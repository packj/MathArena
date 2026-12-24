from flask import Blueprint, render_template_string, render_template, request, redirect, url_for, session
import sqlalchemy
from utils import (
    login_required, award_contribution_points, fetch_problems_by_filter, ensure_contribution_tables,
    ensure_user_type_schema, get_max_public_accounts, set_max_public_accounts, count_public_accounts,
    VALID_USER_TYPES,
)
admin_bp = Blueprint('admin', __name__)
from db_aws import sql_db

@admin_bp.route('/show_live_scores', methods=['GET'])
@login_required
def show_live_scores():
    """Display the live scores."""
    #if session.get('username') != 'admin':
    #    return redirect(url_for('login'))

    room_scores = []
    try:
        with sql_db.connect() as conn:
            # look in the rooms table to find the ids of all rooms that are busy (room_state == 'busy')
            busy_rooms = conn.execute(sqlalchemy.text('''
                SELECT id FROM rooms WHERE room_state = 'busy'
            ''')).fetchall()
            busy_room_ids = [row[0] for row in busy_rooms]

            # build the table names for the busy rooms
            room_tables = [f'room{room_id}' for room_id in busy_room_ids]

            # build color list for the busy rooms
            from arena import id_to_color_and_name
       
            room_scores = []
            for table in room_tables:
                # get the scores for all users in the room
                scores = conn.execute(sqlalchemy.text(f'''
                    SELECT username, score FROM {table}
                ''')).fetchall()
                # pass the scores to the template
                scores = [{'username': row[0], 'score': row[1]} for row in scores]
                # sort scores by score in descending order
                scores.sort(key=lambda x: x['score'], reverse=True)
                # store the scores for this table along with the table name
                rm_id = table.replace('room', '')
                room_color, rm_name = id_to_color_and_name(rm_id)
                room_scores.append({
                    'table_name': table,
                    'heading': rm_name + ' Room',
                    'color': room_color,
                    'scores': scores
                })

    except Exception as e:
        print(f"Error fetching scores: {e}")
        return "An error occurred while fetching scores."


    return render_template('show_live_scores.html', room_scores=room_scores)



def convert_image(image_path):
    """
    Placeholder function to convert images.
    """
    import numpy as np
    from PIL import Image
    import io
    import boto3 # Import boto3 for AWS S3 interaction

    # AWS S3 bucket details
    aws_bucket_name = "math-arena-bucket" # Your S3 bucket name

    # Initialize S3 client
    s3_client = boto3.client('s3')

    A_name = image_path.replace('Answers/', '')
    object_key = f"Answers/{A_name}"

    try:
        # Read the image from S3
        response = s3_client.get_object(Bucket=aws_bucket_name, Key=object_key)
        img_data = response['Body'].read()

        # Open the image using PIL
        image = Image.open(io.BytesIO(img_data))

        # Convert the image to a NumPy array
        img_array = np.array(image)

        # Check to see if the first pixel is more red or more blue
        img1 = img_array[1, 1, :].reshape(1, 1, 3)
        if img1[0][0][0] > img1[0][0][2]:
            # if the first pixel is more red, swap the red and blue channels
            img_array = img_array[:, :, [2, 1, 0]]
            #convert the numpy array back to a PIL image
            image2 = Image.fromarray(img_array)
            # convert PIL image image2 to a byte array
            img_byte_arr = io.BytesIO()
            image2.save(img_byte_arr, format='PNG')
            img_byte_arr = img_byte_arr.getvalue()

            # Upload the modified image back to S3
            s3_client.put_object(Bucket=aws_bucket_name, Key=object_key, Body=img_byte_arr, ContentType='image/png')
            print("Image uploaded successfully to S3.")
    except Exception as e:
        print(f"Error processing image with S3: {e}")
        raise # Re-raise the exception to indicate failure



@admin_bp.route('/convert_images')
@login_required
def convert_images():
    """Admin page to convert images."""
    if session.get('username') != 'admin':
        return redirect(url_for('login'))
    # Get the list of problems from the database
    try:
        with sql_db.connect() as conn:
            print("Fetching problems...")
            problems = conn.execute(sqlalchemy.text('''
                SELECT id, answer_ref FROM problems
            ''')).fetchall()
            problems = [{'id': row[0], 'answer_ref': row[1]} for row in problems]
            print(len(problems))
            for problem in problems[:850]:
                # Fetch the answer image from the database
                print(problem)
                answer_ref = problem['answer_ref']
                if answer_ref:
                    # Assuming you have a function to convert the image
                    convert_image(answer_ref)  # Placeholder for actual conversion logic
                        
    except Exception as e:
        print(f"Error fetching problems: {e}")
        return "An error occurred while fetching problems."

    return render_template_string('''
        <!doctype html>
        <title>Convert Images</title>
        <h1>Convert Images</h1>
        <p>This page will be used to convert images.</p>
        <button onclick="window.location.href='/admin/admin_landing'">Back to Admin Landing</button>
    ''')

@admin_bp.route('/review_tag_recommendations', methods=['GET', 'POST'])
@login_required
def review_tag_recommendations():
    if session.get('username') != 'admin':  # Restrict access to admin
        return redirect(url_for('login'))

    try:
        with sql_db.connect() as conn:
            if request.method == 'POST':
                action = request.form.get('action')
                selected_ids = request.form.getlist('recommendation_id')

                if action in ['approve', 'reject'] and selected_ids:
                    for recommendation_id in selected_ids:
                        recommendation = conn.execute(sqlalchemy.text('''
                            SELECT problem_id, tags, username FROM tag_recommendations WHERE id = :id
                        '''), {'id': recommendation_id}).fetchone()

                        if recommendation and action == 'approve':
                            problem_id, new_tags, username = recommendation
                            # Fetch existing tags
                            existing_tags = conn.execute(sqlalchemy.text('''
                                SELECT tags FROM problems WHERE id = :problem_id
                            '''), {'problem_id': problem_id}).fetchone()[0]

                            # Merge tags
                            updated_tags = set()
                            if existing_tags and existing_tags != '[]':
                                updated_tags.update(existing_tags.strip('[]').replace('`', '').split(','))
                            updated_tags.update(new_tags.strip('[]').replace('`', '').split(','))
                            updated_tags = [f"`{tag.strip()}`" for tag in updated_tags if tag.strip()]
                            conn.execute(sqlalchemy.text('''
                                UPDATE problems SET tags = :tags WHERE id = :problem_id
                            '''), {'tags': f"[{','.join(updated_tags)}]", 'problem_id': problem_id})

                            # Award points to the contributor
                            award_contribution_points(sql_db, username, 5)  # Pass sql_db explicitly

                        # Delete the recommendation
                        conn.execute(sqlalchemy.text('''
                            DELETE FROM tag_recommendations WHERE id = :id
                        '''), {'id': recommendation_id})
                    conn.commit()

            # Fetch all tag recommendations
            recommendations = conn.execute(sqlalchemy.text('''
                SELECT tr.id, tr.problem_id, tr.username, tr.tags, p.tags AS existing_tags, p.question_ref
                FROM tag_recommendations tr
                LEFT JOIN problems p ON tr.problem_id = p.id
            ''')).fetchall()
    except Exception as e:
        print(f"Error reviewing tag recommendations: {e}")
        return "An error occurred while reviewing tag recommendations."

    return render_template_string('''
        <!doctype html>
        <title>Review Tag Recommendations</title>
        <h1>Review Tag Recommendations</h1>
        <form method="post">
            <button type="button" onclick="selectAll()">Select All</button>
            <button type="submit" name="action" value="approve">Approve Selected</button>
            <button type="submit" name="action" value="reject">Reject Selected</button>
            <table border="1" style="border-collapse: collapse; width: 100%;">
                <thead>
                    <tr>
                        <th>Select</th>
                        <th style="width: 45%;">Problem Image</th>
                        <th>Problem ID</th>
                        <th>Username</th>
                        <th>Existing Tags</th>
                        <th>Recommended Tags</th>
                    </tr>
                </thead>
                <tbody>
                    {% for rec in recommendations %}
                    <tr>
                        <td><input type="checkbox" name="recommendation_id" value="{{ rec[0] }}"></td>
                        <td>
                            <div style="width: 100%; aspect-ratio: 16/9; overflow: hidden; display: flex; justify-content: center; align-items: center;">
                                <img src="{{ url_for('serve_image', image_type='Questions', image_name=rec[5].replace('Questions/', '')) }}" 
                                     alt="Problem Image" 
                                     style="width: 100%; height: auto;">
                            </div>
                        </td>
                        <td>{{ rec[1] }}</td>
                        <td>{{ rec[2] }}</td>
                        <td>{{ rec[4] }}</td>
                        <td>{{ rec[3] }}</td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
        </form>
        <script>
            function selectAll() {
                document.querySelectorAll('input[type="checkbox"]').forEach(cb => cb.checked = true);
            }
        </script>
        <br>
        <button onclick="window.location.href='/landing'">Back to Admin Landing</button>
    ''', recommendations=recommendations)

@admin_bp.route('/review_classification_recommendations', methods=['GET', 'POST'])
@login_required
def review_classification_recommendations():
    if session.get('username') != 'admin':  # Restrict access to admin
        return redirect(url_for('login'))

    try:
        with sql_db.connect() as conn:
            if request.method == 'POST':
                action = request.form.get('action')
                selected_ids = request.form.getlist('recommendation_id')

                if action in ['approve', 'reject'] and selected_ids:
                    for recommendation_id in selected_ids:
                        recommendation = conn.execute(sqlalchemy.text('''
                            SELECT problem_id, classification, username FROM recommendations WHERE id = :id
                        '''), {'id': recommendation_id}).fetchone()

                        if recommendation and action == 'approve':
                            problem_id, new_classification, username = recommendation
                            conn.execute(sqlalchemy.text('''
                                UPDATE problems SET classification = :classification WHERE id = :problem_id
                            '''), {'classification': new_classification, 'problem_id': problem_id})

                            # Award points to the contributor
                            award_contribution_points(sql_db, username, 3)  # Pass sql_db explicitly

                        # Delete the recommendation
                        conn.execute(sqlalchemy.text('''
                            DELETE FROM recommendations WHERE id = :id
                        '''), {'id': recommendation_id})
                    conn.commit()

            # Fetch all classification recommendations
            recommendations = conn.execute(sqlalchemy.text('''
                SELECT r.id, r.problem_id, r.username, r.classification, p.classification AS existing_classification, p.question_ref
                FROM recommendations r
                LEFT JOIN problems p ON r.problem_id = p.id
            ''')).fetchall()
    except Exception as e:
        print(f"Error reviewing classification recommendations: {e}")
        return "An error occurred while reviewing classification recommendations."

    return render_template_string('''
        <!doctype html>
        <title>Review Classification Recommendations</title>
        <h1>Review Classification Recommendations</h1>
        <form method="post">
            <button type="button" onclick="selectAll()">Select All</button>
            <button type="submit" name="action" value="approve">Approve Selected</button>
            <button type="submit" name="action" value="reject">Reject Selected</button>
            <table border="1" style="border-collapse: collapse; width: 100%;">
                <thead>
                    <tr>
                        <th>Select</th>
                        <th style="width: 45%;">Problem Image</th>
                        <th>Problem ID</th>
                        <th>Username</th>
                        <th>Existing Classification</th>
                        <th>Recommended Classification</th>
                    </tr>
                </thead>
                <tbody>
                    {% for rec in recommendations %}
                    <tr>
                        <td><input type="checkbox" name="recommendation_id" value="{{ rec[0] }}"></td>
                        <td>
                            <div style="width: 100%; aspect-ratio: 16/9; overflow: hidden; display: flex; justify-content: center; align-items: center;">
                                <img src="{{ url_for('serve_image', image_type='Questions', image_name=rec[5].replace('Questions/', '')) }}" 
                                     alt="Problem Image" 
                                     style="width: 100%; height: auto;">
                            </div>
                        </td>
                        <td>{{ rec[1] }}</td>
                        <td>{{ rec[2] }}</td>
                        <td>{{ rec[4] }}</td>
                        <td>{{ rec[3] }}</td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
        </form>
        <script>
            function selectAll() {
                document.querySelectorAll('input[type="checkbox"]').forEach(cb => cb.checked = true);
            }
        </script>
        <br>
        <button onclick="window.location.href='/landing'">Back to Admin Landing</button>
    ''', recommendations=recommendations)

@admin_bp.route('/review_videos', methods=['GET', 'POST'])
@login_required
def review_videos():
    if session.get('username') != 'admin':  # Restrict access to admin
        return redirect(url_for('login'))

    try:
        with sql_db.connect() as conn:
            if request.method == 'POST':
                action = request.form.get('action')
                selected_ids = request.form.getlist('suggested_link_id')

                if action in ['approve', 'reject'] and selected_ids:
                    for link_id in selected_ids:
                        link = conn.execute(sqlalchemy.text('''
                            SELECT problem_id, suggested_link, username FROM suggested_links WHERE id = :id
                        '''), {'id': link_id}).fetchone()

                        if link and action == 'approve':
                            problem_id, suggested_link, username = link
                            conn.execute(sqlalchemy.text('''
                                UPDATE problems SET link = :link WHERE id = :problem_id
                            '''), {'link': suggested_link, 'problem_id': problem_id})

                            # Award points to the contributor
                            award_contribution_points(sql_db, username, 10)

                        # Delete the suggestion
                        conn.execute(sqlalchemy.text('''
                            DELETE FROM suggested_links WHERE id = :id
                        '''), {'id': link_id})
                    conn.commit()

            # Fetch all suggested links
            suggestions = conn.execute(sqlalchemy.text('''
                SELECT sl.id, sl.problem_id, sl.username, sl.suggested_link, p.link AS existing_link, p.question_ref
                FROM suggested_links sl
                LEFT JOIN problems p ON sl.problem_id = p.id
            ''')).fetchall()
    except Exception as e:
        print(f"Error reviewing video suggestions: {e}")
        return "An error occurred while reviewing video suggestions."

    return render_template_string('''
        <!doctype html>
        <title>Review Video Suggestions</title>
        <h1>Review Video Suggestions</h1>
        <form method="post">
            <button type="button" onclick="selectAll()">Select All</button>
            <button type="submit" name="action" value="approve">Approve Selected</button>
            <button type="submit" name="action" value="reject">Reject Selected</button>
            <table border="1" style="border-collapse: collapse; width: 100%;">
                <thead>
                    <tr>
                        <th>Select</th>
                        <th style="width: 45%;">Problem Image</th>
                        <th>Problem ID</th>
                        <th>Username</th>
                        <th>Existing Link</th>
                        <th>Suggested Link</th>
                    </tr>
                </thead>
                <tbody>
                    {% for suggestion in suggestions %}
                    <tr>
                        <td><input type="checkbox" name="suggested_link_id" value="{{ suggestion[0] }}"></td>
                        <td>
                            <div style="width: 100%; aspect-ratio: 16/9; overflow: hidden; display: flex; justify-content: center; align-items: center;">
                                <img src="{{ url_for('serve_image', image_type='Questions', image_name=suggestion[5].replace('Questions/', '')) }}" 
                                     alt="Problem Image" 
                                     style="width: 100%; height: auto;">
                            </div>
                        </td>
                        <td>{{ suggestion[1] }}</td>
                        <td>{{ suggestion[2] }}</td>
                        <td>{{ suggestion[4] }}</td>
                        <td>{{ suggestion[3] }}</td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
        </form>
        <script>
            function selectAll() {
                document.querySelectorAll('input[type="checkbox"]').forEach(cb => cb.checked = true);
            }
        </script>
        <br>
        <button onclick="window.location.href='/landing'">Back to Admin Landing</button>
    ''', suggestions=suggestions)

@admin_bp.route('/review_suggestions', methods=['GET', 'POST'])
@login_required
def review_suggestions():
    """
    Admin page to review user suggestions.
    """
    if session.get('username') != 'admin':  # Restrict access to admin
        return redirect(url_for('login'))

    try:
        with sql_db.connect() as conn:
            if request.method == 'POST':
                action = request.form.get('action')
                selected_ids = request.form.getlist('suggestion_id')
                #alternate_scores = request.form.getlist('alternate_score')
                
                if action in ['accept', 'reject'] and selected_ids:
                    for suggestion_id in selected_ids:
                        # Find the index of the suggestion_id in the form data
                        index = request.form.getlist('suggestion_id').index(suggestion_id)
                        suggestion = conn.execute(sqlalchemy.text('''
                            SELECT username, suggestion_text FROM suggestions WHERE id = :id
                        '''), {'id': suggestion_id}).fetchone()

                        if suggestion and action == 'accept':
                            username, suggestion_text = suggestion
                            alternate_score_name = f'alternate_score_{suggestion_id}'
                            alternate_score = request.form.get(alternate_score_name)
                            score = int(alternate_score) if alternate_score and alternate_score.isdigit() else 100
                            # Create the accepted_suggestions table if it doesn't exist
                            conn.execute(sqlalchemy.text('''
                               CREATE TABLE IF NOT EXISTS accepted_suggestions (
                                    id INT AUTO_INCREMENT PRIMARY KEY,
                                    username VARCHAR(255) NOT NULL,
                                    suggestion_text TEXT NOT NULL,
                                    accepted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                                )
                            '''))

                            # Insert the suggestion into the accepted_suggestions table
                            conn.execute(sqlalchemy.text('''
                                INSERT INTO accepted_suggestions (username, suggestion_text)
                                VALUES (:username, :suggestion_text)
                            '''), {
                                'username': username,
                                'suggestion_text': suggestion_text
                            })

                            # Award the specified contributor points to the user
                            award_contribution_points(sql_db, username, score)

                        # Delete the suggestion from the suggestions table
                        conn.execute(sqlalchemy.text('''
                            DELETE FROM suggestions WHERE id = :id
                        '''), {'id': suggestion_id})

                    conn.commit()

            # Fetch all suggestions
            suggestions = conn.execute(sqlalchemy.text('''
                SELECT id, username, suggestion_text, created_at FROM suggestions
            ''')).fetchall()

    except Exception as e:
        return "An error occurred while reviewing suggestions."

    return render_template_string('''
        <!doctype html>
        <title>Review Suggestions</title>
        <h1>Review Suggestions</h1>
        <form method="post">
            <button type="button" onclick="selectAll()">Select All</button>
            <button type="submit" name="action" value="accept">Accept Selected</button>
            <button type="submit" name="action" value="reject">Reject Selected</button>
            <table border="1" style="border-collapse: collapse; width: 100%;">
                <thead>
                    <tr>
                        <th>Select</th>
                        <th>Username</th>
                        <th>Suggestion</th>
                        <th>Submitted At</th>
                        <th>Alternate Score</th>
                    </tr>
                </thead>
                <tbody>
                    {% for suggestion in suggestions %}
                    <tr>
                        <td><input type="checkbox" name="suggestion_id" value="{{ suggestion[0] }}"></td>
                        <td>{{ suggestion[1] }}</td>
                        <td>{{ suggestion[2] }}</td>
                        <td>{{ suggestion[3] }}</td>
                        <td><input type="number" name="alternate_score_{{ suggestion[0] }}" placeholder="100" style="width: 60px;"></td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
        </form>
        <script>
            function selectAll() {
                document.querySelectorAll('input[type="checkbox"]').forEach(cb => cb.checked = true);
            }
        </script>
        <br>
        <button onclick="window.location.href='/landing'">Back to Admin Landing</button>
    ''', suggestions=suggestions)

@admin_bp.route('/review_problem_reports', methods=['GET', 'POST'])
@login_required
def review_problem_reports():
    if session.get('username') != 'admin':  # Restrict access to admin
        return redirect(url_for('login'))

    try:
        with sql_db.connect() as conn:
            if request.method == 'POST':
                action = request.form.get('action')
                selected_ids = request.form.getlist('report_id')

                if action in ['resolve', 'reject'] and selected_ids:
                    for report_id in selected_ids:
                        # Fetch the report details
                        report = conn.execute(sqlalchemy.text('''
                            SELECT username, problem_id, report_text, date
                            FROM problem_reports
                            WHERE id = :id
                        '''), {'id': report_id}).fetchone()

                        if report:
                            username, problem_id, report_text, report_date = report

                            if action == 'resolve':
                                # Create resolved_reports table if it doesn't exist
                                conn.execute(sqlalchemy.text('''
                                    CREATE TABLE IF NOT EXISTS resolved_reports (
                                        id INT AUTO_INCREMENT PRIMARY KEY,
                                        username VARCHAR(255) NOT NULL,
                                        problem_id INT NOT NULL,
                                        report_text TEXT NOT NULL,
                                        report_date TIMESTAMP NOT NULL,
                                        resolution_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                                    )
                                '''))

                                # Insert the report into resolved_reports
                                conn.execute(sqlalchemy.text('''
                                    INSERT INTO resolved_reports (username, problem_id, report_text, report_date)
                                    VALUES (:username, :problem_id, :report_text, :report_date)
                                '''), {
                                    'username': username,
                                    'problem_id': problem_id,
                                    'report_text': report_text,
                                    'report_date': report_date
                                })

                            elif action == 'reject':
                                # Create rejected_reports table if it doesn't exist
                                conn.execute(sqlalchemy.text('''
                                    CREATE TABLE IF NOT EXISTS rejected_reports (
                                        id INT AUTO_INCREMENT PRIMARY KEY,
                                        username VARCHAR(255) NOT NULL,
                                        problem_id INT NOT NULL,
                                        report_text TEXT NOT NULL,
                                        report_date TIMESTAMP NOT NULL,
                                        rejection_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                                    )
                                '''))

                                # Insert the report into rejected_reports
                                conn.execute(sqlalchemy.text('''
                                    INSERT INTO rejected_reports (username, problem_id, report_text, report_date)
                                    VALUES (:username, :problem_id, :report_text, :report_date)
                                '''), {
                                    'username': username,
                                    'problem_id': problem_id,
                                    'report_text': report_text,
                                    'report_date': report_date
                                })

                            # Delete the report from problem_reports
                            conn.execute(sqlalchemy.text('''
                                DELETE FROM problem_reports WHERE id = :id
                            '''), {'id': report_id})

                    conn.commit()

            # Fetch all problem reports
            reports = conn.execute(sqlalchemy.text('''
                SELECT id, username, problem_id, report_text, date
                FROM problem_reports
            ''')).fetchall()

    except Exception as e:
        print(f"Error reviewing problem reports: {e}")
        return "An error occurred while reviewing problem reports."

    return render_template_string('''
        <!doctype html>
        <title>Review Problem Reports</title>
        <h1>Review Problem Reports</h1>
        <form method="post">
            <button type="button" onclick="selectAll()">Select All</button>
            <button type="button" onclick="deselectAll()">Deselect All</button>
            <button type="submit" name="action" value="resolve">Resolve Selected</button>
            <button type="submit" name="action" value="reject">Reject Selected</button>
            <table border="1" style="border-collapse: collapse; width: 100%;">
                <thead>
                    <tr>
                        <th>Select</th>
                        <th>Username</th>
                        <th>Problem ID</th>
                        <th>Report Text</th>
                        <th>Report Date</th>
                    </tr>
                </thead>
                <tbody>
                    {% for report in reports %}
                    <tr>
                        <td><input type="checkbox" name="report_id" value="{{ report[0] }}"></td>
                        <td>{{ report[1] }}</td>
                        <td>{{ report[2] }}</td>
                        <td>{{ report[3] }}</td>
                        <td>{{ report[4] }}</td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
        </form>
        <script>
            function selectAll() {
                document.querySelectorAll('input[type="checkbox"]').forEach(cb => cb.checked = true);
            }
            function deselectAll() {
                document.querySelectorAll('input[type="checkbox"]').forEach(cb => cb.checked = false);
            }
        </script>
        <br>
        <button onclick="window.location.href='/landing'">Back to Admin Landing</button>
    ''', reports=reports)

@admin_bp.route('/list_users', methods=['GET'])
@login_required
def list_users():
    """
    List all users, manage user types (coach/my_student/public), activate queued
    Iroquois Mathcounts student/parent requests, and configure the public account limit.
    """
    if session.get('username') != 'admin':  # Restrict access to admin
        return redirect(url_for('login'))

    users = []
    public_count = 0
    max_public = 200
    pending_students = []
    message = request.args.get('msg', '')
    try:
        with sql_db.connect() as conn:
            ensure_user_type_schema(conn)
            conn.commit()
            public_count = count_public_accounts(conn)
            max_public = get_max_public_accounts(conn)
            myusers = conn.execute(sqlalchemy.text('''
                SELECT id, username, first_name, last_name, grade, school, email, approved, user_type, requested_student
                FROM users
                ORDER BY requested_student DESC, username ASC
            ''')).fetchall()

            for row in myusers:
                u = {
                    "id": row[0],
                    "username": row[1],
                    "first_name": row[2],
                    "last_name": row[3],
                    "grade": row[4],
                    "school": row[5],
                    "email": row[6],
                    "approved": row[7],
                    "user_type": row[8] or 'public',
                    "requested_student": bool(row[9]),
                }
                users.append(u)
                if u["requested_student"] and u["user_type"] == 'public' and u["username"] != 'admin':
                    pending_students.append(u)
    except Exception as e:
        print(f"Error fetching users: {e}")
        return "An error occurred while fetching the users."

    return render_template_string('''
        <!doctype html>
        <title>List of Users</title>
        <body style="font-family: Arial, sans-serif; margin: 20px;">
        <h1>All Users</h1>
        {% if message %}
        <p style="background: #d4edda; color: #155724; padding: 8px 12px; border-radius: 4px; display: inline-block;">{{ message }}</p>
        {% endif %}

        <div style="background: #f4f6f9; border: 1px solid #d0d7de; border-radius: 6px; padding: 12px 16px; margin-bottom: 18px; display: inline-block;">
            <strong>Public Accounts:</strong> {{ public_count }} / {{ max_public }}
            <form method="post" action="/admin/update_public_limit" style="display: inline-block; margin-left: 16px;">
                <label for="max_public_accounts">Set Limit:</label>
                <input type="number" id="max_public_accounts" name="max_public_accounts" min="0" value="{{ max_public }}" style="width: 80px; padding: 3px;">
                <button type="submit" style="padding: 4px 10px; cursor: pointer;">Save Limit</button>
            </form>
        </div>

        {% if pending_students %}
        <div style="background: #fff8e1; border: 1px solid #f5c542; border-radius: 6px; padding: 12px 16px; margin-bottom: 18px;">
            <h3 style="margin-top: 0;">Queued Iroquois Mathcounts Student/Parent Requests ({{ pending_students|length }})</h3>
            <ul>
                {% for u in pending_students %}
                <li style="margin-bottom: 6px;">
                    <strong>{{ u['username'] }}</strong> (Grade: {{ u['grade'] or '?' }})
                    <form method="post" action="/admin/set_user_type/{{ u['id'] }}" style="display: inline; margin-left: 10px;">
                        <input type="hidden" name="user_type" value="my_student">
                        <button type="submit" style="background-color: #27ae60; color: white; border: none; padding: 4px 10px; cursor: pointer; border-radius: 3px;">Activate as my_student</button>
                    </form>
                </li>
                {% endfor %}
            </ul>
        </div>
        {% endif %}

        <table border="1" style="border-collapse: collapse; width: 100%;">
            <thead>
                <tr>
                    <th>ID</th>
                    <th>Username</th>
                    <th>Grade</th>
                    <th>Email</th>
                    <th>Approved</th>
                    <th>User Type</th>
                    <th>Student Request</th>
                    <th>Actions</th>
                </tr>
            </thead>
            <tbody>
                {% for user in users %}
                <tr {% if user['requested_student'] and user['user_type'] == 'public' %}style="background-color: #fffbe6;"{% endif %}>
                    <td>{{ user['id'] }}</td>
                    <td>{{ user['username'] }}</td>
                    <td>{{ user['grade'] }}</td>
                    <td>{{ user['email'] }}</td>
                    <td>{{ 'Yes' if user['approved'] else 'No' }}</td>
                    <td>
                        {% if user['username'] != 'admin' %}
                        <form method="post" action="/admin/set_user_type/{{ user['id'] }}" style="display:inline;">
                            <select name="user_type" style="padding: 3px;">
                                <option value="public" {% if user['user_type'] == 'public' %}selected{% endif %}>public</option>
                                <option value="my_student" {% if user['user_type'] == 'my_student' %}selected{% endif %}>my_student</option>
                                <option value="coach" {% if user['user_type'] == 'coach' %}selected{% endif %}>coach</option>
                            </select>
                            <button type="submit" style="padding: 3px 8px; cursor: pointer;">Save</button>
                        </form>
                        {% else %}
                        <em>admin</em>
                        {% endif %}
                    </td>
                    <td>{{ 'Queued' if (user['requested_student'] and user['user_type'] == 'public') else '' }}</td>
                    <td>
                        {% if user['username'] != 'admin' %}
                        <form method="post" action="/admin/delete_user/{{ user['username'] }}" style="display:inline;"
                              onsubmit="return confirm('Delete user {{ user['username'] }} and all their contributions?');">
                            <button type="submit" style="background-color: #c0392b; color: white; border: none; padding: 4px 10px; cursor: pointer; border-radius: 3px;">Delete Account</button>
                        </form>
                        {% else %}
                        <em>Admin</em>
                        {% endif %}
                    </td>
                </tr>
                {% endfor %}
            </tbody>
        </table>
        <br>
        <button onclick="window.location.href='/landing'">Back to Admin Landing</button>
        </body>
    ''', users=users, public_count=public_count, max_public=max_public,
         pending_students=pending_students, message=message)


@admin_bp.route('/set_user_type/<int:user_id>', methods=['POST'])
@login_required
def set_user_type(user_id):
    """Update a user's user_type (public / my_student / coach)."""
    if session.get('username') != 'admin':
        return redirect(url_for('login'))

    new_type = (request.form.get('user_type') or '').strip().lower()
    if new_type not in VALID_USER_TYPES:
        return redirect(url_for('admin.list_users', msg='Invalid user type.'))

    try:
        with sql_db.connect() as conn:
            ensure_user_type_schema(conn)
            clear_req = 0 if new_type in ('my_student', 'coach') else None
            if clear_req is not None:
                conn.execute(sqlalchemy.text('''
                    UPDATE users
                    SET user_type = :ut, requested_student = 0, approved = 1
                    WHERE id = :uid AND username != 'admin'
                '''), {'ut': new_type, 'uid': user_id})
            else:
                conn.execute(sqlalchemy.text('''
                    UPDATE users
                    SET user_type = :ut
                    WHERE id = :uid AND username != 'admin'
                '''), {'ut': new_type, 'uid': user_id})
            conn.commit()
    except Exception as e:
        print(f"Error updating user type for {user_id}: {e}")
        return redirect(url_for('admin.list_users', msg='Error updating user type.'))

    return redirect(url_for('admin.list_users', msg=f'Updated user #{user_id} to {new_type}.'))


@admin_bp.route('/update_public_limit', methods=['POST'])
@login_required
def update_public_limit():
    """Update the maximum allowed number of public accounts."""
    if session.get('username') != 'admin':
        return redirect(url_for('login'))

    raw_limit = request.form.get('max_public_accounts', '').strip()
    try:
        limit = max(0, int(raw_limit))
    except ValueError:
        return redirect(url_for('admin.list_users', msg='Invalid limit value.'))

    try:
        with sql_db.connect() as conn:
            set_max_public_accounts(conn, limit)
            conn.commit()
    except Exception as e:
        print(f"Error updating max_public_accounts: {e}")
        return redirect(url_for('admin.list_users', msg='Error updating public limit.'))

    return redirect(url_for('admin.list_users', msg=f'Public account limit updated to {limit}.'))

@admin_bp.route('/approve', methods=['GET', 'POST'])
@login_required
def approve_users():
    """
    Admin page to approve or disapprove user accounts.
    """
    if session.get('username') != 'admin':  # Restrict access to admin
        return redirect(url_for('login'))

    try:
        with sql_db.connect() as conn:
            if request.method == 'POST':
                user_id = request.form.get('user_id')
                action = request.form.get('action')

                if not user_id or not action:
                    return 'Invalid request. Missing user_id or action.'

                if action == 'approve':
                    # Approve the user by updating the database
                    conn.execute(sqlalchemy.text('''
                        UPDATE users SET approved = 1 WHERE id = :user_id
                    '''), {'user_id': user_id})
                elif action == 'disapprove':
                    # Disapprove the user by deleting the row
                    conn.execute(sqlalchemy.text('''
                        DELETE FROM users WHERE id = :user_id
                    '''), {'user_id': user_id})
                else:
                    return 'Invalid action.'

                conn.commit()

            # Fetch all pending users
            pending_users = conn.execute(sqlalchemy.text('''
                SELECT id, username, first_name, last_name, grade, school, email, note
                FROM users
                WHERE approved = 0
            ''')).fetchall()
    except Exception as e:
        print(f"Error during user approval/disapproval: {e}")
        return 'An error occurred while approving or disapproving users.'

    return render_template_string('''
        <!doctype html>
        <title>Approve Users</title>
        <h1>Pending User Approvals</h1>
        <form method="post">
            <table border="1" style="border-collapse: collapse; width: 100%;">
                <thead>
                    <tr>
                        <th>Username</th>
                        <th>First Name</th>
                        <th>Last Name</th>
                        <th>Grade</th>
                        <th>School</th>
                        <th>Email</th>
                        <th>Note</th>
                        <th>Actions</th>
                    </tr>
                </thead>
                <tbody>
                    {% for user in pending_users %}
                    <tr>
                        <td>{{ user[1] }}</td>
                        <td>{{ user[2] }}</td>
                        <td>{{ user[3] }}</td>
                        <td>{{ user[4] }}</td>
                        <td>{{ user[5] }}</td>
                        <td>{{ user[6] }}</td>
                        <td>{{ user[7] }}</td>
                        <td>
                            <form method="post" style="display:inline;">
                                <input type="hidden" name="user_id" value="{{ user[0] }}">
                                <button type="submit" name="action" value="approve">Approve</button>
                            </form>
                            <form method="post" style="display:inline;">
                                <input type="hidden" name="user_id" value="{{ user[0] }}">
                                <button type="submit" name="action" value="disapprove">Disapprove</button>
                            </form>
                        </td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
        </form>
        <br>
        <button onclick="window.location.href='/landing'">Back to Admin Landing</button>
    ''', pending_users=pending_users)

@admin_bp.route('/list_tags', methods=['GET', 'POST'])
@login_required
def list_tags():
    if session.get('username') != 'admin':  # Restrict access to admin
        return redirect(url_for('login'))

    tags = []
    try:
        with sql_db.connect() as conn:
            if request.method == 'POST':
                # Handle tag replacement
                old_tag = request.form.get('old_tag', '').strip()
                new_tag = request.form.get('new_tag', '').strip()

                # Validate that both old_tag and new_tag are not empty
                if not old_tag or not new_tag:
                    print("Error: Old tag or New tag is empty.")
                    return "Error: Both Old tag and New tag must be provided."

                # Debugging: Print the query and parameters
                query = '''
                    UPDATE problems
                    SET tags = REPLACE(tags, :old_tag, :new_tag)
                    WHERE tags LIKE :like_old_tag
                '''
                params = {
                    'old_tag': old_tag,
                    'new_tag': new_tag,
                    'like_old_tag': f"%{old_tag}%"
                }

                # Execute the query
                conn.execute(sqlalchemy.text(query), params)
                conn.commit()

            # Fetch all unique tags from the database
            results = conn.execute(sqlalchemy.text('''
                SELECT DISTINCT tags FROM problems
            ''')).fetchall()

            # Split and collect unique tags, separating them by commas
            tag_set = set()
            for row in results:
                if (row[0]):
                    cleaned_tags = row[0].replace('[', '').replace(']', '').replace("`", '')
                    tag_set.update(tag.strip() for tag in cleaned_tags.split(',') if tag.strip())  # Exclude empty tags

            tags = sorted(tag_set)
    except Exception as e:
        print(f"Error fetching or updating tags: {e}")
        return "An error occurred while fetching or updating tags."

    return render_template_string('''
        <!doctype html>
        <title>List Tags</title>
        <h1>List of Tags</h1>
        <table border="1" style="border-collapse: collapse; width: 100%;">
            <thead>
                <tr>
                    <th>Tag</th>
                    <th>Replace With</th>
                    <th>Action</th>
                </tr>
            </thead>
            <tbody>
                {% for tag in tags %}
                <tr>
                    <form method="post">
                        <td>{{ tag }}</td>
                        <td>
                            <input type="text" name="new_tag" placeholder="New tag for '{{ tag }}'">
                            <input type="hidden" name="old_tag" value="{{ tag }}">
                        </td>
                        <td>
                            <button type="submit">Replace</button>
                        </td>
                    </form>
                </tr>
                {% endfor %}
            </tbody>
        </table>
        <br>
        <button onclick="window.location.href='/landing'">Back to Admin Landing</button>
    ''', tags=tags)

@admin_bp.route('/scoreboard', methods=['GET'])
@login_required
def scoreboard():
    """
    Display the scoreboard with codenames and point totals.
    """
    if session.get('username') != 'admin':  # Restrict access to admin
        return redirect(url_for('login'))

    try:
        with sql_db.connect() as conn:
            # Fetch scoreboard data sorted by points (descending) and codename (alphabetically)
            results = conn.execute(sqlalchemy.text('''
                SELECT codename, points
                FROM scoreboard
                ORDER BY points DESC, codename ASC
            ''')).fetchall()
    except Exception as e:
        print(f"Error fetching scoreboard: {e}")
        return "An error occurred while fetching the scoreboard."

    return render_template_string('''
        <!doctype html>
        <title>Scoreboard</title>
        <meta http-equiv="refresh" content="120"> <!-- Refresh every 120 seconds -->
        <style>
            body {
                background-color: #d4e9d4; /* Light forest green */
                font-family: Arial, sans-serif;
            }
        </style>
        <h1>Scoreboard</h1>
        <form method="post" action="/admin/reset_scores">
            <button type="submit" style="background-color: red; color: white; padding: 10px; border: none; border-radius: 5px; cursor: pointer;">
                Reset All Scores
            </button>
        </form>
        <button onclick="window.location.reload()" style="background-color: blue; color: white; padding: 10px; border: none; border-radius: 5px; cursor: pointer; margin-top: 10px;">
            Refresh Page
        </button>
        <table border="1" style="border-collapse: collapse; width: 50%; margin: auto;">
            <thead>
                <tr>
                    <th>Codename</th>
                    <th>Points</th>
                </tr>
            </thead>
            <tbody>
                {% for row in results %}
                <tr>
                    <td>{{ row[0] }}</td>
                    <td>{{ row[1] }}</td>
                </tr>
                {% endfor %}
            </tbody>
        </table>
        <br>
        <div style="text-align: center;">
            <button onclick="window.location.href='/landing'">Back to Admin Landing</button>
        </div>
    ''', results=results)

@admin_bp.route('/reset_scores', methods=['POST'])
@login_required
def reset_scores():
    """
    Reset all scores on the scoreboard to zero. Admin only.
    """
    if session.get('username') != 'admin':  # Restrict access to admin
        return redirect(url_for('login'))

    try:
        with sql_db.connect() as conn:
            # Reset all scores to zero
            conn.execute(sqlalchemy.text('''
                UPDATE scoreboard SET points = 0
            '''))
            conn.commit()
    except Exception as e:
        print(f"Error resetting scores: {e}")
        return "An error occurred while resetting scores."

    return redirect(url_for('admin.scoreboard'))

@admin_bp.route('/list_filters', methods=['GET', 'POST'])
@login_required
def list_filters():
    if session.get('username') != 'admin':  # Restrict access to admin
        return redirect(url_for('login'))

    filters = []
    try:
        with sql_db.connect() as conn:
            if request.method == 'POST':
                # Handle filter deletion
                filter_name = request.form.get('filter_name')
                if filter_name:
                    conn.execute(sqlalchemy.text('''
                        DELETE FROM filters WHERE username = :username
                    '''), {'username': filter_name})
                    conn.commit()

            # Fetch all filters with usernames starting with "_"
            results = conn.execute(sqlalchemy.text('''
                SELECT username, start_year, end_year, formats, levels, classifications, tags, start_question, end_question, shuffle
                FROM filters
                WHERE username LIKE '\\_%'
            ''')).fetchall()

            for row in results:
                # Prepare filter criteria for each filter
                filter_criteria = {
                    'start_year': row[1],
                    'end_year': row[2],
                    'formats': row[3].split(','),
                    'levels': row[4].split(','),
                    'classifications': row[5].split(',') if row[5] else [],
                    'tags': row[6].split(',') if row[6] else [],
                    'start_question': row[7],
                    'end_question': row[8],
                    'shuffle': bool(row[9])
                }

                # Use fetch_problems_by_filter to count matching questions
                problem_ids = fetch_problems_by_filter(sql_db, filter_criteria)  # Pass sql_db explicitly
                question_count = len(problem_ids)

                filters.append({
                    'username': row[0],
                    'question_count': question_count
                })
    except Exception as e:
        print(f"Error fetching filters: {e}")
        return "An error occurred while fetching the filters."

    return render_template_string('''
        <!doctype html>
        <title>List Filters</title>
        <h1>List of Filters</h1>
        <table border="1" style="border-collapse: collapse; width: 100%;">
            <thead>
                <tr>
                    <th>Filter Name</th>
                    <th>Number of Questions</th>
                    <th>Actions</th>
                </tr>
            </thead>
            <tbody>
                {% for filter in filters %}
                <tr>
                    <td>{{ filter['username'] }}</td>
                    <td>{{ filter['question_count'] }}</td>
                    <td>
                        <form method="post" style="display:inline;">
                            <input type="hidden" name="filter_name" value="{{ filter['username'] }}">
                            <button type="submit">Delete</button>
                        </form>
                    </td>
                </tr>
                {% endfor %}
            </tbody>
        </table>
        <br>
        <button onclick="window.location.href='/landing'">Back to Admin Landing</button>
    ''', filters=filters)

@admin_bp.route('/verify_answers', methods=['GET', 'POST'])
@login_required
def verify_answers():
    """
    Verify answers by checking results_* tables for entries with result = 2
    and corresponding problems without a true_answer.
    """
    if session.get('username') != 'admin':  # Restrict access to admin
        return redirect(url_for('login'))

    if request.method == 'POST':
        action = request.form.get('action')
        selected_rows = request.form.getlist('selected_rows')
        print("action:", action)
        print("selected_rows:", selected_rows)

        # Retrieve collected_data from the session
        collected_data = session.get('collected_data', [])
        try:
            with sql_db.connect() as conn:
                # Ensure the user_fidelity table exists
                conn.execute(sqlalchemy.text('''
                    CREATE TABLE IF NOT EXISTS user_fidelity (
                        username VARCHAR(255) PRIMARY KEY,
                        accept_count INT DEFAULT 0,
                        reject_count INT DEFAULT 0
                    )
                '''))

                for row in selected_rows:
                    problem_id, username = row.split('|')
                    problem_id = int(problem_id.strip())
                    if action == 'approve':
                        # Approve: Update the true_answer and accepted_answers columns
                        print(f"Approving answer for problem_id: {problem_id}, username: {username}")
                        
                        # Use the user_answer from collected_data
                        user_answer = next(
                            (data['user_answer'] for data in collected_data 
                             if data['problem_id'] == problem_id and data['username'] == username), 
                            None
                        )
                        
                        print(f"User answer: {user_answer}")
                        if user_answer:
                            # Fetch existing true_answer and accepted_answers
                            existing_prob = conn.execute(sqlalchemy.text('''
                                SELECT true_answer, accepted_answers FROM problems WHERE id = :problem_id
                            '''), {'problem_id': problem_id}).fetchone()

                            existing_true = existing_prob[0] if existing_prob else None
                            existing_acc = existing_prob[1] if existing_prob else None

                            import json
                            ans_list = []
                            if existing_acc:
                                try:
                                    parsed = json.loads(existing_acc)
                                    if isinstance(parsed, list):
                                        ans_list = parsed
                                    elif isinstance(parsed, str):
                                        ans_list = [parsed]
                                except Exception:
                                    ans_list = [existing_acc]
                            if existing_true and existing_true not in ans_list:
                                ans_list.append(existing_true)

                            clean_ans = user_answer.strip()
                            if clean_ans not in ans_list:
                                ans_list.append(clean_ans)

                            new_true = existing_true or clean_ans
                            conn.execute(sqlalchemy.text('''
                                UPDATE problems
                                SET true_answer = :true_answer, accepted_answers = :accepted_answers
                                WHERE id = :problem_id
                            '''), {
                                'true_answer': new_true,
                                'accepted_answers': json.dumps(ans_list),
                                'problem_id': problem_id
                            })
                            print(f"Updated answers for problem_id: {problem_id}: true={new_true}, accepted={ans_list}")
                        
                        # Increment accept_count in user_fidelity
                        conn.execute(sqlalchemy.text('''
                            INSERT INTO user_fidelity (username, accept_count, reject_count)
                            VALUES (:username, 1, 0)
                            ON DUPLICATE KEY UPDATE accept_count = accept_count + 1
                        '''), {'username': username})
                            
                    elif action == 'reject':
                        # Reject: Clear the user_answer from the results_<user> table
                        conn.execute(sqlalchemy.text('''UPDATE results_:username
                            SET user_answer = NULL
                            WHERE problem_id = :problem_id
                        '''.replace(':username', username)), {'problem_id': problem_id})
                        
                        # Increment reject_count in user_fidelity
                        conn.execute(sqlalchemy.text('''
                            INSERT INTO user_fidelity (username, accept_count, reject_count)
                            VALUES (:username, 0, 1)
                            ON DUPLICATE KEY UPDATE reject_count = reject_count + 1
                        '''), {'username': username})
                    else:
                        print(f"Unknown action: {action}")
                conn.commit()
        except Exception as e:
            print(f"Error processing verify answers: {e}")
            return "An error occurred while processing the selected answers."
        return redirect(url_for('admin.verify_answers'))

    # Handle GET request
    collected_data = []
    try:
        with sql_db.connect() as conn:
            # Ensure the `true_answer` column exists in the `problems` table
            try:
                conn.execute(sqlalchemy.text('''
                    ALTER TABLE problems ADD COLUMN true_answer TEXT
                '''))
            except sqlalchemy.exc.OperationalError as e:
                # Ignore error if the column already exists
                if "Duplicate column name" not in str(e):
                    raise

            # Fetch all tables with names starting with "results_"
            result_tables = conn.execute(sqlalchemy.text('''
                SELECT table_name
                FROM information_schema.tables
                WHERE table_name LIKE 'results_%'
            ''')).fetchall()

            # Collect data from each table
            for table in result_tables:
                table_name = table[0]

                # Check if the `user_answer` column exists in the table
                columns = conn.execute(sqlalchemy.text(f'''
                    SELECT column_name
                    FROM information_schema.columns
                    WHERE table_name = :table_name
                '''), {'table_name': table_name}).fetchall()

                column_names = [col[0] for col in columns]
                if 'user_answer' not in column_names:
                    continue

                # Fetch entries with result = 2 and missing true_answer
                entries = conn.execute(sqlalchemy.text(f'''
                    SELECT r.problem_id, r.user_answer, r.username, p.answer_ref
                    FROM {table_name} r
                    LEFT JOIN problems p ON r.problem_id = p.id
                    WHERE r.result = 2 AND (p.true_answer IS NULL OR p.true_answer = '')
                ''')).fetchall()

                for entry in entries:
                    if entry[1] is not None and entry[1].strip():  # Exclude entries where user_answer is None or empty
                        collected_data.append({
                            'problem_id': entry[0],
                            'user_answer': entry[1],
                            'username': entry[2],
                            'answer_ref': entry[3]
                        })

            # Limit to the first 20 rows
            collected_data = collected_data[:80]

            # Store collected_data in the session
            session['collected_data'] = collected_data

    except Exception as e:
        print(f"Error verifying answers: {e}")
        return "An error occurred while verifying answers."

    # Render the collected data in a table
    return render_template_string('''
        <!doctype html>
        <title>Verify Answers</title>
        <h1>Verify Answers</h1>
        <form method="post">
            <div>
                <button type="button" onclick="selectAll()">Select All</button>
                <button type="button" onclick="deselectAll()">Deselect All</button>
                <button type="button" onclick="selectByUser()">Select All from User</button>
                <button type="submit" name="action" value="approve">Approve Selected</button>
                <button type="submit" name="action" value="reject">Reject Selected</button>
            </div>
            <table border="1" style="border-collapse: collapse; width: 100%;">
                <thead>
                    <tr>
                        <th>Select</th>
                        <th>Problem ID</th>
                        <th style="width: 16.67%;">Answer Image</th>
                        <th>User Answer</th>
                        <th>Username</th>
                    </tr>
                </thead>
                <tbody>
                    {% for row in collected_data %}
                    <tr>
                        <td><input type="checkbox" name="selected_rows" value="{{ row['problem_id'] }}|{{ row['username'] }}"></td>
                        <td>{{ row['problem_id'] }}</td>
                        <td>
                            <div style="width: 100%; aspect-ratio: 16/9; overflow: hidden; display: flex; justify-content: center; align-items: center;">
                                <img src="{{ url_for('serve_image', image_type='Answers', image_name=row['answer_ref'].replace('Answers/', '')) }}" 
                                     alt="Answer Image" 
                                     style="width: 100%; height: auto;">
                            </div>
                        </td>
                        <td>{{ row['user_answer'] }}</td>
                        <td>{{ row['username'] }}</td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
        </form>
        <script>
            function selectAll() {
                document.querySelectorAll('input[type="checkbox"]').forEach(cb => cb.checked = true);
            }
            function deselectAll() {
                document.querySelectorAll('input[type="checkbox"]').forEach(cb => cb.checked = false);
            }
            function selectByUser() {
                const username = prompt("Enter the username to select all their answers:");
                if (username) {
                    document.querySelectorAll('input[type="checkbox"]').forEach(cb => {
                        if (cb.value.includes(`|${username}`)) cb.checked = true;
                    });
                }
            }
        </script>
        <br>
        <button onclick="window.location.href='/admin/admin_landing'">Back to Admin Landing</button>
    ''', collected_data=collected_data)

@admin_bp.route('/admin_landing', methods=['GET', 'POST'])
@login_required
def admin_landing():
    """Landing page for admin users."""
    if session.get('username') != 'admin':  # Restrict access to admin
        return redirect(url_for('login'))

    try:
        with sql_db.connect() as conn:
            pending_users_count = conn.execute(sqlalchemy.text('''
                SELECT COUNT(*) FROM users WHERE approved = 0
            ''')).scalar()

            tag_recommendations_count = conn.execute(sqlalchemy.text('''
                SELECT COUNT(*) FROM tag_recommendations
            ''')).scalar()

            classification_recommendations_count = conn.execute(sqlalchemy.text('''
                SELECT COUNT(*) FROM recommendations
            ''')).scalar()

            problem_reports_count = conn.execute(sqlalchemy.text('''
                SELECT COUNT(*) FROM problem_reports
            ''')).scalar()

            video_suggestions_count = conn.execute(sqlalchemy.text('''
                SELECT COUNT(*) FROM suggested_links
            ''')).scalar()

            suggestions_count = conn.execute(sqlalchemy.text('''
                SELECT COUNT(*) FROM suggestions
            ''')).scalar()
    except Exception as e:
        print(f"Error fetching counts for admin actions: {e}")
        pending_users_count = tag_recommendations_count = classification_recommendations_count = 0
        problem_reports_count = video_suggestions_count = suggestions_count = 0

    return render_template(
        'admin_landing.html',
        pending_users_count=pending_users_count,
        tag_recommendations_count=tag_recommendations_count,
        classification_recommendations_count=classification_recommendations_count,
        problem_reports_count=problem_reports_count,
        video_suggestions_count=video_suggestions_count,
        suggestions_count=suggestions_count
    )

@admin_bp.route('/clear_rooms', methods=['GET'])
@login_required
def clear_rooms():
    """
    Clear all rooms by removing all users and resetting the room_state to 'empty'.
    """
    if session.get('username') != 'admin':
        return redirect(url_for('login'))

    try:
        for room_id in range(1, 6):
            # Clear all users from the room table
            with sql_db.connect() as conn:
                room_table_name = f"room{room_id}"
                conn.execute(sqlalchemy.text(f'''
                    DELETE FROM {room_table_name}
                '''))
                conn.commit()
    except Exception as e:
        print(f"Error clearing rooms: {e}")
        return "An error occurred while clearing the rooms."

    # set room_state to 'empty' in the rooms table
    try:
        with sql_db.connect() as conn:
            conn.execute(sqlalchemy.text('''
                UPDATE rooms SET room_state = 'empty'
            '''))
            conn.commit()
    except Exception as e:
        print(f"Error resetting room states: {e}")
        return "An error occurred while resetting the room states."

    return redirect(url_for('admin.admin_landing'))


@admin_bp.route('/reset_room/<int:room_id>', methods=['POST'])
@login_required
def reset_room(room_id):
    """
    Reset a single stuck room: clear its users and set its state back to 'empty'.
    """
    if session.get('username') != 'admin':
        return redirect(url_for('login'))
    if room_id not in range(1, 6):
        return 'Invalid room ID.', 400
    try:
        with sql_db.connect() as conn:
            room_table_name = f'room{room_id}'
            conn.execute(sqlalchemy.text(f'DELETE FROM {room_table_name}'))
            conn.execute(sqlalchemy.text(
                'UPDATE rooms SET room_state = :state WHERE id = :id'
            ), {'state': 'empty', 'id': room_id})
            conn.commit()
            try:
                conn.execute(sqlalchemy.text(
                    'UPDATE rooms SET last_state_change = NOW() WHERE id = :id'
                ), {'id': room_id})
                conn.commit()
            except Exception:
                pass  # Column not yet migrated
    except Exception as e:
        print(f'Error resetting room {room_id}: {e}')
        return f'Error resetting room {room_id}: {e}', 500
    return redirect(url_for('admin.admin_landing'))


@admin_bp.route('/temp_passwords')
@login_required
def temp_passwords():
    """Display temporary passwords."""
    if session.get('username') != 'admin':
        return redirect(url_for('login'))

    try:
        with sql_db.connect() as conn:
            # Fetch usernames and temporary passwords from the users table
            temp_passwords = conn.execute(sqlalchemy.text('''
                SELECT username, temp_password FROM users WHERE temp_password IS NOT NULL
            ''')).fetchall()
    except Exception as e:
        print(f"Error fetching temporary passwords: {e}")
        return "An error occurred while fetching temporary passwords."

    return render_template('temp_passwords.html', temp_passwords=temp_passwords)

@admin_bp.route('/grant_points', methods=['POST'])
@login_required
def grant_points():
    """Grant points to a specified user."""
    if session.get('username') != 'admin':
        return redirect(url_for('login'))

    username = request.form.get('username')
    points_str = request.form.get('points')

    if not username or not points_str:
        return "Missing username or points.", 400

    #sol: 14128, espe: 636
    #sol: 14764, espe: 0

    try:
        points = int(points_str)
        #if points <= 0:
        #    return "Points must be a positive number.", 400
    except ValueError:
        return "Invalid points value. Must be a number.", 400

    try:
        with sql_db.connect() as conn:
            # Check if the user exists in the users table
            user_exists = conn.execute(sqlalchemy.text('''
                SELECT 1 FROM users WHERE username = :username
            '''), {'username': username}).fetchone()

            if not user_exists:
                return f"User '{username}' not found.", 404

            # Update points in the leaderboard table
            conn.execute(sqlalchemy.text('''
                INSERT INTO leaderboard (username, points)
                VALUES (:username, :points)
                ON DUPLICATE KEY UPDATE points = points + :points
            '''), {'username': username, 'points': points})
            conn.commit()

            try:
                import weekly_manager
                weekly_manager.add_weekly_points(conn, username, float(points))
            except Exception as we:
                print(f"Error updating weekly points in grant_points: {we}")
    except Exception as e:
        print(f"Error granting points: {e}")
        return "An error occurred while granting points.", 500

    return redirect(url_for('admin.admin_landing'))


@admin_bp.route('/manage_contributions', methods=['GET'])
@login_required
def manage_contributions():
    """List all user-contributed hints and solutions for admin moderation."""
    if session.get('username') != 'admin':
        return redirect(url_for('login'))

    contributions = []
    try:
        with sql_db.connect() as conn:
            ensure_contribution_tables(conn)
            rows = conn.execute(sqlalchemy.text('''
                SELECT
                    pc.id,
                    pc.problem_id,
                    pc.username,
                    pc.contribution_type,
                    pc.content,
                    pc.points_awarded,
                    pc.created_at,
                    p.year,
                    p.level,
                    p.format,
                    p.question_number,
                    AVG(cr.rating) AS avg_rating,
                    COUNT(cr.id) AS rating_count
                FROM problem_contributions pc
                LEFT JOIN problems p ON p.id = pc.problem_id
                LEFT JOIN contribution_ratings cr ON cr.contribution_id = pc.id
                GROUP BY pc.id, pc.problem_id, pc.username, pc.contribution_type, pc.content,
                         pc.points_awarded, pc.created_at, p.year, p.level, p.format, p.question_number
                ORDER BY pc.created_at DESC
            ''')).fetchall()

            for r in rows:
                avg_r = float(r[11]) if r[11] is not None else None
                cnt_r = int(r[12] or 0)
                rating_str = f"{avg_r:.1f}/5 ({cnt_r})" if cnt_r > 0 and avg_r is not None else "No ratings"
                contributions.append({
                    'id': r[0],
                    'problem_id': r[1],
                    'username': r[2],
                    'type': r[3],
                    'content': r[4],
                    'points_awarded': r[5],
                    'created_at': r[6],
                    'problem_label': f"{r[7]} {r[8]} {r[9]} #{r[10]}" if r[7] else f"Problem #{r[1]}",
                    'rating': rating_str,
                })
    except Exception as e:
        print(f"Error fetching contributions: {e}")
        return "An error occurred while fetching contributions.", 500

    return render_template_string('''
        <!doctype html>
        <html>
        <head><title>Manage Hints &amp; Solutions</title></head>
        <body style="font-family: Arial, sans-serif; margin: 20px;">
            <h1>Manage Hints &amp; Solutions</h1>
            <button onclick="window.location.href='/admin/admin_landing'">Back to Admin Landing</button>
            <br><br>
            {% if not contributions %}
            <p>No hints or solutions have been contributed yet.</p>
            {% else %}
            <table border="1" style="border-collapse: collapse; width: 100%;">
                <thead>
                    <tr>
                        <th>ID</th>
                        <th>Problem</th>
                        <th>Contributor</th>
                        <th>Type</th>
                        <th>Content</th>
                        <th>Rating</th>
                        <th>Created</th>
                        <th>Actions</th>
                    </tr>
                </thead>
                <tbody>
                    {% for c in contributions %}
                    <tr>
                        <td>{{ c['id'] }}</td>
                        <td>{{ c['problem_label'] }} (ID {{ c['problem_id'] }})</td>
                        <td>{{ c['username'] }}</td>
                        <td>{{ c['type'].capitalize() }}</td>
                        <td style="white-space: pre-wrap; max-width: 450px;">{{ c['content'] }}</td>
                        <td>{{ c['rating'] }}</td>
                        <td>{{ c['created_at'] }}</td>
                        <td>
                            <form method="post" action="/admin/delete_contribution/{{ c['id'] }}" style="display:inline;"
                                  onsubmit="return confirm('Remove this contribution?');">
                                <button type="submit" style="background-color: #e67e22; color: white; border: none; padding: 5px 10px; cursor: pointer; border-radius: 3px;">Remove Contribution</button>
                            </form>
                            {% if c['username'] != 'admin' %}
                            <form method="post" action="/admin/delete_user/{{ c['username'] }}" style="display:inline; margin-left: 4px;"
                                  onsubmit="return confirm('Delete account {{ c['username'] }} and all their contributions?');">
                                <button type="submit" style="background-color: #c0392b; color: white; border: none; padding: 5px 10px; cursor: pointer; border-radius: 3px;">Delete Account</button>
                            </form>
                            {% endif %}
                        </td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
            {% endif %}
        </body>
        </html>
    ''', contributions=contributions)


@admin_bp.route('/delete_contribution/<int:contribution_id>', methods=['POST'])
@login_required
def delete_contribution(contribution_id):
    """Remove a hint or solution contribution and deduct any awarded contribution points."""
    if session.get('username') != 'admin':
        return redirect(url_for('login'))

    try:
        with sql_db.connect() as conn:
            ensure_contribution_tables(conn)
            row = conn.execute(sqlalchemy.text('''
                SELECT username, points_awarded FROM problem_contributions WHERE id = :id
            '''), {'id': contribution_id}).fetchone()

            if row:
                contributor, pts = row[0], int(row[1] or 0)
                conn.execute(sqlalchemy.text('''
                    DELETE FROM contribution_ratings WHERE contribution_id = :id
                '''), {'id': contribution_id})
                conn.execute(sqlalchemy.text('''
                    DELETE FROM problem_contributions WHERE id = :id
                '''), {'id': contribution_id})
                if pts > 0:
                    conn.execute(sqlalchemy.text('''
                        UPDATE contribution_points
                        SET points = GREATEST(0, points - :pts)
                        WHERE username = :username
                    '''), {'pts': pts, 'username': contributor})
                conn.commit()
    except Exception as e:
        print(f"Error deleting contribution {contribution_id}: {e}")
        return "An error occurred while deleting the contribution.", 500

    return redirect(url_for('admin.manage_contributions'))


@admin_bp.route('/delete_user/<username>', methods=['POST'])
@login_required
def delete_user(username):
    """Delete a user account and their associated contributions/data."""
    if session.get('username') != 'admin':
        return redirect(url_for('login'))

    if not username or username == 'admin':
        return "Cannot delete admin account.", 400

    try:
        with sql_db.connect() as conn:
            ensure_contribution_tables(conn)
            # Delete ratings on contributions made by this user, then the contributions themselves
            conn.execute(sqlalchemy.text('''
                DELETE FROM contribution_ratings
                WHERE contribution_id IN (
                    SELECT id FROM problem_contributions WHERE username = :username
                )
            '''), {'username': username})
            conn.execute(sqlalchemy.text('''
                DELETE FROM contribution_ratings WHERE username = :username
            '''), {'username': username})
            conn.execute(sqlalchemy.text('''
                DELETE FROM problem_contributions WHERE username = :username
            '''), {'username': username})

            # Clean up user data across user-keyed tables
            for tbl in (
                'contribution_points',
                'leaderboard',
                'weekly_leaderboard',
                'scoreboard',
                'user_fidelity',
                'filters',
                'users',
            ):
                try:
                    conn.execute(sqlalchemy.text(f'DELETE FROM {tbl} WHERE username = :username'), {'username': username})
                except Exception as te:
                    print(f"Note: cleanup of {tbl} for {username}: {te}")

            if username.isalnum():
                try:
                    conn.execute(sqlalchemy.text(f'DROP TABLE IF EXISTS results_{username}'))
                except Exception as de:
                    print(f"Note: dropping results_{username}: {de}")

            conn.commit()
    except Exception as e:
        print(f"Error deleting user {username}: {e}")
        return "An error occurred while deleting the user.", 500

    return redirect(request.referrer or url_for('admin.list_users'))


@admin_bp.route('/topic_coverage', methods=['GET'])
@login_required
def topic_coverage():
    """Admin page showing primary/secondary problem counts per topic leaf and unassigned counts,
    broken down by MATHCOUNTS (sprint/target/team) vs non-MATHCOUNTS (AMC/AIME/Mock)."""
    if session.get('username') != 'admin':
        return redirect(url_for('login'))

    import math_tree
    cfg = math_tree.load_topic_tree_config()
    leaf_ids = list(cfg.get("leaf_ids", []))
    by_id = cfg.get("by_id", {})
    leaf_to_top = cfg.get("leaf_to_top", {})

    stats_by_leaf = {}
    summary = {
        "total": [0, 0, 0],        # [all, mc, non_mc]
        "no_primary": [0, 0, 0],
        "no_secondary": [0, 0, 0],
        "no_any": [0, 0, 0],
    }

    try:
        with sql_db.connect() as conn:
            # 1) Total & unassigned summary
            row_tot = conn.execute(sqlalchemy.text('''
                SELECT
                    COUNT(*),
                    SUM(CASE WHEN LOWER(COALESCE(p.format, '')) IN ('sprint', 'target', 'team') THEN 1 ELSE 0 END),
                    SUM(CASE WHEN LOWER(COALESCE(p.format, '')) NOT IN ('sprint', 'target', 'team') THEN 1 ELSE 0 END)
                FROM problems p
            ''')).fetchone()
            summary["total"] = [int(row_tot[0] or 0), int(row_tot[1] or 0), int(row_tot[2] or 0)]

            row_unassigned = conn.execute(sqlalchemy.text('''
                SELECT
                    SUM(CASE WHEN prim.cnt IS NULL OR prim.cnt = 0 THEN 1 ELSE 0 END),
                    SUM(CASE WHEN (prim.cnt IS NULL OR prim.cnt = 0) AND is_mc = 1 THEN 1 ELSE 0 END),
                    SUM(CASE WHEN (prim.cnt IS NULL OR prim.cnt = 0) AND is_mc = 0 THEN 1 ELSE 0 END),
                    SUM(CASE WHEN sec.cnt IS NULL OR sec.cnt = 0 THEN 1 ELSE 0 END),
                    SUM(CASE WHEN (sec.cnt IS NULL OR sec.cnt = 0) AND is_mc = 1 THEN 1 ELSE 0 END),
                    SUM(CASE WHEN (sec.cnt IS NULL OR sec.cnt = 0) AND is_mc = 0 THEN 1 ELSE 0 END),
                    SUM(CASE WHEN (prim.cnt IS NULL OR prim.cnt = 0) AND (sec.cnt IS NULL OR sec.cnt = 0) THEN 1 ELSE 0 END),
                    SUM(CASE WHEN (prim.cnt IS NULL OR prim.cnt = 0) AND (sec.cnt IS NULL OR sec.cnt = 0) AND is_mc = 1 THEN 1 ELSE 0 END),
                    SUM(CASE WHEN (prim.cnt IS NULL OR prim.cnt = 0) AND (sec.cnt IS NULL OR sec.cnt = 0) AND is_mc = 0 THEN 1 ELSE 0 END)
                FROM (
                    SELECT
                        id,
                        CASE WHEN LOWER(COALESCE(format, '')) IN ('sprint', 'target', 'team') THEN 1 ELSE 0 END AS is_mc
                    FROM problems
                ) p
                LEFT JOIN (
                    SELECT problem_id, COUNT(*) AS cnt FROM problem_topics WHERE is_primary = 1 GROUP BY problem_id
                ) prim ON prim.problem_id = p.id
                LEFT JOIN (
                    SELECT problem_id, COUNT(*) AS cnt FROM problem_topics WHERE is_primary = 0 GROUP BY problem_id
                ) sec ON sec.problem_id = p.id
            ''')).fetchone()
            summary["no_primary"] = [int(row_unassigned[0] or 0), int(row_unassigned[1] or 0), int(row_unassigned[2] or 0)]
            summary["no_secondary"] = [int(row_unassigned[3] or 0), int(row_unassigned[4] or 0), int(row_unassigned[5] or 0)]
            summary["no_any"] = [int(row_unassigned[6] or 0), int(row_unassigned[7] or 0), int(row_unassigned[8] or 0)]

            # 2) Per-leaf primary & secondary counts
            leaf_rows = conn.execute(sqlalchemy.text('''
                SELECT
                    pt.topic_id,
                    SUM(CASE WHEN pt.is_primary = 1 THEN 1 ELSE 0 END) AS p_all,
                    SUM(CASE WHEN pt.is_primary = 1 AND LOWER(COALESCE(p.format, '')) IN ('sprint', 'target', 'team') THEN 1 ELSE 0 END) AS p_mc,
                    SUM(CASE WHEN pt.is_primary = 1 AND LOWER(COALESCE(p.format, '')) NOT IN ('sprint', 'target', 'team') THEN 1 ELSE 0 END) AS p_non,
                    SUM(CASE WHEN pt.is_primary = 0 THEN 1 ELSE 0 END) AS s_all,
                    SUM(CASE WHEN pt.is_primary = 0 AND LOWER(COALESCE(p.format, '')) IN ('sprint', 'target', 'team') THEN 1 ELSE 0 END) AS s_mc,
                    SUM(CASE WHEN pt.is_primary = 0 AND LOWER(COALESCE(p.format, '')) NOT IN ('sprint', 'target', 'team') THEN 1 ELSE 0 END) AS s_non
                FROM problem_topics pt
                JOIN problems p ON p.id = pt.problem_id
                GROUP BY pt.topic_id
            ''')).fetchall()
            for r in leaf_rows:
                stats_by_leaf[r[0]] = tuple(int(x or 0) for x in r[1:])
    except Exception as e:
        print(f"Error computing topic coverage: {e}")
        return f"An error occurred while computing topic coverage: {e}", 500

    # Build ordered table rows (all known tree leaves + any unknown IDs found in DB)
    ordered_ids = list(leaf_ids)
    for tid in sorted(stats_by_leaf):
        if tid not in by_id:
            ordered_ids.append(tid)

    rows = []
    for tid in ordered_ids:
        meta = by_id.get(tid, {})
        top_id = leaf_to_top.get(tid)
        top_meta = by_id.get(top_id, {}) if top_id else {}
        category = top_meta.get("display_name") or top_meta.get("name") or ("Unknown" if tid not in by_id else "")
        leaf_name = meta.get("name") or meta.get("display_name") or tid
        p_all, p_mc, p_non, s_all, s_mc, s_non = stats_by_leaf.get(tid, (0, 0, 0, 0, 0, 0))
        rows.append({
            "category": category,
            "id": tid,
            "name": leaf_name,
            "p_all": p_all, "p_mc": p_mc, "p_non": p_non,
            "s_all": s_all, "s_mc": s_mc, "s_non": s_non,
            "t_all": p_all + s_all,
            "t_mc": p_mc + s_mc,
            "t_non": p_non + s_non,
        })

    return render_template_string('''
        <!doctype html>
        <html lang="en">
        <head>
            <meta charset="utf-8">
            <title>Topic Leaf Coverage</title>
            <style>
                body { font-family: Arial, sans-serif; margin: 20px; background: #f8fafc; color: #1e293b; }
                h1, h2 { margin-bottom: 8px; }
                table { border-collapse: collapse; width: 100%; background: #fff; margin-bottom: 24px; font-size: 13px; }
                th, td { border: 1px solid #cbd5e1; padding: 6px 8px; text-align: right; }
                th { background: #e2e8f0; text-align: center; }
                td.left { text-align: left; }
                td.zero { background: #fef2f2; color: #991b1b; }
                tr:nth-child(even) td { background-color: #f8fafc; }
                tr:nth-child(even) td.zero { background-color: #fee2e2; }
                .summary-table { max-width: 720px; }
                .btn { padding: 7px 14px; border-radius: 5px; border: 1px solid #475569; background: #475569; color: #fff; cursor: pointer; text-decoration: none; display: inline-block; margin-bottom: 16px; }
                code { font-size: 11px; color: #475569; }
            </style>
        </head>
        <body>
            <h1>Topic Leaf Coverage</h1>
            <a class="btn" href="/landing">&larr; Back to Admin Landing</a>

            <h2>Summary &amp; Unassigned Problems</h2>
            <table class="summary-table">
                <thead>
                    <tr>
                        <th style="text-align:left;">Metric</th>
                        <th>Total</th>
                        <th>Mathcounts</th>
                        <th>Non-Mathcounts</th>
                    </tr>
                </thead>
                <tbody>
                    <tr>
                        <td class="left"><strong>Total Problems</strong></td>
                        <td><strong>{{ summary.total[0] }}</strong></td>
                        <td>{{ summary.total[1] }}</td>
                        <td>{{ summary.total[2] }}</td>
                    </tr>
                    <tr>
                        <td class="left">Unassigned Primary</td>
                        <td class="{{ 'zero' if summary.no_primary[0] > 0 else '' }}">{{ summary.no_primary[0] }}</td>
                        <td>{{ summary.no_primary[1] }}</td>
                        <td>{{ summary.no_primary[2] }}</td>
                    </tr>
                    <tr>
                        <td class="left">Unassigned Secondary</td>
                        <td>{{ summary.no_secondary[0] }}</td>
                        <td>{{ summary.no_secondary[1] }}</td>
                        <td>{{ summary.no_secondary[2] }}</td>
                    </tr>
                    <tr>
                        <td class="left">Unassigned Both (Primary &amp; Secondary)</td>
                        <td class="{{ 'zero' if summary.no_any[0] > 0 else '' }}">{{ summary.no_any[0] }}</td>
                        <td>{{ summary.no_any[1] }}</td>
                        <td>{{ summary.no_any[2] }}</td>
                    </tr>
                </tbody>
            </table>

            <h2>Per-Leaf Breakdown ({{ rows|length }} leaves)</h2>
            <table>
                <thead>
                    <tr>
                        <th rowspan="2" style="text-align:left;">Category</th>
                        <th rowspan="2" style="text-align:left;">Leaf</th>
                        <th colspan="3">Primary</th>
                        <th colspan="3">Secondary</th>
                        <th colspan="3">Total (P + S)</th>
                    </tr>
                    <tr>
                        <th>All</th><th>MC</th><th>Non-MC</th>
                        <th>All</th><th>MC</th><th>Non-MC</th>
                        <th>All</th><th>MC</th><th>Non-MC</th>
                    </tr>
                </thead>
                <tbody>
                    {% for r in rows %}
                    <tr>
                        <td class="left">{{ r.category }}</td>
                        <td class="left">{{ r.name }} <br><code>{{ r.id }}</code></td>
                        <td class="{{ 'zero' if r.p_all == 0 else '' }}">{{ r.p_all }}</td>
                        <td class="{{ 'zero' if r.p_mc == 0 else '' }}">{{ r.p_mc }}</td>
                        <td class="{{ 'zero' if r.p_non == 0 else '' }}">{{ r.p_non }}</td>
                        <td class="{{ 'zero' if r.s_all == 0 else '' }}">{{ r.s_all }}</td>
                        <td class="{{ 'zero' if r.s_mc == 0 else '' }}">{{ r.s_mc }}</td>
                        <td class="{{ 'zero' if r.s_non == 0 else '' }}">{{ r.s_non }}</td>
                        <td class="{{ 'zero' if r.t_all == 0 else '' }}"><strong>{{ r.t_all }}</strong></td>
                        <td>{{ r.t_mc }}</td>
                        <td class="{{ 'zero' if r.t_non == 0 else '' }}">{{ r.t_non }}</td>
                    </tr>
                    {% endfor %}
                </tbody>
            </table>
        </body>
        </html>
    ''', summary=summary, rows=rows)
