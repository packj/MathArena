"""Retrospective Elo + spring rating calibration script for MathArena.

Usage:
    python calibrate_ratings.py --dry-run
    python calibrate_ratings.py
"""

import argparse
from datetime import datetime
import json
import statistics
from typing import Dict, List, Tuple, Any, Optional, Set
import sqlalchemy

from ratings import (
    INITIAL_USER_RATING,
    compute_initial_hardness,
    compute_elo_step,
    outcome_from_result,
)
from utils import check_answer_match, is_unambiguous_math_answer


def is_verified_incorrect(
    user_answer: Optional[str],
    accepted_answers_json: Optional[str],
    true_answer: Optional[str],
) -> bool:
    """
    Return True if user_answer is non-empty, the problem has an unambiguous ground-truth
    answer, and check_answer_match() says the user's answer does not match.
    """
    if not user_answer or not str(user_answer).strip():
        return False
    if not accepted_answers_json and not true_answer:
        return False

    cand_answers = []
    if true_answer:
        cand_answers.append(true_answer)
    if accepted_answers_json:
        try:
            parsed = json.loads(accepted_answers_json)
            if isinstance(parsed, list):
                cand_answers.extend(parsed)
            elif isinstance(parsed, str):
                cand_answers.append(parsed)
        except Exception:
            cand_answers.append(accepted_answers_json)

    if not cand_answers or not any(is_unambiguous_math_answer(c) for c in cand_answers):
        return False

    return not check_answer_match(str(user_answer), accepted_answers_json, true_answer)


def replay_attempts(
    attempts: List[Tuple[Any, ...]],
    usernames: List[str],
    problems_meta: Dict[int, Tuple[Any, ...]],
    first_attempt_only: bool = True,
    excluded_users: Optional[Set[str]] = None,
    verify_answers: bool = False,
    mismatch_action: str = "skip",
    skip_empty_wins: bool = False,
) -> Dict[str, Any]:
    """
    Replay chronological attempts through the Elo + spring model in memory.

    Args:
        attempts: List of (time, username, problem_id, result_code[, user_answer]) sorted chronologically.
        usernames: All known usernames to initialize at INITIAL_USER_RATING.
        problems_meta: Mapping problem_id -> (question_number, level, format, initial_hardness[, true_answer, accepted_answers]).
        first_attempt_only: If True, only the first attempt per (username, problem_id) updates ratings.
        excluded_users: Optional set of usernames whose attempts are skipped so they do not
            distort problem hardness or appear in calibrated rankings.
        verify_answers: If True, check non-empty user_answer on wins (result in {1, 2}) against
            unambiguous problem answers and apply `mismatch_action` ('skip' or 'zero').
        mismatch_action: 'skip' to ignore mismatched wins, or 'zero' to re-score them as 0.
        skip_empty_wins: If True, skip wins (result in {1, 2}) where user_answer is empty/NULL.

    Returns:
        Dict with calibrated `users`, `problems`, `history`, and `stats`.
    """
    excluded = {u.strip() for u in (excluded_users or set()) if u and u.strip()}
    users: Dict[str, Dict[str, Any]] = {
        u: {"rating": INITIAL_USER_RATING, "rating_attempts": 0} for u in usernames
    }

    problems: Dict[int, Dict[str, Any]] = {}
    for pid, meta in problems_meta.items():
        q_num, level, fmt, init_h = meta[0], meta[1], meta[2], meta[3]
        true_ans = meta[4] if len(meta) > 4 else None
        accepted_ans = meta[5] if len(meta) > 5 else None
        base_h = float(init_h) if init_h is not None else compute_initial_hardness(q_num, level, fmt)
        problems[pid] = {
            "initial_hardness": base_h,
            "hardness": base_h,
            "true_answer": true_ans,
            "accepted_answers": accepted_ans,
        }

    seen_pairs = set()
    history = []
    replayed = 0
    skipped_repeats = 0
    skipped_missing = 0
    skipped_excluded = 0
    verified_mismatches = 0
    skipped_empty_wins = 0

    for row in attempts:
        _ts, username, pid, result_code = row[0], row[1], row[2], row[3]
        user_answer = row[4] if len(row) > 4 else None

        if username in excluded:
            skipped_excluded += 1
            continue

        outcome = outcome_from_result(result_code)
        if outcome is None:
            skipped_missing += 1
            continue

        if username not in users or pid not in problems:
            skipped_missing += 1
            continue

        p_state = problems[pid]

        if result_code in (1, 2):
            if skip_empty_wins and (not user_answer or not str(user_answer).strip()):
                skipped_empty_wins += 1
                continue

            if is_verified_incorrect(user_answer, p_state["accepted_answers"], p_state["true_answer"]):
                verified_mismatches += 1
                if verify_answers:
                    if mismatch_action == "zero":
                        outcome = 0.0
                    else:
                        continue

        if first_attempt_only:
            pair = (username, pid)
            if pair in seen_pairs:
                skipped_repeats += 1
                continue
            seen_pairs.add(pair)

        u_state = users[username]
        old_rating = u_state["rating"]
        old_hardness = p_state["hardness"]

        new_rating, new_hardness = compute_elo_step(
            user_rating=old_rating,
            rating_attempts=u_state["rating_attempts"],
            problem_hardness=old_hardness,
            initial_hardness=p_state["initial_hardness"],
            outcome=outcome,
            update_hardness=True,
        )

        u_state["rating"] = new_rating
        u_state["rating_attempts"] += 1
        p_state["hardness"] = new_hardness
        replayed += 1

        history.append(
            {
                "username": username,
                "problem_id": pid,
                "old_rating": old_rating,
                "new_rating": new_rating,
                "old_hardness": old_hardness,
                "new_hardness": new_hardness,
                "outcome": outcome,
            }
        )

    return {
        "users": users,
        "problems": problems,
        "history": history,
        "stats": {
            "total_rows": len(attempts),
            "replayed": replayed,
            "skipped_repeats": skipped_repeats,
            "skipped_missing": skipped_missing,
            "skipped_excluded": skipped_excluded,
            "verified_mismatches": verified_mismatches,
            "skipped_empty_wins": skipped_empty_wins,
        },
    }


def _fetch_all_data(conn):
    """Load users, problems metadata, and chronological attempts from RDS."""
    user_rows = conn.execute(sqlalchemy.text("SELECT username FROM users")).fetchall()
    usernames = [r[0] for r in user_rows if r[0]]

    prob_rows = conn.execute(
        sqlalchemy.text(
            "SELECT id, question_number, level, format, initial_hardness, true_answer, accepted_answers "
            "FROM problems"
        )
    ).fetchall()
    problems_meta = {int(r[0]): (r[1], r[2], r[3], r[4], r[5], r[6]) for r in prob_rows}

    table_rows = conn.execute(
        sqlalchemy.text(
            "SELECT TABLE_NAME FROM INFORMATION_SCHEMA.TABLES "
            "WHERE TABLE_SCHEMA = DATABASE() AND TABLE_NAME LIKE 'results\\_%'"
        )
    ).fetchall()

    attempts = []
    user_signals: Dict[str, Dict[str, Any]] = {}
    for (table_name,) in table_rows:
        suffix_user = table_name[len("results_"):]
        has_user_answer = conn.execute(
            sqlalchemy.text(f"SHOW COLUMNS FROM `{table_name}` LIKE 'user_answer'")
        ).fetchone()
        ans_expr = "user_answer" if has_user_answer else "NULL AS user_answer"
        rows = conn.execute(
            sqlalchemy.text(f"SELECT id, problem_id, username, result, {ans_expr}, time FROM `{table_name}`")
        ).fetchall()
        user_rows_sorted = sorted(rows, key=lambda r: (r[5] if r[5] is not None else datetime.min, int(r[0] or 0)))
        prev_ts = None
        for row_id, pid, row_user, result_code, user_ans, ts in user_rows_sorted:
            uname = row_user or suffix_user
            sort_ts = ts if ts is not None else datetime.min
            attempts.append((sort_ts, int(row_id or 0), uname, int(pid), int(result_code), user_ans))

            sig = user_signals.setdefault(uname, {"total": 0, "wins": 0, "empty_wins": 0, "fast_solves": 0})
            sig["total"] += 1
            if int(result_code) == 2:
                sig["wins"] += 1
                if not (user_ans or "").strip():
                    sig["empty_wins"] += 1
                if prev_ts is not None and ts is not None and (ts - prev_ts).total_seconds() < 10:
                    sig["fast_solves"] += 1
            if ts is not None:
                prev_ts = ts

    attempts.sort(key=lambda x: (x[0], x[1]))
    # Strip row_id after sorting
    sorted_attempts = [(ts, uname, pid, res, ans) for ts, _rid, uname, pid, res, ans in attempts]
    return usernames, problems_meta, sorted_attempts, user_signals


def _print_summary(result: Dict[str, Any], dry_run: bool, user_signals: Optional[Dict[str, Dict[str, Any]]] = None):
    """Print calibration distribution and top hardness shifts."""
    stats = result["stats"]
    users = result["users"]
    problems = result["problems"]
    signals = user_signals or {}

    active_ratings = sorted(
        u["rating"] for u in users.values() if u["rating_attempts"] > 0
    )

    mode_label = "DRY RUN" if dry_run else "COMMITTED"
    print(f"\n=== Rating Calibration Summary ({mode_label}) ===")
    print(
        f"Attempts: total={stats['total_rows']}, replayed={stats['replayed']}, "
        f"skipped_repeats={stats['skipped_repeats']}, "
        f"skipped_excluded={stats.get('skipped_excluded', 0)}, "
        f"verified_mismatches={stats.get('verified_mismatches', 0)}, "
        f"skipped_empty_wins={stats.get('skipped_empty_wins', 0)}, "
        f"skipped_missing={stats['skipped_missing']}"
    )

    if active_ratings:
        print(
            f"Active users ({len(active_ratings)}): "
            f"min={active_ratings[0]:.2f}, "
            f"median={statistics.median(active_ratings):.2f}, "
            f"mean={statistics.mean(active_ratings):.2f}, "
            f"max={active_ratings[-1]:.2f}"
        )
        top_users = sorted(
            ((uname, u["rating"], u["rating_attempts"]) for uname, u in users.items() if u["rating_attempts"] > 0),
            key=lambda x: x[1],
            reverse=True,
        )[:10]
        print("Top 10 users by rating:")
        for uname, r, n in top_users:
            sig = signals.get(uname, {})
            wins = sig.get("wins", 0)
            total = sig.get("total", n)
            acc = (100.0 * wins / total) if total else 0.0
            empty_w = sig.get("empty_wins", 0)
            fast_s = sig.get("fast_solves", 0)
            print(
                f"  {uname:20s} rating={r:7.2f}  attempts={n:4d}  "
                f"win%={acc:5.1f}%  empty_wins={empty_w:3d}  fast(<10s)={fast_s:3d}"
            )
    else:
        print("No active users with attempts found.")

    shifts = [
        (pid, p["hardness"] - p["initial_hardness"], p["initial_hardness"], p["hardness"])
        for pid, p in problems.items()
        if abs(p["hardness"] - p["initial_hardness"]) > 1e-6
    ]
    print(f"Problems with hardness shifts: {len(shifts)} / {len(problems)}")
    if shifts:
        shifts_sorted = sorted(shifts, key=lambda x: x[1], reverse=True)
        print("Top 5 hardest upward shifts (harder than expected):")
        for pid, delta, init_h, new_h in shifts_sorted[:5]:
            print(f"  problem_id={pid:<6d} {init_h:6.1f} -> {new_h:6.1f} ({delta:+.2f})")
        print("Top 5 largest downward shifts (easier than expected):")
        for pid, delta, init_h, new_h in shifts_sorted[-5:]:
            print(f"  problem_id={pid:<6d} {init_h:6.1f} -> {new_h:6.1f} ({delta:+.2f})")


def _commit_calibration(conn, result: Dict[str, Any], write_history: bool = True):
    """Persist calibrated ratings, hardness values, and rating_history to RDS."""
    for uname, u_state in result["users"].items():
        conn.execute(
            sqlalchemy.text(
                "UPDATE users SET rating = :rating, rating_attempts = :attempts WHERE username = :username"
            ),
            {
                "rating": u_state["rating"],
                "attempts": u_state["rating_attempts"],
                "username": uname,
            },
        )

    for pid, p_state in result["problems"].items():
        conn.execute(
            sqlalchemy.text(
                "UPDATE problems SET initial_hardness = :init_h, hardness = :hardness WHERE id = :pid"
            ),
            {
                "init_h": p_state["initial_hardness"],
                "hardness": p_state["hardness"],
                "pid": pid,
            },
        )

    if write_history:
        conn.execute(sqlalchemy.text("DELETE FROM rating_history"))
        history = result["history"]
        if history:
            conn.execute(
                sqlalchemy.text(
                    """
                    INSERT INTO rating_history
                        (username, problem_id, old_rating, new_rating, old_hardness, new_hardness, outcome)
                    VALUES
                        (:username, :problem_id, :old_rating, :new_rating, :old_hardness, :new_hardness, :outcome)
                    """
                ),
                history,
            )

    conn.commit()


def main():
    parser = argparse.ArgumentParser(description="Retrospectively calibrate MathArena Elo ratings.")
    parser.add_argument("--dry-run", action="store_true", help="Compute and print stats without writing to DB.")
    parser.add_argument(
        "--include-repeats",
        action="store_true",
        help="Include repeat attempts on the same problem (default: first attempt only).",
    )
    parser.add_argument(
        "--no-history",
        action="store_true",
        help="Skip repopulating rating_history when committing.",
    )
    parser.add_argument(
        "--exclude-users",
        type=str,
        default="",
        help="Comma-separated usernames to exclude from calibration (e.g. '12345,cheater2').",
    )
    parser.add_argument(
        "--verify-answers",
        action="store_true",
        help="Verify non-empty user_answer on wins against unambiguous problem answers.",
    )
    parser.add_argument(
        "--mismatch-action",
        choices=["skip", "zero"],
        default="skip",
        help="Action when --verify-answers finds a wrong answer scored as a win (default: skip).",
    )
    parser.add_argument(
        "--skip-empty-wins",
        action="store_true",
        help="Skip wins (result 1 or 2) where user_answer is empty/NULL.",
    )
    args = parser.parse_args()

    excluded_users = {u.strip() for u in args.exclude_users.split(",") if u.strip()}

    from db_aws import sql_db

    with sql_db.connect() as conn:
        usernames, problems_meta, attempts, user_signals = _fetch_all_data(conn)
        result = replay_attempts(
            attempts=attempts,
            usernames=usernames,
            problems_meta=problems_meta,
            first_attempt_only=not args.include_repeats,
            excluded_users=excluded_users,
            verify_answers=args.verify_answers,
            mismatch_action=args.mismatch_action,
            skip_empty_wins=args.skip_empty_wins,
        )
        _print_summary(result, dry_run=args.dry_run, user_signals=user_signals)
        if not args.dry_run:
            _commit_calibration(conn, result, write_history=not args.no_history)
            print("Calibration committed to database.")


if __name__ == "__main__":
    main()
