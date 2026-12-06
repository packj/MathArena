from flask import Blueprint, render_template_string, request, redirect, url_for, session, render_template
import sqlalchemy
from utils import (
    login_required,
    get_sorted_tag_set,
    award_contribution_points,
    calculate_regular_points,
    contains_inappropriate_language,
    ensure_contribution_tables,
    CONTRIBUTION_SCALING_FACTOR,
)
from db_aws import sql_db

contrib_bp = Blueprint('contrib', __name__)  # Create a Blueprint 

@contrib_bp.route('/recommend_classification/<int:problem_id>', methods=['GET', 'POST'])
@login_required
def recommend_classification(problem_id):
    classifications = ['Arithmetic', 'Statistics', 'Number Theory', 'Algebra', 'Probability and Counting', 'Geometry', 'None']
    if request.method == 'POST':
        selected_classification = request.form.get('classification')
        if selected_classification:
            try:
                with sql_db.connect() as conn:
                    conn.execute(sqlalchemy.text('''
                        INSERT INTO recommendations (problem_id, username, classification)
                        VALUES (:problem_id, :username, :classification)
                    '''), {
                        'problem_id': problem_id,
                        'username': session.get('username'),
                        'classification': selected_classification
                    })
                    conn.commit()
                return redirect(url_for('display_problem'))
            except Exception as e:
                print(f"Error saving recommendation: {e}")
                return "An error occurred while saving the recommendation."
    return render_template('recommend_classification.html', classifications=classifications)

@contrib_bp.route('/recommend_tags/<int:problem_id>', methods=['GET', 'POST'])
@login_required
def recommend_tags(problem_id):
    try:
        with sql_db.connect() as conn:
            # Fetch the problem details for the current ID
            problem_query = '''
                SELECT question_ref FROM problems WHERE id = :id
            '''
            problem = conn.execute(sqlalchemy.text(problem_query), {'id': problem_id}).fetchone()

            if not problem:
                return "Problem not found."

            Q_name = problem[0].replace('Questions/', '')
            Q_url = url_for('serve_image', image_type='Questions', image_name=Q_name)

            tags = get_sorted_tag_set(sql_db)

            if request.method == 'POST':
                # Collect selected tags and new tags
                selected_tags = request.form.getlist('tags')
                new_tags = request.form.get('new_tags', '').strip()

                # Add new tags to the selected tags list
                if new_tags:
                    selected_tags.extend(tag.strip() for tag in new_tags.split(',') if tag.strip())

                # Convert tags to a comma-separated string
                tag_string = ','.join(selected_tags)

                # Insert the recommendation into the database
                conn.execute(sqlalchemy.text('''
                    INSERT INTO tag_recommendations (problem_id, username, tags)
                    VALUES (:problem_id, :username, :tags)
                '''), {
                    'problem_id': problem_id,
                    'username': session.get('username'),
                    'tags': tag_string
                })
                conn.commit()

                return redirect(url_for('display_problem'))

    except Exception as e:
        print(f"Error during recommend tags: {e}")
        return "An error occurred while recommending tags."

    return render_template('recommend_tags.html', Q_url=Q_url, tags=tags)

@contrib_bp.route('/suggestions', methods=['GET', 'POST'])
@login_required
def suggestions():
    """
    Handle user suggestions for improving the website.
    """
    if request.method == 'POST':
        suggestion_text = request.form.get('suggestion_text', '').strip()
        if suggestion_text:
            try:
                with sql_db.connect() as conn:
                    # Create the suggestions table if it doesn't exist
                    conn.execute(sqlalchemy.text('''
                        CREATE TABLE IF NOT EXISTS suggestions (
                            id INT AUTO_INCREMENT PRIMARY KEY,
                            username VARCHAR(255) NOT NULL,
                            suggestion_text TEXT NOT NULL,
                            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                        )
                    '''))

                    # Insert the suggestion into the table
                    conn.execute(sqlalchemy.text('''
                        INSERT INTO suggestions (username, suggestion_text)
                        VALUES (:username, :suggestion_text)
                    '''), {
                        'username': session.get('username'),
                        'suggestion_text': suggestion_text
                    })

                    conn.commit()
                return redirect(url_for('landing'))
            except Exception as e:
                print(f"Error saving suggestion: {e}")
                return "An error occurred while submitting your suggestion."

    return render_template_string('''
        <!doctype html>
        <title>Suggestions</title>
        <h1>Suggestions</h1>
        <form method="post">
            <label for="suggestion_text">Your Suggestion:</label><br>
            <textarea id="suggestion_text" name="suggestion_text" rows="10" cols="50" required></textarea><br><br>
            <input type="submit" value="Submit Suggestion">
        </form>
        <br>
        <button onclick="window.location.href='/landing'">Cancel</button>
    ''')


@contrib_bp.route('/recommend_link/<int:problem_id>', methods=['GET', 'POST'])
@login_required
def recommend_link(problem_id):
    if request.method == 'POST':
        suggested_link = request.form.get('suggested_link', '').strip()
        if suggested_link:
            try:
                with sql_db.connect() as conn:
                    # Create the suggested_links table if it doesn't exist
                    conn.execute(sqlalchemy.text('''
                        CREATE TABLE IF NOT EXISTS suggested_links (
                            id INT AUTO_INCREMENT PRIMARY KEY,
                            problem_id INT NOT NULL,
                            username VARCHAR(255) NOT NULL,
                            suggested_link TEXT NOT NULL,
                            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                        )
                    '''))

                    # Insert the suggested link into the table
                    conn.execute(sqlalchemy.text('''
                        INSERT INTO suggested_links (problem_id, username, suggested_link)
                        VALUES (:problem_id, :username, :suggested_link)
                    '''), {
                        'problem_id': problem_id,
                        'username': session.get('username'),
                        'suggested_link': suggested_link
                    })

                    conn.commit()
                return redirect(url_for('display_problem'))
            except Exception as e:
                print(f"Error saving suggested link: {e}")
                return "An error occurred while submitting the suggested link."

    return render_template_string('''
        <!doctype html>
        <title>Recommend Link</title>
        <h1>Recommend Link</h1>
        <form method="post">
            <label for="suggested_link">Enter the link:</label><br>
            <input type="url" id="suggested_link" name="suggested_link" required style="width: 100%;"><br><br>
            <input type="submit" value="Submit Recommendation">
        </form>
        <br>
        <button onclick="window.location.href='/display_problem'">Cancel</button>
    ''')


@contrib_bp.route('/report_problem/<int:problem_id>', methods=['GET', 'POST'])
@login_required
def report_problem(problem_id):
    if request.method == 'POST':
        report_text = request.form.get('report_text', '').strip()
        if report_text:
            try:
                with sql_db.connect() as conn:
                    # Create the problem_reports table if it doesn't exist
                    conn.execute(sqlalchemy.text('''
                        CREATE TABLE IF NOT EXISTS problem_reports (
                            id INT AUTO_INCREMENT PRIMARY KEY,
                            username VARCHAR(255) NOT NULL,
                            problem_id INT NOT NULL,
                            report_text TEXT NOT NULL,
                            date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                        )
                    '''))

                    # Insert the report into the table
                    conn.execute(sqlalchemy.text('''
                        INSERT INTO problem_reports (username, problem_id, report_text)
                        VALUES (:username, :problem_id, :report_text)
                    '''), {
                        'username': session.get('username'),
                        'problem_id': problem_id,
                        'report_text': report_text
                    })

                    conn.commit()
                return redirect(url_for('display_problem'))
            except Exception as e:
                print(f"Error saving problem report: {e}")
                return "An error occurred while submitting the problem report."

    return render_template_string('''
        <!doctype html>
        <title>Report Problem</title>
        <h1>Report Problem</h1>
        <form method="post">
            <label for="report_text">Describe the issue:</label><br>
            <textarea id="report_text" name="report_text" rows="10" cols="50" required></textarea><br><br>
            <input type="submit" value="Submit Report">
        </form>
        <br>
        <button onclick="window.location.href='/display_problem'">Cancel</button>
    ''')


def _handle_add_contribution(problem_id, contrib_type):
    """Shared handler for adding a user hint or solution to a problem."""
    label = 'Hint' if contrib_type == 'hint' else 'Solution'
    error_message = None
    content = ''

    try:
        with sql_db.connect() as conn:
            ensure_contribution_tables(conn)
            problem = conn.execute(sqlalchemy.text('''
                SELECT question_ref, question_number, level, format, answer_ref
                FROM problems WHERE id = :id
            '''), {'id': problem_id}).fetchone()

            if not problem:
                return "Problem not found."

            Q_name = problem[0].replace('Questions/', '')
            Q_url = url_for('serve_image', image_type='Questions', image_name=Q_name)
            A_name = problem[4].replace('Answers/', '') if problem[4] else None
            A_url = url_for('serve_image', image_type='Answers', image_name=A_name) if A_name else None
            question_number, level, problem_format = problem[1], problem[2], problem[3]

            regular_points = calculate_regular_points(question_number, level, problem_format, button_factor=2)
            potential_points = round(regular_points * CONTRIBUTION_SCALING_FACTOR)

            viewed_answers = list(session.get('viewed_answers', []))
            viewed_solutions = list(session.get('viewed_solutions', []))
            answer_revealed = (problem_id in viewed_answers) or (problem_id in viewed_solutions)

            if request.method == 'POST':
                action = request.form.get('action', 'submit')
                if action == 'reveal_answer':
                    content = request.form.get('content', '')
                    if problem_id not in viewed_answers:
                        viewed_answers.append(problem_id)
                        session['viewed_answers'] = viewed_answers
                    answer_revealed = True
                else:
                    content = request.form.get('content', '').strip()
                    if not content:
                        error_message = f"Please enter a {contrib_type} before submitting."
                    elif contains_inappropriate_language(content):
                        error_message = "Please edit this post to ensure the language is appropriate"
                    else:
                        username = session.get('username')
                        conn.execute(sqlalchemy.text('''
                            INSERT INTO problem_contributions (problem_id, username, contribution_type, content, points_awarded)
                            VALUES (:problem_id, :username, :contribution_type, :content, :points_awarded)
                        '''), {
                            'problem_id': problem_id,
                            'username': username,
                            'contribution_type': contrib_type,
                            'content': content,
                            'points_awarded': potential_points
                        })
                        conn.commit()
                        award_contribution_points(sql_db, username, potential_points)
                        session['contrib_success_message'] = (
                            f"Thank you! Your {contrib_type} has been posted and you earned "
                            f"{potential_points} contribution points."
                        )
                        return redirect(url_for('display_problem'))
    except Exception as e:
        print(f"Error saving {contrib_type}: {e}")
        return f"An error occurred while submitting your {contrib_type}."

    return render_template_string('''
        <!doctype html>
        <html>
        <head>
            <title>Add {{ label }}</title>
            <style>
                body { background-color: #dce6f1; font-family: Arial, sans-serif; margin: 20px; text-align: center; }
                .container { max-width: 750px; margin: auto; background: white; padding: 25px; border-radius: 8px; box-shadow: 0 4px 10px rgba(0,0,0,0.1); }
                textarea { width: 95%; padding: 10px; font-size: 15px; border-radius: 5px; border: 1px solid #ccc; }
                button, input[type="submit"] { padding: 10px 20px; font-size: 16px; border: none; border-radius: 5px; cursor: pointer; margin: 8px; }
                .submit-btn { background-color: #2e7d32; color: white; }
                .cancel-btn { background-color: #a2b9bc; color: #333; }
                .answer-btn { background-color: #7da6d0; color: #333; }
                .answer-box { background-color: #f8f9fa; border: 1px solid #ddd; border-radius: 6px; padding: 12px; margin: 12px auto 18px; }
                .answer-note { color: #c0392b; font-size: 13px; font-weight: bold; margin-top: 6px; }
                .error-msg { color: #c0392b; font-weight: bold; margin: 12px 0; }
            </style>
        </head>
        <body>
            <div class="container">
                <h1>Add {{ label }}</h1>
                <p>You will earn <strong>{{ potential_points }}</strong> contribution points when you post this {{ contrib_type }}.</p>
                <img src="{{ Q_url }}" alt="Problem Image" style="max-width: 100%; margin-bottom: 15px;">
                {% if error_message %}
                <p class="error-msg">{{ error_message }}</p>
                {% endif %}
                <form method="post">
                    {% if A_url %}
                        {% if answer_revealed %}
                        <div class="answer-box">
                            <p style="margin: 0 0 8px;"><strong>Correct Answer:</strong></p>
                            <img src="{{ A_url }}" alt="Correct Answer" style="max-width: 100%;">
                            <p class="answer-note">Note: Since you viewed the answer, you will receive 0 points if you go back and solve this problem.</p>
                        </div>
                        {% else %}
                        <div style="margin-bottom: 15px;">
                            <button type="submit" name="action" value="reveal_answer" formnovalidate class="answer-btn">Show Correct Answer</button>
                            <div style="font-size: 12px; color: #666;">(Viewing the answer will set problem solve points to 0 if you go back and solve it.)</div>
                        </div>
                        {% endif %}
                    {% endif %}
                    <label for="content"><strong>Your {{ label }}:</strong></label><br><br>
                    <textarea id="content" name="content" rows="8" required>{{ content }}</textarea><br><br>
                    <input type="submit" class="submit-btn" value="Submit {{ label }}">
                    <button type="button" class="cancel-btn" onclick="window.location.href='/display_problem'">Cancel</button>
                </form>
            </div>
        </body>
        </html>
    ''', label=label, contrib_type=contrib_type, Q_url=Q_url, A_url=A_url,
        answer_revealed=answer_revealed, potential_points=potential_points,
        error_message=error_message, content=content)


@contrib_bp.route('/add_hint/<int:problem_id>', methods=['GET', 'POST'])
@login_required
def add_hint(problem_id):
    return _handle_add_contribution(problem_id, 'hint')


@contrib_bp.route('/add_solution/<int:problem_id>', methods=['GET', 'POST'])
@login_required
def add_solution(problem_id):
    return _handle_add_contribution(problem_id, 'solution')


@contrib_bp.route('/view/<int:contribution_id>', methods=['GET', 'POST'])
@login_required
def view_contribution(contribution_id):
    try:
        with sql_db.connect() as conn:
            ensure_contribution_tables(conn)
            row = conn.execute(sqlalchemy.text('''
                SELECT id, problem_id, contribution_type
                FROM problem_contributions
                WHERE id = :id
            '''), {'id': contribution_id}).fetchone()

            if not row:
                return "Contribution not found.", 404

            contrib_id, problem_id, contrib_type = row[0], row[1], row[2]
            if contrib_type == 'hint':
                viewed = list(session.get('viewed_hints', []))
                if problem_id not in viewed:
                    viewed.append(problem_id)
                session['viewed_hints'] = viewed
                session['active_hint_id'] = contrib_id
            else:
                viewed = list(session.get('viewed_solutions', []))
                if problem_id not in viewed:
                    viewed.append(problem_id)
                session['viewed_solutions'] = viewed
                session['active_solution_id'] = contrib_id
    except Exception as e:
        print(f"Error viewing contribution: {e}")
        return "An error occurred while loading the contribution."

    return redirect(url_for('display_problem'))


@contrib_bp.route('/rate/<int:contribution_id>', methods=['POST'])
@login_required
def rate_contribution(contribution_id):
    rating = request.form.get('rating', type=int)
    if rating not in (1, 2, 3, 4, 5):
        return redirect(url_for('display_problem'))

    username = session.get('username')
    try:
        with sql_db.connect() as conn:
            ensure_contribution_tables(conn)
            exists = conn.execute(sqlalchemy.text('''
                SELECT id FROM problem_contributions WHERE id = :id
            '''), {'id': contribution_id}).fetchone()
            if exists:
                conn.execute(sqlalchemy.text('''
                    INSERT INTO contribution_ratings (contribution_id, username, rating)
                    VALUES (:contribution_id, :username, :rating)
                    ON DUPLICATE KEY UPDATE rating = :rating
                '''), {
                    'contribution_id': contribution_id,
                    'username': username,
                    'rating': rating
                })
                conn.commit()
                session['contrib_success_message'] = f"Thank you for rating ({rating}/5 stars)!"
    except Exception as e:
        print(f"Error rating contribution: {e}")

    return redirect(url_for('display_problem'))
