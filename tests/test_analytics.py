"""Run with python3 -m unittest discover -s tests -p test_analytics.py -v."""

import io
import sys
import unittest
from contextlib import redirect_stdout
from copy import deepcopy
from datetime import date
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch


def order(number=1, customer="C001", garment="Shirt", status="Received", tailor="Ravi"):
    return {
        "order_id": f"O{number:03d}", "customer_id": customer,
        "measurement_id": f"M{number:03d}", "clothing_type": garment,
        "fabric": "Cotton", "requirements": "", "total_amount": "500",
        "order_date": "2026-12-20", "delivery_date": "2026-12-25",
        "actual_delivery_date": "2026-12-25" if status == "Delivered" else "",
        "status": status, "tailor_name": tailor,
    }


def payment(number, amount, day, kind):
    return {
        "payment_id": f"P{number:03d}", "order_id": "O001",
        "amount": str(amount), "payment_date": day, "payment_type": kind,
    }


class AnalyticsTests(unittest.TestCase):
    def setUp(self):
        self.orders = []
        self.payments = []
        files = {"orders.csv": self.orders, "payments.csv": self.payments}
        storage = SimpleNamespace(read_data=files.__getitem__)
        self.ui = SimpleNamespace(
            show_header=Mock(), get_choice=Mock(), show_error=Mock(),
            show_success=Mock(), pause=Mock(),
        )
        # Isolate imports so the suite also runs before the shared modules land.
        path = Path(__file__).resolve().parents[1] / "analytics.py"
        spec = spec_from_file_location("analytics", path)
        self.app = module_from_spec(spec)
        with patch.dict(sys.modules, storage=storage, ui=self.ui):
            spec.loader.exec_module(self.app)
        self.ui.get_choice.assert_not_called()

    def menu(self, *choices):
        self.ui.get_choice.side_effect = choices
        output = io.StringIO()
        with redirect_stdout(output):
            self.app.analytics_menu()
        return output.getvalue()

    def test_empty_files(self):
        app = self.app
        self.assertEqual(app.total_orders(), 0)
        self.assertEqual(app.monthly_revenue(2026, 12), 0)
        self.assertEqual(app.popular_clothing(), [])
        self.assertEqual(app.pending_orders(), [])
        self.assertEqual(app.completed_orders(), [])
        self.assertEqual(app.repeat_customers(), [])
        self.assertEqual(app.tailor_workload(), {})
        output = self.menu("8", "0")
        self.assertIn("Most popular: None", output)
        self.assertIn("Repeat customers: None", output)

    def test_delivery_does_not_move_or_duplicate_advance(self):
        self.orders.append(order())
        self.payments.append(payment(1, 200, "2026-12-20", "Advance"))
        revenue = self.app.monthly_revenue
        self.assertEqual(revenue(2026, 12), 200)
        self.assertEqual(revenue(2027, 1), 0)
        self.payments.append(payment(2, 300, "2027-01-02", "Balance"))
        self.orders[0].update(status="Delivered", actual_delivery_date="2027-01-02")
        self.assertEqual(revenue(2026, 12), 200)
        self.assertEqual(revenue(2027, 1), 300)
        self.assertEqual(revenue(2026, 1), 0)
        self.assertEqual(self.app.completed_orders(), self.orders)
        self.assertEqual(self.app.pending_orders(), [])

    def test_full_and_advance_payments_in_same_month(self):
        self.payments.extend([
            payment(1, 200, "2026-12-01", "Advance"),
            dict(payment(2, 500, "2026-12-31", "Full"), order_id="O002"),
        ])
        amount = self.app.monthly_revenue(2026, 12)
        self.assertIs(type(amount), int)
        self.assertEqual(amount, 700)

    def test_ties_repeat_ids_and_cancelled_orders(self):
        self.orders.extend([
            order(1, "C003"), order(2, "C001", "Pant"),
            order(3, "C003", "Pant", "Delivered"), order(4, "C001"),
            order(5, "C002", "Dress"), order(6, "C002", "Shirt", "Cancelled"),
        ])
        self.assertEqual(self.app.total_orders(), 6)
        self.assertEqual(self.app.popular_clothing(), ["Pant", "Shirt"])
        self.assertEqual(self.app.repeat_customers(), ["C001", "C003"])

    def test_status_rows_and_workload(self):
        statuses = ("Received", "Cutting", "Stitching", "Ready", "Delivered", "Cancelled")
        for number, status in enumerate(statuses, 1):
            self.orders.append(order(number, status=status, tailor="Mira" if number == 2 else "Ravi"))
        original = deepcopy(self.orders)
        self.assertEqual(self.app.pending_orders(), original[:4])
        self.assertEqual(self.app.completed_orders(), original[4:5])
        self.assertEqual(self.app.tailor_workload(), {
            "Ravi": {"assigned": 4, "completed": 1, "pending": 3},
            "Mira": {"assigned": 1, "completed": 0, "pending": 1},
        })
        self.assertEqual(self.orders, original)

    def test_all_menu_choices_and_summary(self):
        self.orders.append(order())
        self.payments.append(payment(1, 200, "2026-12-20", "Advance"))
        with patch.object(self.app, "date", wraps=date) as clock:
            clock.today.return_value = date(2026, 12, 20)
            output = self.menu("1", "2", "3", "2026", "12", "4", "5", "6", "7", "8", "0")
        self.assertEqual(self.ui.pause.call_count, 8)
        self.ui.show_error.assert_not_called()
        self.assertIn("O001", output)
        self.assertEqual(output.count("Revenue received: INR 200"), 2)
        self.assertIn("[8] Business summary    December 2026", output)
        self.assertIn("Orders 1    Pending 1    Completed 0", output)
        self.assertIn("Most popular: Shirt", output)
        self.assertRegex(output, r"Ravi\s+1\s+0\s+1")

    def test_invalid_input_returns_to_menu(self):
        with self.assertRaises(ValueError):
            self.app.monthly_revenue(2026, 13)
        output = self.menu("9", "3", "bad", "3", "2026", "0", "1", "0")
        self.assertEqual(self.ui.show_error.call_count, 3)
        self.assertIn("Total orders: 0", output)


if __name__ == "__main__":
    unittest.main()
