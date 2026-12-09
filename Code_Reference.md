## Original Codebase Reference

- **Tech Stack:** Python 3, Flask (`2.2.2`), SQLAlchemy (`2.0.36`) + PyMySQL on AWS RDS (MySQL), AWS S3 (`math-arena-bucket` via `boto3`), Jinja2 HTML templates.
- **Core Application Files:**
  - `main.py`: App entry point, auth (`/register`, `/login`, `/logout`), landing/filters (`/main_landing`, `/setup_filter`, `/launch_training`), solo problem loop (`/display_problem`, `/submit_answer`, `/award_points/<int:button_factor>`), profile (`/profile`, `/profile/<username>`), `/leaderboard`, and S3 image proxy (`/serve_image/<image_type>/<image_name>`).
  - `db_aws.py`: Connection pool (`sql_db`), `create_all_tables(sql_db)`, and `ensure_*` schema migration helpers run at startup.
  - `utils.py`:
    - `calculate_regular_points(question_number, level, problem_format, button_factor=2)`:
      - `level_factors`: `school=1, chapter=2, state=3, national=4`
      - `button_factors`: `0 -> 0` (incorrect / viewed answer or solution), `1 -> 1` (used hint / partial), `2 -> 1.5` (full correct)
      - Base formula: Target uses `[8, 15, 10, 18, 14, 23, 16, 30]`, Team uses `q*3 + 10`, Sprint/other uses `q + 5`, multiplied by `level_factor * button_multiplier`.
      - With `button_factor=2` (full credit), initial problem points range roughly from **9** (School Sprint #1) to **210** (National Sprint #30) and **240** (National Team #10).
    - `fetch_problems_by_filter(sql_db, filter_criteria, room_id=None)`
    - `check_answer_match(...)`, `is_unambiguous_math_answer(...)`, `get_sorted_tag_set(...)`
  - `badges.py`: `get_user_stats(conn, username)`, `evaluate_all_badges(user_stats)`, and badge definitions (`POINT_BADGES`, `STREAK_BADGES`, `DIFFICULTY_BADGES`, `SUBJECT_BADGES`, `CONSISTENCY_BADGES`, `CONTRIBUTION_BADGES`).
  - `arena.py` (`arena_bp`, `/arena`): Competitive & collaborative multiplayer rooms (`rooms`, `room1`–`room5`, `room_problem_solvers`, `room_collaborative_state`).
  - `contributions.py` (`contrib_bp`, `/contrib`): Community hints/solutions, tag recommendations, and classification recommendations.
  - `admin_routes.py` (`admin_bp`, `/admin`), `playlists.py` (`playlists_bp`), `user_logs_routes.py` (`user_logs_bp`).
- **Key Database Tables:**
  - `users`: `id, username, password, first_name, last_name, grade, school, email, note, temp_password, approved`
  - `problems`: `id, classification, link, tags, question_ref, answer_ref, year, level, format, question_number, true_answer, accepted_answers`
    - Existing `classification` values (`main.py:710`, `contributions.py:19`): `'Arithmetic'`, `'Statistics'`, `'Number Theory'`, `'Algebra'`, `'Probability and Counting'`, `'Geometry'`, `'None'`.
    - `tags` are stored as bracketed backtick strings: ``[`Tag1`, `Tag2`]``.
    - Questions and answers are stored as PNG images in S3 (`Questions/...`, `Answers/...`).
  - `results_{username}` (dynamically created per user in `main.py:1131`): `id, problem_id, username, result, user_answer, time`
    - `result` values: `2` = correct (full credit), `1` = correct with hint / partial, `0` = incorrect or viewed answer/solution.
- **Existing Vision/S3 Offline Pipeline Precedent:**
  - See `ANSWER_EXTRACTION_PLAN.md`, `extract_answers.py`, and `apply_extracted_answers.py` for the established pattern of downloading S3 images, calling a Vision LLM in batches with JSONL checkpoints, benchmarking, and applying updates to RDS.

## New features implemented after the above reference:

Feature 1: Adaptive Difficulty & Elo-Like Rating System
Feature 2: Math Tree (Interactive Topic Map & Weakness Explorer)
(The math tree page can be used to launch problems of a chosen topic at a chosen difficulty level)

