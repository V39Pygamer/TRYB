"""Run from the project root: python -m unittest discover -s tests -p test_customers.py -v"""

import io
import sys
import unittest
from contextlib import redirect_stdout
from datetime import date
from unittest.mock import Mock, patch


# Keep tests independent of the team's CSV files, even before setup is merged.
with patch.dict(sys.modules, {"storage": Mock(), "ui": Mock()}):
    sys.modules.pop("customers", None)
    import customers as c


class CustomerTests(unittest.TestCase):
    def setUp(self):
        self.data = {"customers.csv": [], "measurements.csv": [], "orders.csv": []}
        # Reading a copy catches edits which forget to call write_data.
        def read(filename):
            return [row.copy() for row in self.data[filename]]

        def append(filename, row):
            self.data[filename].append(row.copy())

        def write(filename, rows):
            self.data[filename] = [row.copy() for row in rows]

        helpers = patch.multiple(c, read_data=read, append_data=append, write_data=write)
        helpers.start()
        self.addCleanup(helpers.stop)
        self.person = c.add_customer("Aishani", "9876543210", "Bengaluru")

    def test_register_search_and_edit(self):
        self.assertEqual(self.person, self.data["customers.csv"][0])
        second = c.add_customer("Ravi", "00123", "Flat 2, Bengaluru")
        self.assertEqual(c.search_customer(""), [self.person, second])
        for keyword in ("c001", " ISHa ", "7654"):
            self.assertEqual(c.search_customer(keyword), [self.person])
        self.assertEqual(c.get_customer("c002")["phone"], "00123")
        edited = c.update_customer("C002", "Ravi K", "00123", "Mysuru")
        self.assertEqual(edited, c.get_customer("C002"))
        self.assertEqual(edited["name"], "Ravi K")
        self.assertEqual(c.get_customer("C001"), self.person)

    def test_invalid_customers(self):
        with self.assertRaises(ValueError):
            c.add_customer("   ", "123", "City")
        with self.assertRaises(ValueError):
            c.update_customer("C999", "Ravi", "123", "City")
        self.assertFalse(c.delete_customer("C999"))
        self.assertEqual(c.search_customer(""), [self.person])

    def test_ids_use_largest_suffix(self):
        self.assertEqual(c.generate_order_id(), "O001")
        for code in ("O999", "O1000", "O002"):
            self.data["orders.csv"].append({"order_id": code, "status": "Cancelled"})
        self.assertEqual(c.generate_order_id(), "O1001")
        self.assertTrue(c.delete_customer("C001"))
        self.assertEqual(c.generate_customer_id(), "C002")

    def test_same_day_versions_and_deactivation(self):
        with patch.object(c, "date") as clock:
            clock.today.return_value = date(2026, 12, 20)
            first = c.add_measurement("C001", "Shirt", 96, 82, 44, 60, 72)
            self.assertEqual(first["measurement_id"], "M001")
            self.assertEqual(first["measurement_date"], "2026-12-20")
            self.assertEqual(first["chest"], "96")
            order = {
                "order_id": c.generate_order_id(), "customer_id": "C001",
                "measurement_id": first["measurement_id"], "clothing_type": "Shirt",
                "fabric": "", "requirements": "", "total_amount": "500",
                "order_date": "2026-12-20", "delivery_date": "2026-12-25",
                "actual_delivery_date": "", "status": "Received", "tailor_name": "Ravi"
            }
            self.data["orders.csv"].append(order.copy())
            second = c.add_measurement("C001", "SHIRT", 98, 82, 44, 60, 72)
            pant = c.add_measurement("C001", "pant", "", 82, "", "", 100)
            self.assertEqual(pant["sleeve"], "")
            self.assertEqual(pant["clothing_type"], "Pant")
            c.add_customer("Other", "0123", "City")
            c.add_measurement("C002", "Shirt", 90, "", "", "", "")
        self.assertEqual(second["measurement_id"], "M002")
        self.assertEqual(c.get_latest_measurement("C001", "shirt"), second)
        self.assertIsNone(c.get_latest_measurement("C001", "Dress"))
        self.assertTrue(c.delete_customer("C001"))
        self.assertFalse(c.delete_customer("C001"))
        self.assertIsNone(c.get_customer("C001"))
        self.assertEqual(c.search_customer(""), [c.get_customer("C002")])
        self.assertEqual(c.get_measurement_history("C001"), [first, second, pant])
        self.assertEqual(self.data["orders.csv"], [order])
        with self.assertRaises(ValueError):
            c.add_measurement("C001", "Shirt", 95, "", "", "", "")

    def test_invalid_measurements_never_append(self):
        for value in ("", "0", "-1", "abc", "nan", "inf"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                c.add_measurement("C001", "Shirt", value, "", "", "", "")
        with self.assertRaises(ValueError):
            c.add_measurement("C001", "Shirt", "95", "-2", "", "", "")
        with self.assertRaises(ValueError):
            c.add_measurement("C001", "Hat", 95, "", "", "", "")
        self.assertEqual(c.get_measurement_history("C001"), [])

    def test_every_menu_option_and_retry(self):
        choices = ["9", "1", "2", "3", "4", "6", "7", "8", "5", "0"]
        answers = ["Ravi", "012", "City", "avi", "C002", "Ravi K", "012", "City",
                   "C001", "Shirt", "96", "82", "44", "60", "72",
                   "C001", "Shirt", "98", "82", "44", "60", "72", "C001", "C002"]
        output = io.StringIO()
        with patch.object(c, "get_choice", side_effect=choices), \
             patch.object(c, "get_input", side_effect=answers), redirect_stdout(output), \
             patch.object(c, "show_success") as success, patch.object(c, "show_error") as error:
            c.customer_menu()
        error.assert_called_once_with("Invalid option")
        success.assert_any_call("Customer C002 registered")
        success.assert_any_call("Measurement M002 saved")
        self.assertIn("Chest 96 cm", output.getvalue())
        self.assertIn("Chest 98 cm", output.getvalue())
        self.assertIsNone(c.get_customer("C002"))

    def test_menu_recovers_from_value_error(self):
        with patch.object(c, "get_choice", side_effect=["1", "2", "0"]), \
             patch.object(c, "get_input", side_effect=["", "123", "City"]), \
             patch.object(c, "show_error") as error, redirect_stdout(io.StringIO()) as output:
            c.customer_menu()
        error.assert_called_once()
        self.assertIn("Aishani", output.getvalue())


if __name__ == "__main__":
    unittest.main()
