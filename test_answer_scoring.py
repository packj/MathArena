import unittest
from utils import (
    normalize_math_answer,
    check_answer_match,
    is_unambiguous_math_answer,
    is_auto_gradable_answer,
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


if __name__ == "__main__":
    unittest.main()
