import unittest
from utils import (
    normalize_math_answer,
    check_answer_match,
    is_unambiguous_math_answer,
    is_auto_gradable_answer,
    collect_answer_candidates,
    evaluate_submission,
    get_user_daily_stats,
    _parse_numeric_value,
)


class TestAnswerScoring(unittest.TestCase):
    def test_pi_variants_equivalence(self):
        forms = ["3pi", r"3\pi", "3*pi", r"3*\pi"]
        normalized = {normalize_math_answer(f) for f in forms}
        self.assertEqual(normalized, {"3*pi"})
        for f1 in forms:
            for f2 in forms:
                self.assertTrue(check_answer_match(f1, None, f2))

    def test_sqrt_and_pi_constant_expressions(self):
        pairs = [
            ("(14*sqrt(3))/3", "14*sqrt(3)/3"),
            ("sqrt(2)/2", "1/sqrt(2)"),
            ("32pi-64", "-64+32*pi"),
            (r"3\sqrt(2)-3", "3*sqrt(2) - 3"),
            ("5*pi/3", "5pi/3"),
            ("2(sqrt(3)+1)", "2 + 2*sqrt(3)"),
            ("2*sqrt13", "2*sqrt(13)"),
            (".3", "0.3"),
            ("-.3", "-0.3"),
        ]
        for a, b in pairs:
            self.assertTrue(check_answer_match(a, None, b), f"Expected {a!r} == {b!r}")
            self.assertTrue(check_answer_match(b, None, a), f"Expected {b!r} == {a!r}")

    def test_unambiguous_answers_require_exact_match(self):
        # Unevaluated expressions must not match an unambiguous true answer
        self.assertFalse(check_answer_match("3^4-4^3", None, "17"))
        self.assertFalse(check_answer_match("10+7", None, "17"))
        self.assertFalse(check_answer_match("5^12", None, "244140625"))
        self.assertFalse(check_answer_match("(1+sqrt(2))(1-sqrt(2))", None, "-1"))
        # Unreduced fractions must not match a reduced fraction answer
        self.assertFalse(check_answer_match("8/6", None, "4/3"))
        self.assertFalse(check_answer_match("6/8", None, "3/4"))
        # Different unambiguous representations must not match unless listed in accepted_answers
        self.assertFalse(check_answer_match("0.8", None, "4/5"))
        self.assertFalse(check_answer_match("3/10", None, ".3"))
        self.assertFalse(check_answer_match(".3", None, "3/10"))
        # Exact matches (with formatting normalization) still pass
        self.assertTrue(check_answer_match("17", None, "17"))
        self.assertTrue(check_answer_match("$17", None, "17"))
        self.assertTrue(check_answer_match(" 4 / 3 ", None, "4/3"))
        self.assertTrue(check_answer_match("0.8", '["4/5", "0.8"]', "4/5"))

    def test_non_matching_numeric_expressions(self):
        self.assertFalse(check_answer_match("3.14", None, "pi"))
        self.assertFalse(check_answer_match("1.414", None, "sqrt(2)"))
        self.assertFalse(check_answer_match("3*sqrt(2)", None, "2*sqrt(3)"))

    def test_unsafe_or_algebraic_expressions_return_none(self):
        self.assertIsNone(_parse_numeric_value("(4+sqrt(5))*a"))
        self.assertIsNone(_parse_numeric_value("sqrt(-1)"))
        self.assertIsNone(_parse_numeric_value("1/0"))
        self.assertIsNone(_parse_numeric_value("__import__('os').system('echo hi')"))
        self.assertIsNone(_parse_numeric_value("10^10000"))

    def test_time_normalization(self):
        self.assertEqual(normalize_math_answer("10:25 a.m."), "10:25am")
        self.assertEqual(normalize_math_answer("10:25 am"), "10:25am")
        self.assertEqual(normalize_math_answer("10:25a.m."), "10:25am")
        self.assertEqual(normalize_math_answer("4:16 P.M."), "4:16pm")
        self.assertTrue(check_answer_match("10:25 am", None, "10:25 a.m."))
        self.assertTrue(check_answer_match("4:16pm", None, "4:16 p.m."))
        self.assertFalse(check_answer_match("10:25 am", None, "10:25 pm"))

    def test_single_letter_and_word_answers(self):
        self.assertTrue(check_answer_match("tuesday", None, "Tuesday"))
        self.assertTrue(check_answer_match("  b ", None, "B"))
        self.assertTrue(check_answer_match("YELLOW", None, "Yellow"))
        self.assertTrue(check_answer_match("cbad", None, "CBAD"))
        self.assertTrue(check_answer_match("equals", None, "EQUALS"))
        self.assertFalse(check_answer_match("monday", None, "Tuesday"))

    def test_unambiguous_unchanged(self):
        self.assertTrue(is_unambiguous_math_answer("42"))
        self.assertTrue(is_unambiguous_math_answer("1,000"))
        self.assertTrue(is_unambiguous_math_answer("4/5"))
        self.assertTrue(is_unambiguous_math_answer(".3"))
        self.assertTrue(is_unambiguous_math_answer("-.3"))
        self.assertFalse(is_unambiguous_math_answer("3*sqrt(2)"))
        self.assertFalse(is_unambiguous_math_answer("9pi"))

    def test_coordinate_tuples_not_collapsed_to_numbers(self):
        self.assertEqual(normalize_math_answer("(1,1)"), "(1,1)")
        self.assertEqual(normalize_math_answer("(15, 4)"), "(15,4)")
        self.assertIsNone(_parse_numeric_value("(1,1)"))
        self.assertIsNone(_parse_numeric_value("(15,4)"))
        self.assertTrue(check_answer_match("(1, 1)", None, "(1,1)"))
        self.assertFalse(check_answer_match("11", None, "(1,1)"))
        self.assertFalse(check_answer_match("154", None, "(15, 4)"))
        self.assertTrue(check_answer_match("1000", None, "1,000"))

    def test_is_auto_gradable_answer(self):
        # Auto-gradable categories
        for ans in [
            "42",
            "4/5",
            "0.25",
            "3*sqrt(2)",
            "5*pi/3",
            "32*pi*sqrt(3)",
            "5^12",
            "(1,1)",
            "(-10, 21)",
            "2:05",
            "10:25 a.m.",
            "4:16 p.m.",
            "Tuesday",
            "B",
            "east",
        ]:
            self.assertTrue(is_auto_gradable_answer(ans), f"Expected auto-gradable: {ans!r}")

        # Remaining self-graded categories
        for ans in [
            "2x/(x^2+1)",
            "October 30",
            "(4+sqrt(5))*a",
            "x+1",
            "36xy",
            "-2,5",
            "A, A, D, C",
            "2, 4",
            "1100_3",
            "",
        ]:
            self.assertFalse(is_auto_gradable_answer(ans), f"Expected self-graded: {ans!r}")

    def test_unicode_math_symbol_normalization(self):
        self.assertEqual(normalize_math_answer("3√2"), "3*sqrt2")
        self.assertEqual(normalize_math_answer("5×π"), "5*pi")
        self.assertTrue(check_answer_match("3√2", None, "3*sqrt(2)"))
        self.assertTrue(check_answer_match("5·π", None, "5*pi"))

    def test_mixed_numbers(self):
        # Preserve canonical "whole num/den" without converting to/from improper fractions (MathCounts rule)
        self.assertEqual(normalize_math_answer("4 3/4"), "4 3/4")
        self.assertEqual(normalize_math_answer("4  3 / 4"), "4 3/4")
        self.assertEqual(normalize_math_answer("-2 1/3"), "-2 1/3")
        self.assertTrue(check_answer_match("4 3/4", None, "4 3/4"))
        self.assertTrue(check_answer_match("4  3 / 4", None, "4 3/4"))
        # Mixed numbers and improper fractions must NOT match each other unless listed in accepted_answers
        self.assertFalse(check_answer_match("4 3/4", None, "19/4"))
        self.assertFalse(check_answer_match("19/4", None, "4 3/4"))
        self.assertFalse(check_answer_match("4 6/8", None, "4 3/4"))
        self.assertTrue(check_answer_match("4 3/4", '["19/4", "4 3/4"]', "19/4"))

    def test_evaluate_submission_deduplicated(self):
        cands = collect_answer_candidates("19/4", '["19/4", "4 3/4", "", null]')
        self.assertEqual(cands, ["19/4", "4 3/4"])
        res_ok = evaluate_submission("4 3/4", "19/4", '["4 3/4"]')
        self.assertTrue(res_ok["matched"])
        self.assertTrue(res_ok["is_unambiguous"])
        self.assertTrue(res_ok["can_auto_grade"])
        res_strict = evaluate_submission("4 3/4", "19/4", None)
        self.assertFalse(res_strict["matched"])
        self.assertTrue(res_strict["can_auto_grade"])
        res_bad = evaluate_submission("5", "3*sqrt(2)", None)
        self.assertFalse(res_bad["matched"])
        self.assertFalse(res_bad["is_unambiguous"])
        self.assertTrue(res_bad["can_auto_grade"])
        res_self = evaluate_submission("foo", "2x/(x^2+1)", None)
        self.assertFalse(res_self["matched"])
        self.assertFalse(res_self["can_auto_grade"])

    def test_get_user_daily_stats(self):
        import datetime, sqlalchemy
        engine = sqlalchemy.create_engine("sqlite:///:memory:")
        today = datetime.date(2026, 12, 21)
        with engine.begin() as conn:
            conn.execute(sqlalchemy.text(
                "CREATE TABLE results_alice (id INTEGER PRIMARY KEY, problem_id INTEGER, result INTEGER, time TEXT)"
            ))
            rows = [
                (1, 10, 2, "2026-12-21 10:00:00"),
                (2, 11, 2, "2026-12-21 11:00:00"),
                (3, 12, 0, "2026-12-21 12:00:00"),
                (4, 13, 2, "2026-12-20 09:00:00"),
                (5, 14, 0, "2026-12-19 08:00:00"),
                (6, 15, 2, "2026-12-17 08:00:00"),  # gap on Dec 18
            ]
            for r in rows:
                conn.execute(
                    sqlalchemy.text("INSERT INTO results_alice VALUES (:id, :pid, :res, :t)"),
                    {"id": r[0], "pid": r[1], "res": r[2], "t": r[3]},
                )
        with engine.connect() as conn:
            stats = get_user_daily_stats(conn, "alice", today=today)
            self.assertEqual(stats, {"solved_today": 2, "current_day_streak": 3})
            # If checked a day later with no Dec 22 activity, streak is still 3
            stats_next = get_user_daily_stats(conn, "alice", today=datetime.date(2026, 12, 22))
            self.assertEqual(stats_next, {"solved_today": 0, "current_day_streak": 3})
            # Missing table returns zeros
            self.assertEqual(get_user_daily_stats(conn, "nobody", today=today), {"solved_today": 0, "current_day_streak": 0})


if __name__ == "__main__":
    unittest.main()
