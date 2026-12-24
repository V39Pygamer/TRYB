"""Read-only SmartTailor reports and the analytics menu."""

from calendar import month_name
from collections import Counter
from datetime import date

from storage import read_data
from ui import get_choice, pause, show_error, show_header


_PENDING = {"Received", "Cutting", "Stitching", "Ready"}


def _active_orders():
    return (row for row in read_data("orders.csv") if row["status"] != "Cancelled")


def total_orders():
    return len(read_data("orders.csv"))


def popular_clothing():
    counts = Counter(row["clothing_type"] for row in _active_orders())
    highest = max(counts.values(), default=0)
    return sorted(name for name, count in counts.items() if count == highest)


def monthly_revenue(year, month):
    """Count each payment once, in the month the money was received."""
    prefix = date(year, month, 1).isoformat()[:8]
    return sum(
        int(row["amount"])
        for row in read_data("payments.csv")
        if row["payment_date"].startswith(prefix)
    )


def pending_orders():
    return [row for row in read_data("orders.csv") if row["status"] in _PENDING]


def completed_orders():
    return [row for row in read_data("orders.csv") if row["status"] == "Delivered"]


def repeat_customers():
    counts = Counter(row["customer_id"] for row in _active_orders())
    return sorted(customer for customer, count in counts.items() if count >= 2)


def tailor_workload():
    workload = {}
    for row in _active_orders():
        counts = workload.setdefault(
            row["tailor_name"], {"assigned": 0, "completed": 0, "pending": 0}
        )
        counts["assigned"] += 1
        if row["status"] == "Delivered":
            counts["completed"] += 1
        elif row["status"] in _PENDING:
            counts["pending"] += 1
    return workload


OPTIONS = (
    "Total orders",
    "Popular clothing",
    "Monthly revenue",
    "Pending orders",
    "Completed orders",
    "Repeat customers",
    "Tailor workload",
    "Business summary",
)


def _print_orders(rows):
    if not rows:
        print("No orders")
        return
    print("Order    Customer    Garment     Status       Due          Delivered    Tailor")
    for row in rows:
        print(
            f"{row['order_id']:<9}{row['customer_id']:<12}{row['clothing_type']:<12}"
            f"{row['status']:<13}{row['delivery_date']:<13}"
            f"{row['actual_delivery_date']:<13}{row['tailor_name']}"
        )


def _print_workload():
    workload = tailor_workload()
    width = max([8] + [len(name) for name in workload])
    print(f"{'Tailor':<{width}}{'Assigned':>12}{'Completed':>13}{'Pending':>11}")
    for name, counts in sorted(workload.items()):
        print(
            f"{name:<{width}}{counts['assigned']:>12}"
            f"{counts['completed']:>13}{counts['pending']:>11}"
        )
    if not workload:
        print("None")


def _print_revenue(year, month):
    print(f"Revenue received: INR {monthly_revenue(year, month)}")


def _print_summary():
    today = date.today()
    print(f"[8] Business summary    {month_name[today.month]} {today.year}")
    print(
        f"Orders {total_orders()}    Pending {len(pending_orders())}    "
        f"Completed {len(completed_orders())}"
    )
    print("Most popular:", ", ".join(popular_clothing()) or "None")
    _print_revenue(today.year, today.month)
    print("Repeat customers:", ", ".join(repeat_customers()) or "None")
    _print_workload()


def analytics_menu():
    while True:
        show_header("Analytics and reports")
        for number, label in enumerate(OPTIONS, 1):
            print(f"[{number}] {label}")
        print("[0] Back to main menu")
        choice = get_choice()
        if choice == "0":
            return
        try:
            if choice == "1":
                print("Total orders:", total_orders())
            elif choice == "2":
                print("Most popular:", ", ".join(popular_clothing()) or "None")
            elif choice == "3":
                print("Year (YYYY)")
                year = int(get_choice())
                print("Month (1-12)")
                month = int(get_choice())
                _print_revenue(year, month)
            elif choice == "4":
                _print_orders(pending_orders())
            elif choice == "5":
                _print_orders(completed_orders())
            elif choice == "6":
                print("Repeat customers:", ", ".join(repeat_customers()) or "None")
            elif choice == "7":
                _print_workload()
            elif choice == "8":
                _print_summary()
            else:
                show_error("Invalid option")
                continue
        except ValueError as error:
            show_error(str(error))
            continue
        pause()
