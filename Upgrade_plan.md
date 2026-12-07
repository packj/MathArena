# MathArena Upgrade Plan

This document outlines the architecture and implementation plan for two major upgrades to MathArena:
1. **Adaptive Difficulty & Elo-Like Rating System** (problem hardness, user rating, retrospective calibration, 10-problem initial assessment, adaptive practice mode, and rating mastery badges).
2. **Math Tree** (interactive polygon topic map on the user profile for exploring strengths/weaknesses, backed by a canonical topic taxonomy and LLM-vision problem tagging).

---

## 1. Existing Codebase Reference (for Future Sessions)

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

---

## 2. Feature 1: Adaptive Difficulty & Elo-Like Rating System

### 2.1 Goals
- Assign every problem an internal difficulty (`hardness`) that evolves from its point value based on real student outcomes.
- Assign every user a skill `rating` (initialized to `100`) representing the problem hardness at which they have a **50% expected probability** of answering correctly.
- Let new users optionally take a **10-problem adaptive initial assessment** to calibrate their rating quickly.
- Enable **adaptive practice mode** that serves problems near the user's "stretch zone" (challenging without causing frustration).
- Award **rating-based mastery badges**.

### 2.2 Mathematical Model (Elo / 1PL IRT with Spring Regularization)
1. **Expected Probability of Correctness:**
   Given user rating $R_u$ and problem hardness $H_p$:
   $$P(\text{correct} \mid R_u, H_p) = \frac{1}{1 + 10^{-(R_u - H_p) / S}}$$
   - When $R_u = H_p$, $P = 0.50$ (matches specification).
   - Scale parameter $S$: Since initial problem hardness spans ~9 to ~240, a scale of $S \approx 50$ (or $40\text{–}60$) means a 50-point advantage yields ~76% expected accuracy and a 100-point advantage yields ~91%. (Can be tuned during retrospective calibration.)

2. **Observed Outcome ($y$):**
   - `result == 2` (correct, no hint/answer/solution viewed) $\rightarrow y = 1.0$.
   - `result == 0` (incorrect) $\rightarrow y = 0.0$.
   - `result == 1` (solved with hint): either $y = 0.5$ or skip/small weight (TBD; $y = 0.5$ is clean and rewards partial success without inflating rating as much as an unassisted solve).
   - *Note:* Viewing the solution/answer before submitting should either count as $y = 0.0$ or not adjust problem hardness downward (to prevent gaming). Also consider only updating ratings on a user's **first attempt** at a given problem (or decaying the update on repeat attempts) so re-doing memorized problems does not distort ratings.

3. **User Rating Update:**
   $$R_u' = R_u + K_u \cdot (y - P)$$
   - **Fast adaptation for new users:** $K_u$ starts high and decays with `rating_attempts` ($n_u$), e.g.:
     $$K_u = K_{\min} + (K_{\max} - K_{\min}) \cdot e^{-n_u / \tau}$$
     (e.g., $K_{\max} = 40$, $K_{\min} = 10$, $\tau = 15$, so the first ~10–15 problems move rating rapidly, then stabilize).
   - Optional floor (e.g., $R_u \ge 1$).

4. **Problem Hardness Update with Weak-Spring Regularization:**
   $$H_p' = H_p + K_p \cdot (P - y) - \lambda \cdot (H_p - H_{p,0})$$
   - If the user answers correctly ($y = 1$), $P - y < 0$, so $H_p$ drops (especially if $H_p > R_u$).
   - If the user answers incorrectly ($y = 0$), $P - y > 0$, so $H_p$ increases (especially if $H_p < R_u$).
   - **Weak spring:** $H_{p,0}$ is the problem's initial hardness (`calculate_regular_points(..., button_factor=2)`), and $\lambda$ is a small regularization constant (e.g., $\lambda \approx 0.005$, $K_p \approx 4\text{–}8$) so hardness cannot drift arbitrarily far from its contest/question-number baseline.

### 2.3 Database Schema Changes (`db_aws.py`)
- **`users` table** (add via `ensure_rating_columns(sql_db)`):
  - `rating FLOAT NOT NULL DEFAULT 100.0`
  - `rating_attempts INT NOT NULL DEFAULT 0`
  - `assessment_completed BOOLEAN NOT NULL DEFAULT FALSE`
- **`problems` table** (add via `ensure_rating_columns(sql_db)`):
  - `initial_hardness FLOAT DEFAULT NULL` (populated from `calculate_regular_points(question_number, level, format, 2)`)
  - `hardness FLOAT DEFAULT NULL` (initialized to `initial_hardness`)
- **Optional audit/history table (`rating_history`)**:
  - `id, username, problem_id, old_rating, new_rating, old_hardness, new_hardness, outcome, created_at`
  - Useful for plotting rating progression over time on the user's profile and debugging calibration.

### 2.4 Integration Points in App
- **Rating Engine Module (new file: `ratings.py`)**:
  - `compute_initial_hardness(question_number, level, fmt)`
  - `expected_score(user_rating, problem_hardness)`
  - `update_rating_and_hardness(conn, username, problem_id, result_code)` (called inside `award_points` in `main.py` and optionally in `arena.py` when solo/competitive answers are logged).
- **Retrospective Calibration Script (new offline script: `calibrate_ratings.py`)**:
  - Queries all `results_{username}` tables, merges all `(time, username, problem_id, result)` rows, sorts chronologically by `time ASC`.
  - Resets `users.rating = 100.0`, `users.rating_attempts = 0`, and `problems.hardness = problems.initial_hardness`.
  - Replays every historical attempt through the Elo + spring update formula.
  - Supports `--dry-run` to inspect distributions (min/median/max user ratings, biggest hardness shifts) before committing to RDS.
- **10-Problem Initial Assessment:**
  - New routes (e.g., `/assessment/start`, `/assessment/next` or integrated into `/display_problem` with `session['assessment_mode'] = True`).
  - Prompted to new users (`rating_attempts == 0` and `assessment_completed == False`) on `/main_landing` or `/profile`, and skippable.
  - **Adaptive selection logic:**
    - Problem 1: pick an easy problem (e.g., `hardness` around `30–50`, or `R_target = 40`).
    - After each submission (Problems 1–9): immediately update `users.rating` (using a high assessment $K_u$, e.g., $40\text{–}60$), set `target_hardness = current_rating + step_bias` (e.g., if all previous answers were correct, bias slightly upward so by Problem 10 a 9/9 student sees a `hardness >= 180` problem), and pick the closest unseen problem.
    - After Problem 10: mark `assessment_completed = True`, display a summary screen with final rating, accuracy, and any newly earned rating badge.
- **Adaptive "Stretch Zone" Practice Mode:**
  - Add an **"Adaptive Practice"** launch option on `main_landing.html` (and optionally a toggle in `setup_filter.html` to order/filter by stretch zone).
  - Selects unseen (or not-recently-solved) problems with `hardness` in `[R_u - 25, R_u + 20]` (user should have >50% likelihood of succeeding), dynamically picking the next problem after each answer rather than pre-loading a static list.
- **Mastery Badges (`badges.py`):**
  - Add `RATING_BADGES` category (e.g., tiers at `115`, `135`, `160`, `190`, `220`, or Bronze/Silver/Gold tiers with a minimum `rating_attempts >= 50` guard so initial variance doesn't prematurely unlock top badges).
  - Fetch `rating` and `rating_attempts` inside `get_user_stats(conn, username)` and render in `profile.html`.

---

## 3. Feature 2: Math Tree (Interactive Topic Map & Weakness Explorer)

### 3.1 Goals
- Provide a **"Math Tree"** link/button/panel on `templates/profile.html`.
- Display an interactive **polygon-based topic map** that lets a student visually spot which math topics they need to practice most and drill down into subtopics.
- Connect topic nodes directly to targeted practice (e.g., clicking a node lets you launch problems for that topic).

### 3.2 UI & Visual Design
- **Entry Point:** `"Math Tree"` button/panel on `templates/profile.html` leading to `/math_tree` (or `/math_tree/<username>`).
- **Hierarchy & Navigation (Start with 2 Levels, Extensible to $N$):**
  - **Level 1 (Root):** 6 top-level classification polygons corresponding to MathArena's existing categories:
    1. `Arithmetic / Logic` (maps to DB `Arithmetic`)
    2. `Algebra`
    3. `Number Theory`
    4. `Geometry`
    5. `Statistics`
    6. `Probability / Counting` (maps to DB `Probability and Counting`)
  - **Level 2 (Subtopics):** Clicking any Level 1 polygon zooms/transitions into its subtopic polygons (e.g., under Geometry: *Triangles & Similarity*, *Circles*, *Area & Perimeter*, *3D Geometry*, *Coordinate Geometry*, *Angles & Polygons*).
  - **"Up" Button:** Returns to the parent level in the tree.
  - **Polygon Rendering:** SVG (or HTML5 Canvas / D3 / custom Voronoi or hex/polygon layout) so polygons are crisp, clickable, labeled with topic name + stats tooltip (attempted count, accuracy %, avg difficulty), and smoothly animated on drill-down.
  - **Quick Action:** Clicking a leaf node (or a "Practice This Topic" button in the node detail panel) launches training filtered to that classification/subtopic.

- **Color & Brightness Encoding (User-Adaptive):**
  Each polygon's color encodes **two dimensions**:
  1. **Hue (Red $\leftrightarrow$ Green) = Performance Score ($S_t$):**
     - Weighted accuracy that accounts for problem difficulty (`hardness` or points):
       $$S_t = \frac{\sum_{i \in \text{topic}} w_i \cdot y_i}{\sum_{i \in \text{topic}} w_i}$$
       where $w_i$ increases with problem `hardness` (e.g., $w_i = \text{hardness}_i$ or $\sqrt{\text{hardness}_i}$) and $y_i \in \{0, 0.5, 1\}$.
     - **User-Adaptive Normalization:** Compute $\min_t S_t$ and $\max_t S_t$ across the user's attempted topics at the current level. Map $S_t$ to a normalized score $\tilde{S}_t \in [0, 1]$ relative to the user's own range—*unless* the user's raw performance is uniformly exceptional (e.g., all $> 85\%$) or uniformly dismal (e.g., all $< 25\%$), in which case clamp/blend toward global green or global red. This ensures a rich variety of reds, ambers, and greens for typical users.
     - Interpolate Hue from Red ($0^\circ$) through Amber/Yellow ($45^\circ\text{–}60^\circ$) to Green ($120^\circ$).
  2. **Brightness / Value & Saturation = Volume ($N_t$ problems attempted/solved):**
     - $N_t = 0 \rightarrow$ **Black** (`#000000` / `#111111` with subtle border so text remains legible).
     - $N_t > 30 \rightarrow$ **Full / High Saturation & Brightness** (e.g., $S = 85\%$, $V = 85\%$).
     - $1 \le N_t \le 30 \rightarrow$ Smoothly scaled brightness/saturation (also adaptable to the user's max volume across topics if desired, capped at 30).

### 3.3 Data & Taxonomy Prerequisites (Multi-Phase Effort)
Because most existing problems lack `classification` and structured `tags`—and problems are stored as PNG images in S3—building the Math Tree requires a dedicated data preparation pipeline before the UI can shine:

1. **Design Canonical Topic Taxonomy (`topic_tree.json`):**
   - Define the 2-level (and future N-level) tree:
     - Level 1: 6 classifications.
     - Level 2: ~5–8 clean, mutually clear subtopics per classification (~35–45 total Level 2 nodes).
   - Map existing messy/ad-hoc tags in `problems.tags` to canonical Level 2 subtopics where possible.

2. **Database Support:**
   - Either store canonical subtopics in `problems.tags` (normalized) or add a dedicated `subtopics` / `topic_path` column (or `problem_topics` join table) so multi-level drill-down queries are fast and unambiguous without fragile `LIKE '%tag%'` matching.

3. **LLM-Vision Tagging & Classification Pipeline (Offline):**
   - Follow the `ANSWER_EXTRACTION_PLAN.md` / `extract_answers.py` pattern:
     1. **Benchmark Phase:** Sample ~50–100 problems that *already* have human-assigned `classification` and `tags`, download their `question_ref` (and optionally `answer_ref`) images from S3, run a Vision LLM constrained to `topic_tree.json`, and measure classification/subtopic agreement.
     2. **Batch Extraction Phase:** Run across all untagged/unclassified problems with JSONL checkpointing and confidence scores (`high` / `medium` / `low`).
     3. **Review & Apply Phase:** Generate an HTML review page for low-confidence cases, then apply verified classifications + subtopics to `problems` in RDS.

---

## 4. Recommended Implementation Order

| Phase | Scope | Key Deliverables |
| :--- | :--- | :--- |
| **Phase 1: Rating Core & Calibration** | Backend Elo + spring model, DB columns, retrospective script | `ratings.py`, `db_aws.py` migrations, `calibrate_ratings.py`, hook in `main.py:award_points` |
| **Phase 2: Assessment, Adaptive Mode & Badges** | 10-problem initial assessment, stretch-zone practice, rating badges | Assessment routes/UI, adaptive selector, `badges.py` `RATING_BADGES`, `profile.html` & `main_landing.html` updates |
| **Phase 3: Topic Taxonomy & LLM Tagging** | Canonical topic tree + offline Vision LLM classification/tagging of S3 problem images | `topic_tree.json`, `tag_problems_vision.py`, `apply_topic_tags.py`, DB topic indexing |
| **Phase 4: Math Tree UI** | Interactive polygon map on profile, user-adaptive color/brightness scaling, drill-down & Up navigation, launch-practice links | `/math_tree` route & API, `templates/math_tree.html`, `"Math Tree"` link on `templates/profile.html` |
