"""E - Alterations, delivery alerts and customer feedback."""

from datetime import date, datetime, timedelta

import A_data
import B_customers
import C_orders


ALTERATION_FIELDS = [
    "alteration_id", "order_id", "alteration_type",
    "charge", "alteration_date"
]

FEEDBACK_FIELDS = [
    "order_id", "rating", "comment", "feedback_date"
]

ALTERATION_CHARGES = {
    "loosen": 150,
    "tighten": 150,
    "shorten": 200,
    "lengthen": 200
}


def services_menu():
    while True:
        A_data.clear_screen()
        A_data.header("Alterations, Alerts and Feedback")
        print("1. Record alteration")
        print("2. View alterations")
        print("3. Pre-delivery measurement check")
        print("4. Overdue orders")
        print("5. Orders due within 2 days")
        print("6. Record customer feedback")
        print("7. Average ratings")
        print("8. Back")

        choice = A_data.ask("\nChoose option: ")
        if choice == "1":
            record_alteration()
        elif choice == "2":
            view_alterations()
        elif choice == "3":
            measurement_check()
        elif choice == "4":
            overdue_orders()
        elif choice == "5":
            due_soon()
        elif choice == "6":
            record_feedback()
        elif choice == "7":
            average_ratings()
        elif choice == "8":
            return
        else:
            print("Invalid option.")
            A_data.pause()


def record_alteration():
    A_data.header("Record Alteration")
    order_id = A_data.ask("Original delivered order ID: ")
    order = C_orders.find_order(order_id)
    if order is None:
        print("Order not found.")
        A_data.pause()
        return
    if order["status"] != "Delivered":
        print("Alterations can only be recorded for delivered orders.")
        A_data.pause()
        return

    print("Types: loosen, tighten, shorten, lengthen")
    alteration_type = A_data.ask("Alteration type: ").lower()
    if alteration_type not in ALTERATION_CHARGES:
        print("Invalid alteration type.")
        A_data.pause()
        return

    # The dictionary provides the fixed price for each alteration type.
    charge = ALTERATION_CHARGES[alteration_type]
    alterations = A_data.read_csv("alterations.csv")
    alteration_id = A_data.generate_id(
        alterations, "alteration_id", "ALT-", 3001
    )
    alteration = {
        "alteration_id": alteration_id,
        "order_id": order["order_id"],
        "alteration_type": alteration_type,
        "charge": str(charge),
        "alteration_date": date.today().isoformat()
    }
    alterations.append(alteration)
    A_data.write_csv("alterations.csv", ALTERATION_FIELDS, alterations)

    # Add the alteration charge to the existing order balance.
    orders = A_data.read_csv("orders.csv")
    for saved_order in orders:
        if saved_order["order_id"] == order["order_id"]:
            saved_order["balance"] = str(
                float(saved_order["balance"]) + charge
            )
    A_data.write_csv("orders.csv", C_orders.ORDER_FIELDS, orders)

    print("Alteration recorded.")
    print("Flat charge: Rs.", charge)
    print("Added to order balance.")
    A_data.pause()


def view_alterations():
    A_data.header("Alteration Records")
    alterations = A_data.read_csv("alterations.csv")
    rows = []
    for alteration in alterations:
        rows.append([
            alteration["alteration_id"], alteration["order_id"],
            alteration["alteration_type"], alteration["charge"],
            alteration["alteration_date"]
        ])
    A_data.print_table(
        ["ID", "Order", "Type", "Charge", "Date"],
        rows
    )
    A_data.pause()


def measurement_check():
    A_data.header("Pre-delivery Measurement Check")
    order_id = A_data.ask("Order ID: ")
    order = C_orders.find_order(order_id)
    if order is None:
        print("Order not found.")
        A_data.pause()
        return

    latest = B_customers.latest_measurements(
        order["customer_id"], order["clothing_type"]
    )
    if latest is None:
        print("No latest measurements found.")
        A_data.pause()
        return

    # Compare each saved order measurement with the customer's newest values.
    fields = ["chest", "waist", "shoulder", "sleeve", "length"]
    differences = []
    for field in fields:
        saved = str(order[field])
        current = str(latest[field])
        if saved != current:
            differences.append([field.title(), saved, current])

    if differences:
        print("MEASUREMENT CHANGES DETECTED")
        A_data.print_table(["Measurement", "At Order", "Latest"], differences)
        print("Action: confirm a re-fit or updated measurements before delivery.")
    else:
        print("No measurement differences found.")
    A_data.pause()


def parse_date(value):
    return datetime.strptime(value, "%Y-%m-%d").date()


def overdue_orders():
    A_data.header("Overdue Orders")
    today = date.today()
    rows = []
    for order in A_data.read_csv("orders.csv"):
        if order["status"] not in ["Delivered", "Cancelled"]:
            try:
                delivery_date = parse_date(order["delivery_date"])
                if delivery_date < today:
                    rows.append([
                        order["order_id"], order["customer_id"],
                        order["delivery_date"], order["status"]
                    ])
            except ValueError:
                pass
    A_data.print_table(
        ["Order", "Customer", "Expected", "Status"],
        rows
    )
    A_data.pause()


def due_soon():
    A_data.header("Orders Due Within 2 Days")
    today = date.today()
    # Both today and the next two days are included in this alert.
    limit = today + timedelta(days=2)
    rows = []
    for order in A_data.read_csv("orders.csv"):
        if order["status"] not in ["Delivered", "Cancelled"]:
            try:
                delivery_date = parse_date(order["delivery_date"])
                if today <= delivery_date <= limit:
                    rows.append([
                        order["order_id"], order["customer_id"],
                        order["delivery_date"], order["status"]
                    ])
            except ValueError:
                pass
    A_data.print_table(
        ["Order", "Customer", "Due Date", "Status"],
        rows
    )
    A_data.pause()


def record_feedback():
    A_data.header("Customer Feedback")
    order_id = A_data.ask("Delivered order ID: ")
    order = C_orders.find_order(order_id)
    if order is None:
        print("Order not found.")
        A_data.pause()
        return
    if order["status"] != "Delivered":
        print("Feedback is accepted only for delivered orders.")
        A_data.pause()
        return

    rating = A_data.ask_int("Rating (1-5): ", 1, 5)
    comment = A_data.ask("Short comment: ")
    feedback = {
        "order_id": order["order_id"],
        "rating": str(rating),
        "comment": comment,
        "feedback_date": date.today().isoformat()
    }

    feedback_rows = A_data.read_csv("feedback.csv")
    feedback_rows.append(feedback)
    A_data.write_csv("feedback.csv", FEEDBACK_FIELDS, feedback_rows)
    print("Feedback saved.")
    A_data.pause()


def average_ratings():
    A_data.header("Average Ratings")
    feedback_rows = A_data.read_csv("feedback.csv")
    if not feedback_rows:
        print("No feedback records found.")
        A_data.pause()
        return

    # Keep a running total and count, then divide to get each average.
    by_tailor = {}
    tailor_counts = {}
    by_type = {}
    type_counts = {}

    for feedback in feedback_rows:
        order = C_orders.find_order(feedback["order_id"])
        if order is not None:
            rating = float(feedback["rating"])
            tailor = order["tailor"].strip().title()
            clothing_type = order["clothing_type"].title()

            by_tailor[tailor] = by_tailor.get(tailor, 0.0) + rating
            tailor_counts[tailor] = tailor_counts.get(tailor, 0) + 1
            by_type[clothing_type] = by_type.get(clothing_type, 0.0) + rating
            type_counts[clothing_type] = type_counts.get(clothing_type, 0) + 1

    print("AVERAGE RATING BY TAILOR")
    tailor_rows = []
    for tailor in sorted(by_tailor):
        average = by_tailor[tailor] / tailor_counts[tailor]
        tailor_rows.append([tailor, str(round(average, 2))])
    A_data.print_table(["Tailor", "Average"], tailor_rows)

    print("\nAVERAGE RATING BY CLOTHING TYPE")
    type_rows = []
    for clothing_type in sorted(by_type):
        average = by_type[clothing_type] / type_counts[clothing_type]
        type_rows.append([clothing_type, str(round(average, 2))])
    A_data.print_table(["Clothing Type", "Average"], type_rows)
    A_data.pause()
