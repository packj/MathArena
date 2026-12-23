"""Elo-like adaptive rating and problem hardness engine for MathArena."""

import math
import random
from typing import Optional, Dict, Any, Tuple, List, Sequence
import sqlalchemy

from utils import calculate_regular_points

# Core Elo + 1PL IRT constants
INITIAL_USER_RATING = 50.0
MIN_USER_RATING = 1.0
MIN_PROBLEM_HARDNESS = 1.0
ELO_SCALE = 50.0

# User K-factor decay: K_u = K_min + (K_max - K_min) * exp(-n_u / tau)
K_USER_MAX = 12.0
K_USER_MIN = 4.0
K_USER_TAU = 20.0

# Problem hardness update & weak-spring regularization
K_PROBLEM = 6.0
SPRING_LAMBDA = 0.005

# Assessment & adaptive stretch-zone constants
ASSESSMENT_K_FACTOR = 28.0
ASSESSMENT_LENGTH = 10
STRETCH_LOW_OFFSET = 25.0
STRETCH_HIGH_OFFSET = 20.0


def compute_initial_hardness(question_number, level, problem_format) -> float:
    """Compute baseline problem hardness from its full-credit regular point value."""
    try:
        q_num = int(question_number) if question_number is not None else 1
    except (TypeError, ValueError):
        q_num = 1
    return float(calculate_regular_points(q_num, level, problem_format, button_factor=2))


def expected_score(user_rating: float, problem_hardness: float, scale: float = ELO_SCALE) -> float:
    """Return expected probability P(correct | R_u, H_p) in (0, 1)."""
    exponent = (float(problem_hardness) - float(user_rating)) / float(scale)
    # Clamp exponent to avoid math.pow overflow on extreme differences
    exponent = max(-50.0, min(50.0, exponent))
    return 1.0 / (1.0 + math.pow(10.0, exponent))


def user_k_factor(
    rating_attempts: int,
    k_max: float = K_USER_MAX,
    k_min: float = K_USER_MIN,
    tau: float = K_USER_TAU,
) -> float:
    """Compute decaying user K-factor so new users adapt faster."""
    n = max(0, int(rating_attempts or 0))
    return k_min + (k_max - k_min) * math.exp(-n / tau)


def outcome_from_result(result_code: int) -> Optional[float]:
    """Map MathArena result code (2=full, 1=hint/partial, 0=incorrect) to [0, 1]."""
    mapping = {2: 1.0, 1: 0.5, 0: 0.0}
    return mapping.get(result_code)


def compute_elo_step(
    user_rating: float,
    rating_attempts: int,
    problem_hardness: float,
    initial_hardness: float,
    outcome: float,
    k_override: Optional[float] = None,
    update_hardness: bool = True,
) -> Tuple[float, float]:
    """Compute (new_user_rating, new_problem_hardness) for one attempt."""
    p = expected_score(user_rating, problem_hardness)
    k_u = float(k_override) if k_override is not None else user_k_factor(rating_attempts)

    new_rating = max(MIN_USER_RATING, float(user_rating) + k_u * (outcome - p))

    if update_hardness:
        raw_hardness = (
            float(problem_hardness)
            + K_PROBLEM * (p - outcome)
            - SPRING_LAMBDA * (float(problem_hardness) - float(initial_hardness))
        )
        new_hardness = max(MIN_PROBLEM_HARDNESS, raw_hardness)
    else:
        new_hardness = float(problem_hardness)

    return round(new_rating, 4), round(new_hardness, 4)


def update_rating_and_hardness(
    conn,
    username: str,
    problem_id: int,
    result_code: int,
    viewed_solution_or_answer: bool = False,
    first_attempt_only: bool = True,
    k_override: Optional[float] = None,
) -> Optional[Dict[str, Any]]:
    """
    Update user rating, problem hardness, and rating_history for a submitted attempt.

    Expects the current attempt to have already been inserted into `results_{username}`
    when `first_attempt_only=True` (so `COUNT(*) > 1` indicates a repeat attempt).
    Returns a summary dict if updated, or None if skipped/missing.
    """
    outcome = outcome_from_result(result_code)
    if outcome is None:
        return None

    if viewed_solution_or_answer:
        outcome = 0.0

    if not username or not username.isalnum():
        return None

    if first_attempt_only:
        table_name = f"results_{username}"
        try:
            attempt_count = conn.execute(
                sqlalchemy.text(f"SELECT COUNT(*) FROM {table_name} WHERE problem_id = :pid"),
                {"pid": problem_id},
            ).scalar()
            if attempt_count and int(attempt_count) > 1:
                return None
        except Exception:
            # If results table doesn't exist yet, treat as first attempt
            pass

    user_row = conn.execute(
        sqlalchemy.text("SELECT rating, rating_attempts FROM users WHERE username = :username"),
        {"username": username},
    ).fetchone()
    if not user_row:
        return None

    old_rating = float(user_row[0]) if user_row[0] is not None else INITIAL_USER_RATING
    rating_attempts = int(user_row[1]) if user_row[1] is not None else 0

    prob_row = conn.execute(
        sqlalchemy.text(
            "SELECT question_number, level, format, initial_hardness, hardness "
            "FROM problems WHERE id = :pid"
        ),
        {"pid": problem_id},
    ).fetchone()
    if not prob_row:
        return None

    q_num, level, fmt, init_h, curr_h = prob_row
    if init_h is None:
        init_h = compute_initial_hardness(q_num, level, fmt)
    else:
        init_h = float(init_h)

    old_hardness = float(curr_h) if curr_h is not None else init_h

    new_rating, new_hardness = compute_elo_step(
        user_rating=old_rating,
        rating_attempts=rating_attempts,
        problem_hardness=old_hardness,
        initial_hardness=init_h,
        outcome=outcome,
        k_override=k_override,
        update_hardness=True,
    )
    new_attempts = rating_attempts + 1

    conn.execute(
        sqlalchemy.text(
            "UPDATE users SET rating = :rating, rating_attempts = :attempts WHERE username = :username"
        ),
        {"rating": new_rating, "attempts": new_attempts, "username": username},
    )

    conn.execute(
        sqlalchemy.text(
            "UPDATE problems SET initial_hardness = :init_h, hardness = :hardness WHERE id = :pid"
        ),
        {"init_h": init_h, "hardness": new_hardness, "pid": problem_id},
    )

    try:
        conn.execute(
            sqlalchemy.text(
                """
                INSERT INTO rating_history
                    (username, problem_id, old_rating, new_rating, old_hardness, new_hardness, outcome)
                VALUES
                    (:username, :problem_id, :old_rating, :new_rating, :old_hardness, :new_hardness, :outcome)
                """
            ),
            {
                "username": username,
                "problem_id": problem_id,
                "old_rating": old_rating,
                "new_rating": new_rating,
                "old_hardness": old_hardness,
                "new_hardness": new_hardness,
                "outcome": outcome,
            },
        )
    except Exception as e:
        print(f"Warning: could not insert into rating_history: {e}")

    return {
        "old_rating": old_rating,
        "new_rating": new_rating,
        "rating_delta": round(new_rating - old_rating, 4),
        "old_hardness": old_hardness,
        "new_hardness": new_hardness,
        "outcome": outcome,
        "rating_attempts": new_attempts,
    }


def get_user_rating_info(conn, username: str) -> Dict[str, Any]:
    """Fetch (rating, rating_attempts, assessment_completed) for a user."""
    default = {
        "rating": INITIAL_USER_RATING,
        "rating_attempts": 0,
        "assessment_completed": False,
    }
    if not username:
        return default
    try:
        row = conn.execute(
            sqlalchemy.text(
                "SELECT rating, rating_attempts, assessment_completed FROM users WHERE username = :u"
            ),
            {"u": username},
        ).fetchone()
        if row:
            return {
                "rating": float(row[0]) if row[0] is not None else INITIAL_USER_RATING,
                "rating_attempts": int(row[1]) if row[1] is not None else 0,
                "assessment_completed": bool(row[2]) if row[2] is not None else False,
            }
    except Exception as e:
        print(f"Error fetching user rating info: {e}")
    return default


def compute_assessment_target(
    current_rating: float, step_index: int, outcomes: Sequence[float]
) -> float:
    """
    Compute the target problem hardness for the next assessment problem.
    Step 0 starts easy (~20). Subsequent steps adapt up on solves and down on misses.
    """
    if step_index <= 0 or not outcomes:
        return 20.0

    last = outcomes[-1]
    if last >= 1.0:
        # Bias upward; gentle streak bonus if undefeated so far
        streak_bonus = 6.0 if all(o >= 1.0 for o in outcomes) else 0.0
        return float(current_rating) + 12.0 + streak_bonus
    elif last >= 0.5:
        return float(current_rating)
    else:
        return max(10.0, float(current_rating) - 12.0)


def select_next_problem_by_target(
    conn,
    username: str,
    target_hardness: float,
    exclude_ids: Optional[Sequence[int]] = None,
    tolerance_window: Optional[Tuple[float, float]] = None,
    exclude_mathcounts: bool = False,
) -> Optional[int]:
    """
    Select an unseen problem closest to `target_hardness` (or randomly within
    `tolerance_window` = (low, high) for adaptive stretch-zone practice).
    """
    seen_ids = set(exclude_ids or [])
    if username and username.isalnum():
        try:
            rows = conn.execute(
                sqlalchemy.text(f"SELECT DISTINCT problem_id FROM results_{username}")
            ).fetchall()
            seen_ids.update(int(r[0]) for r in rows if r[0] is not None)
        except Exception:
            pass

    where_sql = (
        " WHERE LOWER(COALESCE(format, '')) NOT IN ('sprint', 'target', 'team')"
        if exclude_mathcounts
        else ""
    )
    prob_rows = conn.execute(
        sqlalchemy.text(
            "SELECT id, hardness, initial_hardness, question_number, level, format "
            f"FROM problems{where_sql}"
        )
    ).fetchall()
    if not prob_rows:
        return None

    unseen = []
    all_probs = []
    for pid, h, init_h, q_num, level, fmt in prob_rows:
        pid_int = int(pid)
        eff_h = (
            float(h)
            if h is not None
            else (float(init_h) if init_h is not None else compute_initial_hardness(q_num, level, fmt))
        )
        item = (pid_int, eff_h)
        all_probs.append(item)
        if pid_int not in seen_ids:
            unseen.append(item)

    pool = unseen if unseen else all_probs
    if not pool:
        return None

    if tolerance_window is not None:
        low, high = tolerance_window
        in_window = [pid for pid, eff_h in pool if low <= eff_h <= high]
        if in_window:
            return random.choice(in_window)

    # Pick randomly among the top 3 closest to target_hardness for variety
    pool_sorted = sorted(pool, key=lambda x: abs(x[1] - target_hardness))
    top_candidates = [pid for pid, _ in pool_sorted[:3]]
    return random.choice(top_candidates)
