"""D - Analytics and reports."""

from datetime import datetime

import A_data


def analytics_menu():
    while True:
        A_data.clear_screen()
        A_data.header("Analytics and Reports")
        print("1. Order summary")
        print("2. Most popular clothing types")
        print("3. Monthly revenue")
        print("4. Pending and completed orders")
        print("5. Repeated customers")
        print("6. Tailor workload")
        print("7. Daily order and delivery report")
        print("8. Back")

        choice = A_data.ask("\nChoose option: ")
        if choice == "1":
            order_summary()
        elif choice == "2":
            popular_types()
        elif choice == "3":
            monthly_revenue()
        elif choice == "4":
            pending_completed()
        elif choice == "5":
            repeated_customers()
        elif choice == "6":
            tailor_workload()
        elif choice == "7":
            daily_report()
        elif choice == "8":
            return
        else:
            print("Invalid option.")
            A_data.pause()


def order_summary():
    A_data.header("Order Summary")
    orders = A_data.read_csv("orders.csv")
    print("Total tailoring orders:", len(orders))

    status_counts = {}
    for order in orders:
        status = order["status"]
        status_counts[status] = status_counts.get(status, 0) + 1

    rows = []
    for status in sorted(status_counts):
        rows.append([status, status_counts[status]])
    A_data.print_table(["Status", "Count"], rows)
    A_data.pause()


def popular_types():
    A_data.header("Most Popular Clothing Types")
    counts = {}
    for order in A_data.read_csv("orders.csv"):
        clothing_type = order["clothing_type"].title()
        counts[clothing_type] = counts.get(clothing_type, 0) + 1

    rows = []
    for clothing_type in sorted(counts, key=lambda name: counts[name], reverse=True):
        rows.append([clothing_type, counts[clothing_type]])
    A_data.print_table(["Clothing Type", "Orders"], rows)
    A_data.pause()


def monthly_revenue():
    A_data.header("Monthly Revenue")
    month = A_data.ask("Enter month (YYYY-MM): ")
    try:
        datetime.strptime(month + "-01", "%Y-%m-%d")
    except ValueError:
        print("Invalid month. Use YYYY-MM.")
        A_data.pause()
        return

    # Count payments collected in this month, plus alterations charged this month.
    revenue = 0.0
    orders = A_data.read_csv("orders.csv")
    for order in orders:
        if order["order_date"].startswith(month):
            revenue = revenue + float(order["advance"])
            # Alteration charges are also revenue and are added to the total.
            for alteration in A_data.read_csv("alterations.csv"):
                if alteration["order_id"] == order["order_id"]:
                    if alteration["alteration_date"].startswith(month):
                        revenue = revenue + float(alteration["charge"])

    print("Revenue for", month, ": Rs.", round(revenue, 2))
    A_data.pause()


def pending_completed():
    A_data.header("Pending and Completed Orders")
    pending = []
    completed = []
    for order in A_data.read_csv("orders.csv"):
        if order["status"] == "Delivered" or order["status"] == "Cancelled":
            completed.append(order)
        else:
            pending.append(order)

    print("PENDING ORDERS:", len(pending))
    pending_rows = []
    for order in pending:
        pending_rows.append([
            order["order_id"], order["customer_id"],
            order["clothing_type"], order["status"]
        ])
    A_data.print_table(["Order", "Customer", "Type", "Status"], pending_rows)

    print("\nCOMPLETED ORDERS:", len(completed))
    completed_rows = []
    for order in completed:
        completed_rows.append([
            order["order_id"], order["customer_id"],
            order["clothing_type"], order["status"]
        ])
    A_data.print_table(["Order", "Customer", "Type", "Status"], completed_rows)
    A_data.pause()


def repeated_customers():
    A_data.header("Customers with Repeated Orders")
    counts = {}
    names = {}
    customers = A_data.read_csv("customers.csv")
    for customer in customers:
        names[customer["customer_id"]] = customer["name"]

    for order in A_data.read_csv("orders.csv"):
        customer_id = order["customer_id"]
        counts[customer_id] = counts.get(customer_id, 0) + 1

    rows = []
    for customer_id in counts:
        if counts[customer_id] > 1:
            rows.append([
                customer_id,
                names.get(customer_id, "Unknown"),
                counts[customer_id]
            ])
    A_data.print_table(["Customer ID", "Name", "Order Count"], rows)
    A_data.pause()


def tailor_workload():
    A_data.header("Tailor-wise Workload")
    workload = {}
    for order in A_data.read_csv("orders.csv"):
        tailor = order["tailor"].strip().title()
        if tailor == "":
            tailor = "Unassigned"
        workload[tailor] = workload.get(tailor, 0) + 1

    rows = []
    for tailor in sorted(workload):
        rows.append([tailor, workload[tailor]])
    A_data.print_table(["Tailor", "Orders Assigned"], rows)
    A_data.pause()


def daily_report():
    A_data.header("Daily Orders and Deliveries")
    report_date = A_data.ask("Enter date (YYYY-MM-DD): ")
    try:
        datetime.strptime(report_date, "%Y-%m-%d")
    except ValueError:
        print("Invalid date. Use YYYY-MM-DD.")
        A_data.pause()
        return

    order_rows = []
    delivery_rows = []
    for order in A_data.read_csv("orders.csv"):
        if order["order_date"] == report_date:
            order_rows.append([
                order["order_id"], order["customer_id"],
                order["clothing_type"], order["tailor"]
            ])
        if order["delivery_date"] == report_date and order["status"] != "Cancelled":
            delivery_rows.append([
                order["order_id"], order["customer_id"],
                order["clothing_type"], order["status"]
            ])

    print("ORDERS PLACED ON", report_date)
    A_data.print_table(["Order", "Customer", "Type", "Tailor"], order_rows)
    print("\nDELIVERIES DUE ON", report_date)
    A_data.print_table(["Order", "Customer", "Type", "Status"], delivery_rows)
    A_data.pause()
