"""Tests for the initial and resumed arithmetic state contract."""
import unittest

from model.apex_mac_model import ErrorBudgetMAC, product_error_bound_q30


class InitialStateTests(unittest.TestCase):
    def test_negative_spend_cannot_create_free_error_budget(self):
        with self.assertRaisesRegex(ValueError, "Initial error spent"):
            ErrorBudgetMAC(budget_q30=0, error_spent_q30=-10**9).step(12000, -9000)

    def test_spend_cannot_start_above_budget(self):
        with self.assertRaisesRegex(ValueError, "Initial error spent"):
            ErrorBudgetMAC(budget_q30=3, error_spent_q30=4)

    def test_initial_accumulator_must_fit_signed_width(self):
        for bad in (-129, 128):
            with self.subTest(accumulator=bad):
                with self.assertRaisesRegex(ValueError, "Initial accumulator"):
                    ErrorBudgetMAC(budget_q30=0, accumulator_width=8, accumulator_q30=bad)

    def test_negative_initial_operation_count_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "Initial operation count"):
            ErrorBudgetMAC(budget_q30=0, operation_count=-1)

    def test_fixed_point_state_fields_require_integer_values(self):
        for name, bad in (("budget_q30", 10.5), ("accumulator_width", 48.0),
                          ("error_spent_q30", 0.0), ("accumulator_q30", 0.0),
                          ("operation_count", True)):
            with self.subTest(name=name):
                fields = {"budget_q30": 50, name: bad}
                with self.assertRaisesRegex(ValueError, f"{name} must be an integer"):
                    ErrorBudgetMAC(**fields)

    def test_valid_resumed_state_continues_at_budget_boundary(self):
        a, b = 12000, -9000
        bound = product_error_bound_q30(a, b, 4)
        mac = ErrorBudgetMAC(budget_q30=bound + 7, error_spent_q30=7,
                             accumulator_q30=23, operation_count=2)
        self.assertEqual(mac.step(a, b), 4)
        self.assertEqual(mac.remaining_budget_q30, 0)
        self.assertEqual(mac.step(a, b), 16)
        self.assertEqual(mac.operation_count, 4)
        for limit in (-128, 127):
            with self.subTest(accumulator=limit):
                edge = ErrorBudgetMAC(budget_q30=0, accumulator_width=8, accumulator_q30=limit)
                self.assertEqual(edge.step(0, 0), 16)
                self.assertEqual(edge.accumulator_q30, limit)
