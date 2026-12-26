from flask import Blueprint, request, redirect, url_for, session, render_template, jsonify, current_app
import sqlalchemy
import time
import datetime
from utils import (
    login_required, fetch_problems_by_filter, get_all_filters,
    check_answer_match, calculate_regular_points, is_unambiguous_math_answer, is_auto_gradable_answer, evaluate_submission,
    is_public_user, problem_ids_have_mathcounts, is_problem_mathcounts,
    ensure_playlist_visibility_schema, can_view_playlist,
)
import json
from db_aws import sql_db

arena_bp = Blueprint('arena', __name__)


def _ensure_collaborative_schema(conn):
    """Ensure room_collaborative_state table and rooms.collaborative_scored column exist."""
    conn.execute(sqlalchemy.text('''
        CREATE TABLE IF NOT EXISTS room_collaborative_state (
            id INT AUTO_INCREMENT PRIMARY KEY,
            room_id INT NOT NULL,
            problem_id INT NOT NULL,
            problem_index INT NOT NULL,
            assigned_user VARCHAR(255) DEFAULT NULL,
            user1_answer TEXT DEFAULT NULL,
            double_check_user VARCHAR(255) DEFAULT NULL,
            user2_answer TEXT DEFAULT NULL,
            final_answer TEXT DEFAULT NULL,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
            UNIQUE KEY unique_room_prob (room_id, problem_id)
        )
    '''))
    col = conn.execute(sqlalchemy.text("SHOW COLUMNS FROM rooms LIKE 'collaborative_scored'")).fetchone()
    if not col:
        conn.execute(sqlalchemy.text("ALTER TABLE rooms ADD COLUMN collaborative_scored TINYINT DEFAULT 0"))
    sg_col = conn.execute(sqlalchemy.text("SHOW COLUMNS FROM room_collaborative_state LIKE 'self_grade_result'")).fetchone()
    if not sg_col:
        conn.execute(sqlalchemy.text("ALTER TABLE room_collaborative_state ADD COLUMN self_grade_result INT DEFAULT NULL"))


def _ensure_collaborative_rows(conn, room_id, problem_ids):
    """Ensure every problem in the room's contest has a row in room_collaborative_state."""
    _ensure_collaborative_schema(conn)
    for idx, pid in enumerate(problem_ids):
        conn.execute(sqlalchemy.text('''
            INSERT IGNORE INTO room_collaborative_state (room_id, problem_id, problem_index)
            VALUES (:room_id, :problem_id, :problem_index)
        '''), {'room_id': int(room_id), 'problem_id': int(pid), 'problem_index': idx})
    conn.commit()


def _evaluate_collaborative_answer(final_ans, self_grade_result, true_ans, accepted_ans, q_num, lvl, fmt):
    """Evaluate a collaborative final answer, returning (is_correct, needs_self_grade, pts)."""
    final_ans = (final_ans or '').strip()
    if not final_ans:
        return False, False, 0

    eval_result = evaluate_submission(final_ans, true_ans, accepted_ans)
    cand_answers = eval_result['candidates']
    can_auto_grade = eval_result['can_auto_grade']

    is_correct = False
    needs_self_grade = False
    if eval_result['matched']:
        is_correct = True
    elif cand_answers and can_auto_grade:
        is_correct = False
    else:
        # No answer in DB or answer requires self-grading (algebraic, dates, lists, base-n)
        needs_self_grade = True
        if self_grade_result == 2:
            is_correct = True
        elif self_grade_result == 0:
            is_correct = False

    pts = 0
    if is_correct and q_num is not None:
        pts = calculate_regular_points(q_num, lvl, fmt, button_factor=2)
    return is_correct, needs_self_grade, pts


def _get_room_host(conn, room_id):
    """Return the username of the room host (first user in room{room_id})."""
    row = conn.execute(sqlalchemy.text(f"SELECT username FROM room{int(room_id)} ORDER BY id ASC LIMIT 1")).fetchone()
    return row[0] if row else None


def update_in_lobby_flag(username, set_flag):
    """Updates the in_room flag in the arena table."""
    with sql_db.connect() as conn:
        try:
            conn.execute(sqlalchemy.text('''
                UPDATE arena SET in_room = :set_flag, last_active_time = CURRENT_TIMESTAMP WHERE username = :username
            '''), {'username': username, 'set_flag': set_flag})
            conn.commit()
        except Exception as e:
            print(f"Error updating arena table: {e}")

def _stamp_state_change(conn, room_id):
    """Attempt to stamp last_state_change; silently ignored if the column doesn't exist yet."""
    try:
        conn.execute(sqlalchemy.text(
            'UPDATE rooms SET last_state_change = NOW() WHERE id = :room_id'
        ), {'room_id': room_id})
        conn.commit()
    except Exception:
        pass  # Column not yet migrated; harmless



@arena_bp.route('/math_arena')
@login_required
def math_arena():
    # make a list of any rooms that have been busy for more than 70 minutes
    # Always use the authenticated username on scoreboards
    session['codename'] = session.get('username')
    try:
        with sql_db.connect() as conn:
            dead_rooms = conn.execute(sqlalchemy.text('''
                SELECT id FROM rooms WHERE
                    (room_state = 'busy' AND start_time < NOW() - INTERVAL 70 MINUTE)
                    OR (room_state IN ('init', 'setup', 'joinable')
                        AND (last_state_change IS NULL OR last_state_change < NOW() - INTERVAL 10 MINUTE))
            ''')).fetchall()
            for room in dead_rooms:
                room_id = room[0]
                conn.execute(sqlalchemy.text('''
                    UPDATE rooms SET room_state = 'empty' WHERE id = :room_id
                '''), {'room_id': room_id})
                conn.commit()
                _stamp_state_change(conn, room_id)
                # Remove users from the room table
                room_table_name = f"room{room_id}"
                conn.execute(sqlalchemy.text(f'''
                    DELETE FROM {room_table_name}
                '''))
    except Exception as e:
        print(f"Error updating busy rooms: {e}")

    username = session.get('username')
    try:
        with sql_db.connect() as conn:
            # Check if the user already exists in the arena table
            existing_user = conn.execute(sqlalchemy.text('''
                SELECT username FROM arena WHERE username = :username
            '''), {'username': username}).fetchone()

            if existing_user is None:
                # Insert a new row if the user doesn't exist
                conn.execute(sqlalchemy.text('''
                    INSERT INTO arena (username) VALUES (:username)
                '''), {'username': username})
            conn.commit()
            update_in_lobby_flag(username, True)
    except Exception as e:
        print(f"Error updating arena table: {e}")

    try:
        with sql_db.connect() as conn:
            # Expire lobby presence for users inactive for more than 2 minutes
            conn.execute(sqlalchemy.text('''
                UPDATE arena SET in_room = FALSE
                WHERE in_room = TRUE AND last_active_time < NOW() - INTERVAL 2 MINUTE
            '''))
            conn.commit()
            users = conn.execute(sqlalchemy.text('''
                SELECT username FROM arena WHERE in_room = TRUE
            ''')).fetchall()
    except Exception as e:
        print(f"Error fetching users from arena table: {e}")
        users = []

    try:
        with sql_db.connect() as conn:
            rooms = conn.execute(sqlalchemy.text('''
                SELECT id, room_state FROM rooms
            ''')).fetchall()
            room_states = {room[0]: room[1] for room in rooms}  # Create a dictionary of room states
    except Exception as e:
        print(f"Error fetching room states: {e}")
        room_states = {}  # Default to empty dictionary if there's an error

    error_message = request.args.get('error_message')

    #get list of users in each room
    users_in_rooms = {} 
    for room_id in room_states.keys():
        try:
            with sql_db.connect() as conn:
                users_in_rooms[room_id] = conn.execute(sqlalchemy.text(f'''
                    SELECT username FROM room{room_id}
                ''')).fetchall()
        except Exception as e:
            print(f"Error fetching users in room {room_id}: {e}")
            users_in_rooms[room_id] = []

    return render_template('math_arena.html', users=users, room_states=room_states, error_message=error_message, users1=users_in_rooms.get(1, []), users2=users_in_rooms.get(2, []), users3=users_in_rooms.get(3, []), users4=users_in_rooms.get(4, []), users5=users_in_rooms.get(5, []))

def id_to_color_and_name(room_id):
    room_colors = {
        '1': '#3498db',  # Blue
        '2': '#e74c3c',  # Red
        '3': '#9b59b6',  # Purple
        '4': '#f39c12',  # Orange
        '5': '#16823e',  # Green
    }
    room_names = {
        '1': 'Blue',
        '2': 'Red',
        '3': 'Purple',
        '4': 'Orange',
        '5': 'Green'
    }
    return room_colors.get(room_id), room_names.get(room_id)    

_ROOM_LAST_ACTIVE_ENSURED = set()
ROOM_PRESENCE_TIMEOUT_MINUTES = 5


def ensure_room_last_active_column(conn, room_id):
    """Ensure room{room_id} has a last_active_time column for stale-presence cleanup."""
    try:
        room_num = int(room_id)
    except (TypeError, ValueError):
        return
    if room_num in _ROOM_LAST_ACTIVE_ENSURED:
        return
    room_table = f"room{room_num}"
    try:
        inspector = sqlalchemy.inspect(conn)
        if not inspector.has_table(room_table):
            return
        cols = {c['name'] for c in inspector.get_columns(room_table)}
        if 'last_active_time' not in cols:
            conn.execute(sqlalchemy.text(
                f"ALTER TABLE {room_table} ADD COLUMN last_active_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP"
            ))
            conn.commit()
        _ROOM_LAST_ACTIVE_ENSURED.add(room_num)
    except Exception as e:
        print(f"Error ensuring last_active_time on {room_table}: {e}")


def touch_room_user(conn, room_id, username):
    """Refresh last_active_time for username in room{room_id}."""
    if not room_id or not username:
        return
    try:
        room_num = int(room_id)
    except (TypeError, ValueError):
        return
    ensure_room_last_active_column(conn, room_num)
    try:
        conn.execute(sqlalchemy.text(
            f"UPDATE room{room_num} SET last_active_time = CURRENT_TIMESTAMP WHERE username = :username"
        ), {'username': username})
        conn.commit()
    except Exception as e:
        print(f"Error touching room {room_num} for {username}: {e}")


def expire_stale_room_users(room_id, timeout_minutes=ROOM_PRESENCE_TIMEOUT_MINUTES):
    """Remove inactive users from room{room_id} and reset room to 'empty' if no users remain."""
    try:
        room_num = int(room_id)
    except (TypeError, ValueError):
        return
    room_table = f"room{room_num}"
    try:
        with sql_db.connect() as conn:
            ensure_room_last_active_column(conn, room_num)
            if room_num not in _ROOM_LAST_ACTIVE_ENSURED:
                return
            result = conn.execute(sqlalchemy.text(
                f"DELETE FROM {room_table} "
                f"WHERE last_active_time IS NOT NULL "
                f"AND last_active_time < NOW() - INTERVAL {int(timeout_minutes)} MINUTE"
            ))
            deleted = result.rowcount or 0
            conn.commit()

            if deleted > 0:
                remaining = conn.execute(sqlalchemy.text(
                    f"SELECT username FROM {room_table}"
                )).fetchall()
                if not remaining:
                    conn.execute(sqlalchemy.text(
                        "UPDATE rooms SET room_state = 'empty' WHERE id = :room_id"
                    ), {'room_id': room_num})
                    conn.execute(sqlalchemy.text(
                        "DELETE FROM room_demo_requests WHERE room_id = :room_id"
                    ), {'room_id': room_num})
                    conn.execute(sqlalchemy.text(
                        "DELETE FROM room_problem_solvers WHERE room_id = :room_id"
                    ), {'room_id': room_num})
                    conn.commit()
                    _stamp_state_change(conn, room_num)
    except Exception as e:
        print(f"Error expiring stale users in room {room_num}: {e}")


def join_room(room_table_name, username, conn, room_id):
    ensure_room_last_active_column(conn, room_id)
    # Check if the user is already in the room
    existing_user = conn.execute(sqlalchemy.text(f'''
        SELECT username FROM {room_table_name} WHERE username = :username
    '''), {'username': username}).fetchone()

    if not existing_user:
        # Insert the user into the room table
        conn.execute(sqlalchemy.text(f'''
            INSERT INTO {room_table_name} (username) VALUES (:username)
        '''), {'username': username})
        conn.commit()
        # if user is in another roomN, delete that row
        for i in range(1, 6):
            if i != int(room_id):
                conn.execute(sqlalchemy.text(f'''
                    DELETE FROM room{i} WHERE username = :username
                '''), {'username': username})
                conn.commit()
    else:
        touch_room_user(conn, room_id, username)


@arena_bp.route('/arena_setup', methods=['GET'])
@login_required
def arena_setup():
    username = session.get('username')
    print(f"username: {username}")
    room_id = request.args.get('room_id',None)
    if room_id:
        session['room_id'] = room_id
    else:
        room_id = session.get('room_id')
    room_color, room_name = id_to_color_and_name(room_id)
    try:
        with sql_db.connect() as conn:
            # Check the room_state
            room = conn.execute(sqlalchemy.text('''
                SELECT room_state FROM rooms WHERE id = :room_id
            '''), {'room_id': room_id}).fetchone()

            room_number = room_id
            room_table_name = f"room{room_number}"

            print("room state:", room[0])

            if room and room[0] == 'empty':
                print("Room is empty, setting up...")
                # Update the room_state to 'init'
                conn.execute(sqlalchemy.text('''
                    UPDATE rooms SET room_state = 'init' WHERE id = :room_id
                '''), {'room_id': room_id})
                _stamp_state_change(conn, room_id)
                # we remove all users and scores from the room
                conn.execute(sqlalchemy.text(f'''
                    DELETE FROM {room_table_name}
                '''))
                conn.execute(sqlalchemy.text('''
                    DELETE FROM room_demo_requests WHERE room_id = :room_id
                '''), {'room_id': room_id})
                conn.execute(sqlalchemy.text('''
                    DELETE FROM room_problem_solvers WHERE room_id = :room_id
                '''), {'room_id': room_id})
                try:
                    _ensure_collaborative_schema(conn)
                    conn.execute(sqlalchemy.text('''
                        DELETE FROM room_collaborative_state WHERE room_id = :room_id
                    '''), {'room_id': room_id})
                    conn.execute(sqlalchemy.text('''
                        UPDATE rooms SET collaborative_scored = 0 WHERE id = :room_id
                    '''), {'room_id': room_id})
                except Exception as ce:
                    print(f"Note clearing collaborative state: {ce}")
                conn.commit()
                #session['filter_criteria'] = None
                if not (session.get('playlist_id') and not session.get('filter_criteria')):
                    session['filter_name'] = f"arena_{room_id}"
                return redirect(url_for('arena.arena_setup', room_id=room_id))
            elif room and room[0] == 'init':
                print("Room is init...")
                # Add the username to the room
                join_room(room_table_name, username, conn, room_id)
                # Set the room_state to 'setup'
                conn.execute(sqlalchemy.text('''
                    UPDATE rooms SET room_state = 'setup' WHERE id = :room_id
                '''), {'room_id': room_id})
                conn.commit()
                _stamp_state_change(conn, room_id)
            elif room and room[0] == 'setup':
                print("Room is being set up...")
                # Check if the user is already in the room (e.g. the host reloading setup)
                existing_user = conn.execute(sqlalchemy.text(f'''
                    SELECT username FROM {room_table_name} WHERE username = :username
                '''), {'username': username}).fetchone()
                if not existing_user:
                    # Allow guests to enter the waiting room early while host finishes setup
                    join_room(room_table_name, username, conn, room_id)
                    update_in_lobby_flag(username, False)
                    return redirect(url_for('arena.waiting_room', room_id=room_id))
            elif room and room[0] == 'joinable':
                print("Room is joinable...")
                # Add the username to the room
                join_room(room_table_name, username, conn, room_id)
                # Redirect to waiting_room
                update_in_lobby_flag(username, False)
                #read the rooms db to get various parameters
                try:
                    with sql_db.connect() as conn:
                        room_id = session.get('room_id')
                        room = conn.execute(sqlalchemy.text('''
                            SELECT collaborative, filter_name, time_limit, live_scoreboard, mode FROM rooms WHERE id = :room_id
                        '''), {'room_id': room_id}).fetchone()
                    if room:
                        room_mode = room[4] if len(room) > 4 and room[4] else ('collaborative' if room[0]==1 else 'competitive')
                        session['collaborative'] = room_mode
                        session['mode'] = room_mode
                        filter_name_from_db = room[1]
                        session['filter_name'] = filter_name_from_db # Set session for other parts of the app
                        session['time_limit'] = room[2]
                        session['live_scoreboard'] = True if room[3]==1 else False
                        
                        if filter_name_from_db:
                            if filter_name_from_db.startswith('playlist_'):
                                pl_id = int(filter_name_from_db.split('_')[1])
                                with sql_db.connect() as conn:
                                    pl_row = conn.execute(sqlalchemy.text('''
                                        SELECT id, name, problem_ids FROM playlists WHERE id = :id
                                    '''), {'id': pl_id}).fetchone()
                                    if pl_row and pl_row[2]:
                                        session['playlist_id'] = pl_row[0]
                                        session['playlist_name'] = pl_row[1]
                                        session['filter_criteria'] = None
                                        problem_ids = [int(i) for i in pl_row[2].split(',') if i.strip().isdigit()]
                                    else:
                                        problem_ids = []
                            else:
                                with sql_db.connect() as conn:
                                    # Query for the filter settings using the filter_name from the rooms table
                                    result = conn.execute(sqlalchemy.text('''
                                        SELECT start_year, end_year, formats, levels, classifications, tags, start_question, end_question, shuffle
                                        FROM filters
                                        WHERE username = :filter_name
                                        ORDER BY id DESC LIMIT 1
                                    '''), {'filter_name': filter_name_from_db}).fetchone()

                                    if result:
                                        # Update session with the loaded filter settings
                                        session['filter_criteria'] = {
                                            'start_year': result[0],
                                            'end_year': result[1],
                                            'formats': result[2].split(','),
                                            'levels': result[3].split(','),
                                            'classifications': result[4].split(',') if result[4] else [],
                                            'tags': result[5].split(',') if result[5] else [],
                                            'start_question': result[6],
                                            'end_question': result[7],
                                            'shuffle': bool(result[8])
                                        }
                                    else:
                                        print(f"--- Filter {filter_name_from_db} NOT FOUND for user {username} ---")
                                filter_criteria = session.get('filter_criteria', None)
                                problem_ids = fetch_problems_by_filter(
                                    sql_db, filter_criteria, room_id=int(room_id),
                                    exclude_mathcounts=is_public_user(sql_db),
                                )
                        else:
                            problem_ids = []

                        session['problem_ids'] = problem_ids
                        session['problem_index'] = 0  # Start with the first problem
                        session['show_answer'] = False  # Hide answer
                        session['points'] = 0  # Reset score to 0
                        session['awarded_problems'] = []
                    else:
                        print(f"Room {room_id} not found in the database.")
                        filter_criteria = None
                except Exception as e:
                    print(f"Error reading rooms db: {e}")
                return redirect(url_for('arena.waiting_room', room_id=room_id, time_limit=session['time_limit'], mode=session.get('mode', session.get('collaborative', 'competitive')), show_live_score=session['live_scoreboard']))
            else:
                # Redirect back to math_arena with an error message
                return redirect(url_for('arena.math_arena', error_message="Sorry, this room is currently busy."))

        update_in_lobby_flag(username, False)
    except Exception as e:
        print(f"Error updating arena table: {e}")

    print("Room ID:", room_id)
    all_filters = get_all_filters(sql_db, exclude_mathcounts=is_public_user(sql_db))

    # Filter out filters with more than 30 problems
    filters = []
    for filter_username in all_filters:
        filter_username = filter_username[0]
        try:
            with sql_db.connect() as conn:
                # Query for the filter settings of the specified username
                result = conn.execute(sqlalchemy.text('''
                    SELECT start_year, end_year, formats, levels, classifications, tags, start_question, end_question, shuffle
                    FROM filters
                    WHERE username = :username
                    ORDER BY id DESC LIMIT 1
                '''), {'username': filter_username}).fetchone()

                if result:
                    filter_criteria = {
                        'start_year': result[0],
                        'end_year': result[1],
                        'formats': result[2].split(','),
                        'levels': result[3].split(','),
                        'classifications': result[4].split(',') if result[4] else [],
                        'tags': result[5].split(',') if result[5] else [],
                        'start_question': result[6],
                        'end_question': result[7],
                        'shuffle': bool(result[8])
                    }
                    problem_ids = fetch_problems_by_filter(sql_db, filter_criteria, exclude_mathcounts=is_public_user(sql_db))
                    if problem_ids and len(problem_ids) <= 30:
                        filters.append((filter_username,))
        except Exception as e:
            print(f"Error loading filter for {filter_username}: {e}")

    # Fetch playlists for the Playlists tab (hide Mathcounts playlists for public users)
    exclude_mc = is_public_user(sql_db)
    playlists = []
    try:
        with sql_db.connect() as conn:
            ensure_playlist_visibility_schema(conn)
            rows = conn.execute(sqlalchemy.text('''
                SELECT id, name, description, created_by,
                       (LENGTH(problem_ids) - LENGTH(REPLACE(problem_ids, ',', '')) + 1) AS problem_count,
                       problem_ids, is_public
                FROM playlists
                ORDER BY name ASC
            ''')).fetchall()
            for r in rows:
                if not can_view_playlist(session.get('username'), r[3], r[6]):
                    continue
                if exclude_mc:
                    pids = [int(i) for i in (r[5] or '').split(',') if i.strip().isdigit()]
                    if problem_ids_have_mathcounts(conn, pids):
                        continue
                playlists.append(r)
    except Exception as e:
        print(f"Error fetching playlists for arena setup: {e}")
        playlists = []

    return render_template('arena_setup.html', room_color=room_color, room_name=room_name,
                           filters=filters, playlists=playlists)

@arena_bp.route('/waiting_room')
@login_required
def waiting_room():
    time_limit = request.args.get('time_limit', None)
    mode = request.args.get('mode', None) or session.get('mode', 'competitive')
    show_live_score = request.args.get('show_live_score', None)
    room_id = request.args.get('room_id')  # Get the room ID from the request

    room_color, room_name = id_to_color_and_name(room_id)
    # Validate room_color, default to white if invalid
    if not room_color or not room_color.startswith('#') or len(room_color) != 7:
        room_color = '#FFFFFF'

    from db_aws import get_users_in_room  # Import the new function
    users = get_users_in_room(sql_db, room_id)  # Fetch the users in the room
    #determine whether the current user is first in the list of users
    username = session.get('username')
    is_first_user = False
    if users and users[0] == username:
        is_first_user = True

    playlist_info = None
    try:
        with sql_db.connect() as conn:
            room = conn.execute(sqlalchemy.text('''
                SELECT room_state, filter_name, time_limit, live_scoreboard, mode
                FROM rooms WHERE id = :room_id
            '''), {'room_id': room_id}).fetchone()
            room_state = room[0] if room else 'unknown'
            filter_name_db = room[1] if room and len(room) > 1 else None
            if time_limit is None and room and len(room) > 2 and room[2] is not None:
                time_limit = room[2]
            if show_live_score is None and room and len(room) > 3 and room[3] is not None:
                show_live_score = bool(room[3])
            if room and len(room) > 4 and room[4]:
                mode = room[4]

            pl_id = None
            if filter_name_db and str(filter_name_db).startswith('playlist_'):
                try:
                    pl_id = int(str(filter_name_db).split('_')[1])
                except (IndexError, ValueError):
                    pl_id = None
            elif not session.get('filter_criteria') and session.get('playlist_id'):
                pl_id = session.get('playlist_id')

            if pl_id is not None:
                pl_row = conn.execute(sqlalchemy.text('''
                    SELECT name, description, problem_ids FROM playlists WHERE id = :id
                '''), {'id': pl_id}).fetchone()
                if pl_row:
                    p_ids = [p for p in (pl_row[2] or '').split(',') if p.strip().isdigit()]
                    playlist_info = {
                        'name': pl_row[0],
                        'description': pl_row[1] or '',
                        'problem_count': len(p_ids),
                    }
    except Exception as e:
        print(f"Error fetching room state: {e}")
        room_state = 'unknown'

    return render_template(
        'waiting_room.html',
        time_limit=time_limit,
        mode=mode,
        show_live_score=show_live_score,
        users=users,
        room_color=room_color,
        room_name=room_name,
        room_id=room_id,
        room_state=room_state,
        is_first_user=is_first_user,
        playlist_info=playlist_info,
    )

@arena_bp.route('/get_users_in_room/<int:room_id>')
@login_required
def get_users_in_room_api(room_id):
    if room_id not in (1, 2, 3, 4, 5):
        return jsonify([]), 400
    username = session.get('username')
    if username and str(session.get('room_id')) == str(room_id):
        try:
            with sql_db.connect() as conn:
                touch_room_user(conn, room_id, username)
        except Exception as e:
            print(f"Error touching room user on poll: {e}")
    expire_stale_room_users(room_id)
    from db_aws import get_users_in_room
    users = get_users_in_room(sql_db, room_id)
    return jsonify(users)

@arena_bp.route('/room_heartbeat', methods=['POST'])
@login_required
def room_heartbeat():
    """Lightweight endpoint called by room pages to keep user presence active."""
    username = session.get('username')
    room_id = session.get('room_id')
    if username and room_id:
        try:
            with sql_db.connect() as conn:
                touch_room_user(conn, room_id, username)
        except Exception as e:
            print(f"Error in room_heartbeat: {e}")
    return '', 204

@arena_bp.route('/get_room_scores/<int:room_id>')
@login_required
def get_room_scores_api(room_id):
    if room_id not in (1, 2, 3, 4, 5):
        return jsonify([]), 400
    try:
        current_user = session.get('username')
        with sql_db.connect() as conn:
            if current_user and str(session.get('room_id')) == str(room_id):
                touch_room_user(conn, room_id, current_user)
            room_table_name = f"room{room_id}"
            scores_result = conn.execute(sqlalchemy.text(f'''
                SELECT username, score FROM {room_table_name} ORDER BY score DESC, username ASC
            ''')).fetchall()
            scores_data = []
            for row in scores_result:
                scores_data.append({
                    'username': row[0],
                    'score': row[1] if row[1] is not None else 0,
                    'is_current_user': (row[0] == current_user)
                })
            return jsonify(scores_data)
    except Exception as e:
        print(f"Error fetching room scores: {e}")
        return jsonify([]), 500


@arena_bp.route('/lobby_state')
@login_required
def lobby_state():
    """AJAX endpoint returning current room states and user lists for the lobby page."""
    username = session.get('username')
    if username:
        update_in_lobby_flag(username, True)

    try:
        with sql_db.connect() as conn:
            rooms = conn.execute(sqlalchemy.text(
                'SELECT id, room_state FROM rooms'
            )).fetchall()
            room_states = {room[0]: room[1] for room in rooms}
    except Exception as e:
        print(f"Error fetching room states for lobby_state: {e}")
        room_states = {}

    users_in_rooms = {}
    for room_id in room_states.keys():
        expire_stale_room_users(room_id)
        try:
            with sql_db.connect() as conn:
                rows = conn.execute(sqlalchemy.text(f'SELECT username FROM room{room_id}')).fetchall()
                users_in_rooms[room_id] = [r[0] for r in rows]
        except Exception as e:
            users_in_rooms[room_id] = []

    # Re-fetch room states in case stale user expiration reset a room to 'empty'
    try:
        with sql_db.connect() as conn:
            rooms = conn.execute(sqlalchemy.text(
                'SELECT id, room_state FROM rooms'
            )).fetchall()
            room_states = {room[0]: room[1] for room in rooms}
    except Exception as e:
        pass

    try:
        with sql_db.connect() as conn:
            # Expire stale lobby presence before returning the list
            conn.execute(sqlalchemy.text(
                'UPDATE arena SET in_room = FALSE '
                'WHERE in_room = TRUE AND last_active_time < NOW() - INTERVAL 2 MINUTE'
            ))
            conn.commit()
            lobby_rows = conn.execute(sqlalchemy.text(
                'SELECT username FROM arena WHERE in_room = TRUE'
            )).fetchall()
            lobby_users = [r[0] for r in lobby_rows]
    except Exception as e:
        lobby_users = []

    return jsonify({
        'room_states': room_states,
        'users_in_rooms': users_in_rooms,
        'lobby_users': lobby_users
    })


@arena_bp.route('/lobby_heartbeat', methods=['POST'])
@login_required
def lobby_heartbeat():
    """Lightweight endpoint called by the lobby page to keep user presence active."""
    username = session.get('username')
    if username:
        update_in_lobby_flag(username, True)
    return '', 204


@arena_bp.route('/lobby_leave', methods=['POST'])
@login_required
def lobby_leave():
    """Called on page unload/hide to clear user from lobby immediately."""
    username = session.get('username')
    if username:
        update_in_lobby_flag(username, False)
    return '', 204


def leave_current_room(username, room_id):
    """Remove username from room{room_id} and reset room to 'empty' if no users remain."""
    if not room_id or not username:
        return
    try:
        room_num = int(room_id)
    except (TypeError, ValueError):
        return
    room_table_name = f"room{room_num}"
    try:
        with sql_db.connect() as conn:
            conn.execute(sqlalchemy.text(f'''
                DELETE FROM {room_table_name} WHERE username = :username
            '''), {'username': username})
            conn.commit()
    except Exception as e:
        print(f"Error exiting room {room_num}: {e}")

    try:
        with sql_db.connect() as conn:
            users_in_room = conn.execute(sqlalchemy.text(f'''
                SELECT username FROM {room_table_name}
            ''')).fetchall()
            if not users_in_room:
                conn.execute(sqlalchemy.text('''
                    UPDATE rooms SET room_state = 'empty' WHERE id = :room_id
                '''), {'room_id': room_num})
                conn.execute(sqlalchemy.text('''
                    DELETE FROM room_demo_requests WHERE room_id = :room_id
                '''), {'room_id': room_num})
                conn.execute(sqlalchemy.text('''
                    DELETE FROM room_problem_solvers WHERE room_id = :room_id
                '''), {'room_id': room_num})
                conn.commit()
                _stamp_state_change(conn, room_num)
    except Exception as e:
        print(f"Error checking users in room {room_num}: {e}")


@arena_bp.route('/exit_room')
@login_required
def exit_room():
    username = session.get('username')
    room_id = session.get('room_id')
    print(f"Exiting room {room_id} for user {username}")
    leave_current_room(username, room_id)

    update_in_lobby_flag(username, True)
    session.pop('room_id', None)  # Remove room_id from session
    return redirect(url_for('arena.math_arena'))

@arena_bp.route('/start_contest/<room_id>')
@login_required
def start_contest(room_id):
    try:
        with sql_db.connect() as conn:
            conn.execute(sqlalchemy.text('''
                UPDATE rooms SET room_state = 'busy' WHERE id = :room_id
            '''), {'room_id': room_id})
            conn.commit()
            _stamp_state_change(conn, room_id)
    except Exception as e:
        print(f"Error updating room state: {e}")
    session['room_id'] = room_id
    # add timestamp column to rooms table
    #try:
    #    with sql_db.connect() as conn:
    #        conn.execute(sqlalchemy.text('''
    #            ALTER TABLE rooms ADD COLUMN start_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    #        '''))
    #        conn.commit()
    #except Exception as e:
    #    print(f"Error adding start_time column: {e}")

    #set the timestamp for the current room to the current time
    try:
        with sql_db.connect() as conn:
            conn.execute(sqlalchemy.text('''
                UPDATE rooms SET start_time = CURRENT_TIMESTAMP WHERE id = :room_id
            '''), {'room_id': room_id})
            conn.execute(sqlalchemy.text('''
                DELETE FROM room_demo_requests WHERE room_id = :room_id
            '''), {'room_id': room_id})
            conn.execute(sqlalchemy.text('''
                DELETE FROM room_problem_solvers WHERE room_id = :room_id
            '''), {'room_id': room_id})
            conn.commit()
    except Exception as e:
        print(f"Error updating start_time and clearing room demo requests: {e}")

    return redirect(url_for('arena.arena_problem'))

@arena_bp.route('/leave_room_and_logout')
@login_required
def leave_room_and_logout():
    username = session.get('username')
    room_id = session.get('room_id')
    leave_current_room(username, room_id)
    update_in_lobby_flag(username, False)
    return redirect(url_for('logout'))


@arena_bp.route('/arena_problem')
@login_required
def arena_problem():
    # If this user's session doesn't have problem_ids (e.g. they joined late or refreshed
    # after a session expiry), reload everything from the rooms DB.
    if not session.get('problem_ids'):
        try:
            with sql_db.connect() as conn:
                room_id = session.get('room_id')
                room = conn.execute(sqlalchemy.text('''
                    SELECT collaborative, filter_name, time_limit, live_scoreboard, mode FROM rooms WHERE id = :room_id
                '''), {'room_id': room_id}).fetchone()
            if room:
                room_mode = room[4] if len(room) > 4 and room[4] else ('collaborative' if room[0] == 1 else 'competitive')
                session['collaborative'] = room_mode
                session['mode'] = room_mode
                filter_name_from_db = room[1]
                session['filter_name'] = filter_name_from_db
                session['time_limit'] = room[2]
                session['live_scoreboard'] = True if room[3] == 1 else False

                if filter_name_from_db:
                    if filter_name_from_db.startswith('playlist_'):
                        pl_id = int(filter_name_from_db.split('_')[1])
                        with sql_db.connect() as conn:
                            pl_row = conn.execute(sqlalchemy.text('''
                                SELECT id, name, problem_ids FROM playlists WHERE id = :id
                            '''), {'id': pl_id}).fetchone()
                            if pl_row and pl_row[2]:
                                session['playlist_id'] = pl_row[0]
                                session['playlist_name'] = pl_row[1]
                                session['filter_criteria'] = None
                                problem_ids = [int(i) for i in pl_row[2].split(',') if i.strip().isdigit()]
                            else:
                                problem_ids = []
                    else:
                        with sql_db.connect() as conn:
                            result = conn.execute(sqlalchemy.text('''
                                SELECT start_year, end_year, formats, levels, classifications, tags, start_question, end_question, shuffle
                                FROM filters
                                WHERE username = :filter_name
                                ORDER BY id DESC LIMIT 1
                            '''), {'filter_name': filter_name_from_db}).fetchone()
                            if result:
                                session['filter_criteria'] = {
                                    'start_year': result[0],
                                    'end_year': result[1],
                                    'formats': result[2].split(','),
                                    'levels': result[3].split(','),
                                    'classifications': result[4].split(',') if result[4] else [],
                                    'tags': result[5].split(',') if result[5] else [],
                                    'start_question': result[6],
                                    'end_question': result[7],
                                    'shuffle': bool(result[8])
                                }

                        filter_criteria = session.get('filter_criteria', None)
                        problem_ids = fetch_problems_by_filter(
                            sql_db, filter_criteria, room_id=int(room_id),
                            exclude_mathcounts=is_public_user(sql_db),
                        )
                else:
                    problem_ids = []

                session['problem_ids'] = problem_ids
                session['problem_index'] = 0

                if is_public_user(sql_db) and problem_ids:
                    with sql_db.connect() as conn:
                        if problem_ids_have_mathcounts(conn, problem_ids):
                            session.pop('problem_ids', None)
                            return redirect(url_for('arena.math_arena', error_message="That room contains MATHCOUNTS problems and is restricted to Iroquois Mathcounts members."))
                session['show_answer'] = False
                session['points'] = 0
                session['awarded_problems'] = []
            else:
                print(f"Room not found in the database when reloading.")
        except Exception as e:
            print(f"Error reloading room state from DB: {e}")
    elapsed_time = 0  # Initialize elapsed_time
    # grab the timestamp from the rooms table
    try:
        with sql_db.connect() as conn:
            room_id = session.get('room_id')
            start_time_result = conn.execute(sqlalchemy.text('''
                SELECT start_time FROM rooms WHERE id = :room_id
            '''), {'room_id': room_id}).fetchone()

            if start_time_result and start_time_result[0]:
                start_time = start_time_result[0]
                current_time = datetime.datetime.now()

                start_time_epoch = time.mktime(start_time.timetuple())
                current_time_epoch = time.mktime(current_time.timetuple())

                elapsed_time = current_time_epoch - start_time_epoch
            conn.commit()
    except Exception as e:
        print(f"Error fetching start_time: {e}")
    room_id = session.get('room_id')
    time_limit = session.get('time_limit')
    remaining_time_sec = time_limit * 60 - elapsed_time if time_limit else None

    if remaining_time_sec is not None and remaining_time_sec <= 0:
        return redirect(url_for('arena.contest_summary', room_id=room_id))

    room_color, room_name = id_to_color_and_name(room_id)
    # Validate room_color, default to white if invalid
    if not room_color or not room_color.startswith('#') or len(room_color) != 7:
        room_color = '#FFFFFF'
    try:
        with sql_db.connect() as conn:
            problem_ids = session.get('problem_ids', [])
            if not problem_ids:
                return redirect(url_for('arena.math_arena', error_message="Problem list is empty. Please rejoin the room."))
            problem_index = session.get('problem_index', 0)
            my_id = problem_ids[problem_index]
            problem_query = '''
                SELECT classification, link, tags, question_ref, answer_ref, year, level, format, question_number, true_answer FROM problems WHERE id = :id
            '''
            problem = conn.execute(sqlalchemy.text(problem_query), {'id': my_id}).fetchone()
            if not problem:
                return "Problem not found."
            if is_public_user(sql_db) and is_problem_mathcounts(conn, my_id):
                return redirect(url_for('arena.math_arena', error_message="That room contains MATHCOUNTS problems and is restricted to Iroquois Mathcounts members."))
            current_year = problem[5]
            current_format = problem[7]
            current_level = problem[6]
            question_number = problem[8]
            current_classification = problem[0]
            true_answer = problem[9]
            Q_name = problem[3].replace('Questions/', '') if problem[3] else ''
            A_name = problem[4].replace('Answers/', '') if problem[4] else ''
            Q_url = url_for('serve_image', image_type='Questions', image_name=Q_name) if Q_name else ''
            A_url = url_for('serve_image', image_type='Answers', image_name=A_name) if A_name else ''
            show_answer = session.get('show_answer', False)
            user_answer = session.get('user_answer', '')
            problem_index_display = f"{problem_index + 1}/{len(problem_ids)}"
            # Fetch points from the room table
            room_number = room_id
            room_table_name = f"room{room_number}"
            points_query = f'''
                SELECT score FROM {room_table_name} WHERE username = :username
            '''
            points_result = conn.execute(sqlalchemy.text(points_query), {'username': session.get('username')}).fetchone()
            points = points_result[0] if points_result else 0

            auto_correct_message = None
            if session.pop('auto_correct', False):
                pts_val = session.pop('last_points_awarded', 0)
                pts_display = int(pts_val) if float(pts_val).is_integer() else pts_val
                auto_correct_message = f"✓ Correct! {pts_display} points awarded."

            incorrect_message = None
            if session.pop('incorrect', False):
                incorrect_message = "✗ Incorrect."

            badge_notification = session.pop('badge_notification', None)
            star_notification = session.pop('star_notification', None)
            allow_self_grade = session.get('allow_self_grade', False)

            mode = session.get('mode')
            if not mode and room_id:
                try:
                    r = conn.execute(sqlalchemy.text('SELECT mode, collaborative FROM rooms WHERE id = :room_id'), {'room_id': room_id}).fetchone()
                    if r:
                        mode = r[0] if r[0] else ('collaborative' if r[1] == 1 else 'competitive')
                        session['mode'] = mode
                except Exception:
                    mode = 'competitive'

            demo_requested = False
            if mode == 'classroom' and room_id and my_id:
                try:
                    d_req = conn.execute(sqlalchemy.text('''
                        SELECT id FROM room_demo_requests
                        WHERE room_id = :room_id AND problem_id = :problem_id AND username = :username
                    '''), {'room_id': int(room_id), 'problem_id': my_id, 'username': session.get('username')}).fetchone()
                    if d_req:
                        demo_requested = True
                except Exception as e:
                    print(f"Error checking demo request: {e}")

            live_scoreboard = session.get('live_scoreboard')
            if live_scoreboard is None and room_id:
                try:
                    ls = conn.execute(sqlalchemy.text('SELECT live_scoreboard FROM rooms WHERE id = :room_id'), {'room_id': room_id}).fetchone()
                    if ls:
                        live_scoreboard = bool(ls[0])
                        session['live_scoreboard'] = live_scoreboard
                except Exception:
                    live_scoreboard = False

            scores = []
            if live_scoreboard and room_id:
                try:
                    scores_result = conn.execute(sqlalchemy.text(f'''
                        SELECT username, score FROM room{room_id} ORDER BY score DESC, username ASC
                    ''')).fetchall()
                    current_user = session.get('username')
                    scores = [{
                        'username': r[0],
                        'score': r[1] if r[1] is not None else 0,
                        'is_current_user': (r[0] == current_user)
                    } for r in scores_result]
                except Exception as e:
                    print(f"Error fetching live scores: {e}")

            is_host = False
            if mode == 'collaborative' and room_id:
                try:
                    _ensure_collaborative_rows(conn, room_id, problem_ids)
                    is_host = (_get_room_host(conn, room_id) == session.get('username'))
                except Exception as ce:
                    print(f"Error initializing collaborative rows: {ce}")

            return render_template(
                'arena_problem.html',
                question_number=question_number,
                current_year=current_year,
                current_format=current_format,
                current_level=current_level,
                current_classification=current_classification,
                Q_url=Q_url,
                A_url=A_url,
                true_answer=true_answer,
                show_answer=show_answer,
                points=points,
                problem_index_display=problem_index_display,
                my_id=my_id,
                user_answer=user_answer,
                room_id=room_id,
                time_limit=remaining_time_sec,
                room_color=room_color,
                room_name=room_name,
                auto_correct_message=auto_correct_message,
                incorrect_message=incorrect_message,
                allow_self_grade=allow_self_grade,
                badge_notification=badge_notification,
                star_notification=star_notification,
                mode=mode,
                is_host=is_host,
                demo_requested=demo_requested,
                live_scoreboard=bool(live_scoreboard),
                scores=scores
            )
    except Exception as e:
        print(f"Error during display problem: {e}")
        return "An error occurred while displaying the problem."


@arena_bp.route('/jump_to_problem/<int:idx>')
@login_required
def jump_to_problem(idx):
    problem_ids = session.get('problem_ids', [])
    if problem_ids and 0 <= idx < len(problem_ids):
        session['problem_index'] = idx
        session['show_answer'] = False
        session['allow_self_grade'] = False
    return redirect(url_for('arena.arena_problem'))


@arena_bp.route('/collaborative_state/<int:room_id>', methods=['GET'])
@login_required
def collaborative_state(room_id):
    current_user = session.get('username')
    try:
        with sql_db.connect() as conn:
            _ensure_collaborative_schema(conn)
            problem_ids = session.get('problem_ids', [])
            if problem_ids and int(room_id) == int(session.get('room_id') or 0):
                _ensure_collaborative_rows(conn, room_id, problem_ids)

            host_username = _get_room_host(conn, room_id)
            rows = conn.execute(sqlalchemy.text('''
                SELECT
                    rcs.problem_id,
                    rcs.problem_index,
                    rcs.assigned_user,
                    rcs.user1_answer,
                    rcs.double_check_user,
                    rcs.user2_answer,
                    rcs.final_answer,
                    p.year,
                    p.format,
                    p.level,
                    p.question_number
                FROM room_collaborative_state rcs
                LEFT JOIN problems p ON p.id = rcs.problem_id
                WHERE rcs.room_id = :room_id
                ORDER BY rcs.problem_index ASC
            '''), {'room_id': room_id}).fetchall()

            result_rows = []
            for r in rows:
                u1 = r[3] or ''
                u2 = r[5] or ''
                final_a = r[6] or ''
                has_user_ans = bool(u1.strip() or u2.strip())
                highlight_blue = has_user_ans and not bool(final_a.strip())
                fmt_str = r[8].capitalize() if r[8] else ''
                lvl_str = r[9].capitalize() if r[9] else ''
                desc = f"#{r[1] + 1} — {fmt_str}, {r[7]}, {lvl_str} (Q{r[10]})" if r[7] else f"#{r[1] + 1}"
                result_rows.append({
                    'problem_id': r[0],
                    'problem_index': r[1],
                    'description': desc,
                    'assigned_user': r[2] or '',
                    'user1_answer': u1,
                    'double_check_user': r[4] or '',
                    'user2_answer': u2,
                    'final_answer': final_a,
                    'highlight_blue': highlight_blue,
                })

            return jsonify({
                'is_host': (host_username == current_user),
                'host_username': host_username or '',
                'current_user': current_user or '',
                'rows': result_rows,
            })
    except Exception as e:
        print(f"Error fetching collaborative state: {e}")
        return jsonify({'error': str(e)}), 500


@arena_bp.route('/collaborative_action', methods=['POST'])
@login_required
def collaborative_action():
    username = session.get('username')
    data = request.get_json(silent=True) or {}
    room_id = data.get('room_id') or session.get('room_id')
    problem_id = data.get('problem_id')
    action = data.get('action')
    answer = (data.get('answer') or '').strip()

    if not room_id or not problem_id or not action or not username:
        return jsonify({'success': False, 'error': 'Missing parameters'}), 400

    room_id = int(room_id)
    problem_id = int(problem_id)

    try:
        with sql_db.connect() as conn:
            _ensure_collaborative_schema(conn)
            if action == 'reserve_assigned':
                res = conn.execute(sqlalchemy.text('''
                    UPDATE room_collaborative_state
                    SET assigned_user = :username
                    WHERE room_id = :room_id AND problem_id = :problem_id
                      AND (assigned_user IS NULL OR assigned_user = '')
                '''), {'username': username, 'room_id': room_id, 'problem_id': problem_id})
                conn.commit()
                if res.rowcount != 1:
                    return jsonify({'success': False, 'error': 'Already reserved by another user.'}), 409

            elif action == 'unvolunteer_assigned':
                res = conn.execute(sqlalchemy.text('''
                    UPDATE room_collaborative_state
                    SET assigned_user = NULL, user1_answer = NULL
                    WHERE room_id = :room_id AND problem_id = :problem_id
                      AND assigned_user = :username
                '''), {'username': username, 'room_id': room_id, 'problem_id': problem_id})
                conn.commit()
                if res.rowcount != 1:
                    return jsonify({'success': False, 'error': 'You are not the assigned user.'}), 403

            elif action == 'submit_user1_answer':
                res = conn.execute(sqlalchemy.text('''
                    UPDATE room_collaborative_state
                    SET user1_answer = :answer
                    WHERE room_id = :room_id AND problem_id = :problem_id
                      AND assigned_user = :username
                '''), {'answer': answer, 'username': username, 'room_id': room_id, 'problem_id': problem_id})
                conn.commit()
                if res.rowcount != 1:
                    return jsonify({'success': False, 'error': 'Only the assigned user can enter User1 answer.'}), 403

            elif action == 'reserve_double_check':
                res = conn.execute(sqlalchemy.text('''
                    UPDATE room_collaborative_state
                    SET double_check_user = :username
                    WHERE room_id = :room_id AND problem_id = :problem_id
                      AND (double_check_user IS NULL OR double_check_user = '')
                      AND (assigned_user IS NULL OR assigned_user != :username)
                      AND user1_answer IS NOT NULL AND TRIM(user1_answer) != ''
                '''), {'username': username, 'room_id': room_id, 'problem_id': problem_id})
                conn.commit()
                if res.rowcount != 1:
                    return jsonify({'success': False, 'error': 'Cannot reserve double check (User1 answer not submitted yet, already taken, or you are assigned).'}), 409

            elif action == 'unvolunteer_double_check':
                res = conn.execute(sqlalchemy.text('''
                    UPDATE room_collaborative_state
                    SET double_check_user = NULL, user2_answer = NULL
                    WHERE room_id = :room_id AND problem_id = :problem_id
                      AND double_check_user = :username
                '''), {'username': username, 'room_id': room_id, 'problem_id': problem_id})
                conn.commit()
                if res.rowcount != 1:
                    return jsonify({'success': False, 'error': 'You are not the double-check user.'}), 403

            elif action == 'submit_user2_answer':
                res = conn.execute(sqlalchemy.text('''
                    UPDATE room_collaborative_state
                    SET user2_answer = :answer
                    WHERE room_id = :room_id AND problem_id = :problem_id
                      AND double_check_user = :username
                '''), {'answer': answer, 'username': username, 'room_id': room_id, 'problem_id': problem_id})
                conn.commit()
                if res.rowcount != 1:
                    return jsonify({'success': False, 'error': 'Only the double-check user can enter User2 answer.'}), 403

            elif action == 'submit_final_answer':
                host_username = _get_room_host(conn, room_id)
                if host_username != username:
                    return jsonify({'success': False, 'error': 'Only the room host can enter the final answer.'}), 403
                conn.execute(sqlalchemy.text('''
                    UPDATE room_collaborative_state
                    SET final_answer = :answer
                    WHERE room_id = :room_id AND problem_id = :problem_id
                '''), {'answer': answer, 'room_id': room_id, 'problem_id': problem_id})
                conn.commit()

            else:
                return jsonify({'success': False, 'error': 'Unknown action'}), 400

        return jsonify({'success': True})
    except Exception as e:
        print(f"Error in collaborative_action: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500


@arena_bp.route('/toggle_demo_request', methods=['POST'])
@login_required
def toggle_demo_request():
    username = session.get('username')
    data = request.get_json(silent=True) or {}
    room_id = data.get('room_id') or session.get('room_id')
    problem_id = data.get('problem_id')
    requested = data.get('requested', True)

    if not room_id or not problem_id or not username:
        return jsonify({'success': False, 'error': 'Missing parameters'}), 400

    try:
        with sql_db.connect() as conn:
            if requested:
                conn.execute(sqlalchemy.text('''
                    INSERT INTO room_demo_requests (room_id, problem_id, username)
                    VALUES (:room_id, :problem_id, :username)
                    ON DUPLICATE KEY UPDATE username = :username
                '''), {'room_id': int(room_id), 'problem_id': int(problem_id), 'username': username})
            else:
                conn.execute(sqlalchemy.text('''
                    DELETE FROM room_demo_requests
                    WHERE room_id = :room_id AND problem_id = :problem_id AND username = :username
                '''), {'room_id': int(room_id), 'problem_id': int(problem_id), 'username': username})
            conn.commit()
        return jsonify({'success': True, 'requested': requested})
    except Exception as e:
        print(f"Error toggling demo request: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

def optimize_demonstrator_order(requested_problems):
    """
    Orders the `correct_users` list for each requested problem so that picking the first
    student in each list maximizes the number of distinct demonstrators across all problems.
    Uses maximum bipartite matching with load-balanced fallback for repeated assignments.
    """
    if not requested_problems:
        return

    valid_indices = [i for i, p in enumerate(requested_problems) if p.get('correct_users')]
    if not valid_indices:
        return

    match_student = {}
    match_problem = {}

    def dfs(prob_idx, visited):
        solvers = requested_problems[prob_idx]['correct_users']
        # Pass 1: directly match an available solver
        for s in solvers:
            if s not in visited and s not in match_student:
                visited.add(s)
                match_student[s] = prob_idx
                match_problem[prob_idx] = s
                return True
        # Pass 2: find an augmenting path by re-routing an already-matched solver
        for s in solvers:
            if s not in visited:
                visited.add(s)
                prev_prob = match_student[s]
                if dfs(prev_prob, visited):
                    match_student[s] = prob_idx
                    match_problem[prob_idx] = s
                    return True
        return False

    for idx in valid_indices:
        visited = set()
        dfs(idx, visited)

    assignment_count = {s: 0 for p in requested_problems for s in p.get('correct_users', [])}
    for prob_idx, student in match_problem.items():
        assignment_count[student] += 1

    # For any problem that could not be matched to a distinct student,
    # assign the solver who has been chosen as first demonstrator the fewest times so far
    for idx in valid_indices:
        if idx not in match_problem:
            solvers = requested_problems[idx]['correct_users']
            best_solver = min(solvers, key=lambda s: (assignment_count.get(s, 0), s))
            match_problem[idx] = best_solver
            assignment_count[best_solver] = assignment_count.get(best_solver, 0) + 1

    # Reorder each problem's correct_users:
    # 1. Chosen primary demonstrator first
    # 2. Remaining solvers sorted by (assignment_count, username) for maximum diversity on backup picks
    for idx in valid_indices:
        primary = match_problem[idx]
        others = [s for s in requested_problems[idx]['correct_users'] if s != primary]
        others.sort(key=lambda s: (assignment_count.get(s, 0), s))
        requested_problems[idx]['correct_users'] = [primary] + others

@arena_bp.route('/contest_summary/<room_id>')
@login_required
def contest_summary(room_id):
    room_color, room_name = id_to_color_and_name(room_id)
    try:
        with sql_db.connect() as conn:
            room_info = conn.execute(sqlalchemy.text('''
                SELECT collaborative, mode, start_time FROM rooms WHERE id = :room_id
            '''), {'room_id': room_id}).fetchone()

            room_mode = 'competitive'
            room_start_time = None
            if room_info:
                room_mode = room_info[1] if (len(room_info) > 1 and room_info[1]) else ('collaborative' if room_info[0] == 1 else 'competitive')
                room_start_time = room_info[2]

            room_number = room_id
            room_table_name = f"room{room_number}"
            scores_query = f'''
                SELECT username, score FROM {room_table_name} ORDER BY score DESC
            '''
            scores_result = conn.execute(sqlalchemy.text(scores_query)).fetchall()
            scores = [(row[0], row[1]) for row in scores_result]
            users_in_room = [row[0] for row in scores_result]

            collaborative_results = []
            team_score = 0
            is_host = False
            if room_mode == 'collaborative':
                _ensure_collaborative_schema(conn)
                is_host = (_get_room_host(conn, room_id) == session.get('username'))
                collab_rows = conn.execute(sqlalchemy.text('''
                    SELECT
                        rcs.problem_id,
                        rcs.problem_index,
                        rcs.assigned_user,
                        rcs.user1_answer,
                        rcs.double_check_user,
                        rcs.user2_answer,
                        rcs.final_answer,
                        rcs.self_grade_result,
                        p.year,
                        p.format,
                        p.level,
                        p.question_number,
                        p.true_answer,
                        p.accepted_answers,
                        p.answer_ref
                    FROM room_collaborative_state rcs
                    LEFT JOIN problems p ON p.id = rcs.problem_id
                    WHERE rcs.room_id = :room_id
                    ORDER BY rcs.problem_index ASC
                '''), {'room_id': int(room_id)}).fetchall()

                for cr in collab_rows:
                    prob_id = cr[0]
                    final_ans = (cr[6] or '').strip()
                    self_grade_result = cr[7]
                    true_ans = cr[12]
                    accepted_ans = cr[13]
                    ans_ref = cr[14]
                    A_name = ans_ref.replace('Answers/', '') if ans_ref else ''
                    A_url = url_for('serve_image', image_type='Answers', image_name=A_name) if A_name else ''

                    is_correct, needs_self_grade, pts = _evaluate_collaborative_answer(
                        final_ans, self_grade_result, true_ans, accepted_ans,
                        cr[11], cr[10], cr[9]
                    )
                    team_score += pts
                    collaborative_results.append({
                        'problem_id': prob_id,
                        'problem_num': cr[1] + 1,
                        'description': f"#{cr[1] + 1} — {cr[9].capitalize() if cr[9] else ''}, {cr[8]}, {cr[10].capitalize() if cr[10] else ''} (Q{cr[11]})",
                        'assigned_user': cr[2] or '',
                        'user1_answer': cr[3] or '',
                        'double_check_user': cr[4] or '',
                        'user2_answer': cr[5] or '',
                        'final_answer': final_ans,
                        'true_answer': true_ans or '',
                        'A_url': A_url,
                        'is_correct': is_correct,
                        'needs_self_grade': needs_self_grade,
                        'self_grade_result': self_grade_result,
                        'points': int(pts) if float(pts).is_integer() else pts,
                    })

                # Award team_score once when contest ends
                scored_res = conn.execute(sqlalchemy.text('''
                    UPDATE rooms
                    SET collaborative_scored = 1
                    WHERE id = :room_id AND (collaborative_scored IS NULL OR collaborative_scored = 0)
                '''), {'room_id': int(room_id)})
                if scored_res.rowcount == 1:
                    conn.execute(sqlalchemy.text(f'''
                        UPDATE {room_table_name} SET score = :team_score
                    '''), {'team_score': team_score})
                    if team_score > 0:
                        import weekly_manager
                        for u in users_in_room:
                            conn.execute(sqlalchemy.text('''
                                INSERT INTO leaderboard (username, points)
                                VALUES (:username, :points)
                                ON DUPLICATE KEY UPDATE points = points + :points
                            '''), {'username': u, 'points': team_score})
                            try:
                                weekly_manager.add_weekly_points(conn, u, team_score)
                            except Exception as we:
                                print(f"Error updating weekly points for {u}: {we}")
                    conn.commit()
                # Refresh scores list for display
                scores = [(u, team_score) for u in users_in_room]

            demo_rows = conn.execute(sqlalchemy.text('''
                SELECT problem_id, COUNT(*) as req_count, GROUP_CONCAT(username SEPARATOR ', ') as requesting_users
                FROM room_demo_requests
                WHERE room_id = :room_id
                GROUP BY problem_id
                ORDER BY req_count DESC, problem_id ASC
            '''), {'room_id': room_id}).fetchall()

            requested_problems = []
            problem_ids_in_session = session.get('problem_ids', [])

            for row in demo_rows:
                prob_id = row[0]
                req_count = row[1]
                req_users = row[2]

                prob_data = conn.execute(sqlalchemy.text('''
                    SELECT year, format, level, question_number, classification, question_ref, answer_ref
                    FROM problems WHERE id = :id
                '''), {'id': prob_id}).fetchone()

                solvers = conn.execute(sqlalchemy.text('''
                    SELECT username FROM room_problem_solvers
                    WHERE room_id = :room_id AND problem_id = :problem_id
                '''), {'room_id': room_id, 'problem_id': prob_id}).fetchall()
                solver_names = set([s[0] for s in solvers])

                for u in users_in_room:
                    if u not in solver_names and u.isalnum():
                        try:
                            u_res = conn.execute(sqlalchemy.text(f'''
                                SELECT id FROM results_{u}
                                WHERE problem_id = :problem_id AND result = 2
                                {"AND time >= :start_time" if room_start_time else ""}
                                LIMIT 1
                            '''), {'problem_id': prob_id, 'start_time': room_start_time} if room_start_time else {'problem_id': prob_id}).fetchone()
                            if u_res:
                                solver_names.add(u)
                        except Exception:
                            pass

                correct_users = sorted(list(solver_names))

                contest_prob_num = None
                if prob_id in problem_ids_in_session:
                    contest_prob_num = problem_ids_in_session.index(prob_id) + 1

                Q_url = None
                A_url = None
                if prob_data:
                    Q_name = prob_data[5].replace('Questions/', '') if prob_data[5] else ''
                    A_name = prob_data[6].replace('Answers/', '') if prob_data[6] else ''
                    Q_url = url_for('serve_image', image_type='Questions', image_name=Q_name) if Q_name else ''
                    A_url = url_for('serve_image', image_type='Answers', image_name=A_name) if A_name else ''

                requested_problems.append({
                    'problem_id': prob_id,
                    'contest_prob_num': contest_prob_num,
                    'request_count': req_count,
                    'requested_users': req_users,
                    'correct_users': correct_users,
                    'year': prob_data[0] if prob_data else 'Unknown',
                    'format': prob_data[1].capitalize() if prob_data and prob_data[1] else '',
                    'level': prob_data[2].capitalize() if prob_data and prob_data[2] else '',
                    'question_number': prob_data[3] if prob_data else '',
                    'classification': prob_data[4] if prob_data else '',
                    'Q_url': Q_url,
                    'A_url': A_url
                })

            optimize_demonstrator_order(requested_problems)
    except Exception as e:
        print(f"Error fetching scores or demos from room {room_id}: {e}")
        scores = []
        requested_problems = []
        collaborative_results = []
        team_score = 0
        is_host = False
        room_mode = 'competitive'

    return render_template(
        'contest_summary.html',
        room_color=room_color,
        room_name=room_name,
        room_id=room_id,
        scores=scores,
        mode=room_mode,
        is_host=is_host,
        requested_problems=requested_problems,
        collaborative_results=collaborative_results,
        team_score=int(team_score) if float(team_score).is_integer() else team_score
    )


@arena_bp.route('/collaborative_self_grade', methods=['POST'])
@login_required
def collaborative_self_grade():
    """Allow the room host to self-grade collaborative problems with no stored/unambiguous DB answer."""
    room_id = request.form.get('room_id', type=int)
    problem_id = request.form.get('problem_id', type=int)
    grade_result = request.form.get('grade_result', type=int)
    username = session.get('username')

    if not room_id or not problem_id or grade_result not in (0, 2):
        return redirect(url_for('arena.contest_summary', room_id=room_id or 1))

    try:
        with sql_db.connect() as conn:
            _ensure_collaborative_schema(conn)
            if _get_room_host(conn, room_id) != username:
                return "Only the room host can self-grade.", 403

            # Compute old score before updating
            old_score_row = conn.execute(sqlalchemy.text(f"SELECT score FROM room{room_id} ORDER BY id ASC LIMIT 1")).fetchone()
            old_score = float(old_score_row[0] or 0) if old_score_row else 0.0

            conn.execute(sqlalchemy.text('''
                UPDATE room_collaborative_state
                SET self_grade_result = :grade_result
                WHERE room_id = :room_id AND problem_id = :problem_id
            '''), {'grade_result': grade_result, 'room_id': room_id, 'problem_id': problem_id})

            # Recompute total team score across all rows
            collab_rows = conn.execute(sqlalchemy.text('''
                SELECT
                    rcs.final_answer, rcs.self_grade_result,
                    p.question_number, p.level, p.format, p.true_answer, p.accepted_answers
                FROM room_collaborative_state rcs
                LEFT JOIN problems p ON p.id = rcs.problem_id
                WHERE rcs.room_id = :room_id
            '''), {'room_id': room_id}).fetchall()

            new_score = 0.0
            for cr in collab_rows:
                _, _, pts = _evaluate_collaborative_answer(
                    cr[0], cr[1], cr[5], cr[6], cr[2], cr[3], cr[4]
                )
                new_score += pts

            delta = new_score - old_score
            conn.execute(sqlalchemy.text(f"UPDATE room{room_id} SET score = :new_score"), {'new_score': new_score})
            if abs(delta) > 1e-6:
                users = [r[0] for r in conn.execute(sqlalchemy.text(f"SELECT username FROM room{room_id}")).fetchall()]
                import weekly_manager
                for u in users:
                    conn.execute(sqlalchemy.text('''
                        INSERT INTO leaderboard (username, points)
                        VALUES (:username, :points)
                        ON DUPLICATE KEY UPDATE points = GREATEST(0, points + :points)
                    '''), {'username': u, 'points': delta})
                    try:
                        weekly_manager.add_weekly_points(conn, u, delta)
                    except Exception as we:
                        print(f"Error updating weekly points for {u}: {we}")
            conn.commit()
    except Exception as e:
        print(f"Error in collaborative_self_grade: {e}")

    return redirect(url_for('arena.contest_summary', room_id=room_id))

@arena_bp.route('/get_room_state/<room_id>')
@login_required
def get_room_state(room_id):
    try:
        with sql_db.connect() as conn:
            room = conn.execute(sqlalchemy.text('''
                SELECT room_state FROM rooms WHERE id = :room_id
            '''), {'room_id': room_id}).fetchone()
            room_state = room[0] if room else 'unknown'
        return jsonify({'room_state': room_state})
    except Exception as e:
        print(f"Error getting room state: {e}")
        return jsonify({'room_state': 'unknown'})

@arena_bp.route('/update_room_state', methods=['POST'])
@login_required
def update_room_state():
    if session.get('username') != 'admin':
        return "Forbidden", 403
    room_id = request.form.get('room_id', type=int)
    state = (request.form.get('state') or '').strip()
    if room_id not in (1, 2, 3, 4, 5) or state not in ('empty', 'init', 'setup', 'joinable', 'busy'):
        return "Invalid room_id or state", 400

    try:
        with sql_db.connect() as conn:
            conn.execute(sqlalchemy.text('''
                UPDATE rooms SET room_state = :state WHERE id = :room_id
            '''), {'room_id': room_id, 'state': state})
            conn.commit()
    except Exception as e:
        print(f"Error updating room state: {e}")

    return redirect(url_for('arena.math_arena'))

@arena_bp.route('/arena_setup', methods=['POST'])
@login_required
def arena_setup_post():
    num_problems = int(request.form['num_problems'])
    if num_problems > 30:
        num_problems = 30

    filter_name = session.get('filter_name', None)
    print(f"----------------filter_name: {filter_name}")
    filter_criteria = session.get('filter_criteria', None)
    playlist_id = session.get('playlist_id', None)

    is_playlist = bool((filter_name and filter_name.startswith('playlist_')) or (playlist_id and not filter_criteria))
    if not filter_criteria and not is_playlist:
        return "No filter criteria or playlist selected. Please select a filter or playlist first."

    room_id = session.get('room_id')
    exclude_mc = is_public_user(sql_db)

    if is_playlist:
        if not (filter_name and filter_name.startswith('playlist_')):
            filter_name = f"playlist_{playlist_id}"
            session['filter_name'] = filter_name
        # Loaded from a playlist
        pl_id = int(filter_name.split('_')[1])
        problem_ids = []
        try:
            with sql_db.connect() as conn:
                pl_row = conn.execute(sqlalchemy.text('SELECT problem_ids FROM playlists WHERE id = :id'), {'id': pl_id}).fetchone()
                if pl_row and pl_row[0]:
                    problem_ids = [int(i) for i in pl_row[0].split(',') if i.strip().isdigit()]
                if exclude_mc and problem_ids_have_mathcounts(conn, problem_ids):
                    return "Public accounts cannot start an arena room with MATHCOUNTS problems.", 403
        except Exception as e:
            print(f"Error fetching playlist problem_ids for arena: {e}")
        if not problem_ids:
            problem_ids = session.get('problem_ids', [])
    else:
        if not filter_name or filter_name.startswith('playlist_'):
            filter_name = f"arena_{room_id}"
            session['filter_name'] = filter_name
        # Save the filter criteria to the database for this room to ensure all users get the same settings
        with sql_db.connect() as conn:
            try:
                # Use INSERT ... ON DUPLICATE KEY UPDATE to create or overwrite the room's filter
                conn.execute(sqlalchemy.text('''
                    INSERT INTO filters (username, start_year, end_year, formats, levels, classifications, tags, start_question, end_question, shuffle)
                    VALUES (:username, :start_year, :end_year, :formats, :levels, :classifications, :tags, :start_question, :end_question, :shuffle)
                    ON DUPLICATE KEY UPDATE
                    start_year = VALUES(start_year),
                    end_year = VALUES(end_year),
                    formats = VALUES(formats),
                    levels = VALUES(levels),
                    classifications = VALUES(classifications),
                    tags = VALUES(tags),
                    start_question = VALUES(start_question),
                    end_question = VALUES(end_question),
                    shuffle = VALUES(shuffle)
                '''), {
                    'username': filter_name,
                    'start_year': filter_criteria['start_year'],
                    'end_year': filter_criteria['end_year'],
                    'formats': ','.join(filter_criteria['formats']),
                    'levels': ','.join(filter_criteria['levels']),
                    'classifications': ','.join(filter_criteria.get('classifications', [])),
                    'tags': ','.join(filter_criteria.get('tags', [])),
                    'start_question': filter_criteria['start_question'],
                    'end_question': filter_criteria['end_question'],
                    'shuffle': filter_criteria.get('shuffle', False)
                })
                conn.commit()
                # Also persist even_only / odd_only if they are in the filter criteria
                if filter_criteria.get('even_only') or filter_criteria.get('odd_only'):
                    try:
                        conn.execute(sqlalchemy.text('''
                            UPDATE filters SET even_only = :even_only, odd_only = :odd_only WHERE username = :username
                        '''), {
                            'username': filter_name,
                            'even_only': int(filter_criteria.get('even_only', False)),
                            'odd_only': int(filter_criteria.get('odd_only', False))
                        })
                        conn.commit()
                    except Exception:
                        pass  # Column may not exist yet; setup_filter route handles ALTER TABLE
            except Exception as e:
                print(f"Error saving filter for room: {e}")

        problem_ids = fetch_problems_by_filter(sql_db, filter_criteria, room_id=int(room_id), exclude_mathcounts=exclude_mc)
        if exclude_mc and not problem_ids:
            return "Public accounts cannot start an arena room with MATHCOUNTS problems.", 403

    if len(problem_ids) > num_problems:
        problem_ids = problem_ids[:num_problems]

    session['problem_ids'] = problem_ids
    session['problem_index'] = 0  # Start with the first problem
    session['show_answer'] = False  # Hide answer
    session['display_tags'] = False  # Hide tags
    session['points'] = 0  # Reset score to 0
    session['awarded_problems'] = []

    time_limit = int(request.form['time_limit'])
    mode = request.form['mode']
    show_live_score = 'show_live_score' in request.form
    session['time_limit'] = time_limit  # Store time_limit in session
    session['mode'] = mode
    session['collaborative'] = mode

    '''
        collaborative BOOLEAN,
        mode VARCHAR(50),
        filter_name VARCHAR(255),
        time_limit INT,
        live_scoreboard BOOLEAN 
    '''
    # set the parameters in the rooms dbase
    room_id = session.get('room_id')
    with sql_db.connect() as conn:
        conn.execute(sqlalchemy.text('''
            UPDATE rooms SET collaborative = :collaborative, mode = :mode, filter_name = :filter_name, time_limit = :time_limit, live_scoreboard = :live_scoreboard WHERE id = :room_id
        '''), {'collaborative': mode == 'collaborative', 'mode': mode, 'filter_name': filter_name, 'time_limit': time_limit, 'live_scoreboard': show_live_score, 'room_id': room_id})
        conn.commit()

    # set room_status to joinable
    room_id = session.get('room_id')
    with sql_db.connect() as conn:
        conn.execute(sqlalchemy.text('''
            UPDATE rooms SET room_state = 'joinable' WHERE id = :room_id
        '''), {'room_id': room_id})
        conn.commit()
        _stamp_state_change(conn, room_id)

    return redirect(url_for('arena.waiting_room', time_limit=time_limit, mode=mode, show_live_score=show_live_score, room_id=room_id))
