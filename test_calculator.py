import contextlib
import io
import math
import unittest

from calculator import CalculatorError, evaluate_expression, main


class CalculatorTests(unittest.TestCase):
    def test_basic_arithmetic(self):
        self.assertEqual(evaluate_expression("2 + 3 * 4"), 14)
        self.assertEqual(evaluate_expression("(2 + 3) * 4"), 20)
        self.assertEqual(evaluate_expression("8 // 3"), 2)
        self.assertEqual(evaluate_expression("8 % 3"), 2)
        self.assertEqual(evaluate_expression("2 ** 3"), 8)

    def test_unary_arithmetic(self):
        self.assertEqual(evaluate_expression("-5 + 2"), -3)
        self.assertEqual(evaluate_expression("+5"), 5)

    def test_true_division(self):
        self.assertEqual(evaluate_expression("5 / 2"), 2.5)

    def test_math_functions_and_constants(self):
        self.assertEqual(evaluate_expression("sqrt(9)"), 3)
        self.assertEqual(evaluate_expression("log(100, 10)"), 2)
        self.assertAlmostEqual(evaluate_expression("sin(pi / 2)"), 1)
        self.assertEqual(evaluate_expression("floor(e)"), 2)
        self.assertEqual(evaluate_expression("round(tau, 2)"), round(math.tau, 2))

    def test_rejects_invalid_input(self):
        invalid_expressions = [
            "",
            "abc",
            "__import__('os').system('dir')",
            "[1, 2, 3]",
            "sum([1, 2, 3])",
            "sqrt(x=9)",
        ]

        for expression in invalid_expressions:
            with self.subTest(expression=expression):
                with self.assertRaises(CalculatorError):
                    evaluate_expression(expression)

    def test_rejects_division_by_zero(self):
        with self.assertRaises(CalculatorError):
            evaluate_expression("1 / 0")

    def test_rejects_math_domain_errors(self):
        with self.assertRaises(CalculatorError):
            evaluate_expression("sqrt(-1)")

    def test_help_command_exits_successfully(self):
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(main(["--help"]), 0)


if __name__ == "__main__":
    unittest.main()
