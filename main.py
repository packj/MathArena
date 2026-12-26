from flask import Flask, send_file, send_from_directory, abort, render_template_string, request, redirect, url_for, session, render_template, jsonify
from datetime import timedelta
from io import BytesIO
import json
import os
import re
import time
import sqlalchemy
import random
import yaml # Import yaml
import boto3 # Import boto3 for AWS S3 interaction
from botocore.exceptions import ClientError # Import ClientError for S3 error handling

#from connect_connector import connect_with_connector
from db_aws import init_connection_pool  # Import the database setup function
from user_logs_routes import user_logs_bp
from admin_routes import admin_bp  # Import the Blueprint
from arena import arena_bp, update_in_lobby_flag, leave_current_room  # Import the Blueprint
from contributions import contrib_bp
from playlists import playlists_bp  # Import the playlists Blueprint
from utils import (
    login_required, fetch_problems_by_filter, get_all_filters, get_sorted_tag_set,
    get_problem_filter_options, get_available_exams, check_answer_match, is_unambiguous_math_answer, is_auto_gradable_answer, evaluate_submission, get_user_daily_stats,
    calculate_regular_points, ensure_contribution_tables,
    ensure_user_type_schema, get_max_public_accounts, count_public_accounts,
    ensure_password_hash_schema, hash_password, verify_password,
    is_public_user, is_coach_or_admin, is_problem_mathcounts, problem_ids_have_mathcounts, MATHCOUNTS_FORMATS,
    contains_inappropriate_username,
    ensure_playlist_visibility_schema, can_view_playlist,
)  # Import from utils
from badges import get_user_stats, evaluate_all_badges, ALL_BADGE_DEFINITIONS
from db_aws import sql_db, get_max_problem_year  # Import the SQLAlchemy engine
from ratings import (
    ASSESSMENT_K_FACTOR,
    ASSESSMENT_LENGTH,
    STRETCH_HIGH_OFFSET,
    STRETCH_LOW_OFFSET,
    compute_assessment_target,
    get_user_rating_info,
    outcome_from_result,
    select_next_problem_by_target,
    update_rating_and_hardness,
)
from math_tree import (
    build_foundational_tree,
    build_math_tree_data,
    fetch_problems_for_topic,
    fetch_problems_for_topic_customized,
    get_chapter_sprint_topic_prevalence,
    has_topic_lesson,
    load_topic_lesson,
    set_user_lesson_rating,
    slider_to_hardness_offset,
)
import weekly_manager

app = Flask(__name__)
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'
if os.environ.get('FLASK_SESSION_SECURE', '').lower() in ('1', 'true', 'yes'):
    app.config['SESSION_COOKIE_SECURE'] = True

# Load secret key from environment or .env file
def _get_secret_key() -> str:
    key = os.environ.get('FLASK_SECRET_KEY') or os.environ.get('MATHARENA_SECRET_KEY')
    if key:
        return key
    # Attempt to read from local .env if present
    env_path = os.path.join(os.path.dirname(__file__), '.env')
    if os.path.exists(env_path):
        try:
            with open(env_path, 'r') as f:
                for line in f:
                    line = line.strip()
                    if line.startswith('FLASK_SECRET_KEY='):
                        return line.split('=', 1)[1].strip().strip('"').strip("'")
        except Exception:
            pass
    # Secure fallback if no env variable or .env file is found
    return 'fallback_matharena_dev_secret_key_change_in_production'

app.secret_key = _get_secret_key()

_RATE_LIMIT_BUCKETS = {}


def _get_client_ip() -> str:
    fwd = request.headers.get('X-Forwarded-For', '')
    if fwd:
        return fwd.split(',')[0].strip()
    return request.remote_addr or 'unknown'


def _is_rate_limited(bucket: str, limit: int, window_sec: int) -> bool:
    """Simple per-IP sliding-window rate limiter (in-memory, single-worker safe)."""
    now = time.time()
    key = (bucket, _get_client_ip())
    hits = [t for t in _RATE_LIMIT_BUCKETS.get(key, []) if now - t < window_sec]
    if len(hits) >= limit:
        _RATE_LIMIT_BUCKETS[key] = hits
        return True
    hits.append(now)
    _RATE_LIMIT_BUCKETS[key] = hits
    # Periodic lightweight cleanup so the dict stays bounded
    if len(_RATE_LIMIT_BUCKETS) > 2000:
        cutoff = now - max(window_sec, 900)
        stale = [k for k, ts in _RATE_LIMIT_BUCKETS.items() if not ts or ts[-1] < cutoff]
        for k in stale:
            _RATE_LIMIT_BUCKETS.pop(k, None)
    return False

@app.before_request
def init_sql_db() -> None:
    """Initiates connection to database and its structure."""
    if sql_db is None:
        init_connection_pool()
        print("Database connection pool initialized.")

# Register the Blueprints
app.register_blueprint(admin_bp, url_prefix='/admin')
app.register_blueprint(arena_bp, url_prefix='/arena')
app.register_blueprint(contrib_bp, url_prefix='/contrib')
app.register_blueprint(user_logs_bp)
app.register_blueprint(playlists_bp)  # Registers /playlists/* and /api/problems/search


@app.template_filter('format_answer_math')
def format_answer_math(value):
    """Wrap LaTeX answers (e.g. \\frac{25}{34}, 147\\pi) in \\(...\\) for MathJax rendering."""
    if not value:
        return ''
    s = str(value).strip()
    if (s.startswith('\\(') and s.endswith('\\)')) or (s.startswith('$') and s.endswith('$')):
        return s
    if re.search(r'\\[a-zA-Z]+', s):
        return f'\\({s}\\)'
    return s


@app.route('/favicon.ico')
def favicon():
    return send_from_directory(
        os.path.join(app.root_path, 'static'),
        'favicon.ico',
        mimetype='image/vnd.microsoft.icon',
    )


def render_register_form(error_message=None, username=""):
    """Helper function to render the registration form with an optional error message."""
    return render_template('register.html', error_message=error_message, username=username)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        if _is_rate_limited('register', limit=10, window_sec=900):
            return render_register_form(
                error_message='Too many registration attempts. Please try again later.',
                username=''
            ), 429
        username = request.form.get('username')
        password = request.form['password']
        grade = request.form['grade']
        email = request.form.get('email', '')  # Email is optional
        note = request.form.get('note', '') # Note is optional
        is_13_or_older = request.form.get('is_13_or_older', False)

        if email and not is_13_or_older:
            return render_register_form(
                error_message='If you supply an email address, you must affirm that the email owner is 13 or older.',
                username=username if username is not None else ""
            )

        if not username or not re.fullmatch(r'[A-Za-z0-9]+', username):
            return render_register_form(
                error_message=f'The username "{username}" contains invalid characters or is empty. Please use only letters and numbers.',
                username=username if username is not None else ""
            )

        if contains_inappropriate_username(username):
            return render_register_form(
                error_message='Please choose a different, appropriate username.',
                username=''
            )

        is_iroquois_student = request.form.get('is_iroquois_student') in ('1', 'on', 'true', 'yes')
        requested_student = 1 if is_iroquois_student else 0

        try:
            with sql_db.connect() as conn:
                ensure_user_type_schema(conn)
                ensure_password_hash_schema(conn)

                # Check if the username already exists
                existing_user = conn.execute(sqlalchemy.text('''
                    SELECT id FROM users WHERE username = :username
                '''), {'username': username}).fetchone()

                if existing_user:
                    return render_register_form(
                        error_message=f'The username "{username}" is already in use. Please choose a different username.',
                        username=username
                    )

                # Enforce configurable cap on public accounts
                max_public = get_max_public_accounts(conn)
                current_public = count_public_accounts(conn)
                if current_public >= max_public:
                    return render_register_form(
                        error_message=(
                            f'Public registration is currently full (limit of {max_public} public accounts reached). '
                            'Please contact Coach Jed if you are an Iroquois Mathcounts student or parent.'
                        ),
                        username=username
                    )

                # If the users table doesn't have a note column, add it
                result = conn.execute(sqlalchemy.text('''
                    SHOW COLUMNS FROM users LIKE 'note'
                ''')).fetchone()
                if not result:
                    conn.execute(sqlalchemy.text('''
                        ALTER TABLE users ADD COLUMN note TEXT
                    '''))

                # New accounts start as approved 'public' accounts; student/parent requests are queued for admin activation
                pw_hash = hash_password(password)
                conn.execute(sqlalchemy.text('''
                    INSERT INTO users (username, password, password_hash, approved, first_name, last_name, grade, school, email, note, user_type, requested_student)
                    VALUES (:username, :password, :password_hash, 1, 'Not collected', 'Not collected', :grade, 'Not collected', :email, :note, 'public', :requested_student)
                '''), {
                    'username': username,
                    'password': password,
                    'password_hash': pw_hash,
                    'grade': grade,
                    'email': email,
                    'note': note,
                    'requested_student': requested_student,
                })
                conn.commit()

            if requested_student:
                return render_template_string('''
                    <!doctype html>
                    <title>Registration Successful</title>
                    <body style="font-family: Arial, sans-serif; max-width: 640px; margin: 60px auto; text-align: center; line-height: 1.6;">
                        <h1>Thank you for registering!</h1>
                        <p>Your account has been created and queued for full activation.</p>
                        <p><strong>Please contact Coach Jed and ask him to fully activate your account.</strong></p>
                        <p>In the meantime, you can log in right away, though you will only have access to
                        <strong>AMC and Iroquois problems</strong> (not Mathcounts problems) until your account is activated.</p>
                        <br>
                        <a href="/login">Go to Login</a>
                    </body>
                ''')
            return render_template_string('''
                <!doctype html>
                <title>Registration Successful</title>
                <body style="font-family: Arial, sans-serif; max-width: 640px; margin: 60px auto; text-align: center; line-height: 1.6;">
                    <h1>Thank you for registering!</h1>
                    <p>Your public account is now active. You have access to AMC and Iroquois problems.</p>
                    <br>
                    <a href="/login">Go to Login</a>
                </body>
            ''')
        except Exception as e:
            print(f"Error inserting user into database: {e}")
            return 'An error occurred while creating the account.'

    return render_register_form()

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        if _is_rate_limited('login', limit=15, window_sec=300):
            return render_template('login.html', error_message='Too many login attempts. Please wait a few minutes and try again.'), 429
        username = request.form['username'].strip()
        password = request.form['password']
        try:
            with sql_db.connect() as conn:
                ensure_password_hash_schema(conn)
                # Query the database for the user by username and approved status
                result = conn.execute(sqlalchemy.text('''
                    SELECT * FROM users WHERE username = :username AND approved = 1
                '''), {
                    'username': username
                }).fetchone()

                authenticated = False
                used_temp = False
                if result:
                    m = result._mapping
                    stored_hash = m.get('password_hash')
                    temp_pw = m.get('temp_password')
                    if stored_hash and verify_password(password, stored_hash):
                        authenticated = True
                    elif not stored_hash and m.get('password') == password:
                        # Legacy fallback: lazily backfill bcrypt hash without touching plaintext password
                        authenticated = True
                        conn.execute(sqlalchemy.text('''
                            UPDATE users SET password_hash = :pw_hash WHERE id = :id
                        '''), {'pw_hash': hash_password(password), 'id': m['id']})
                        conn.commit()
                    elif temp_pw is not None and temp_pw == password:
                        authenticated = True
                        used_temp = True

                if authenticated:
                    m = result._mapping
                    session['logged_in'] = True
                    session['username'] = m['username']  # Store the canonical DB username in the session
                    canonical_u = session['username']
                    session['user_type'] = 'admin' if canonical_u == 'admin' else (m.get('user_type') or 'public')
                    session['filter_criteria'] = None  # Reset filter criteria in the session

                    # Redirect to change_password if logged in with temp_password (or temp_password is set)
                    if used_temp or m.get('temp_password') is not None:
                        return redirect(url_for('change_password'))
                    else:
                        return redirect(url_for('landing'))  # Redirect to landing page
                else:
                    return render_template('login.html', error_message='Invalid credentials.', username=username), 401
        except Exception as e:
            # Debugging: Log any errors
            print(f"Error during login: {e}")
            return 'An error occurred during login.'
    return render_template('login.html')

import secrets

@app.route('/logout')
def logout():
    username = session.get('username')
    room_id = session.get('room_id')

    # Clean up room membership so rooms don't get stuck when users log out mid-session.
    if room_id:
        try:
            room_table_name = f"room{room_id}"
            with sql_db.connect() as conn:
                conn.execute(sqlalchemy.text(
                    f'DELETE FROM {room_table_name} WHERE username = :username'
                ), {'username': username})
                conn.commit()
                remaining = conn.execute(sqlalchemy.text(
                    f'SELECT COUNT(*) FROM {room_table_name}'
                )).fetchone()[0]
                if remaining == 0:
                    conn.execute(sqlalchemy.text(
                        'UPDATE rooms SET room_state = :state WHERE id = :id'
                    ), {'state': 'empty', 'id': room_id})
                    conn.commit()
        except Exception as e:
            print(f"Error cleaning up room on logout: {e}")

    try:
        update_in_lobby_flag(username, False)
    except Exception as e:
        print(f"Error updating arena table: {e}")
    session.clear()
    return redirect(url_for('login'))


@app.route('/forgot_password', methods=['GET', 'POST'])
def forgot_password():
    if request.method == 'POST':
        if _is_rate_limited('forgot_password', limit=5, window_sec=900):
            return 'Too many password reset requests. Please try again later.', 429
        username = request.form['username'].strip()
        email = request.form['email'].strip()
        generic_response = render_template_string('''
            <!doctype html>
            <title>Password Reset</title>
            <h1>Password Reset Initiated</h1>
            <p>If an account matching that username and email exists, a temporary password has been generated.</p>
            <p>You will eventually receive an email from the website admin with this temporary password.</p>
            <p>If you are in a hurry, you may want to email the admin and ask him to check on this.</p>
            <p>Alternatively, you can just create a new account and try not to forget your password this time.</p>
            <a href="/login">Return to Login</a>
        ''')
        if username.lower() == 'admin':
            return generic_response
        try:
            with sql_db.connect() as conn:
                # Check if the username and email match (without leaking existence to the caller)
                user = conn.execute(sqlalchemy.text('''
                    SELECT id, email FROM users WHERE username = :username
                '''), {'username': username}).fetchone()
                if user is None or (user._mapping.get('email') or '').strip().lower() != email.lower():
                    return generic_response

                # Generate a temporary password
                temp_password = secrets.token_urlsafe(16)

                # Check if the temp_password column exists, and add it if missing
                result = conn.execute(sqlalchemy.text('''
                    SHOW COLUMNS FROM users LIKE 'temp_password'
                ''')).fetchone()
                if not result:
                    conn.execute(sqlalchemy.text('''
                        ALTER TABLE users ADD COLUMN temp_password TEXT
                    '''))
                    conn.commit()

                # Update the user's temp_password in the database
                conn.execute(sqlalchemy.text('''
                    UPDATE users SET temp_password = :temp_password WHERE username = :username
                '''), {
                    'username': username,
                    'temp_password': temp_password
                })
                conn.commit()
                return generic_response
        except Exception as e:
            print(f"Error updating password: {e}")
            return 'An error occurred while resetting the password.'
    return render_template('forgot_password.html')

@app.route('/serve_image/<path:image_type>/<path:image_name>')
@login_required
def serve_image(image_type, image_name):
    """
    Serve images (questions or answers) from AWS S3 to avoid CORB issues.
    """
    if image_type not in ('Questions', 'Answers'):
        return abort(404)
    if '..' in image_name or image_name.startswith('/') or '\\' in image_name:
        return abort(404)
    aws_bucket_name = "math-arena-bucket" # Your S3 bucket name
    s3_client = boto3.client('s3')

    image_name = image_name.replace('cards/','')

    object_key = f"{image_type}/{image_name}"

    print('\n\nobject_key: \n\n', object_key)
    print('\n\nimage_name: \n\n', image_name)

    try:
        # Check if the object exists
        s3_client.head_object(Bucket=aws_bucket_name, Key=object_key)
        # If it exists, download and serve it
        response = s3_client.get_object(Bucket=aws_bucket_name, Key=object_key)
        image_data = response['Body'].read()
        return send_file(BytesIO(image_data), mimetype='image/png')
    except ClientError as e:
        if e.response['Error']['Code'] == '404':
            # If the requested image does not exist, serve the backup image
            backup_object_key = "Questions/noImage.png"
            try:
                s3_client.head_object(Bucket=aws_bucket_name, Key=backup_object_key)
                backup_response = s3_client.get_object(Bucket=aws_bucket_name, Key=backup_object_key)
                backup_image_data = backup_response['Body'].read()
                return send_file(BytesIO(backup_image_data), mimetype='image/png')
            except ClientError as backup_e:
                if backup_e.response['Error']['Code'] == '404':
                    return abort(404) # Return 404 if the backup image also does not exist
                else:
                    print(f"Error accessing backup image from S3: {backup_e}")
                    return "An error occurred while accessing the backup image.", 500
        else:
            print(f"Error accessing image from S3: {e}")
            return "An error occurred while accessing the image.", 500

@app.route('/')
@login_required
def index():
    return redirect(url_for('landing'))

@app.route('/landing', methods=['GET', 'POST'])
@login_required
def landing():
    """Redirect to the appropriate landing page based on the username."""
    if session.get('username') == 'admin':
        return redirect(url_for('admin.admin_landing'))
    return redirect(url_for('main_landing'))

@app.route('/change_password', methods=['GET', 'POST'])
@login_required
def change_password():
    """Page for users to change their password."""
    username = session.get('username')
    if request.method == 'POST':
        old_password = request.form['old_password']
        new_password = request.form['new_password']
        try:
            with sql_db.connect() as conn:
                ensure_password_hash_schema(conn)
                # Verify the old password against bcrypt hash (falling back to legacy plaintext or temp_password)
                result = conn.execute(sqlalchemy.text('''
                    SELECT * FROM users WHERE username = :username
                '''), {
                    'username': username,
                }).fetchone()

                old_ok = False
                if result:
                    m = result._mapping
                    stored_hash = m.get('password_hash')
                    if stored_hash and verify_password(old_password, stored_hash):
                        old_ok = True
                    elif not stored_hash and m.get('password') == old_password:
                        old_ok = True
                    elif m.get('temp_password') is not None and m.get('temp_password') == old_password:
                        old_ok = True

                if not old_ok:
                    return render_template_string('''
                        <!doctype html>
                        <title>My Account</title>
                        <h1>My Account</h1>
                        <p>Incorrect old password.</p>
                        <button onclick="window.location.href='/change_password'">Try Again</button>
                    ''')

                # Update both plaintext (kept temporarily) and bcrypt hash
                new_hash = hash_password(new_password)
                conn.execute(sqlalchemy.text('''
                    UPDATE users SET password = :new_password, password_hash = :new_hash WHERE username = :username
                '''), {
                    'username': username,
                    'new_password': new_password,
                    'new_hash': new_hash,
                })

                # Clear the temporary password if it was used
                conn.execute(sqlalchemy.text('''
                    UPDATE users SET temp_password = NULL WHERE username = :username AND temp_password = :old_password
                '''), {
                    'username': username,
                    'old_password': old_password
                })
                conn.commit()

                return render_template_string('''
                    <!doctype html>
                    <title>My Account</title>
                    <h1>My Account</h1>
                    <p>Password changed successfully.</p>
                    <button onclick="window.location.href='/main_landing'">Back to Home</button>
                ''')
        except Exception as e:
            print(f"Error updating password: {e}")
            return 'An error occurred while changing the password.'

    return render_template('change_password.html')

def get_question_count(filter_criteria):
    if filter_criteria:
        problem_ids = fetch_problems_by_filter(sql_db, filter_criteria)
        question_count = len(problem_ids)
    else:
        question_count = 0
    return question_count

@app.route('/refresh_count', methods=['POST'])
@login_required
def refresh_count():
    start_year = int(request.form.get('start_year', 2000))
    end_year = int(request.form.get('end_year', get_max_problem_year(sql_db)))
    start_question = int(request.form.get('start_question', 1))
    end_question = int(request.form.get('end_question', 30))
    print(f"start_year: {start_year}, end_year: {end_year}, start_question: {start_question}, end_question: {end_question}")

    filter_criteria = {
        'start_year': start_year,
        'end_year': end_year,
        'formats': request.form.getlist('formats'),
        'levels': request.form.getlist('levels'),
        'classifications': request.form.getlist('classifications'),
        'tags': request.form.getlist('tags'),
        'start_question': start_question,
        'end_question': end_question,
        'shuffle': 'shuffle' in request.form,
        'even_only': 'even_only' in request.form,
        'odd_only': 'odd_only' in request.form
    }

    session['question_count'] = get_question_count(filter_criteria)


    return jsonify({'count': session['question_count']})

@app.route('/resources')
def resources():
    """Display curated external math competition resources."""
    return render_template('resources.html')

@app.route('/about')
def about():
    """Display the About Us page."""
    return render_template('about.html')

@app.route('/privacy')
def privacy():
    """Display the Privacy Policy page."""
    return render_template('privacy.html')

@app.route('/main_landing', methods=['GET', 'POST'])
@login_required
def main_landing():
    """Clean landing page for regular users with Learn, Train, and Compete."""
    username = session.get('username', '')
    room_id = session.pop('room_id', None)
    if room_id:
        leave_current_room(username, room_id)
    update_in_lobby_flag(username, False)

    badge_notification = session.pop('badge_notification', None)
    star_notification = session.pop('star_notification', None)

    user_rating_info = {'rating': 50.0, 'rating_attempts': 0, 'assessment_completed': False}
    daily_stats = {'solved_today': 0, 'current_day_streak': 0}
    try:
        with sql_db.connect() as conn:
            user_rating_info = get_user_rating_info(conn, username)
            daily_stats = get_user_daily_stats(conn, username)
    except Exception as e:
        print(f"Error fetching user rating info for main_landing: {e}")

    return render_template(
        'main_landing.html',
        badge_notification=badge_notification,
        star_notification=star_notification,
        user_rating_info=user_rating_info,
        daily_stats=daily_stats,
    )


@app.route('/train')
@login_required
def train_setup():
    """Train setup page for Adaptive Training and Solo Training (filters/playlists)."""
    username = session.get('username', '')
    room_id = session.pop('room_id', None)
    if room_id:
        leave_current_room(username, room_id)
    filter_criteria = session.get('filter_criteria', None)
    playlist_id = session.get('playlist_id', None)
    playlist_name = session.get('playlist_name', None)
    update_in_lobby_flag(username, False)

    # If a playlist is active, determine problem count from session or DB
    if playlist_id and not filter_criteria:
        problem_ids = session.get('problem_ids', [])
        if not problem_ids:
            try:
                with sql_db.connect() as conn:
                    pl_row = conn.execute(sqlalchemy.text('SELECT problem_ids FROM playlists WHERE id = :id'), {'id': playlist_id}).fetchone()
                    if pl_row and pl_row[0]:
                        problem_ids = [int(i) for i in pl_row[0].split(',') if i.strip().isdigit()]
                        session['problem_ids'] = problem_ids
            except Exception as e:
                print(f"Error fetching playlist problem_ids for main_landing: {e}")
                problem_ids = []
        question_count = len(problem_ids)
    else:
        # Fetch the latest filter criteria from the session or database
        if not filter_criteria:
            try:
                with sql_db.connect() as conn:
                    # Query for the last saved filter for the current user
                    result = conn.execute(sqlalchemy.text('''
                        SELECT start_year, end_year, formats, levels, classifications, tags, start_question, end_question, shuffle
                        FROM filters
                        WHERE username = :username
                        ORDER BY id DESC LIMIT 1
                    '''), {'username': session.get('username')}).fetchone()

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
                        session['filter_criteria'] = filter_criteria  # Save to session
                    else:
                        # If no user-specific filters, query for admin filters
                        admin_result = conn.execute(sqlalchemy.text('''
                            SELECT start_year, end_year, formats, levels, classifications, tags, start_question, end_question, shuffle
                            FROM filters
                            WHERE username = 'admin'
                            ORDER BY id DESC LIMIT 1
                        ''')).fetchone()

                        if admin_result:
                            filter_criteria = {
                                'start_year': admin_result[0],
                                'end_year': admin_result[1],
                                'formats': admin_result[2].split(','),
                                'levels': admin_result[3].split(','),
                                'classifications': admin_result[4].split(',') if admin_result[4] else [],
                                'tags': admin_result[5].split(',') if admin_result[5] else [],
                                'start_question': admin_result[6],
                                'end_question': admin_result[7],
                                'shuffle': bool(admin_result[8])
                            }
                            session['filter_criteria'] = filter_criteria  # Save to session
                        else:
                            filter_criteria = None  # No filters found for admin or user
            except Exception as e:
                print(f"Error fetching filter criteria: {e}")
                filter_criteria = None

        if filter_criteria:
            problem_ids = fetch_problems_by_filter(
                sql_db, filter_criteria, exclude_mathcounts=is_public_user(sql_db)
            )
            question_count = len(problem_ids)
        else:
            question_count = 0

    exclude_mc = is_public_user(sql_db)
    filters = get_all_filters(sql_db, exclude_mathcounts=exclude_mc)
    filter_loaded_message = session.pop('filter_loaded_message', None)  # Retrieve and clear the success message
    badge_notification = session.pop('badge_notification', None)
    star_notification = session.pop('star_notification', None)

    user_rating_info = {'rating': 50.0, 'rating_attempts': 0, 'assessment_completed': False}
    exclude_mc = is_public_user(sql_db)
    playlists = []
    try:
        with sql_db.connect() as conn:
            user_rating_info = get_user_rating_info(conn, username)
            ensure_playlist_visibility_schema(conn)
            rows = conn.execute(sqlalchemy.text('''
                SELECT id, name, description, created_by,
                       (LENGTH(problem_ids) - LENGTH(REPLACE(problem_ids, ',', '')) + 1) AS problem_count,
                       problem_ids, is_public
                FROM playlists
                ORDER BY name ASC
            ''')).fetchall()
            for r in rows:
                if not can_view_playlist(username, r[3], r[6]):
                    continue
                if exclude_mc:
                    pids = [int(i) for i in (r[5] or '').split(',') if i.strip().isdigit()]
                    if problem_ids_have_mathcounts(conn, pids):
                        continue
                playlists.append(r)
    except Exception as e:
        print(f"Error fetching user rating/playlists for train_setup: {e}")

    return render_template(
        'train_setup.html',
        filter_criteria=filter_criteria,
        playlist_name=playlist_name if (playlist_id and not filter_criteria) else None,
        question_count=question_count,
        adaptive_slider=session.get('adaptive_difficulty_slider', 50),
        filters=filters,
        playlists=playlists,
        filter_loaded_message=filter_loaded_message,
        user_rating_info=user_rating_info,
        is_public=exclude_mc,
    )


PRACTICE_TEST_CATEGORIES = {
    'mathcounts': {
        'label': 'Mathcounts',
        'formats': {'sprint', 'target', 'team'},
        'default_minutes': 40,
    },
    'amc': {
        'label': 'AMC',
        'formats': {'amc'},
        'default_minutes': 40,
    },
    'mock': {
        'label': 'Iroquois Mock',
        'formats': {'mock'},
        'default_minutes': 60,
    },
    'vamo': {
        'label': 'VAMO',
        'formats': {'vamo_individual', 'vamo_team', 'vamo'},
        'default_minutes': 30,
    },
    'aime': {
        'label': 'AIME',
        'formats': {'aime'},
        'default_minutes': 180,
    },
}


def _default_minutes_for_exam(fmt, level=''):
    f = (fmt or '').strip().lower()
    l = (level or '').strip().lower()
    if f == 'sprint':
        return 40
    if f == 'target':
        return 24
    if f == 'team':
        return 20
    if f == 'amc':
        return 40 if l == '8' else 75
    if f == 'aime':
        return 180
    if f == 'vamo_team':
        return 50
    if f in ('vamo_individual', 'vamo'):
        return 30
    if f == 'mock':
        return 60
    return 40


@app.route('/practice_tests/<category>')
@login_required
def practice_tests(category):
    """List available full practice tests for a chosen competition category."""
    cat = (category or '').strip().lower()
    meta = PRACTICE_TEST_CATEGORIES.get(cat)
    if not meta:
        return redirect(url_for('train_setup'))

    exclude_mc = is_public_user(sql_db)
    if cat == 'mathcounts' and exclude_mc:
        return "Mathcounts practice tests are restricted to Iroquois Mathcounts members.", 403

    all_groups = get_available_exams(sql_db, exclude_mathcounts=exclude_mc)
    exam_groups = []
    for g in all_groups:
        if g['format'].strip().lower() in meta['formats']:
            g_copy = dict(g)
            g_copy['default_minutes'] = _default_minutes_for_exam(g['format'], g['level'])
            exam_groups.append(g_copy)

    default_minutes = exam_groups[0]['default_minutes'] if exam_groups else meta['default_minutes']

    completed_keys = set()
    try:
        with sql_db.connect() as conn:
            ensure_practice_test_results_table(conn)
            rows = conn.execute(sqlalchemy.text('''
                SELECT DISTINCT format, level, year
                FROM practice_test_results
                WHERE username = :u
            '''), {'u': session.get('username')}).fetchall()
            for r in rows:
                completed_keys.add(f"{(r[0] or '').strip().lower()}|{(r[1] or '').strip().lower()}|{str(r[2] or '').strip()}")
    except Exception as e:
        print(f"Error fetching completed practice tests: {e}")

    return render_template(
        'practice_tests.html',
        category=cat,
        category_label=meta['label'],
        exam_groups=exam_groups,
        default_minutes=default_minutes,
        completed_keys=completed_keys,
        error_message=request.args.get('error'),
    )


@app.route('/start_practice_test', methods=['POST'])
@login_required
def start_practice_test():
    """Start a full practice test with an optional countdown timer."""
    fmt = (request.form.get('format') or '').strip()
    level = (request.form.get('level') or '').strip()
    year = (request.form.get('year') or '').strip()
    label = (request.form.get('label') or fmt.capitalize()).strip()
    use_timer = request.form.get('use_timer') == '1'

    exclude_mc = is_public_user(sql_db)
    if exclude_mc and fmt.lower() in MATHCOUNTS_FORMATS:
        return "Mathcounts practice tests are restricted to Iroquois Mathcounts members.", 403

    try:
        with sql_db.connect() as conn:
            rows = conn.execute(sqlalchemy.text('''
                SELECT id FROM problems
                WHERE TRIM(format) = :fmt
                  AND COALESCE(TRIM(level), '') = :lvl
                  AND year = :year
                ORDER BY question_number ASC, id ASC
            '''), {'fmt': fmt, 'lvl': level, 'year': year}).fetchall()
        problem_ids = [r[0] for r in rows]
    except Exception as e:
        print(f"Error starting practice test: {e}")
        return redirect(url_for('train_setup'))

    if not problem_ids:
        return redirect(url_for('train_setup'))

    session['problem_ids'] = problem_ids
    session['problem_index'] = 0
    session['show_answer'] = False
    session['display_tags'] = False
    session['points'] = 0
    session['practice_mode'] = 'practice_test'
    session['practice_test_label'] = f"{label} {year}".strip()
    session['practice_test_meta'] = {'format': fmt, 'level': level, 'year': year, 'label': f"{label} {year}".strip()}
    session['practice_test_answers'] = {}
    session['practice_start_time'] = time.time()
    session['allow_self_grade'] = False
    session.pop('practice_saved_notice', None)
    session.pop('filter_criteria', None)
    session.pop('playlist_id', None)
    session.pop('playlist_name', None)

    if use_timer:
        try:
            mins = max(1, min(300, int(request.form.get('time_limit_minutes') or _default_minutes_for_exam(fmt, level))))
        except (TypeError, ValueError):
            mins = _default_minutes_for_exam(fmt, level)
        session['practice_timer_end'] = time.time() + mins * 60
        session['practice_timer_minutes'] = mins
    else:
        session.pop('practice_timer_end', None)
        session.pop('practice_timer_minutes', None)

    return redirect(url_for('display_problem'))


def _is_amc_10_12(fmt, level=''):
    f = (fmt or '').strip().lower()
    l = (level or '').strip().lower()
    if f == 'amc' and (l.startswith('10') or l.startswith('12')):
        return True
    if f.startswith('amc10') or f.startswith('amc12'):
        return True
    return False


def _format_score_value(val):
    """Format numeric score cleanly without trailing .0."""
    num = float(val or 0)
    if abs(num - round(num)) < 1e-9:
        return str(int(round(num)))
    return f"{num:.1f}"


def _format_duration(seconds):
    """Format elapsed seconds as MM:SS or H:MM:SS, or None if unavailable."""
    if seconds is None:
        return None
    try:
        secs = max(0, int(round(seconds)))
    except (TypeError, ValueError):
        return None
    hrs = secs // 3600
    mins = (secs % 3600) // 60
    rem = secs % 60
    if hrs > 0:
        return f"{hrs}:{mins:02d}:{rem:02d}"
    return f"{mins}:{rem:02d}"


def ensure_practice_test_results_table(conn):
    """Ensure the practice_test_results table and required columns exist."""
    conn.execute(sqlalchemy.text('''
        CREATE TABLE IF NOT EXISTS practice_test_results (
            id INT AUTO_INCREMENT PRIMARY KEY,
            username VARCHAR(255) NOT NULL,
            test_label VARCHAR(255) NOT NULL,
            format VARCHAR(64) DEFAULT '',
            level VARCHAR(64) DEFAULT '',
            year VARCHAR(16) DEFAULT '',
            score DOUBLE NOT NULL DEFAULT 0,
            correct_count INT NOT NULL DEFAULT 0,
            total_problems INT NOT NULL DEFAULT 0,
            time_limit_minutes INT DEFAULT NULL,
            time_taken_seconds INT DEFAULT NULL,
            details_json TEXT,
            completed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            INDEX idx_ptr_user (username, completed_at)
        )
    '''))
    try:
        conn.execute(sqlalchemy.text(
            'ALTER TABLE practice_test_results ADD COLUMN time_taken_seconds INT DEFAULT NULL'
        ))
    except Exception:
        pass


def _fetch_practice_test_results(conn, username, limit=50):
    ensure_practice_test_results_table(conn)
    rows = conn.execute(sqlalchemy.text('''
        SELECT id, username, test_label, format, level, year,
               score, correct_count, total_problems, time_limit_minutes,
               time_taken_seconds, completed_at
        FROM practice_test_results
        WHERE username = :u
        ORDER BY completed_at DESC, id DESC
        LIMIT :lim
    '''), {'u': username, 'lim': limit}).fetchall()
    out = []
    for r in rows:
        tot = int(r[8] or 0)
        cor = int(r[7] or 0)
        score_num = float(r[6] or 0)
        is_amc_10_12 = _is_amc_10_12(r[3], r[4])
        if is_amc_10_12:
            max_score = tot * 6
            score_display = f"{_format_score_value(score_num)} / {max_score}"
            pct = round(100 * score_num / max_score) if max_score > 0 else 0
        else:
            max_score = tot
            score_display = f"{cor} / {tot}"
            pct = round(100 * cor / tot) if tot > 0 else 0
        out.append({
            'id': r[0],
            'username': r[1],
            'test_label': r[2],
            'format': r[3],
            'level': r[4],
            'year': r[5],
            'score': score_num,
            'score_display': score_display,
            'max_score': max_score,
            'is_amc_10_12': is_amc_10_12,
            'correct_count': cor,
            'total_problems': tot,
            'pct': pct,
            'time_limit_minutes': r[9],
            'time_taken_seconds': r[10],
            'time_taken_display': _format_duration(r[10]),
            'completed_at': r[11].strftime('%Y-%m-%d %H:%M') if r[11] else '',
        })
    return out


@app.route('/finish_practice_test', methods=['GET', 'POST'])
@login_required
def finish_practice_test():
    """Grade all saved draft answers for the active practice test and log the result."""
    if session.get('practice_mode') != 'practice_test':
        return redirect(url_for('practice_test_history'))

    username = session.get('username')
    problem_ids = session.get('problem_ids', [])
    saved_answers = session.get('practice_test_answers', {}) or {}
    meta = session.get('practice_test_meta') or {}
    test_label = session.get('practice_test_label') or meta.get('label') or 'Practice Test'
    time_limit_minutes = session.get('practice_timer_minutes')
    start_time = session.get('practice_start_time')
    time_taken_seconds = None
    if start_time is not None:
        elapsed = max(0, int(round(time.time() - float(start_time))))
        if time_limit_minutes:
            elapsed = min(elapsed, int(time_limit_minutes) * 60)
        time_taken_seconds = elapsed

    details = []
    correct_count = 0
    blank_count = 0
    incorrect_count = 0
    result_id = None
    try:
        with sql_db.connect() as conn:
            ensure_practice_test_results_table(conn)
            for idx, pid in enumerate(problem_ids, 1):
                prob = conn.execute(sqlalchemy.text('''
                    SELECT question_number, true_answer, accepted_answers
                    FROM problems WHERE id = :id
                '''), {'id': pid}).fetchone()
                q_num = prob[0] if prob and prob[0] is not None else idx
                true_ans = (prob[1] or '') if prob else ''
                acc_json = prob[2] if prob else None
                u_ans = str(saved_answers.get(str(pid), '') or '').strip()
                is_corr = False
                if not u_ans:
                    blank_count += 1
                else:
                    if prob:
                        eval_res = evaluate_submission(u_ans, true_ans, acc_json)
                        is_corr = bool(eval_res.get('matched'))
                    if is_corr:
                        correct_count += 1
                    else:
                        incorrect_count += 1
                details.append({
                    'problem_id': pid,
                    'question_number': q_num,
                    'user_answer': u_ans,
                    'true_answer': true_ans,
                    'is_correct': is_corr,
                })

            total = len(problem_ids)
            if _is_amc_10_12(meta.get('format', ''), meta.get('level', '')):
                score_val = correct_count * 6.0 + blank_count * 1.5
            else:
                score_val = float(correct_count)
            res = conn.execute(sqlalchemy.text('''
                INSERT INTO practice_test_results
                    (username, test_label, format, level, year, score, correct_count, total_problems, time_limit_minutes, time_taken_seconds, details_json)
                VALUES
                    (:username, :test_label, :format, :level, :year, :score, :correct_count, :total_problems, :time_limit_minutes, :time_taken_seconds, :details_json)
            '''), {
                'username': username,
                'test_label': test_label,
                'format': meta.get('format', ''),
                'level': meta.get('level', ''),
                'year': meta.get('year', ''),
                'score': score_val,
                'correct_count': correct_count,
                'total_problems': total,
                'time_limit_minutes': time_limit_minutes,
                'time_taken_seconds': time_taken_seconds,
                'details_json': json.dumps(details),
            })
            result_id = res.lastrowid

            # Log answered practice test problems into results_<username> so they count
            # toward daily stats, streaks, and problem history.
            if username:
                res_table = f"results_{username}"
                inspector = sqlalchemy.inspect(conn)
                if inspector.has_table(res_table):
                    for item in details:
                        if not item['user_answer']:
                            continue
                        conn.execute(sqlalchemy.text(f'''
                            INSERT INTO `{res_table}` (problem_id, username, result, user_answer)
                            VALUES (:problem_id, :username, :result, :user_answer)
                        '''), {
                            'problem_id': item['problem_id'],
                            'username': username,
                            'result': 2 if item['is_correct'] else 0,
                            'user_answer': item['user_answer'],
                        })

            conn.commit()
    except Exception as e:
        print(f"Error finishing practice test: {e}")

    # Clear active practice test state
    for key in ('practice_mode', 'practice_test_label', 'practice_test_meta',
                'practice_test_answers', 'practice_timer_end', 'practice_timer_minutes',
                'practice_start_time', 'practice_saved_notice'):
        session.pop(key, None)

    if result_id:
        return redirect(url_for('practice_test_result', result_id=result_id))
    return redirect(url_for('practice_test_history'))


@app.route('/practice_test_history')
@app.route('/practice_test_history/<username>')
@login_required
def practice_test_history(username=None):
    """Display practice test score history for the user."""
    viewer = session.get('username')
    target_user = username or viewer
    if target_user != viewer and not is_coach_or_admin(sql_db, viewer):
        return "Forbidden", 403
    try:
        with sql_db.connect() as conn:
            results = _fetch_practice_test_results(conn, target_user, limit=100)
    except Exception as e:
        print(f"Error loading practice test history: {e}")
        results = []
    return render_template(
        'practice_test_history.html',
        target_user=target_user,
        results=results,
        from_profile=(request.args.get('from') == 'profile'),
    )


@app.route('/practice_test_result/<int:result_id>')
@login_required
def practice_test_result(result_id):
    """Display per-question breakdown for a completed practice test."""
    viewer = session.get('username')
    try:
        with sql_db.connect() as conn:
            ensure_practice_test_results_table(conn)
            row = conn.execute(sqlalchemy.text('''
                SELECT id, username, test_label, format, level, year,
                       score, correct_count, total_problems, time_limit_minutes,
                       time_taken_seconds, details_json, completed_at
                FROM practice_test_results WHERE id = :id
            '''), {'id': result_id}).fetchone()
    except Exception as e:
        print(f"Error loading practice test result {result_id}: {e}")
        row = None

    if not row:
        return redirect(url_for('practice_test_history'))
    if row[1] != viewer and not is_coach_or_admin(sql_db, viewer):
        return "Forbidden", 403

    tot = int(row[8] or 0)
    cor = int(row[7] or 0)
    score_num = float(row[6] or 0)
    is_amc_10_12 = _is_amc_10_12(row[3], row[4])
    try:
        details = json.loads(row[11] or '[]')
    except Exception:
        details = []
    blank_count = sum(1 for item in details if not str(item.get('user_answer') or '').strip())
    incorrect_count = sum(1 for item in details if str(item.get('user_answer') or '').strip() and not item.get('is_correct'))
    if is_amc_10_12:
        max_score = tot * 6
        score_display = f"{_format_score_value(score_num)} / {max_score}"
        pct = round(100 * score_num / max_score) if max_score > 0 else 0
    else:
        max_score = tot
        score_display = f"{cor} / {tot}"
        pct = round(100 * cor / tot) if tot > 0 else 0
    result = {
        'id': row[0],
        'username': row[1],
        'test_label': row[2],
        'score': score_num,
        'score_display': score_display,
        'max_score': max_score,
        'is_amc_10_12': is_amc_10_12,
        'correct_count': cor,
        'blank_count': blank_count,
        'incorrect_count': incorrect_count,
        'total_problems': tot,
        'pct': pct,
        'time_limit_minutes': row[9],
        'time_taken_seconds': row[10],
        'time_taken_display': _format_duration(row[10]),
        'completed_at': row[12].strftime('%Y-%m-%d %H:%M') if row[12] else '',
    }

    pids = [item['problem_id'] for item in details if item.get('problem_id')]
    if pids:
        try:
            with sql_db.connect() as conn:
                placeholders = ','.join(f':p{i}' for i in range(len(pids)))
                params = {f'p{i}': pid for i, pid in enumerate(pids)}
                prob_rows = conn.execute(
                    sqlalchemy.text(f'SELECT id, question_ref FROM problems WHERE id IN ({placeholders})'),
                    params,
                ).fetchall()
                q_map = {
                    pr[0]: pr[1].replace('Questions/', '') if pr[1] else ''
                    for pr in prob_rows
                }
                for item in details:
                    q_name = q_map.get(item.get('problem_id'), '')
                    item['q_url'] = url_for('serve_image', image_type='Questions', image_name=q_name) if q_name else ''
        except Exception as e:
            print(f"Error loading problem images for result {result_id}: {e}")

    return render_template('practice_test_result.html', result=result, details=details)

@app.route('/load_filter/<path:username>')
@login_required
def load_filter(username):
    """
    Load filter settings for the specified username and redirect back to the landing page.
    """
    # store username in session as filter_name
    session['filter_name'] = username
    session.pop('playlist_id', None)
    session.pop('playlist_name', None)
    print("session filter_name: ", session['filter_name'])
    try:
        with sql_db.connect() as conn:
            # Query for the filter settings of the specified username
            result = conn.execute(sqlalchemy.text('''
                SELECT start_year, end_year, formats, levels, classifications, tags, start_question, end_question, shuffle
                FROM filters
                WHERE TRIM(username) = TRIM(:username)
                ORDER BY id DESC LIMIT 1
            '''), {'username': username}).fetchone()

            if result:
                raw_fmts = (result[2] or '').strip()
                fmts = [f.strip().lower() for f in raw_fmts.split(',') if f.strip()]
                if is_public_user(sql_db) and (not fmts or any(f in MATHCOUNTS_FORMATS for f in fmts)):
                    session.pop('filter_name', None)
                    return "This filter includes MATHCOUNTS problems and is restricted to Iroquois Mathcounts members.", 403
                # Update session with the loaded filter settings
                session['filter_criteria'] = {
                    'start_year': result[0],
                    'end_year': result[1],
                    'formats': result[2].split(','),
                    'levels': result[3].split(','),
                    'classifications': result[4].split(',') if result[4] else [],  # Handle NULL classifications
                    'tags': result[5].split(',') if result[5] else [],  # Handle NULL tags
                    'start_question': result[6],
                    'end_question': result[7],
                    'shuffle': bool(result[8])
                }
                # Ensure session variables are properly set for training
                session['problem_ids'] = []
                session['problem_index'] = 0
                session['show_answer'] = False
                session['display_tags'] = False
                session['points'] = 0
                session['awarded_problems'] = []
                session['viewed_hints'] = []
                session['viewed_solutions'] = []
                session['viewed_answers'] = []
                session['active_hint_id'] = None
                session['active_solution_id'] = None
                filter_clean = username[1:]  # Remove the leading underscore for display
                session['filter_loaded_message'] = f"""Filter "{filter_clean}" was successfully loaded."""  # Add success message
                if request.referrer and '/arena_setup' in request.referrer:
                    return redirect(url_for('arena.arena_setup'))
                return redirect(url_for('train_setup'))
            else:
                return f"No filters found for user: {username}"
    except Exception as e:
        print(f"Error loading filter for {username}: {e}")
        return "An error occurred while loading the filter."

@app.route('/setup_filter', methods=['GET', 'POST'])
@login_required
def setup_filter():
    if request.method == 'POST':
        start_year = int(request.form.get('start_year', 2000))
        end_year = int(request.form.get('end_year', get_max_problem_year(sql_db)))

        # check if the user is in a room
        room_id = session.get('room_id', None)
        if room_id:
            filter_name = f"arena_{room_id}"
            session['filter_name'] = filter_name  # Store the filter name in the session
        else:
            # Add an underscore to the filter name if the user is admin
            filter_name = f"_{request.form.get('filter_name')}" if session.get('username') == 'admin' else session['username']
        exclude_mc = is_public_user(sql_db)
        selected_formats = request.form.getlist('formats')
        if exclude_mc:
            selected_formats = [f for f in selected_formats if f.strip().lower() not in MATHCOUNTS_FORMATS]
        filter_criteria = {
            'start_year': start_year,
            'end_year': end_year,
            'formats': selected_formats,
            'levels': request.form.getlist('levels'),
            'classifications': request.form.getlist('classifications'),
            'tags': request.form.getlist('tags'),
            'start_question': int(request.form.get('start_question', 1)),
            'end_question': int(request.form.get('end_question', 30)),
            'shuffle': 'shuffle' in request.form,
            'even_only': 'even_only' in request.form,
            'odd_only': 'odd_only' in request.form
        }
        session['filter_criteria'] = filter_criteria
        session.pop('playlist_id', None)
        session.pop('playlist_name', None)

        # Save or update filter criteria in the database
        try:
            with sql_db.connect() as conn:
                # Check if even_only column exists and add it if not
                result = conn.execute(sqlalchemy.text("SHOW COLUMNS FROM filters LIKE 'even_only'")).fetchone()
                if not result:
                    conn.execute(sqlalchemy.text("ALTER TABLE filters ADD COLUMN even_only INT DEFAULT 0"))

                # Check if odd_only column exists and add it if not
                result = conn.execute(sqlalchemy.text("SHOW COLUMNS FROM filters LIKE 'odd_only'")).fetchone()
                if not result:
                    conn.execute(sqlalchemy.text("ALTER TABLE filters ADD COLUMN odd_only INT DEFAULT 0"))
                conn.commit()  # Commit schema changes

                # Check if a row already exists for the filter name
                existing_row = conn.execute(sqlalchemy.text('''
                    SELECT id FROM filters WHERE username = :username
                '''), {'username': filter_name}).fetchone()

                if existing_row:
                    # Update the existing filter
                    conn.execute(sqlalchemy.text('''
                        UPDATE filters
                        SET start_year = :start_year, end_year = :end_year, formats = :formats,
                            levels = :levels, classifications = :classifications, tags = :tags,
                            start_question = :start_question, end_question = :end_question, shuffle = :shuffle,
                            even_only = :even_only, odd_only = :odd_only
                        WHERE username = :username
                    '''), {
                        'username': filter_name,
                        'start_year': filter_criteria['start_year'],
                        'end_year': filter_criteria['end_year'],
                        'formats': ','.join(filter_criteria['formats']),
                        'levels': ','.join(filter_criteria['levels']),
                        'classifications': ','.join(filter_criteria['classifications']),
                        'tags': ','.join(filter_criteria['tags']),
                        'start_question': filter_criteria['start_question'],
                        'end_question': filter_criteria['end_question'],
                        'shuffle': int(filter_criteria['shuffle']),  # Convert boolean to integer
                        'even_only': int(filter_criteria['even_only']),
                        'odd_only': int(filter_criteria['odd_only'])
                    })
                else:
                    # Insert a new row if no existing row is found
                    conn.execute(sqlalchemy.text('''
                        INSERT INTO filters (username, start_year, end_year, formats, levels, classifications, tags, start_question, end_question, shuffle, even_only, odd_only)
                        VALUES (:username, :start_year, :end_year, :formats, :levels, :classifications, :tags, :start_question, :end_question, :shuffle, :even_only, :odd_only)
                    '''), {
                        'username': filter_name,
                        'start_year': filter_criteria['start_year'],
                        'end_year': filter_criteria['end_year'],
                        'formats': ','.join(filter_criteria['formats']),
                        'levels': ','.join(filter_criteria['levels']),
                        'classifications': ','.join(filter_criteria['classifications']),
                        'tags': ','.join(filter_criteria['tags']),
                        'start_question': filter_criteria['start_question'],
                        'end_question': filter_criteria['end_question'],
                        'shuffle': int(filter_criteria['shuffle']),  # Convert boolean to integer
                        'even_only': int(filter_criteria['even_only']),
                        'odd_only': int(filter_criteria['odd_only'])
                    })
                conn.commit()
        except Exception as e:
            print(f"Error saving filters to database: {e}")
            return 'An error occurred while saving the filters.'
        if room_id:
            return redirect(url_for('arena.arena_setup'))
        return redirect(url_for('train_setup'))

    max_year = get_max_problem_year(sql_db)
    # Fetch the current filter criteria from the session or use defaults this is line 482
    filter_criteria = session.get('filter_criteria')
    if filter_criteria is None:
        filter_criteria = {
            'start_year': 2000,
            'end_year': max_year,
            'formats': ['sprint'],
            'levels': ['chapter'],
            'classifications': [],
            'tags': [],
            'start_question': 1,
            'end_question': 30,
            'shuffle': False,
            'even_only': False,
            'odd_only': False
        }
    filter_criteria['start_question'] = int(filter_criteria.get('start_question', 1))
    filter_criteria['end_question'] = int(filter_criteria.get('end_question', 30))
    print("filter_criteria: ", filter_criteria)

    # Add a session variable to track tag visibility
    if 'show_tags' not in session:
        session['show_tags'] = False
    #test
    years = range(2000, max_year + 1)
    exclude_mc = is_public_user(sql_db)
    formats, levels = get_problem_filter_options(sql_db, exclude_mathcounts=exclude_mc)
    available_exams = get_available_exams(sql_db, exclude_mathcounts=exclude_mc)
    classifications = ['Arithmetic', 'Statistics', 'Number Theory', 'Algebra', 'Probability and Counting', 'Geometry', 'None']

    tags = get_sorted_tag_set(sql_db)

    question_count = session.get('question_count', 0)
    print("filter_criteria2: ", filter_criteria)

    return render_template('setup_filter.html', years=years, formats=formats, levels=levels, classifications=classifications, tags=tags, filter_criteria=filter_criteria, question_count=question_count, available_exams=available_exams)

@app.route('/toggle_tags_visibility', methods=['POST'])
@login_required
def toggle_tags_visibility():
    session['show_tags'] = not session.get('show_tags', False)
    return '', 204

@app.route('/launch_training')
@login_required
def launch_training():
    session.pop('room_id', None)
    filter_criteria = session.get('filter_criteria', None)
    playlist_id = session.get('playlist_id', None)

    exclude_mc = is_public_user(sql_db)
    if playlist_id and not filter_criteria:
        problem_ids = session.get('problem_ids', [])
        if not problem_ids:
            try:
                with sql_db.connect() as conn:
                    pl_row = conn.execute(sqlalchemy.text('SELECT problem_ids FROM playlists WHERE id = :id'), {'id': playlist_id}).fetchone()
                    if pl_row and pl_row[0]:
                        problem_ids = [int(i) for i in pl_row[0].split(',') if i.strip().isdigit()]
            except Exception as e:
                print(f"Error fetching playlist problem_ids for launch_training: {e}")
                problem_ids = []
        if exclude_mc:
            with sql_db.connect() as conn:
                if problem_ids_have_mathcounts(conn, problem_ids):
                    return "This playlist contains MATHCOUNTS problems and is restricted to Iroquois Mathcounts members.", 403
    elif filter_criteria:
        problem_ids = fetch_problems_by_filter(sql_db, filter_criteria, exclude_mathcounts=exclude_mc)
        if filter_criteria.get('shuffle', False):
            random.shuffle(problem_ids)
    else:
        return "No filter criteria or playlist found. Please select a filter or playlist first."

    # Update session with the problem IDs
    session['practice_mode'] = 'standard'
    session['assessment_outcomes'] = []
    session['problem_ids'] = problem_ids
    session['problem_index'] = 0  # Start with the first problem
    session['show_answer'] = False  # Hide answer
    session['display_tags'] = False  # Hide tags
    session['points'] = 0  # Reset score to 0
    session['awarded_problems'] = []  # Reset awarded_problems to an empty set
    session['viewed_hints'] = []
    session['viewed_solutions'] = []
    session['viewed_answers'] = []
    session['active_hint_id'] = None
    session['active_solution_id'] = None

    return redirect(url_for('display_problem'))


def _init_dynamic_practice_session(mode: str, first_problem_id: int, start_rating: float):
    """Initialize session state for assessment or adaptive stretch-zone practice."""
    session.pop('room_id', None)
    session['practice_mode'] = mode
    session['assessment_outcomes'] = []
    session['assessment_start_rating'] = start_rating
    session['assessment_badges_earned'] = []
    session['problem_ids'] = [first_problem_id]
    session['problem_index'] = 0
    session['show_answer'] = False
    session['allow_self_grade'] = False
    session['display_tags'] = False
    session['points'] = 0
    session['awarded_problems'] = []
    session['viewed_hints'] = []
    session['viewed_solutions'] = []
    session['viewed_answers'] = []
    session['active_hint_id'] = None
    session['active_solution_id'] = None
    session['user_answer'] = ''


@app.route('/assessment/start')
@login_required
def start_assessment():
    """Start the 10-problem adaptive initial rating assessment."""
    username = session.get('username')
    exclude_mc = is_public_user(sql_db)
    with sql_db.connect() as conn:
        info = get_user_rating_info(conn, username)
        target_h = compute_assessment_target(info['rating'], 0, [])
        first_pid = select_next_problem_by_target(conn, username, target_h, exclude_mathcounts=exclude_mc)
    if not first_pid:
        return "No problems available for assessment."
    _init_dynamic_practice_session('assessment', first_pid, info['rating'])
    return redirect(url_for('display_problem'))


@app.route('/assessment/skip')
@login_required
def skip_assessment():
    """Dismiss the initial assessment prompt for the current user."""
    username = session.get('username')
    try:
        with sql_db.connect() as conn:
            conn.execute(
                sqlalchemy.text("UPDATE users SET assessment_completed = TRUE WHERE username = :u"),
                {'u': username},
            )
            conn.commit()
    except Exception as e:
        print(f"Error skipping assessment: {e}")
    return redirect(url_for('main_landing'))


@app.route('/assessment/summary')
@login_required
def assessment_summary():
    """Display final rating, accuracy, and any newly earned rating badges after assessment."""
    username = session.get('username')
    outcomes = session.get('assessment_outcomes', [])
    start_rating = float(session.get('assessment_start_rating', 50.0))
    newly_earned = session.get('assessment_badges_earned', [])

    with sql_db.connect() as conn:
        info = get_user_rating_info(conn, username)
        if not info['assessment_completed']:
            conn.execute(
                sqlalchemy.text("UPDATE users SET assessment_completed = TRUE WHERE username = :u"),
                {'u': username},
            )
            conn.commit()

    correct_count = sum(1 for o in outcomes if o >= 1.0)
    partial_count = sum(1 for o in outcomes if 0.0 < o < 1.0)
    total_answered = len(outcomes)
    accuracy_pct = round(100.0 * sum(outcomes) / total_answered, 1) if total_answered else 0.0

    session['practice_mode'] = 'standard'

    return render_template(
        'assessment_summary.html',
        final_rating=info['rating'],
        start_rating=start_rating,
        rating_delta=round(info['rating'] - start_rating, 1),
        correct_count=correct_count,
        partial_count=partial_count,
        total_answered=total_answered,
        accuracy_pct=accuracy_pct,
        newly_earned=newly_earned,
    )


@app.route('/launch_adaptive')
@login_required
def launch_adaptive():
    """Start dynamic adaptive practice matched to the user's rating plus a difficulty slider offset."""
    username = session.get('username')
    raw_slider = request.args.get('slider')
    if raw_slider is not None:
        try:
            slider_val = max(0, min(100, int(round(float(raw_slider)))))
        except (TypeError, ValueError):
            slider_val = 50
    else:
        slider_val = int(session.get('adaptive_difficulty_slider', 50))
    session['adaptive_difficulty_slider'] = slider_val
    offset = slider_to_hardness_offset(slider_val)

    exclude_mc = is_public_user(sql_db)
    with sql_db.connect() as conn:
        info = get_user_rating_info(conn, username)
        r_u = info['rating']
        target_h = max(1.0, r_u + offset)
        first_pid = select_next_problem_by_target(
            conn,
            username,
            target_h,
            tolerance_window=(target_h - STRETCH_LOW_OFFSET, target_h + STRETCH_HIGH_OFFSET),
            exclude_mathcounts=exclude_mc,
        )
    if not first_pid:
        return "No problems available for adaptive practice."
    _init_dynamic_practice_session('adaptive', first_pid, r_u)
    return redirect(url_for('display_problem'))

@app.route('/display_problem', methods=['GET', 'POST'])
@login_required
def display_problem():
    if request.method == 'POST':
        print("we got a post request")
        # Im not sure this code is ever used now that we have submit_answer:
        user_answer = request.form.get('user_answer', '').strip()  # Get the user's answer from the form
        session['user_answer'] = user_answer  # Store the user's answer in the session
        session['show_answer'] = True  # Show answer after submission
        return redirect(url_for('display_problem'))

    problem_ids = session.get('problem_ids', [])
    problem_index = session.get('problem_index', 0)

    if not problem_ids or problem_index >= len(problem_ids):
        return "No problems to display. Please restart training."

    try:
        with sql_db.connect() as conn:
            # Fetch the problem details for the current ID
            my_id = problem_ids[problem_index]
            problem_query = '''
                SELECT classification, link, tags, question_ref, answer_ref, year, level, format, question_number, true_answer FROM problems WHERE id = :id
            '''
            problem = conn.execute(sqlalchemy.text(problem_query), {'id': my_id}).fetchone()

            if not problem:
                return "Problem not found."
            if is_public_user(sql_db) and is_problem_mathcounts(conn, my_id):
                return redirect(url_for('train_setup'))

            current_classification = problem[0]
            current_link = problem[1]
            current_tags = problem[2]
            Q_name = problem[3].replace('Questions/', '') if problem[3] else ''
            A_name = problem[4].replace('Answers/', '') if problem[4] else ''
            current_year = problem[5]
            current_level = problem[6]
            current_format = problem[7]
            question_number = problem[8]
            true_answer = problem[9]

            # Display the image referenced by question_ref (and answer_ref if available)
            Q_url = url_for('serve_image', image_type='Questions', image_name=Q_name) if Q_name else ''
            A_url = url_for('serve_image', image_type='Answers', image_name=A_name) if A_name else ''

            # Toggle answer and tags visibility
            show_answer = session.get('show_answer', False)
            display_tags = session.get('display_tags', False)
            points = session.get('points', 0)
            user_answer = session.get('user_answer', '')

            # Calculate problem index display
            practice_mode = session.get('practice_mode', 'standard')
            user_rating_info = get_user_rating_info(conn, session.get('username'))
            if practice_mode == 'assessment':
                problem_index_display = f"{problem_index + 1}/{ASSESSMENT_LENGTH}"
            elif practice_mode == 'adaptive':
                problem_index_display = f"Adaptive #{problem_index + 1}"
            else:
                problem_index_display = f"{problem_index + 1}/{len(problem_ids)}"

            embed_link = None
            if current_link:
                if 'youtu.be' in current_link:
                    embed_link = current_link.replace("youtu.be/", "youtube.com/embed/").replace("?t=", "?start=")
                elif 'youtube.com' in current_link:
                    embed_link = current_link.replace("youtube.com/watch?v=", "youtube.com/embed/").replace("&t=", "?start=")
                else:
                    embed_link = current_link


            # Fetch attempt history for the current problem
            attempt_history = []
            try:
                table_name = f"results_{session.get('username')}"
                results = conn.execute(sqlalchemy.text(f'''
                    SELECT result FROM {table_name} WHERE problem_id = :problem_id ORDER BY time ASC
                '''), {'problem_id': my_id}).fetchall()
                for row in results:
                    if row[0] == 2:
                        attempt_history.append('<span class="square green"></span>')
                    elif row[0] == 1:
                        attempt_history.append('<span class="square yellow"></span>')
                    elif row[0] == 0:
                        attempt_history.append('<span class="square orange"></span>')
            except Exception as e:
                print(f"Error fetching attempt history: {e}")

            # Check for auto_correct feedback message
            auto_correct_message = None
            if session.pop('auto_correct', False):
                pts_val = session.pop('last_points_awarded', 0)
                pts_display = int(pts_val) if float(pts_val).is_integer() else pts_val
                override = session.pop('auto_correct_message_override', None)
                if override:
                    auto_correct_message = override.format(points=pts_display)
                else:
                    auto_correct_message = f"✓ Correct! {pts_display} points awarded."

            # Check for incorrect feedback message
            incorrect_message = None
            if session.pop('incorrect', False):
                incorrect_message = "✗ Incorrect."

            # Check for invalid response message
            invalid_response_message = None
            if session.pop('invalid_response', False):
                invalid_response_message = "Invalid response"

            # Check for badge unlock notification
            badge_notification = session.pop('badge_notification', None)

            # Check for star notification
            star_notification = session.pop('star_notification', None)

            contrib_success_message = session.pop('contrib_success_message', None)

            # Fetch hints and solutions for this problem along with rating stats
            ensure_contribution_tables(conn)
            current_username = session.get('username')
            viewer_is_coach_or_admin = 1 if is_coach_or_admin(conn, current_username) else 0
            contrib_rows = conn.execute(sqlalchemy.text('''
                SELECT
                    pc.id,
                    pc.username,
                    pc.contribution_type,
                    pc.content,
                    pc.created_at,
                    AVG(cr.rating) AS avg_rating,
                    COUNT(cr.id) AS rating_count,
                    MAX(CASE WHEN cr.username = :current_user THEN cr.rating ELSE NULL END) AS user_rating
                FROM problem_contributions pc
                LEFT JOIN contribution_ratings cr ON cr.contribution_id = pc.id
                LEFT JOIN users u ON u.username = pc.username
                WHERE pc.problem_id = :problem_id
                  AND (
                      COALESCE(pc.coach_reviewed, 0) = 1
                      OR pc.username = :current_user
                      OR :viewer_is_coach_or_admin = 1
                      OR pc.username = 'MathArena_AI'
                      OR pc.username = 'admin'
                      OR COALESCE(u.user_type, 'public') IN ('student', 'coach', 'admin')
                  )
                GROUP BY pc.id, pc.username, pc.contribution_type, pc.content, pc.created_at
                ORDER BY avg_rating DESC, rating_count DESC, pc.created_at ASC
            '''), {
                'problem_id': my_id,
                'current_user': current_username,
                'viewer_is_coach_or_admin': viewer_is_coach_or_admin,
            }).fetchall()

            hints = []
            solutions = []
            for crow in contrib_rows:
                avg_r = float(crow[5]) if crow[5] is not None else None
                cnt_r = int(crow[6] or 0)
                if cnt_r > 0 and avg_r is not None:
                    rating_summary = f"{avg_r:.1f}/5 stars (based on {cnt_r} rating{'s' if cnt_r != 1 else ''})"
                else:
                    rating_summary = "No ratings yet"
                item = {
                    'id': crow[0],
                    'username': crow[1],
                    'type': crow[2],
                    'content': crow[3],
                    'avg_rating': avg_r,
                    'rating_count': cnt_r,
                    'user_rating': int(crow[7]) if crow[7] is not None else None,
                    'rating_summary': rating_summary,
                }
                if crow[2] == 'hint':
                    hints.append(item)
                else:
                    solutions.append(item)

            viewed_hint = my_id in session.get('viewed_hints', [])
            viewed_solution = my_id in session.get('viewed_solutions', [])
            viewed_answer = my_id in session.get('viewed_answers', [])
            active_hint_id = session.get('active_hint_id') if viewed_hint else None
            active_solution_id = session.get('active_solution_id') if viewed_solution else None
            active_hint = next((h for h in hints if h['id'] == active_hint_id), None)
            active_solution = next((s for s in solutions if s['id'] == active_solution_id), None)

            allow_self_grade = session.get('allow_self_grade', False)
            practice_timer_remaining = None
            saved_answer = ''
            practice_saved_count = 0
            practice_total_count = len(problem_ids)
            practice_saved_notice = session.pop('practice_saved_notice', None)
            practice_nav_items = []
            if practice_mode == 'practice_test':
                if session.get('practice_timer_end'):
                    practice_timer_remaining = max(0, int(session['practice_timer_end'] - time.time()))
                    if practice_timer_remaining <= 0:
                        return redirect(url_for('finish_practice_test'))
                pt_answers = session.get('practice_test_answers', {}) or {}
                saved_answer = str(pt_answers.get(str(my_id), '') or '')
                practice_saved_count = sum(1 for pid in problem_ids if str(pt_answers.get(str(pid), '') or '').strip())
                practice_nav_items = [
                    {
                        'index': i,
                        'number': i + 1,
                        'answered': bool(str(pt_answers.get(str(pid), '') or '').strip()),
                        'current': (i == problem_index),
                    }
                    for i, pid in enumerate(problem_ids)
                ]
                show_answer = False
                allow_self_grade = False

            return render_template(
                'display_problem.html',
                question_number=question_number,
                current_year=current_year,
                current_format=current_format,
                current_level=current_level,
                current_classification=current_classification,
                current_tags=current_tags,
                Q_url=Q_url,
                A_url=A_url,
                true_answer=true_answer,
                show_answer=show_answer,
                display_tags=display_tags,
                current_link=current_link,
                points=points,
                problem_index_display=problem_index_display,
                my_id=my_id,
                embed_link=embed_link,
                attempt_history=''.join(attempt_history),
                user_answer=user_answer,
                invalid_response_message=invalid_response_message,
                auto_correct_message=auto_correct_message,
                incorrect_message=incorrect_message,
                allow_self_grade=allow_self_grade,
                badge_notification=badge_notification,
                star_notification=star_notification,
                contrib_success_message=contrib_success_message,
                hints=hints,
                solutions=solutions,
                active_hint=active_hint,
                active_solution=active_solution,
                viewed_hint=viewed_hint,
                viewed_solution=viewed_solution,
                viewed_answer=viewed_answer,
                practice_mode=practice_mode,
                practice_test_label=session.get('practice_test_label'),
                practice_timer_remaining=practice_timer_remaining,
                saved_answer=saved_answer,
                practice_saved_count=practice_saved_count,
                practice_total_count=practice_total_count,
                practice_saved_notice=practice_saved_notice,
                practice_nav_items=practice_nav_items,
                user_rating=user_rating_info['rating'],
                assessment_total=ASSESSMENT_LENGTH,
                assessment_step=problem_index + 1,
            )

    except Exception as e:
        print(f"Error during display problem: {e}")
        return "An error occurred while displaying the problem."

def next_question_url():
    room_id = session.get('room_id', None)
    if room_id:
        url = url_for('arena.arena_problem')
    else:
        print("redirecting to display problem")
        url = url_for('display_problem')
    return url

@app.route('/submit_answer', methods=['POST'])
@login_required
def submit_answer():
    user_answer = request.form.get('user_answer', '').strip()  # Get the user's answer from the form

    # Validate user_answer
    if ';' in user_answer or len(user_answer) > 30:
        session['invalid_response'] = True
        return redirect(next_question_url())

    session['user_answer'] = user_answer  # Store the user's answer in the session

    # Practice test mode: save draft answer without grading until the test ends
    if session.get('practice_mode') == 'practice_test':
        if session.get('practice_timer_end') and time.time() >= session['practice_timer_end']:
            return redirect(url_for('finish_practice_test'))
        problem_ids = session.get('problem_ids', [])
        problem_index = session.get('problem_index', 0)
        if problem_ids and problem_index < len(problem_ids):
            pid_key = str(problem_ids[problem_index])
            pt_answers = dict(session.get('practice_test_answers', {}) or {})
            pt_answers[pid_key] = user_answer
            session['practice_test_answers'] = pt_answers
            q_label = problem_index + 1
            session['practice_saved_notice'] = (
                f"Saved answer for Problem {q_label}: {user_answer}"
                if user_answer
                else f"Cleared answer for Problem {q_label}."
            )
            if problem_index + 1 < len(problem_ids):
                session['problem_index'] = problem_index + 1
        return redirect(url_for('display_problem'))

    # Check if this answer matches any accepted/true answers in the database
    problem_ids = session.get('problem_ids', [])
    problem_index = session.get('problem_index', 0)
    matched = False
    can_auto_grade = False

    if problem_ids and problem_index < len(problem_ids):
        current_problem_id = problem_ids[problem_index]
        try:
            with sql_db.connect() as conn:
                prob = conn.execute(sqlalchemy.text('''
                    SELECT accepted_answers, true_answer FROM problems WHERE id = :id
                '''), {'id': current_problem_id}).fetchone()
                if prob:
                    accepted_answers_json = prob[0]
                    true_answer = prob[1]
                    eval_result = evaluate_submission(user_answer, true_answer, accepted_answers_json)
                    matched = eval_result['matched']
                    can_auto_grade = eval_result['can_auto_grade']
        except Exception as e:
            print(f"Error checking answer match: {e}")

    if matched:
        # User is automatically verified correct! Award points based on whether hint/solution was viewed.
        session['auto_correct'] = True
        session['show_answer'] = True
        session['allow_self_grade'] = False
        viewed_solutions = session.get('viewed_solutions', [])
        viewed_answers = session.get('viewed_answers', [])
        viewed_hints = session.get('viewed_hints', [])
        if current_problem_id in viewed_solutions:
            session['auto_correct_message_override'] = "✓ Correct! (0 points awarded because solution was viewed.)"
            return award_points(button_factor=0, advance=False)
        elif current_problem_id in viewed_answers:
            session['auto_correct_message_override'] = "✓ Correct! (0 points awarded because the answer was viewed.)"
            return award_points(button_factor=0, advance=False)
        elif current_problem_id in viewed_hints:
            session['auto_correct_message_override'] = "✓ Correct! {points} points awarded (reduced because hint was viewed)."
            return award_points(button_factor=1, advance=False)
        return award_points(button_factor=2, advance=False)

    if can_auto_grade:
        # Auto-gradable answer and user did not match: mark as incorrect (0 points).
        # Do not allow self-grade/points cheating. Record as incorrect on current problem.
        session['incorrect'] = True
        session['show_answer'] = True
        session['allow_self_grade'] = False
        return award_points(button_factor=0, advance=False)

    # If answer requires self-grading (e.g. algebraic expressions, dates, lists, base-n)
    # or answer not known in DB, show the answer and let the user select among the 3 options.
    session['show_answer'] = True
    session['allow_self_grade'] = True
    url = next_question_url()
    return redirect(url)

@app.route('/toggle_tags')
@login_required
def toggle_tags():
    session['display_tags'] = not session.get('display_tags', False)
    return redirect(url_for('display_problem'))

@app.route('/decrement_problem')
@login_required
def decrement_problem():
    problem_ids = session.get('problem_ids', [])
    if problem_ids:
        session['problem_index'] = (session.get('problem_index', 0) - 1) % len(problem_ids)
        session['show_answer'] = False
        session['allow_self_grade'] = False
        session['display_tags'] = False
        session['active_hint_id'] = None
        session['active_solution_id'] = None
    return redirect(request.referrer or next_question_url())


@app.route('/jump_to_problem/<int:index>')
@login_required
def jump_to_problem(index):
    problem_ids = session.get('problem_ids', [])
    if problem_ids and 0 <= index < len(problem_ids):
        session['problem_index'] = index
        session['show_answer'] = False
        session['allow_self_grade'] = False
        session['display_tags'] = False
        session['active_hint_id'] = None
        session['active_solution_id'] = None
    return redirect(url_for('display_problem'))

def _advance_dynamic_problem():
    """Advance problem_index, dynamically picking the next problem for assessment/adaptive modes."""
    problem_ids = list(session.get('problem_ids', []))
    problem_index = session.get('problem_index', 0)
    practice_mode = session.get('practice_mode', 'standard')
    username = session.get('username')

    session['show_answer'] = False
    session['allow_self_grade'] = False
    session['display_tags'] = False
    session['active_hint_id'] = None
    session['active_solution_id'] = None
    session['user_answer'] = ''

    if practice_mode == 'assessment':
        outcomes = session.get('assessment_outcomes', [])
        if len(outcomes) >= ASSESSMENT_LENGTH:
            return url_for('assessment_summary')
        if problem_index + 1 >= len(problem_ids):
            with sql_db.connect() as conn:
                info = get_user_rating_info(conn, username)
                target_h = compute_assessment_target(info['rating'], len(problem_ids), outcomes)
                next_pid = select_next_problem_by_target(
                    conn, username, target_h, exclude_ids=problem_ids,
                    exclude_mathcounts=is_public_user(sql_db),
                )
            if next_pid:
                problem_ids.append(next_pid)
                session['problem_ids'] = problem_ids
                session['problem_index'] = len(problem_ids) - 1
            else:
                return url_for('assessment_summary')
        else:
            session['problem_index'] = problem_index + 1
        return url_for('display_problem')

    if practice_mode == 'adaptive':
        if problem_index + 1 >= len(problem_ids):
            slider_val = session.get('adaptive_difficulty_slider', 50)
            offset = slider_to_hardness_offset(slider_val)
            with sql_db.connect() as conn:
                info = get_user_rating_info(conn, username)
                r_u = info['rating']
                target_h = max(1.0, r_u + offset)
                next_pid = select_next_problem_by_target(
                    conn,
                    username,
                    target_h,
                    exclude_ids=problem_ids[-20:],
                    tolerance_window=(target_h - STRETCH_LOW_OFFSET, target_h + STRETCH_HIGH_OFFSET),
                    exclude_mathcounts=is_public_user(sql_db),
                )
            if next_pid:
                problem_ids.append(next_pid)
                session['problem_ids'] = problem_ids
                session['problem_index'] = len(problem_ids) - 1
        else:
            session['problem_index'] = problem_index + 1
        return url_for('display_problem')

    if problem_ids:
        session['problem_index'] = (problem_index + 1) % len(problem_ids)
    return None


@app.route('/increment_problem')
@login_required
def increment_problem():
    target_url = _advance_dynamic_problem()
    return redirect(target_url or request.referrer or next_question_url())

@app.route('/award_points/<int:button_factor>')
@login_required
def award_points_route(button_factor):
    if button_factor not in (0, 1, 2):
        return "Invalid button factor.", 400
    if not session.get('allow_self_grade', False):
        return redirect(next_question_url() or url_for('display_problem'))
    session['allow_self_grade'] = False
    session['show_answer'] = False
    return award_points(button_factor=button_factor, advance=True)

def award_points(button_factor, advance=True):
    session['last_points_awarded'] = 0
    problem_ids = session.get('problem_ids', [])
    problem_index = session.get('problem_index', 0)
    user_answer = session.get('user_answer', '').strip()
    print(f"User answer: {user_answer}")  # Debugging line to check user answer
    # Remove any semicolons from user_answer
    user_answer = user_answer.replace(';', '')

    if problem_ids:
        current_problem_id = problem_ids[problem_index]
        # Enforce hint/solution point reduction regardless of how award_points was called
        viewed_solutions = session.get('viewed_solutions', [])
        viewed_answers = session.get('viewed_answers', [])
        viewed_hints = session.get('viewed_hints', [])
        if current_problem_id in viewed_solutions or current_problem_id in viewed_answers:
            button_factor = 0
        elif current_problem_id in viewed_hints:
            button_factor = min(button_factor, 1)

        awarded_problems = set(session.get('awarded_problems', []))  # Convert list back to a set

        if current_problem_id not in awarded_problems:
            # Fetch problem details
            try:
                with sql_db.connect() as conn:
                    # Validate table name
                    username_from_session = session.get('username')
                    if not username_from_session or not username_from_session.isalnum():
                        raise ValueError("Invalid username in session")

                    # Create user-specific results table if it doesn't exist
                    table_name = f"results_{username_from_session}"
                    conn.execute(sqlalchemy.text(f'''
                        CREATE TABLE IF NOT EXISTS {table_name} (
                            id INT AUTO_INCREMENT PRIMARY KEY,
                            problem_id INT NOT NULL,
                            username VARCHAR(255) NOT NULL,
                            result INT NOT NULL,
                            user_answer TEXT,
                            time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                        )
                    '''))

                    # Check if the user_answer column exists, and add it if missing
                    result = conn.execute(sqlalchemy.text(f'''
                        SHOW COLUMNS FROM {table_name} LIKE 'user_answer'
                    ''')).fetchone()
                    if not result:
                        conn.execute(sqlalchemy.text(f'''
                            ALTER TABLE {table_name} ADD COLUMN user_answer TEXT
                        '''))

                    # Log the result in the results table
                    conn.execute(sqlalchemy.text(f'''
                        INSERT INTO {table_name} (problem_id, username, result, user_answer)
                        VALUES (:problem_id, :username, :result, :user_answer)
                    '''), {
                        'problem_id': current_problem_id,
                        'username': session.get('username'),
                        'result': button_factor,
                        'user_answer': user_answer
                    })

                    # Fetch problem details for scoring
                    problem = conn.execute(sqlalchemy.text('''
                        SELECT question_number, level, format FROM problems WHERE id = :id
                    '''), {'id': current_problem_id}).fetchone()

                    if problem:
                        question_number = problem[0]
                        level = problem[1].lower()
                        format = problem[2].lower()

                        # Calculate points using shared helper
                        points_awarded = calculate_regular_points(question_number, level, format, button_factor)

                        # Update session points
                        session['last_points_awarded'] = points_awarded
                        session['points'] = session.get('points', 0) + points_awarded
                        awarded_problems.add(current_problem_id)
                        session['awarded_problems'] = list(awarded_problems)  # Convert set back to a list for JSON serialization

                        # check if room_id is set in session
                        room_id = session.get('room_id', None)
                        print(f"Room ID: {room_id}")  # Debugging line to check room_id
                        if room_id:
                            print(f"Room ID is set: {room_id}")  # Debugging line to check room_id  
                            # Update the room table with the new points
                            room_table = f"room{room_id}"
                            print(f"Room table: {room_table}")  # Debugging line to check room_table
                            conn.execute(sqlalchemy.text(f'''
                                UPDATE {room_table} SET score = score + :points WHERE username = :username
                            '''), {
                                'points': points_awarded,
                                'username': session.get('username')
                            })
                            if button_factor == 2:
                                try:
                                    conn.execute(sqlalchemy.text('''
                                        INSERT INTO room_problem_solvers (room_id, problem_id, username)
                                        VALUES (:room_id, :problem_id, :username)
                                        ON DUPLICATE KEY UPDATE username = :username
                                    '''), {
                                        'room_id': int(room_id),
                                        'problem_id': current_problem_id,
                                        'username': session.get('username')
                                    })
                                except Exception as e:
                                    print(f"Error recording room problem solver: {e}")
                            conn.commit()
                            print(f"Points awarded to room {room_id}: {points_awarded}")  # Debugging line to check points awarded
                        else:   
                            # Write the new point total to the scoreboard table
                            conn.execute(sqlalchemy.text('''
                                INSERT INTO scoreboard (username, codename, points)
                                VALUES (:username, :codename, :points)
                                ON DUPLICATE KEY UPDATE points = :points
                            '''), {
                                'username': session.get('username'),
                                'codename': session.get('username'),
                                'points': session['points']
                            })

                        # Fetch stats before points awarded to detect any newly unlocked badges
                        uname = session.get('username')
                        stats_before = get_user_stats(conn, uname)
                        badges_before, _, _ = evaluate_all_badges(stats_before)
                        earned_before_ids = {b['id'] for b in badges_before if b['earned']}

                        # Write the cumulative points to the leaderboard table
                        conn.execute(sqlalchemy.text('''
                            INSERT INTO leaderboard (username, points)
                            VALUES (:username, :points)
                            ON DUPLICATE KEY UPDATE points = points + :points
                        '''), {
                            'username': uname,
                            'points': points_awarded
                        })

                        # Update Elo user rating and problem hardness
                        practice_mode = session.get('practice_mode', 'standard')
                        try:
                            viewed_sol_or_ans = (
                                current_problem_id in viewed_solutions
                                or current_problem_id in viewed_answers
                            )
                            k_override = ASSESSMENT_K_FACTOR if practice_mode == 'assessment' else None
                            rating_res = update_rating_and_hardness(
                                conn,
                                uname,
                                current_problem_id,
                                button_factor,
                                viewed_solution_or_answer=viewed_sol_or_ans,
                                first_attempt_only=True,
                                k_override=k_override,
                            )
                            if rating_res:
                                session['last_rating_update'] = rating_res
                            if practice_mode == 'assessment':
                                outcomes = list(session.get('assessment_outcomes', []))
                                step_out = 0.0 if viewed_sol_or_ans else (outcome_from_result(button_factor) or 0.0)
                                outcomes.append(step_out)
                                session['assessment_outcomes'] = outcomes
                                if len(outcomes) >= ASSESSMENT_LENGTH:
                                    conn.execute(
                                        sqlalchemy.text(
                                            "UPDATE users SET assessment_completed = TRUE WHERE username = :u"
                                        ),
                                        {'u': uname},
                                    )
                        except Exception as re_err:
                            print(f"Error updating rating: {re_err}")

                        conn.commit()

                        # Update weekly leaderboard and check podium status (compared only against top 3)
                        try:
                            weekly_score, star_earned = weekly_manager.add_weekly_points(conn, uname, points_awarded)
                            if star_earned:
                                star_emoji = '⭐' if star_earned == 'gold' else ('🥈' if star_earned == 'silver' else '🥉')
                                session['star_notification'] = {
                                    'tier': star_earned,
                                    'emoji': star_emoji,
                                    'score': weekly_score
                                }
                        except Exception as we:
                            print(f"Error updating weekly points: {we}")

                        # Evaluate badges after points & answer logging
                        stats_after = get_user_stats(conn, uname)
                        badges_after, _, _ = evaluate_all_badges(stats_after)
                        newly_unlocked = [b for b in badges_after if b['earned'] and b['id'] not in earned_before_ids]

                        if newly_unlocked:
                            # Notify about the most prestigious or first newly earned badge
                            nb = newly_unlocked[0]
                            tier_emoji = '🥇' if nb['tier'] == 'gold' else ('🥈' if nb['tier'] == 'silver' else '🥉')
                            session['badge_notification'] = {
                                'name': nb['name'],
                                'tier': nb['tier'],
                                'desc': nb['desc'],
                                'category': nb['category'],
                                'emoji': tier_emoji
                            }
                            if session.get('practice_mode') == 'assessment':
                                earned_list = list(session.get('assessment_badges_earned', []))
                                earned_list.extend(newly_unlocked)
                                session['assessment_badges_earned'] = earned_list
            except Exception as e:
                print(f"Error updating scoreboard/leaderboard or fetching problem details: {e}")

    if advance:
        target_url = _advance_dynamic_problem()
        if target_url:
            return redirect(target_url)

    url = next_question_url()  # Redirect to the question display
    return redirect(url)

@app.route('/leaderboard')
@login_required
def leaderboard():
    """
    Display the leaderboard with tabs for Weekly and All-Time practice points.
    """
    active_tab = request.args.get('tab', 'weekly')  # default to weekly tab

    try:
        with sql_db.connect() as conn:
            # 1. Ensure weekly cycle is current
            weekly_manager.check_and_apply_weekly_reset(conn)

            # 2. Fetch Weekly Leaderboard
            weekly_db = conn.execute(sqlalchemy.text('''
                SELECT username, points
                FROM weekly_leaderboard
                ORDER BY points DESC, username ASC
            ''')).fetchall()

            # Podium information for top 3 stars
            podium = weekly_manager.get_weekly_podium(conn)
            podium_stars = {}
            for p in podium:
                if p['username'] and p['score'] > 0:
                    if p['rank_pos'] == 1:
                        podium_stars[p['username']] = ('gold', '⭐ Gold Star (1st)')
                    elif p['rank_pos'] == 2:
                        podium_stars[p['username']] = ('silver', '🥈 Silver Star (2nd)')
                    elif p['rank_pos'] == 3:
                        podium_stars[p['username']] = ('bronze', '🥉 Bronze Star (3rd)')

            weekly_results = []
            for idx, row in enumerate(weekly_db):
                uname = row[0]
                pts = float(row[1]) if row[1] is not None else 0.0
                star_info = podium_stars.get(uname)
                weekly_results.append({
                    'rank': idx + 1,
                    'username': uname,
                    'points': pts,
                    'star_tier': star_info[0] if star_info else None,
                    'star_label': star_info[1] if star_info else None
                })

            # Next reset time formatted in Eastern Time
            next_reset = weekly_manager.get_next_cycle_reset()
            next_reset_str = next_reset.strftime("%A, %b %d at %I:%M %p %Z")

            # 3. Fetch All-Time Leaderboard
            all_time_db = conn.execute(sqlalchemy.text('''
                SELECT username, points
                FROM leaderboard
                ORDER BY points DESC, username ASC
            ''')).fetchall()

            all_time_results = []
            for row in all_time_db:
                uname = row[0]
                pts = float(row[1]) if row[1] is not None else 0.0
                user_stats = get_user_stats(conn, uname)
                _, count, tier = evaluate_all_badges(user_stats)
                all_time_results.append({
                    'username': uname,
                    'points': pts,
                    'badge_count': count,
                    'tier': tier
                })
    except Exception as e:
        print(f"Error fetching leaderboard: {e}")
        return render_template_string('''
            <!doctype html>
            <title>Error</title>
            <h1>An error occurred while fetching the leaderboard.</h1>
            <p>{{ error_message }}</p>
            <button onclick="window.location.href='/landing'">Exit</button>
        ''', error_message=str(e))

    return render_template_string('''
        <!doctype html>
        <title>Leaderboard</title>
        <link rel="stylesheet" href="{{ url_for('static', filename='arena_setup.css') }}">
        <style>
            body {
                background-color: #dce6f1;
                background-image: linear-gradient(rgba(235, 240, 247, 0.85), rgba(226, 234, 244, 0.90)), url("{{ url_for('static', filename='colosseum_bg.jpg') }}");
                background-size: cover;
                background-position: center;
                background-attachment: fixed;
                font-family: Arial, sans-serif;
                margin: 0;
                text-align: center;
            }
            .leaderboard-card {
                background: rgba(255, 255, 255, 0.93);
                backdrop-filter: blur(5px);
                border-radius: 14px;
                padding: 24px 28px;
                box-shadow: 0 10px 30px rgba(0, 0, 0, 0.18);
                max-width: 920px;
                margin: 28px auto 40px;
            }
            .leaderboard-card table {
                width: 100% !important;
                background: #ffffff;
            }
            .user-link {
                text-decoration: none;
                font-weight: bold;
                transition: opacity 0.2s;
            }
            .user-link:hover {
                text-decoration: underline;
                opacity: 0.85;
            }
            .tier-bronze {
                color: #b85d19 !important;
            }
            .tier-silver {
                color: #5c6b73 !important;
            }
            .tier-gold {
                color: #c98a00 !important;
            }
            .tier-none {
                color: #333333 !important;
            }
            .badge-count-tag {
                font-size: 13px;
                font-weight: normal;
                margin-left: 6px;
                color: #444;
            }
            .tab-btn {
                padding: 10px 24px;
                font-size: 16px;
                font-weight: bold;
                border: 2px solid #8e44ad;
                cursor: pointer;
                border-radius: 6px;
                margin: 0 5px;
                transition: all 0.2s ease;
            }
            .tab-btn.active {
                background-color: #8e44ad;
                color: white;
            }
            .tab-btn.inactive {
                background-color: white;
                color: #8e44ad;
            }
            .tab-btn.inactive:hover {
                background-color: #f4ecf7;
            }
            .star-badge-gold {
                background: linear-gradient(135deg, #ffd700, #ffb300);
                color: #5a3800;
                padding: 3px 8px;
                border-radius: 12px;
                font-size: 12px;
                font-weight: bold;
                display: inline-block;
                margin-left: 8px;
                box-shadow: 0 1px 3px rgba(0,0,0,0.2);
            }
            .star-badge-silver {
                background: linear-gradient(135deg, #e0e0e0, #b0bec5);
                color: #263238;
                padding: 3px 8px;
                border-radius: 12px;
                font-size: 12px;
                font-weight: bold;
                display: inline-block;
                margin-left: 8px;
                box-shadow: 0 1px 3px rgba(0,0,0,0.2);
            }
            .star-badge-bronze {
                background: linear-gradient(135deg, #ffcc80, #d7ccc8);
                color: #4e342e;
                padding: 3px 8px;
                border-radius: 12px;
                font-size: 12px;
                font-weight: bold;
                display: inline-block;
                margin-left: 8px;
                box-shadow: 0 1px 3px rgba(0,0,0,0.2);
            }
            .countdown-banner {
                background-color: #fff9e6;
                border: 1px solid #ffe082;
                color: #6d4c41;
                padding: 8px 16px;
                border-radius: 6px;
                display: inline-block;
                margin: 10px auto;
                font-size: 14px;
            }
        </style>
        {% from '_nav_icons.html' import home_icon, user_menu %}
        <div class="banner" style="display: flex; width: 100%; height: 50px; background-color: #333; color: white; align-items: center;">
            <div class="banner-section" style="flex: 1; text-align: center; cursor: pointer;" onclick="window.location.href='/main_landing'" title="Back to Home" aria-label="Back to Home">{{ home_icon() }}</div>
            {{ user_menu(session.get('username', '')) }}
        </div>
        <div class="leaderboard-card">
        <h1>🏛️ Colosseum Leaderboard</h1>
        <div style="margin: 15px 0;">
            <button class="tab-btn {{ 'active' if active_tab == 'weekly' else 'inactive' }}" onclick="switchTab('weekly')">📅 Weekly Leaderboard</button>
            <button class="tab-btn {{ 'active' if active_tab == 'all_time' else 'inactive' }}" onclick="switchTab('all_time')">🏆 All-Time Leaderboard</button>
            <button onclick="window.location.href='/contributor_leaderboard'" style="background-color: #6C6F20; color: white; padding: 10px 18px; border: none; border-radius: 6px; font-size: 15px; cursor: pointer; margin-left: 10px;">Contributor Leaderboard</button>
        </div>

        <!-- Weekly Leaderboard Tab -->
        <div id="tab-weekly" style="display: {{ 'block' if active_tab == 'weekly' else 'none' }};">
            <div class="countdown-banner">
                ⏳ <strong>Weekly Cycle:</strong> Resets every <strong>Tuesday at 5:00 PM Eastern</strong>.<br>
                Next reset: <strong>{{ next_reset_str }}</strong>
            </div>
            <p style="font-size: 14px; color: #555;">Live top 3 earn ⭐ Gold, 🥈 Silver, and 🥉 Bronze Star status!</p>
            <table border="1" style="border-collapse: collapse; width: 60%; margin: auto;">
                <thead>
                    <tr style="background-color: #eae1d0;">
                        <th style="width: 10%;">Rank</th>
                        <th style="width: 60%;">Username</th>
                        <th style="width: 30%;">Weekly Points</th>
                    </tr>
                </thead>
                <tbody>
                    {% if weekly_results %}
                        {% for row in weekly_results %}
                        <tr>
                            <td>{{ row.rank }}</td>
                            <td style="text-align: left; padding-left: 20px;">
                                <a href="/profile/{{ row.username }}" class="user-link tier-none">
                                    {{ row.username }}
                                </a>
                                {% if row.star_tier == 'gold' %}
                                    <span class="star-badge-gold">⭐ Gold Star (1st)</span>
                                {% elif row.star_tier == 'silver' %}
                                    <span class="star-badge-silver">🥈 Silver Star (2nd)</span>
                                {% elif row.star_tier == 'bronze' %}
                                    <span class="star-badge-bronze">🥉 Bronze Star (3rd)</span>
                                {% endif %}
                            </td>
                            <td><strong>{{ row.points }}</strong></td>
                        </tr>
                        {% endfor %}
                    {% else %}
                        <tr>
                            <td colspan="3" style="padding: 20px; color: #777;">No points earned yet in this week's cycle. Be the first to solve a problem and take 1st place!</td>
                        </tr>
                    {% endif %}
                </tbody>
            </table>
        </div>

        <!-- All-Time Leaderboard Tab -->
        <div id="tab-all-time" style="display: {{ 'block' if active_tab == 'all_time' else 'none' }};">
            <p>Cumulative points across all practice sessions.</p>
            <p style="font-size: 14px; color: #555;">💡 Click on any username to view their profile and earned badges!</p>
            <table border="1" style="border-collapse: collapse; width: 60%; margin: auto;">
                <thead>
                    <tr style="background-color: #eae1d0;">
                        <th style="width: 65%;">Username</th>
                        <th style="width: 35%;">Cumulative Points</th>
                    </tr>
                </thead>
                <tbody>
                    {% for row in all_time_results %}
                    <tr>
                        <td style="text-align: left; padding-left: 20px;">
                            <a href="/profile/{{ row.username }}" class="user-link tier-{{ row.tier if row.tier else 'none' }}">
                                {% if row.tier == 'bronze' %}🥉
                                {% elif row.tier == 'silver' %}🥈
                                {% elif row.tier == 'gold' %}🥇
                                {% else %}👤{% endif %}
                                {{ row.username }}
                            </a>
                            <span class="badge-count-tag">({{ row.badge_count }} badge{{ 's' if row.badge_count != 1 else '' }})</span>
                        </td>
                        <td>{{ row.points }}</td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
        </div>

        <br>
        <script>
            function switchTab(tabName) {
                const url = new URL(window.location.href);
                url.searchParams.set('tab', tabName);
                window.history.replaceState({}, '', url);

                document.getElementById('tab-weekly').style.display = tabName === 'weekly' ? 'block' : 'none';
                document.getElementById('tab-all-time').style.display = tabName === 'all_time' ? 'block' : 'none';

                const buttons = document.querySelectorAll('.tab-btn');
                buttons[0].className = 'tab-btn ' + (tabName === 'weekly' ? 'active' : 'inactive');
                buttons[1].className = 'tab-btn ' + (tabName === 'all_time' ? 'active' : 'inactive');
            }
        </script>
        </div>
    ''',
    active_tab=active_tab,
    weekly_results=weekly_results,
    next_reset_str=next_reset_str,
    all_time_results=all_time_results)


@app.route('/profile')
@app.route('/profile/<username>')
@login_required
def view_profile(username=None):
    """Display user profile page with cumulative points and full badge achievements across categories."""
    if not username:
        username = session.get('username')

    viewer = session.get('username')
    can_view_practice_log = (username == viewer) or is_coach_or_admin(sql_db, viewer)

    try:
        with sql_db.connect() as conn:
            user_stats = get_user_stats(conn, username)
            points = user_stats.get('practice_points', 0.0)
            contrib_points = user_stats.get('contribution_points', 0)
            badges, earned_count, highest_tier = evaluate_all_badges(user_stats)
            practice_test_results = (
                _fetch_practice_test_results(conn, username, limit=15)
                if can_view_practice_log
                else []
            )
    except Exception as e:
        print(f"Error fetching profile points for {username}: {e}")
        points = 0.0
        contrib_points = 0
        user_stats = {}
        badges = []
        earned_count = 0
        highest_tier = None
        practice_test_results = []

    return render_template(
        'profile.html',
        user=username,
        points=points,
        contrib_points=contrib_points,
        user_stats=user_stats,
        badges=badges,
        earned_count=earned_count,
        total_count=len(badges),
        highest_tier=highest_tier,
        practice_test_results=practice_test_results,
        can_view_practice_log=can_view_practice_log,
    )


@app.route('/math_tree')
@app.route('/math_tree/<username>')
@login_required
def view_math_tree(username=None):
    """Display interactive polygon Math Tree for exploring topic strengths & weaknesses."""
    if not username:
        username = session.get('username')
    try:
        with sql_db.connect() as conn:
            user_row = conn.execute(
                sqlalchemy.text("SELECT username FROM users WHERE username = :u"),
                {"u": username},
            ).fetchone()
            if not user_row:
                return render_template_string(
                    '''
                    <!doctype html>
                    <html>
                    <head><title>User Not Found — Math Arena</title></head>
                    <body style="background:#0f172a;color:#e2e8f0;font-family:Arial,sans-serif;display:flex;align-items:center;justify-content:center;min-height:100vh;margin:0;">
                        <div style="background:#1e293b;border:1px solid #334155;border-radius:12px;padding:28px;max-width:480px;text-align:center;">
                            <h2 style="margin-top:0;color:#f87171;">User Not Found</h2>
                            <p style="line-height:1.5;color:#cbd5e1;">No user named <strong>{{ target }}</strong> exists.</p>
                            <a href="{{ url_for('view_math_tree') }}" style="display:inline-block;margin-top:12px;background:#2563eb;color:#fff;padding:10px 18px;border-radius:8px;text-decoration:none;font-weight:bold;">&larr; Back to My Math Tree</a>
                        </div>
                    </body>
                    </html>
                    ''',
                    target=username,
                ), 404
            username = user_row[0]
            tree_data = build_math_tree_data(conn, username)
    except Exception as e:
        print(f"Error building Math Tree for {username}: {e}")
        tree_data = {"username": username, "total_attempts": 0, "volume_cap": 30, "topics": []}
    is_own_profile = (username == session.get('username'))
    return render_template(
        'math_tree.html',
        target_user=username,
        is_own_profile=is_own_profile,
        tree_data=tree_data,
    )


@app.route('/api/math_tree')
@app.route('/api/math_tree/<username>')
@login_required
def api_math_tree(username=None):
    """Return Math Tree JSON data for a user."""
    if not username:
        username = session.get('username')
    with sql_db.connect() as conn:
        user_row = conn.execute(
            sqlalchemy.text("SELECT username FROM users WHERE username = :u"),
            {"u": username},
        ).fetchone()
        if not user_row:
            return jsonify({"error": f"User '{username}' not found."}), 404
        tree_data = build_math_tree_data(conn, user_row[0])
    return jsonify(tree_data)


@app.route('/math_tree/fundamentals')
@login_required
def view_foundational_math():
    """Display the pruned Foundational Mathcounts Material outline or frequency-sorted list."""
    view_mode = request.args.get('view', 'frequency').strip().lower()
    if view_mode not in ('outline', 'frequency'):
        view_mode = 'frequency'

    prevalence = None
    topics = None
    if view_mode == 'frequency':
        with sql_db.connect() as conn:
            prevalence = get_chapter_sprint_topic_prevalence(
                conn,
                min_year=2010,
                max_question_number=20,
                username=session.get('username'),
            )
    else:
        topics = build_foundational_tree()

    return render_template(
        'foundational_math.html',
        view_mode=view_mode,
        topics=topics,
        prevalence=prevalence,
        username=session.get('username'),
    )


@app.route('/math_tree/videos')
@login_required
def view_iroquois_videos():
    """Display the catalog of Iroquois MathCounts YouTube videos."""
    videos_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'iroquois_videos.json')
    with open(videos_path, 'r', encoding='utf-8') as f:
        catalog = json.load(f)
    total_videos = sum(len(cat.get('videos', [])) for cat in catalog.get('categories', []))
    return render_template(
        'iroquois_videos.html',
        catalog=catalog,
        total_videos=total_videos,
        username=session.get('username'),
    )


@app.route('/api/math_tree/lesson/<topic_id>')
@login_required
def api_topic_lesson(topic_id):
    """Return rendered HTML lesson JSON for a Math Tree topic."""
    lesson = load_topic_lesson(topic_id)
    if not lesson:
        return jsonify({'error': 'Lesson not found'}), 404
    return jsonify(lesson)


@app.route('/api/math_tree/lesson/<topic_id>/rating', methods=['POST'])
@login_required
def api_rate_topic_lesson(topic_id):
    """Save the logged-in user's 1-5 star understanding rating for a topic lesson."""
    if not has_topic_lesson(topic_id):
        return jsonify({'error': 'Lesson not found'}), 404
    data = request.get_json(silent=True) or {}
    raw_rating = data.get('rating')
    try:
        rating = int(raw_rating)
    except (TypeError, ValueError):
        return jsonify({'error': 'Rating must be an integer between 1 and 5.'}), 400
    if not (1 <= rating <= 5):
        return jsonify({'error': 'Rating must be an integer between 1 and 5.'}), 400
    username = session.get('username')
    with sql_db.begin() as conn:
        saved = set_user_lesson_rating(conn, username, topic_id, rating)
    return jsonify({'ok': True, 'topic_id': topic_id, 'rating': saved})


@app.route('/math_tree/lesson/<topic_id>')
@login_required
def view_topic_lesson(topic_id):
    """Redirect directly into the unified Math Tree + Lesson view at `topic_id`."""
    lesson = load_topic_lesson(topic_id)
    if not lesson:
        abort(404)
    return redirect(url_for('view_math_tree', topic=topic_id))


@app.route('/math_tree/practice/<topic_id>')
@login_required
def launch_topic_practice(topic_id):
    """Launch practice filtered to a Math Tree topic or subtopic (all or customized hardness)."""
    username = session.get('username')
    mode = request.args.get('mode', 'all').strip().lower()
    check_only = request.args.get('check') == '1'

    if mode == 'custom':
        try:
            slider_val = float(request.args.get('slider', 50.0))
        except (TypeError, ValueError):
            slider_val = 50.0
        slider_val = max(0.0, min(100.0, slider_val))

        with sql_db.connect() as conn:
            res = fetch_problems_for_topic_customized(
                conn, topic_id, username=username, slider_val=slider_val, limit=50,
                exclude_mathcounts=is_public_user(sql_db),
            )
        if not res["topic_name"]:
            if check_only:
                return jsonify({"ok": False, "message": "Unknown topic."}), 404
            abort(404)
        if check_only:
            return jsonify({
                "ok": bool(res["problem_ids"]),
                "too_hard": res["too_hard"],
                "message": res["message"],
                "target_hardness": res["target_hardness"],
                "effective_rating": res["effective_rating"],
                "max_available_hardness": res["max_available_hardness"],
            })
        if not res["problem_ids"]:
            msg = res["message"] or f"No problems found for topic: {res['topic_name']}."
            return render_template_string(
                '''
                <!doctype html>
                <html>
                <head><title>Topic Practice — Math Arena</title></head>
                <body style="background:#0f172a;color:#e2e8f0;font-family:Arial,sans-serif;display:flex;align-items:center;justify-content:center;min-height:100vh;margin:0;">
                    <div style="background:#1e293b;border:1px solid #334155;border-radius:12px;padding:28px;max-width:480px;text-align:center;">
                        <h2 style="margin-top:0;color:#fbbf24;">Difficulty Too High</h2>
                        <p style="line-height:1.5;color:#cbd5e1;">{{ msg }}</p>
                        <a href="{{ url_for('view_math_tree') }}" style="display:inline-block;margin-top:12px;background:#2563eb;color:#fff;padding:10px 18px;border-radius:8px;text-decoration:none;font-weight:bold;">&larr; Back to Math Tree</a>
                    </div>
                </body>
                </html>
                ''',
                msg=msg,
            )
        problem_ids = res["problem_ids"]
    else:
        with sql_db.connect() as conn:
            topic_name, problem_ids = fetch_problems_for_topic(
                conn, topic_id, username=username, limit=50,
                exclude_mathcounts=is_public_user(sql_db),
            )
        if not topic_name:
            if check_only:
                return jsonify({"ok": False, "message": "Unknown topic."}), 404
            abort(404)
        if check_only:
            return jsonify({
                "ok": bool(problem_ids),
                "too_hard": False,
                "message": None if problem_ids else f"No problems found for topic: {topic_name}.",
            })
        if not problem_ids:
            return f"No problems found for topic: {topic_name}.", 404

    session.pop('room_id', None)
    session['practice_mode'] = 'standard'
    session['assessment_outcomes'] = []
    session['problem_ids'] = problem_ids
    session['problem_index'] = 0
    session['show_answer'] = False
    session['display_tags'] = False
    session['points'] = 0
    session['awarded_problems'] = []
    session['viewed_hints'] = []
    session['viewed_solutions'] = []
    session['viewed_answers'] = []
    session['active_hint_id'] = None
    session['active_solution_id'] = None
    return redirect(url_for('display_problem'))

@app.route('/contributor_leaderboard')
@login_required
def contributor_leaderboard():
    """
    Display the contributor leaderboard with usernames, contribution point totals,
    hints added, solutions added, average contribution rating, and (for coaches/admins)
    clickable unreviewed/reviewed counts.
    """
    can_review = is_coach_or_admin(sql_db)
    review_msg = request.args.get('review_msg', '')
    try:
        with sql_db.connect() as conn:
            ensure_contribution_tables(conn)
            conn.commit()
            # Fetch contributor leaderboard data sorted by points (descending) and username (alphabetically)
            results = conn.execute(sqlalchemy.text('''
                SELECT
                    cp.username,
                    cp.points,
                    COALESCE(pc_stats.hints_added, 0) AS hints_added,
                    COALESCE(pc_stats.solutions_added, 0) AS solutions_added,
                    pc_stats.avg_rating,
                    COALESCE(pc_stats.rating_count, 0) AS rating_count,
                    COALESCE(pc_stats.unreviewed_count, 0) AS unreviewed_count,
                    COALESCE(pc_stats.reviewed_count, 0) AS reviewed_count
                FROM contribution_points cp
                LEFT JOIN (
                    SELECT
                        pc.username,
                        COUNT(DISTINCT CASE WHEN pc.contribution_type = 'hint' THEN pc.id END) AS hints_added,
                        COUNT(DISTINCT CASE WHEN pc.contribution_type = 'solution' THEN pc.id END) AS solutions_added,
                        AVG(cr.rating) AS avg_rating,
                        COUNT(cr.id) AS rating_count,
                        COUNT(DISTINCT CASE WHEN COALESCE(pc.coach_reviewed, 0) = 0 THEN pc.id END) AS unreviewed_count,
                        COUNT(DISTINCT CASE WHEN COALESCE(pc.coach_reviewed, 0) = 1 THEN pc.id END) AS reviewed_count
                    FROM problem_contributions pc
                    LEFT JOIN contribution_ratings cr ON cr.contribution_id = pc.id
                    GROUP BY pc.username
                ) pc_stats ON pc_stats.username = cp.username
                ORDER BY cp.points DESC, cp.username ASC
            ''')).fetchall()
    except Exception as e:
        # Log the error details for debugging
        print(f"Error fetching contributor leaderboard: {e}")
        return render_template_string('''
            <!doctype html>
            <title>Error</title>
            <h1>An error occurred while fetching the contributor leaderboard.</h1>
            <p>{{ error_message }}</p>
            <button onclick="window.location.href='/landing'">Exit</button>
        ''', error_message=str(e))

    return render_template_string('''
        <!doctype html>
        <title>Contributor Leaderboard</title>
        <link rel="stylesheet" href="{{ url_for('static', filename='arena_setup.css') }}">
        <style>
            body {
                background-color: #dce6f1;
                background-image: linear-gradient(rgba(235, 240, 247, 0.85), rgba(226, 234, 244, 0.90)), url("{{ url_for('static', filename='colosseum_bg.jpg') }}");
                background-size: cover;
                background-position: center;
                background-attachment: fixed;
                font-family: Arial, sans-serif;
                margin: 0;
            }
            .leaderboard-card {
                background: rgba(255, 255, 255, 0.93);
                backdrop-filter: blur(5px);
                border-radius: 14px;
                padding: 24px 28px;
                box-shadow: 0 10px 30px rgba(0, 0, 0, 0.18);
                max-width: 960px;
                margin: 28px auto 40px;
            }
            .leaderboard-card table {
                width: 100% !important;
                background: #ffffff;
            }
            th, td {
                padding: 8px 12px;
                text-align: center;
            }
        </style>
        {% from '_nav_icons.html' import home_icon, user_menu %}
        <div class="banner" style="display: flex; width: 100%; height: 50px; background-color: #333; color: white; align-items: center;">
            <div class="banner-section" style="flex: 1; text-align: center; cursor: pointer;" onclick="window.location.href='/main_landing'" title="Back to Home" aria-label="Back to Home">{{ home_icon() }}</div>
            {{ user_menu(session.get('username', '')) }}
        </div>
        <div class="leaderboard-card">
        <div style="text-align: center;">
        <h1>🏛️ Colosseum Builders Leaderboard</h1>
            {% if review_msg %}
            <p style="background: #d4edda; color: #155724; padding: 8px 14px; border-radius: 6px; display: inline-block; margin-bottom: 12px;">{{ review_msg }}</p><br>
            {% endif %}
            <button style="background-color: #8e44ad !important; color: white !important; padding: 15px 30px !important; font-size: 18px !important; border: none !important; border-radius: 5px !important; cursor: pointer !important; text-decoration: none !important; display: inline-block !important;" onclick="window.location.href='/leaderboard'">View Leaderboard</button>
        </div>
        <p>Points are awarded as follows:</p>
        <ul>
            <li><strong>25% of problem points</strong> for contributed Hints &amp; Solutions</li>
            <li><strong>5 points</strong> for accepted Tag recommendations</li>
            <li><strong>10 points</strong> for accepted Video link recommendations</li>
            <li><strong>Up to 100 points</strong> for accepted website improvement recommendations</li>
        </ul>
        <table border="1" style="border-collapse: collapse; width: 75%; margin: auto;">
            <thead>
                <tr>
                    <th>Username</th>
                    <th>Contribution Points</th>
                    <th>Hints Added</th>
                    <th>Solutions Added</th>
                    <th>Avg Hint/Soln Rating</th>
                    {% if can_review %}
                    <th>Unreviewed</th>
                    <th>Reviewed</th>
                    {% endif %}
                </tr>
            </thead>
            <tbody>
                {% for row in results %}
                <tr>
                    <td><a href="/profile/{{ row[0] }}" style="color: #6a1b9a; text-decoration: none; font-weight: bold;">👤 {{ row[0] }}</a></td>
                    <td>{{ row[1] }}</td>
                    <td>{{ row[2] }}</td>
                    <td>{{ row[3] }}</td>
                    <td>
                        {% if row[5] > 0 and row[4] is not none %}
                            {{ '%.1f'|format(row[4]) }}/5 ({{ row[5] }})
                        {% else %}
                            &mdash;
                        {% endif %}
                    </td>
                    {% if can_review %}
                    <td>
                        {% if row[6] > 0 %}
                            <a href="{{ url_for('contrib.review_contributions', target_username=row[0]) }}" style="color: #c0392b; font-weight: bold; text-decoration: underline;">{{ row[6] }}</a>
                        {% else %}
                            0
                        {% endif %}
                    </td>
                    <td>{{ row[7] }}</td>
                    {% endif %}
                </tr>
                {% endfor %}
            </tbody>
        </table>
        </div>
        <br>
    ''', results=results, can_review=can_review, review_msg=review_msg)

if __name__ == '__main__':
    app.run(debug=True)
