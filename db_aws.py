import sqlalchemy
import pymysql # Ensure pymysql is imported for direct connection
from sqlalchemy.pool import NullPool # Import NullPool for direct connections
import yaml # Import yaml for reading config file
import bcrypt  # Password hashing

def load_db_config():
    """Loads database configuration from config.yaml."""
    with open('config.yaml', 'r') as file:
        config = yaml.safe_load(file)
    return config['database']

import os
password = os.environ.get("MATHARENA_DB_PASSWORD")

db_config = load_db_config()

host = db_config['host']
port = db_config['port']
user = db_config['user']
#password = db_config['password']       # Now in environment
db_name = db_config['db_name']

sql_db = None

def init_connection_pool() -> sqlalchemy.engine.base.Engine:
    """Sets up connection pool for the app using AWS RDS."""
    global sql_db
    try:
        # Construct the connection string for SQLAlchemy
        # Using pymysql as the driver
        db_connection_str = (
            f"mysql+pymysql://{user}:{password}@{host}:{port}/{db_name}"
        )
        
        # Create the SQLAlchemy engine
        # Using NullPool because AWS RDS connections are typically managed by the application
        # or a connection proxy, and we don't want SQLAlchemy to manage a pool itself
        sql_db = sqlalchemy.create_engine(
            db_connection_str,
            poolclass=NullPool, # Use NullPool for direct connections
            pool_pre_ping=True # Optional: test connections before use
        )

        # Test the connection
        with sql_db.connect() as conn:
            conn.execute(sqlalchemy.text("SELECT 1"))
        print("Successfully connected to database.")
    except:
        print("Error connecting to database.")

    print("Connection pool initialized successfully for local db.")
    return sql_db

def create_all_tables(sql_db: sqlalchemy.engine.base.Engine):
    """Creates all necessary database tables if they do not already exist."""
    try:
        with sql_db.connect() as conn:
            conn.execute(sqlalchemy.text('''
                CREATE TABLE IF NOT EXISTS rooms (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    room_state ENUM('empty', 'init', 'setup', 'joinable', 'busy') NOT NULL DEFAULT 'empty',
                    collaborative BOOLEAN,
                    filter_name VARCHAR(255),
                    time_limit INT,
                    start_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_state_change TIMESTAMP NULL DEFAULT NULL,
                    live_scoreboard BOOLEAN )
            '''))
            conn.commit()
            # Migrate existing tables: add 'init' to ENUM and add last_state_change if missing
            try:
                conn.execute(sqlalchemy.text(
                    "ALTER TABLE rooms MODIFY COLUMN room_state "
                    "ENUM('empty', 'init', 'setup', 'joinable', 'busy') NOT NULL DEFAULT 'empty'"
                ))
                conn.commit()
            except Exception:
                pass  # Column already has correct type
            try:
                conn.execute(sqlalchemy.text(
                    'ALTER TABLE rooms ADD COLUMN last_state_change TIMESTAMP NULL DEFAULT NULL'
                ))
                conn.commit()
            except Exception:
                pass  # Column already exists
            try:
                conn.execute(sqlalchemy.text(
                    "ALTER TABLE rooms ADD COLUMN mode VARCHAR(50) DEFAULT 'competitive'"
                ))
                conn.commit()
            except Exception:
                pass  # Column already exists

            # Check if the rooms table is empty and populate it if necessary
            result = conn.execute(sqlalchemy.text("SELECT COUNT(*) FROM rooms")).scalar()
            if result == 0:
                for i in range(1, 6):
                    conn.execute(sqlalchemy.text(
                        "INSERT INTO rooms (id, room_state) VALUES (:id, 'empty')"
                    ), {'id': i})
                conn.commit()
        # print("Rooms table ensured in the database.") # Removed redundant print
    except Exception as e:
        print(f"Error creating rooms table: {e}")
        raise # Re-raise the exception

    try:
        with sql_db.connect() as conn:
            conn.execute(sqlalchemy.text('''
                CREATE TABLE IF NOT EXISTS room1 (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    username VARCHAR(255) NOT NULL,
                    score FLOAT DEFAULT 0,
                    claimed_problem_indices TEXT,
                    last_active_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            '''))
            conn.commit()
            conn.execute(sqlalchemy.text('''
                CREATE TABLE IF NOT EXISTS room2 (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    username VARCHAR(255) NOT NULL,
                    score FLOAT DEFAULT 0,
                    claimed_problem_indices TEXT,
                    last_active_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            '''))
            conn.commit()
            conn.execute(sqlalchemy.text('''
                CREATE TABLE IF NOT EXISTS room3 (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    username VARCHAR(255) NOT NULL,
                    score FLOAT DEFAULT 0,
                    claimed_problem_indices TEXT,
                    last_active_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            '''))
            conn.commit()
            conn.execute(sqlalchemy.text('''
                CREATE TABLE IF NOT EXISTS room4 (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    username VARCHAR(255) NOT NULL,
                    score FLOAT DEFAULT 0,
                    claimed_problem_indices TEXT,
                    last_active_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            '''))
            conn.commit()
            conn.execute(sqlalchemy.text('''
                CREATE TABLE IF NOT EXISTS room5 (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    username VARCHAR(255) NOT NULL,
                    score FLOAT DEFAULT 0,
                    claimed_problem_indices TEXT,
                    last_active_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            '''))
            conn.commit()
        # print("Room tables ensured in the database.") # Removed redundant print
    except Exception as e:
        print(f"Error creating room tables: {e}")
        raise # Re-raise the exception

    try:
        with sql_db.connect() as conn:
            conn.execute(sqlalchemy.text('''
                CREATE TABLE IF NOT EXISTS arena (
                    username VARCHAR(255) PRIMARY KEY,
                    in_room BOOLEAN,
                    last_active_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    room_id INT,
                    FOREIGN KEY (room_id) REFERENCES rooms(id)
                )
            '''))
            conn.commit()
        # print("Arena table ensured in the database.") # Removed redundant print
    except Exception as e:
        print(f"Error creating arena table: {e}")
        raise # Re-raise the exception

    try:
        with sql_db.connect() as conn:
            conn.execute(sqlalchemy.text('''
                CREATE TABLE IF NOT EXISTS users (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    username VARCHAR(255) NOT NULL UNIQUE,
                    password VARCHAR(255) NOT NULL,
                    first_name VARCHAR(255),
                    last_name VARCHAR(255),
                    grade VARCHAR(50),
                    school VARCHAR(255),
                    email VARCHAR(255),
                    note TEXT,
                    temp_password TEXT,
                    approved BOOLEAN DEFAULT FALSE
                )
            '''))
            conn.commit()
        # print("Users table ensured in the database.") # Removed redundant print
    except Exception as e:
        print(f"Error creating users table: {e}")
        raise # Re-raise the exception

    try:
        with sql_db.connect() as conn:
            conn.execute(sqlalchemy.text('''
                INSERT IGNORE INTO users (username, password, first_name, last_name, grade, school, email, note, temp_password, approved)
                VALUES (:username, :password, :first_name, :last_name, :grade, :school, :email, :note, :temp_password, :approved)
            '''), {
                'username': 'admin',
                'password': 'admin',
                'first_name': '',
                'last_name': '',
                'grade': '',
                'school': '',
                'email': '',
                'note': '',
                'temp_password': None,
                'approved': True
            })
            conn.commit()
        # print("Admin user ensured in the database.") # Removed redundant print
    except Exception as e:
        print(f"Error ensuring admin user: {e}")

    try:
        with sql_db.connect() as conn:
            conn.execute(sqlalchemy.text('''
                CREATE TABLE IF NOT EXISTS filters (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    username VARCHAR(255) UNIQUE NOT NULL,
                    start_year INT,
                    end_year INT,
                    formats TEXT,
                    levels TEXT,
                    classifications TEXT,
                    tags TEXT,
                    start_question INT,
                    end_question INT,
                    shuffle BOOLEAN
                )
            '''))
            conn.commit()
        # print("Filters table ensured in the database.") # Removed redundant print
    except Exception as e:
        print(f"Error creating filters table: {e}")
        raise # Re-raise the exception

    try:
        with sql_db.connect() as conn:
            conn.execute(sqlalchemy.text('''
                CREATE TABLE IF NOT EXISTS problems (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    classification VARCHAR(255),
                    link TEXT,
                    tags TEXT,
                    question_ref VARCHAR(255),
                    answer_ref VARCHAR(255),
                    year INT,
                    level VARCHAR(255),
                    format VARCHAR(255),
                    question_number INT,
                    true_answer TEXT,
                    accepted_answers TEXT
                )
            '''))
            conn.commit()
        # print("Problems table ensured in the database.") # Removed redundant print
    except Exception as e:
        print(f"Error creating problems table: {e}")
        raise # Re-raise the exception

    try:
        with sql_db.connect() as conn:
            conn.execute(sqlalchemy.text('''
                CREATE TABLE IF NOT EXISTS tag_recommendations (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    problem_id INT NOT NULL,
                    username VARCHAR(255) NOT NULL,
                    tags TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            '''))
            conn.commit()
        # print("Tag recommendations table ensured in the database.") # Removed redundant print
    except Exception as e:
        print(f"Error creating tag_recommendations table: {e}")
        raise # Re-raise the exception

    try:
        with sql_db.connect() as conn:
            conn.execute(sqlalchemy.text('''
                CREATE TABLE IF NOT EXISTS recommendations (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    problem_id INT NOT NULL,
                    username VARCHAR(255) NOT NULL,
                    classification VARCHAR(255) NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            '''))
            conn.commit()
        # print("Recommendations table ensured in the database.") # Removed redundant print
    except Exception as e:
        print(f"Error creating recommendations table: {e}")
        raise # Re-raise the exception

    try:
        with sql_db.connect() as conn:
            conn.execute(sqlalchemy.text('''
                CREATE TABLE IF NOT EXISTS problem_reports (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    username VARCHAR(255) NOT NULL,
                    problem_id INT NOT NULL,
                    report_text TEXT NOT NULL,
                    date TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            '''))
            conn.commit()
        # print("Problem reports table ensured in the database.") # Removed redundant print
    except Exception as e:
        print(f"Error creating problem_reports table: {e}")
        raise # Re-raise the exception

    try:
        with sql_db.connect() as conn:
            conn.execute(sqlalchemy.text('''
                CREATE TABLE IF NOT EXISTS suggested_links (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    problem_id INT NOT NULL,
                    username VARCHAR(255) NOT NULL,
                    suggested_link TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            '''))
            conn.commit()
        # print("Suggested links table ensured in the database.") # Removed redundant print
    except Exception as e:
        print(f"Error creating suggested_links table: {e}")
        raise # Re-raise the exception

    try:
        with sql_db.connect() as conn:
            conn.execute(sqlalchemy.text('''
                CREATE TABLE IF NOT EXISTS suggestions (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    username VARCHAR(255) NOT NULL,
                    suggestion_text TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            '''))
            conn.commit()
        # print("Suggestions table ensured in the database.") # Removed redundant print
    except Exception as e:
        print(f"Error creating suggestions table: {e}")
        raise # Re-raise the exception

    try:
        with sql_db.connect() as conn:
            conn.execute(sqlalchemy.text('''
                CREATE TABLE IF NOT EXISTS scoreboard (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    username VARCHAR(255) NOT NULL,
                    codename VARCHAR(255) NOT NULL,
                    points FLOAT NOT NULL
                )
            '''))
            conn.commit()
        # print("Scoreboard table ensured in the database.") # Removed redundant print
    except Exception as e:
        print(f"Error creating scoreboard table: {e}")
        raise # Re-raise the exception

    try:
        with sql_db.connect() as conn:
            conn.execute(sqlalchemy.text('''
                CREATE TABLE IF NOT EXISTS leaderboard (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    username VARCHAR(255) NOT NULL UNIQUE,
                    points FLOAT NOT NULL DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
                )
            '''))
            conn.commit()
        # print("Leaderboard table ensured in the database.") # Removed redundant print
    except Exception as e:
        print(f"Error creating leaderboard table: {e}")
        raise # Re-raise the exception

    try:
        with sql_db.connect() as conn:
            conn.execute(sqlalchemy.text('''
                CREATE TABLE IF NOT EXISTS weekly_leaderboard (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    username VARCHAR(255) NOT NULL UNIQUE,
                    points FLOAT NOT NULL DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
                )
            '''))
            conn.execute(sqlalchemy.text('''
                CREATE TABLE IF NOT EXISTS weekly_podium (
                    rank_pos INT PRIMARY KEY,
                    username VARCHAR(255) NULL,
                    score FLOAT NOT NULL DEFAULT 0,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
                )
            '''))
            conn.execute(sqlalchemy.text('''
                CREATE TABLE IF NOT EXISTS weekly_reset_meta (
                    id INT PRIMARY KEY,
                    last_reset_time VARCHAR(64) NOT NULL
                )
            '''))
            for r in (1, 2, 3):
                conn.execute(sqlalchemy.text('''
                    INSERT IGNORE INTO weekly_podium (rank_pos, username, score)
                    VALUES (:r, NULL, 0)
                '''), {'r': r})
            conn.commit()
    except Exception as e:
        print(f"Error creating weekly leaderboard tables: {e}")
        raise

    try:
        with sql_db.connect() as conn:
            conn.execute(sqlalchemy.text('''
                CREATE TABLE IF NOT EXISTS contribution_points (
                    username VARCHAR(255) PRIMARY KEY,
                    points INT DEFAULT NULL
                )
            '''))
            conn.execute(sqlalchemy.text('''
                CREATE TABLE IF NOT EXISTS room_demo_requests (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    room_id INT NOT NULL,
                    problem_id INT NOT NULL,
                    username VARCHAR(255) NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE KEY unique_room_prob_user (room_id, problem_id, username)
                )
            '''))
            conn.execute(sqlalchemy.text('''
                CREATE TABLE IF NOT EXISTS room_problem_solvers (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    room_id INT NOT NULL,
                    problem_id INT NOT NULL,
                    username VARCHAR(255) NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    UNIQUE KEY unique_room_prob_solver (room_id, problem_id, username)
                )
            '''))
            conn.execute(sqlalchemy.text('''
                CREATE TABLE IF NOT EXISTS problem_contributions (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    problem_id INT NOT NULL,
                    username VARCHAR(255) NOT NULL,
                    contribution_type VARCHAR(20) NOT NULL,
                    content TEXT NOT NULL,
                    points_awarded INT NOT NULL DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    INDEX idx_prob_type (problem_id, contribution_type)
                )
            '''))
            conn.execute(sqlalchemy.text('''
                CREATE TABLE IF NOT EXISTS contribution_ratings (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    contribution_id INT NOT NULL,
                    username VARCHAR(255) NOT NULL,
                    rating INT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                    UNIQUE KEY unique_contrib_user (contribution_id, username)
                )
            '''))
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
            conn.commit()
        # print("Contribution points table ensured in the database.") # Removed redundant print
    except Exception as e:
        print(f"Error creating contribution_points table: {e}")
        raise # Re-raise the exception

    try:
        with sql_db.connect() as conn:
            conn.execute(sqlalchemy.text('''
                CREATE TABLE IF NOT EXISTS user_fidelity (
                    username VARCHAR(255) PRIMARY KEY,
                    accept_count INT DEFAULT 0,
                    reject_count INT DEFAULT 0
                )
            '''))
            conn.commit()
        # print("User fidelity table ensured in the database.") # Removed redundant print
    except Exception as e:
        print(f"Error creating user_fidelity table: {e}")
        raise # Re-raise the exception

    try:
        with sql_db.connect() as conn:
            conn.execute(sqlalchemy.text('''
                CREATE TABLE IF NOT EXISTS accepted_suggestions (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    username VARCHAR(255) NOT NULL,
                    suggestion_text TEXT NOT NULL,
                    accepted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            '''))
            conn.commit()
        # print("Accepted suggestions table ensured in the database.") # Removed redundant print
    except Exception as e:
        print(f"Error creating accepted_suggestions table: {e}")
        raise # Re-raise the exception

    try:
        with sql_db.connect() as conn:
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
            conn.commit()
        # print("Resolved reports table ensured in the database.") # Removed redundant print
    except Exception as e:
        print(f"Error creating resolved_reports table: {e}")
        raise # Re-raise the exception

    try:
        with sql_db.connect() as conn:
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
            conn.commit()
        # print("Rejected reports table ensured in the database.") # Removed redundant print
    except Exception as e:
        print(f"Error creating rejected_reports table: {e}")
        raise # Re-raise the exception

def get_users_in_room(sql_db, room_id):
    try:
        room_num = int(room_id)
    except (TypeError, ValueError):
        return []
    if room_num not in (1, 2, 3, 4, 5):
        return []
    room_table_name = f"room{room_num}"
    with sql_db.connect() as conn:
        result = conn.execute(sqlalchemy.text(f'''
            SELECT username FROM {room_table_name}
        ''')).fetchall()
        
        if result:
            users = [row[0] for row in result]  # Extract usernames from the result
            return users
        else:
            return []


def ensure_playlists_table(sql_db):
    """Ensures the playlists table exists. Safe to call at startup on existing DBs."""
    try:
        with sql_db.connect() as conn:
            conn.execute(sqlalchemy.text('''
                CREATE TABLE IF NOT EXISTS playlists (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    name VARCHAR(255) NOT NULL UNIQUE,
                    description TEXT,
                    created_by VARCHAR(255) NOT NULL,
                    problem_ids TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
                )
            '''))
            conn.commit()
    except Exception as e:
        print(f"Error ensuring playlists table: {e}")


def ensure_accepted_answers_column(sql_db):
    """Ensures the accepted_answers column exists in the problems table."""
    try:
        with sql_db.connect() as conn:
            result = conn.execute(sqlalchemy.text("SHOW COLUMNS FROM problems LIKE 'accepted_answers'")).fetchone()
            if not result:
                conn.execute(sqlalchemy.text("ALTER TABLE problems ADD COLUMN accepted_answers TEXT"))
                conn.commit()
    except Exception as e:
        print(f"Error ensuring accepted_answers column: {e}")


def ensure_rating_columns(sql_db):
    """Ensures rating columns exist on users and problems, and backfills initial hardness."""
    user_columns = [
        ("rating", "FLOAT NOT NULL DEFAULT 50.0"),
        ("rating_attempts", "INT NOT NULL DEFAULT 0"),
        ("assessment_completed", "BOOLEAN NOT NULL DEFAULT FALSE"),
    ]
    problem_columns = [
        ("initial_hardness", "FLOAT DEFAULT NULL"),
        ("hardness", "FLOAT DEFAULT NULL"),
    ]
    try:
        with sql_db.connect() as conn:
            for col_name, col_def in user_columns:
                exists = conn.execute(
                    sqlalchemy.text(f"SHOW COLUMNS FROM users LIKE '{col_name}'")
                ).fetchone()
                if not exists:
                    conn.execute(sqlalchemy.text(f"ALTER TABLE users ADD COLUMN {col_name} {col_def}"))
                    conn.commit()
                elif col_name == "rating" and str(exists[4]) in ("100", "100.0"):
                    conn.execute(
                        sqlalchemy.text("ALTER TABLE users MODIFY COLUMN rating FLOAT NOT NULL DEFAULT 50.0")
                    )
                    conn.commit()

            for col_name, col_def in problem_columns:
                exists = conn.execute(
                    sqlalchemy.text(f"SHOW COLUMNS FROM problems LIKE '{col_name}'")
                ).fetchone()
                if not exists:
                    conn.execute(sqlalchemy.text(f"ALTER TABLE problems ADD COLUMN {col_name} {col_def}"))
                    conn.commit()

            # Backfill initial_hardness / hardness for problems missing them
            missing = conn.execute(
                sqlalchemy.text(
                    "SELECT id, question_number, level, format FROM problems "
                    "WHERE initial_hardness IS NULL OR hardness IS NULL"
                )
            ).fetchall()
            if missing:
                from utils import calculate_regular_points

                for pid, q_num, level, fmt in missing:
                    try:
                        q_int = int(q_num) if q_num is not None else 1
                    except (TypeError, ValueError):
                        q_int = 1
                    init_h = float(calculate_regular_points(q_int, level, fmt, button_factor=2))
                    conn.execute(
                        sqlalchemy.text(
                            "UPDATE problems "
                            "SET initial_hardness = COALESCE(initial_hardness, :init_h), "
                            "    hardness = COALESCE(hardness, :init_h) "
                            "WHERE id = :pid"
                        ),
                        {"init_h": init_h, "pid": pid},
                    )
                conn.commit()
    except Exception as e:
        print(f"Error ensuring rating columns: {e}")


def ensure_rating_history_table(sql_db):
    """Ensures the rating_history audit table exists."""
    try:
        with sql_db.connect() as conn:
            conn.execute(sqlalchemy.text('''
                CREATE TABLE IF NOT EXISTS rating_history (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    username VARCHAR(255) NOT NULL,
                    problem_id INT NOT NULL,
                    old_rating FLOAT NOT NULL,
                    new_rating FLOAT NOT NULL,
                    old_hardness FLOAT NOT NULL,
                    new_hardness FLOAT NOT NULL,
                    outcome FLOAT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    INDEX idx_rating_history_user (username),
                    INDEX idx_rating_history_prob (problem_id)
                )
            '''))
            conn.commit()
    except Exception as e:
        print(f"Error ensuring rating_history table: {e}")


def ensure_topic_columns(sql_db):
    """Ensures `problems.subtopics` column and `problem_topics` join table exist."""
    try:
        with sql_db.connect() as conn:
            exists = conn.execute(
                sqlalchemy.text("SHOW COLUMNS FROM problems LIKE 'subtopics'")
            ).fetchone()
            if not exists:
                conn.execute(sqlalchemy.text("ALTER TABLE problems ADD COLUMN subtopics TEXT DEFAULT NULL"))
                conn.commit()

            conn.execute(sqlalchemy.text('''
                CREATE TABLE IF NOT EXISTS problem_topics (
                    problem_id INT NOT NULL,
                    topic_id VARCHAR(100) NOT NULL,
                    is_primary BOOLEAN NOT NULL DEFAULT FALSE,
                    PRIMARY KEY (problem_id, topic_id),
                    INDEX idx_problem_topics_topic (topic_id)
                )
            '''))
            conn.commit()
    except Exception as e:
        print(f"Error ensuring topic columns/tables: {e}")


def get_max_problem_year(sql_db, default: int = 2026) -> int:
    """Return the maximum problem year in the `problems` table, or `default` on empty/error."""
    try:
        with sql_db.connect() as conn:
            val = conn.execute(sqlalchemy.text("SELECT MAX(CAST(year AS UNSIGNED)) FROM problems")).scalar()
            if val is not None:
                return max(int(val), 2024)
    except Exception as e:
        print(f"Error fetching max problem year: {e}")
    return default


sql_db = init_connection_pool()


# Always ensure all tables and required migrations exist (even on existing databases)
create_all_tables(sql_db)
ensure_playlists_table(sql_db)
ensure_accepted_answers_column(sql_db)
ensure_rating_columns(sql_db)
ensure_rating_history_table(sql_db)
ensure_topic_columns(sql_db)
