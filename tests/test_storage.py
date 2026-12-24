import csv
import tempfile
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch

import storage


class StorageTests(unittest.TestCase):
    def setUp(self):
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.data_path = Path(self.temporary_directory.name)
        self.data_patch = patch.object(storage, "DATA", self.data_path)
        self.data_patch.start()
        storage.initialize_files()

    def tearDown(self):
        self.data_patch.stop()
        self.temporary_directory.cleanup()

    def order(self, **overrides):
        row = {
            "order_id": "O001",
            "customer_id": "C001",
            "measurement_id": "M001",
            "clothing_type": "Shirt",
            "fabric": "Cotton",
            "requirements": "",
            "total_amount": "500",
            "order_date": "2026-12-20",
            "delivery_date": "2026-12-25",
            "actual_delivery_date": "",
            "status": "Received",
            "tailor_name": "Ravi",
        }
        row.update(overrides)
        return row

    def test_initialization_creates_headers_without_overwriting_data(self):
        customers_path = self.data_path / "customers.csv"
        customers_path.write_text(
            "customer_id,name,phone,address,active\nC001,Aishani,001,Home,1\n",
            encoding="utf-8",
        )

        storage.initialize_files()

        self.assertEqual(
            customers_path.read_text(encoding="utf-8"),
            "customer_id,name,phone,address,active\nC001,Aishani,001,Home,1\n",
        )
        for filename, fields in storage.FIELDS.items():
            with (self.data_path / filename).open(
                encoding="utf-8", newline=""
            ) as file:
                self.assertEqual(next(csv.reader(file)), fields)

    def test_rejects_incomplete_records_and_preserves_existing_file(self):
        storage.append_data("orders.csv", self.order())
        original = (self.data_path / "orders.csv").read_text(encoding="utf-8")

        with self.assertRaises(ValueError):
            storage.write_data("orders.csv", [{"order_id": "O002"}])

        self.assertEqual(
            (self.data_path / "orders.csv").read_text(encoding="utf-8"),
            original,
        )

    def test_search_and_daily_reports_use_their_contract_fields(self):
        storage.append_data("orders.csv", self.order())
        storage.append_data(
            "orders.csv",
            self.order(
                order_id="O002",
                order_date="2026-12-21",
                delivery_date="2026-12-26",
                actual_delivery_date="2026-12-26",
                status="Delivered",
            ),
        )

        self.assertEqual(storage.search_order("O001"), self.order())
        self.assertIsNone(storage.search_order("missing"))
        self.assertEqual(len(storage.search_orders_by_customer("C001")), 2)
        self.assertEqual(
            [row["order_id"] for row in storage.daily_orders("2026-12-20")],
            ["O001"],
        )
        self.assertEqual(
            [
                row["order_id"]
                for row in storage.daily_deliveries("2026-12-26")
            ],
            ["O002"],
        )

    def test_rewrite_failure_does_not_replace_existing_data(self):
        storage.append_data("orders.csv", self.order())
        original = (self.data_path / "orders.csv").read_text(encoding="utf-8")

        with patch.object(storage.os, "replace", side_effect=OSError("failed")):
            with self.assertRaises(OSError):
                storage.write_data("orders.csv", [])

        self.assertEqual(
            (self.data_path / "orders.csv").read_text(encoding="utf-8"),
            original,
        )
        self.assertEqual(list(self.data_path.glob("*.tmp")), [])

    def test_daily_reports_reject_non_iso_dates(self):
        with self.assertRaises(ValueError):
            storage.daily_orders("20-12-2026")

    def test_measurement_history_menu_reads_measurements_directly(self):
        measurement = {
            "measurement_id": "M001",
            "customer_id": "C001",
            "clothing_type": "Shirt",
            "chest": "90",
            "waist": "76",
            "shoulder": "40",
            "sleeve": "60",
            "length": "70",
            "measurement_date": "2026-12-20",
        }
        storage.append_data("measurements.csv", measurement)
        output = StringIO()

        with patch.object(storage, "get_choice", side_effect=["5", "0"]), patch.object(
            storage, "get_input", return_value="C001"
        ), patch.object(storage, "pause"), redirect_stdout(output):
            storage.data_menu()

        self.assertIn("M001 Shirt", output.getvalue())


if __name__ == "__main__":
    unittest.main()
