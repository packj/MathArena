"""Unit tests for Phase 1 Rating Core & Calibration."""

import unittest
from datetime import datetime
import sqlalchemy

from ratings import (
    INITIAL_USER_RATING,
    K_USER_MAX,
    K_USER_MIN,
    MIN_PROBLEM_HARDNESS,
    MIN_USER_RATING,
    compute_assessment_target,
    compute_elo_step,
    compute_initial_hardness,
    expected_score,
    outcome_from_result,
    select_next_problem_by_target,
    update_rating_and_hardness,
    user_k_factor,
)
from badges import evaluate_all_badges, RATING_MIN_ATTEMPTS
from calibrate_ratings import replay_attempts, is_verified_incorrect


class TestRatingsMath(unittest.TestCase):
    def test_initial_hardness(self):
        # School Sprint #1: (1 + 5) * 1 * 1.5 = 9.0
        self.assertEqual(compute_initial_hardness(1, "school", "sprint"), 9.0)
        # National Sprint #30: (30 + 5) * 4 * 1.5 = 210.0
        self.assertEqual(compute_initial_hardness(30, "national", "sprint"), 210.0)
        # National Team #10: (10*3 + 10) * 4 * 1.5 = 240.0
        self.assertEqual(compute_initial_hardness(10, "national", "team"), 240.0)
        # Target #8: 30 * 2 * 1.5 = 90.0 (Chapter)
        self.assertEqual(compute_initial_hardness(8, "chapter", "target"), 90.0)
        # Graceful fallback on None
        self.assertEqual(compute_initial_hardness(None, "school", "sprint"), 9.0)

    def test_expected_score(self):
        self.assertAlmostEqual(expected_score(100.0, 100.0), 0.5)
        self.assertGreater(expected_score(150.0, 100.0), 0.5)
        self.assertLess(expected_score(50.0, 100.0), 0.5)
        # Extreme values should not overflow
        self.assertAlmostEqual(expected_score(10000.0, 10.0), 1.0)
        self.assertAlmostEqual(expected_score(10.0, 10000.0), 0.0)

    def test_user_k_factor_decay(self):
        self.assertAlmostEqual(user_k_factor(0), K_USER_MAX)
        k_15 = user_k_factor(15)
        self.assertGreater(k_15, K_USER_MIN)
        self.assertLess(k_15, K_USER_MAX)
        self.assertGreater(user_k_factor(5), user_k_factor(50))

    def test_outcome_from_result(self):
        self.assertEqual(outcome_from_result(2), 1.0)
        self.assertEqual(outcome_from_result(1), 0.5)
        self.assertEqual(outcome_from_result(0), 0.0)
        self.assertIsNone(outcome_from_result(99))

    def test_compute_elo_step_direction_and_floors(self):
        # Correct solve on equal hardness -> rating up, hardness down
        new_r, new_h = compute_elo_step(100.0, 0, 100.0, 100.0, outcome=1.0)
        self.assertGreater(new_r, 100.0)
        self.assertLess(new_h, 100.0)

        # Incorrect on equal hardness -> rating down, hardness up
        new_r2, new_h2 = compute_elo_step(100.0, 0, 100.0, 100.0, outcome=0.0)
        self.assertLess(new_r2, 100.0)
        self.assertGreater(new_h2, 100.0)

        # Floor enforcement
        low_r, low_h = compute_elo_step(1.0, 0, 1.0, 1.0, outcome=0.0)
        self.assertGreaterEqual(low_r, MIN_USER_RATING)
        low_r2, low_h2 = compute_elo_step(500.0, 0, 1.0, 1.0, outcome=1.0)
        self.assertGreaterEqual(low_h2, MIN_PROBLEM_HARDNESS)


class TestRatingsDBAndCalibration(unittest.TestCase):
    def setUp(self):
        self.engine = sqlalchemy.create_engine("sqlite:///:memory:")
        with self.engine.begin() as conn:
            conn.execute(
                sqlalchemy.text(
                    "CREATE TABLE users (username TEXT PRIMARY KEY, rating REAL, rating_attempts INTEGER)"
                )
            )
            conn.execute(
                sqlalchemy.text(
                    "CREATE TABLE problems ("
                    "id INTEGER PRIMARY KEY, question_number INTEGER, level TEXT, "
                    "format TEXT, initial_hardness REAL, hardness REAL)"
                )
            )
            conn.execute(
                sqlalchemy.text(
                    "CREATE TABLE results_alice ("
                    "id INTEGER PRIMARY KEY AUTOINCREMENT, problem_id INTEGER, "
                    "username TEXT, result INTEGER, user_answer TEXT, time TEXT)"
                )
            )
            conn.execute(
                sqlalchemy.text(
                    "CREATE TABLE rating_history ("
                    "id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT, problem_id INTEGER, "
                    "old_rating REAL, new_rating REAL, old_hardness REAL, new_hardness REAL, outcome REAL)"
                )
            )
            conn.execute(
                sqlalchemy.text(
                    "INSERT INTO users (username, rating, rating_attempts) VALUES ('alice', 100.0, 0)"
                )
            )
            conn.execute(
                sqlalchemy.text(
                    "INSERT INTO problems (id, question_number, level, format, initial_hardness, hardness) "
                    "VALUES (1, 10, 'chapter', 'sprint', 45.0, 45.0)"
                )
            )

    def test_update_rating_first_attempt_and_skip_repeat(self):
        with self.engine.begin() as conn:
            # Simulate award_points inserting first attempt into results_alice
            conn.execute(
                sqlalchemy.text(
                    "INSERT INTO results_alice (problem_id, username, result, user_answer) "
                    "VALUES (1, 'alice', 2, '42')"
                )
            )
            res = update_rating_and_hardness(conn, "alice", 1, 2, first_attempt_only=True)
            self.assertIsNotNone(res)
            self.assertGreater(res["new_rating"], 100.0)
            self.assertLess(res["new_hardness"], 45.0)
            self.assertEqual(res["rating_attempts"], 1)

            # Second attempt on same problem should be skipped
            conn.execute(
                sqlalchemy.text(
                    "INSERT INTO results_alice (problem_id, username, result, user_answer) "
                    "VALUES (1, 'alice', 0, '99')"
                )
            )
            res2 = update_rating_and_hardness(conn, "alice", 1, 0, first_attempt_only=True)
            self.assertIsNone(res2)

            hist_count = conn.execute(sqlalchemy.text("SELECT COUNT(*) FROM rating_history")).scalar()
            self.assertEqual(hist_count, 1)

    def test_replay_attempts_calibration(self):
        attempts = [
            (datetime(2026, 1, 1, 10, 0), "alice", 1, 2),
            (datetime(2026, 1, 1, 10, 5), "alice", 1, 0),  # repeat -> skipped
            (datetime(2026, 1, 1, 10, 10), "bob", 1, 0),
        ]
        problems_meta = {1: (10, "chapter", "sprint", None)}  # initial_hardness = 45.0
        out = replay_attempts(attempts, ["alice", "bob"], problems_meta, first_attempt_only=True)

        self.assertEqual(out["stats"]["replayed"], 2)
        self.assertEqual(out["stats"]["skipped_repeats"], 1)
        self.assertGreater(out["users"]["alice"]["rating"], INITIAL_USER_RATING)
        self.assertLess(out["users"]["bob"]["rating"], INITIAL_USER_RATING)
        self.assertEqual(out["users"]["alice"]["rating_attempts"], 1)
        self.assertEqual(out["users"]["bob"]["rating_attempts"], 1)
        self.assertEqual(len(out["history"]), 2)

    def test_replay_attempts_excluded_users(self):
        attempts = [
            (datetime(2026, 1, 1, 10, 0), "12345", 1, 2),
            (datetime(2026, 1, 1, 10, 5), "alice", 1, 0),
        ]
        problems_meta = {1: (10, "chapter", "sprint", 45.0)}
        out = replay_attempts(
            attempts,
            ["12345", "alice"],
            problems_meta,
            first_attempt_only=True,
            excluded_users={"12345"},
        )
        self.assertEqual(out["stats"]["replayed"], 1)
        self.assertEqual(out["stats"]["skipped_excluded"], 1)
        self.assertEqual(out["users"]["12345"]["rating"], INITIAL_USER_RATING)
        self.assertEqual(out["users"]["12345"]["rating_attempts"], 0)
        # Problem hardness should only reflect alice's miss (moved up from 45.0), not 12345's solve
        self.assertGreater(out["problems"][1]["hardness"], 45.0)

    def test_verify_answers_catches_cheated_self_grades(self):
        # Unambiguous answer is '42', user typed '99' but self-graded as 2
        self.assertTrue(is_verified_incorrect("99", '["42"]', "42"))
        self.assertFalse(is_verified_incorrect("42", '["42"]', "42"))
        # Ambiguous answer (e.g. '3*sqrt(2)') should NOT be flagged as verified incorrect
        self.assertFalse(is_verified_incorrect("3 sqrt(2)", None, "3*sqrt(2)"))
        # Empty user_answer cannot be proven wrong by text alone
        self.assertFalse(is_verified_incorrect("", '["42"]', "42"))

        attempts = [
            (datetime(2026, 1, 1, 10, 0), "alice", 1, 2, "99"),  # cheated win
            (datetime(2026, 1, 1, 10, 5), "alice", 2, 2, ""),    # empty win
        ]
        problems_meta = {
            1: (10, "chapter", "sprint", 45.0, "42", '["42"]'),
            2: (10, "chapter", "sprint", 45.0, "10", '["10"]'),
        }

        # With verify_answers=True, mismatch_action='skip', skip_empty_wins=True -> 0 replayed
        out_skip = replay_attempts(
            attempts, ["alice"], problems_meta,
            verify_answers=True, mismatch_action="skip", skip_empty_wins=True,
        )
        self.assertEqual(out_skip["stats"]["verified_mismatches"], 1)
        self.assertEqual(out_skip["stats"]["skipped_empty_wins"], 1)
        self.assertEqual(out_skip["stats"]["replayed"], 0)

        # With verify_answers=True, mismatch_action='zero' -> cheated win becomes loss
        out_zero = replay_attempts(
            attempts, ["alice"], problems_meta,
            verify_answers=True, mismatch_action="zero", skip_empty_wins=True,
        )
        self.assertEqual(out_zero["stats"]["replayed"], 1)
        self.assertLess(out_zero["users"]["alice"]["rating"], INITIAL_USER_RATING)


class TestPhase2AdaptiveAndBadges(unittest.TestCase):
    def setUp(self):
        self.engine = sqlalchemy.create_engine("sqlite:///:memory:")
        with self.engine.begin() as conn:
            conn.execute(
                sqlalchemy.text(
                    "CREATE TABLE problems ("
                    "id INTEGER PRIMARY KEY, question_number INTEGER, level TEXT, "
                    "format TEXT, initial_hardness REAL, hardness REAL)"
                )
            )
            conn.execute(
                sqlalchemy.text(
                    "CREATE TABLE results_alice ("
                    "id INTEGER PRIMARY KEY AUTOINCREMENT, problem_id INTEGER, "
                    "username TEXT, result INTEGER, user_answer TEXT, time TEXT)"
                )
            )
            # Insert problems spanning hardness 20..200
            for idx, h in enumerate([20.0, 40.0, 85.0, 105.0, 118.0, 150.0, 195.0], start=1):
                conn.execute(
                    sqlalchemy.text(
                        "INSERT INTO problems (id, question_number, level, format, initial_hardness, hardness) "
                        "VALUES (:id, 10, 'chapter', 'sprint', :h, :h)"
                    ),
                    {"id": idx, "h": h},
                )
            # Alice already saw problem 4 (hardness 105.0)
            conn.execute(
                sqlalchemy.text(
                    "INSERT INTO results_alice (problem_id, username, result, user_answer) "
                    "VALUES (4, 'alice', 2, '42')"
                )
            )

    def test_assessment_target_progression(self):
        self.assertEqual(compute_assessment_target(50.0, 0, []), 20.0)
        # Undefeated climbs upward
        t_win = compute_assessment_target(130.0, 3, [1.0, 1.0, 1.0])
        self.assertGreater(t_win, 130.0)
        # Miss steps downward
        t_loss = compute_assessment_target(130.0, 3, [1.0, 0.0])
        self.assertLess(t_loss, 130.0)

    def test_select_next_problem_stretch_zone_and_unseen(self):
        with self.engine.begin() as conn:
            # Stretch zone for rating 100.0 is [75.0, 120.0].
            # Unseen in that window: id=3 (85.0) and id=5 (118.0); id=4 (105.0) is already seen.
            for _ in range(10):
                pid = select_next_problem_by_target(
                    conn, "alice", 100.0, tolerance_window=(75.0, 120.0)
                )
                self.assertIn(pid, (3, 5))

            # Assessment target 40.0 with exclude_ids=[1, 3] should pick near 40.0 (id=2)
            pid_assess = select_next_problem_by_target(conn, "alice", 40.0, exclude_ids=[1, 3])
            self.assertIn(pid_assess, (2, 5, 6))  # top 3 closest excluding 1, 3, 4

    def test_rating_badges_require_min_attempts(self):
        # High rating but < 50 attempts -> no rating badges earned
        stats_low_n = {
            "practice_points": 0.0,
            "contribution_points": 0,
            "max_streak": 0,
            "difficult_solved": 0,
            "subject_counts": {},
            "max_day_streak": 0,
            "max_week_streak": 0,
            "rating": 200.0,
            "rating_attempts": RATING_MIN_ATTEMPTS - 1,
        }
        badges_low, _, _ = evaluate_all_badges(stats_low_n)
        rating_earned_low = [b for b in badges_low if b["id"].startswith("rating_") and b["earned"]]
        self.assertEqual(rating_earned_low, [])

        # Rating 165 with >= 50 attempts -> 115, 135, 160 earned; 190, 220 locked
        stats_ok = dict(stats_low_n, rating=165.0, rating_attempts=RATING_MIN_ATTEMPTS)
        badges_ok, _, _ = evaluate_all_badges(stats_ok)
        earned_ids = {b["id"] for b in badges_ok if b["id"].startswith("rating_") and b["earned"]}
        self.assertEqual(earned_ids, {"rating_115", "rating_135", "rating_160"})


if __name__ == "__main__":
    unittest.main()
