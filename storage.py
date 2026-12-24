import csv
import os
import tempfile
from datetime import date
from pathlib import Path

from ui import get_choice, get_input, pause, show_error, show_header, show_success


DATA = Path(__file__).resolve().parent / "data"
FIELDS = {
    "customers.csv": "customer_id,name,phone,address,active".split(","),
    "measurements.csv": (
        "measurement_id,customer_id,clothing_type,chest,waist,"
        "shoulder,sleeve,length,measurement_date"
    ).split(","),
    "orders.csv": (
        "order_id,customer_id,measurement_id,clothing_type,fabric,"
        "requirements,total_amount,order_date,delivery_date,"
        "actual_delivery_date,status,tailor_name"
    ).split(","),
    "payments.csv": "payment_id,order_id,amount,payment_date,payment_type".split(","),
}


def _fields_for(filename):
    try:
        return FIELDS[filename]
    except KeyError as exc:
        raise ValueError("Unsupported data file") from exc


def _validate_record(filename, record):
    fields = _fields_for(filename)
    if not isinstance(record, dict) or set(record) != set(fields):
        raise ValueError("Record must contain every CSV column exactly once")
    if any(not isinstance(record[field], str) for field in fields):
        raise ValueError("CSV values must be strings")


def initialize_files():
    DATA.mkdir(parents=True, exist_ok=True)
    for filename in FIELDS:
        if not (DATA / filename).exists():
            write_data(filename, [])


def read_data(filename):
    fields = _fields_for(filename)
    path = DATA / filename
    with path.open(encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        if reader.fieldnames != fields:
            raise ValueError("Unexpected CSV header")
        records = []
        for row in reader:
            if None in row or any(row[field] is None for field in fields):
                raise ValueError("Incomplete CSV row")
            _validate_record(filename, row)
            records.append(row)
        return records


def write_data(filename, records):
    fields = _fields_for(filename)
    DATA.mkdir(parents=True, exist_ok=True)
    destination = DATA / filename
    temporary_path = None
    try:
        with tempfile.NamedTemporaryFile(
            mode="w",
            encoding="utf-8",
            newline="",
            dir=DATA,
            prefix=filename + ".",
            suffix=".tmp",
            delete=False,
        ) as temporary_file:
            temporary_path = Path(temporary_file.name)
            writer = csv.DictWriter(temporary_file, fieldnames=fields)
            writer.writeheader()
            for record in records:
                _validate_record(filename, record)
                writer.writerow(record)
        os.replace(temporary_path, destination)
        temporary_path = None
    finally:
        if temporary_path is not None and temporary_path.exists():
            temporary_path.unlink()


def append_data(filename, record):
    fields = _fields_for(filename)
    _validate_record(filename, record)
    read_data(filename)
    with (DATA / filename).open("a", encoding="utf-8", newline="") as file:
        csv.DictWriter(file, fieldnames=fields).writerow(record)


def search_order(order_id):
    order_id = order_id.strip()
    if not order_id:
        raise ValueError("Order ID is required")
    return next(
        (row for row in read_data("orders.csv") if row["order_id"] == order_id),
        None,
    )


def search_orders_by_customer(customer_id):
    customer_id = customer_id.strip()
    if not customer_id:
        raise ValueError("Customer ID is required")
    return [
        row
        for row in read_data("orders.csv")
        if row["customer_id"] == customer_id
    ]


def _validate_date(date_text):
    try:
        parsed_date = date.fromisoformat(date_text)
    except (TypeError, ValueError) as exc:
        raise ValueError("Date must use YYYY-MM-DD format") from exc
    if parsed_date.isoformat() != date_text:
        raise ValueError("Date must use YYYY-MM-DD format")
    return date_text


def daily_orders(date_text):
    date_text = _validate_date(date_text)
    return [
        row
        for row in read_data("orders.csv")
        if row["order_date"] == date_text
    ]


def daily_deliveries(date_text):
    date_text = _validate_date(date_text)
    return [
        row
        for row in read_data("orders.csv")
        if row["actual_delivery_date"] == date_text
    ]


def _format_order(row):
    return (
        f"{row['order_id']:<8} {row['customer_id']:<6} "
        f"{row['clothing_type']:<8} {row['tailor_name']:<8} {row['status']}"
    )


def _show_order_results(rows, empty_message):
    if rows:
        for row in rows:
            print(_format_order(row))
    else:
        show_error(empty_message)


def _search_order_menu():
    order_id = get_input("Enter order ID: ").strip()
    row = search_order(order_id)
    if row is None:
        show_error("Order not found")
    else:
        print(_format_order(row))
        show_success("Order found")


def _search_customer_menu():
    customer_id = get_input("Enter customer ID: ").strip()
    rows = search_orders_by_customer(customer_id)
    _show_order_results(rows, "No orders found for this customer")


def _daily_orders_menu():
    report_date = get_input("Enter order date (YYYY-MM-DD): ").strip()
    rows = daily_orders(report_date)
    print(f"{report_date}    {len(rows)} {'order' if len(rows) == 1 else 'orders'}")
    for row in rows:
        print(_format_order(row))


def _daily_deliveries_menu():
    report_date = get_input("Enter delivery date (YYYY-MM-DD): ").strip()
    rows = daily_deliveries(report_date)
    print(f"{report_date}    {len(rows)} delivered")
    for row in rows:
        print(_format_order(row))


def _measurement_history_menu():
    customer_id = get_input("Enter customer ID: ").strip()
    if not customer_id:
        raise ValueError("Customer ID is required")
    rows = [
        row
        for row in read_data("measurements.csv")
        if row["customer_id"] == customer_id
    ]
    if not rows:
        show_error("No measurement history found for this customer")
        return
    for row in rows:
        print(
            f"{row['measurement_id']} {row['clothing_type']} "
            f"chest {row['chest']} waist {row['waist']} "
            f"shoulder {row['shoulder']} sleeve {row['sleeve']} "
            f"length {row['length']} {row['measurement_date']}"
        )


OPTIONS = (
    "Search by order ID",
    "Search by customer ID",
    "Daily orders",
    "Daily deliveries",
    "Measurement history",
)

_HANDLERS = {
    "1": _search_order_menu,
    "2": _search_customer_menu,
    "3": _daily_orders_menu,
    "4": _daily_deliveries_menu,
    "5": _measurement_history_menu,
}


def data_menu():
    while True:
        show_header("Storage and integration")
        for number, label in enumerate(OPTIONS, 1):
            print(f"[{number}] {label}")
        print("[0] Back to main menu")
        choice = get_choice()
        if choice == "0":
            return
        handler = _HANDLERS.get(choice)
        if handler is None:
            show_error("Invalid choice")
            continue
        try:
            handler()
        except ValueError as exc:
            show_error(str(exc))
        pause()
