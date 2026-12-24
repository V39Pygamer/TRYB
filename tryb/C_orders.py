"""C - Order processing, billing, status and receipts."""

from datetime import date, timedelta

import A_data
import B_customers


ORDER_FIELDS = [
    "order_id", "customer_id", "clothing_type", "fabric",
    "requirements", "tailor", "order_date", "delivery_date",
    "status", "chest", "waist", "shoulder", "sleeve", "length",
    "total", "advance", "balance"
]

CHARGES = {
    "shirt": 500,
    "pant": 600,
    "blouse": 700,
    "suit": 1800,
    "dress": 1200
}

STATUSES = [
    "ordered", "packed", "shipped", "out for delivery",
    "delivered", "cancelled"
]

# Demo mode: orders are due and marked delivered immediately.
DELIVERY_DAYS = 0


def order_menu():
    while True:
        A_data.clear_screen()
        A_data.header("Orders and Billing")
        print("1. Create order")
        print("2. View all orders")
        print("3. Search order")
        print("4. Update order status")
        print("5. Record payment")
        print("6. Print bill")
        print("7. Print delivery receipt")
        print("8. Back")

        choice = A_data.ask("\nChoose option: ")
        if choice == "1":
            create_order()
        elif choice == "2":
            view_orders()
        elif choice == "3":
            search_order()
        elif choice == "4":
            update_status()
        elif choice == "5":
            record_payment()
        elif choice == "6":
            print_bill()
        elif choice == "7":
            print_delivery_receipt()
        elif choice == "8":
            return
        else:
            print("Invalid option.")
            A_data.pause()


def find_order(order_id):
    for order in A_data.read_csv("orders.csv"):
        if order["order_id"].lower() == order_id.lower():
            return order
    return None


def create_order():
    A_data.header("Create Tailoring Order")
    customer_id = A_data.ask("Customer ID: ")
    if B_customers.find_customer(customer_id) is None:
        print("Customer not found. Register the customer first.")
        A_data.pause()
        return

    clothing_type = A_data.ask("Clothing type (shirt/pant/blouse/suit/dress): ").lower()
    if clothing_type not in CHARGES:
        print("Invalid clothing type.")
        A_data.pause()
        return

    fabric = A_data.ask("Fabric details: ")
    requirements = A_data.ask("Stitching requirements: ")
    tailor = A_data.ask("Assigned tailor name: ")

    order_date = date.today()
    # Demo mode uses zero wait days. Change DELIVERY_DAYS to restore delay.
    delivery_date = (order_date + timedelta(days=DELIVERY_DAYS)).isoformat()

    print("\nChecking saved measurements for this customer and clothing type.")
    latest = B_customers.latest_measurements(customer_id, clothing_type)
    if latest is None:
        print(
            "No saved measurements found for this customer for "
            + clothing_type.title()
            + ". Please save measurements for this clothing type first."
        )
        A_data.pause()
        return

    print("Enter measurements in inches.")
    chest = latest["chest"]
    waist = latest["waist"]
    shoulder = latest["shoulder"]
    sleeve = latest["sleeve"]
    length = latest["length"]

    # The clothing type selects its price from the CHARGES dictionary.
    total = CHARGES[clothing_type]
    advance = A_data.ask_float("Advance payment (stitching charge is Rs." + str(total) + "): ")
    if advance > total:
        print("Advance cannot be more than total.")
        A_data.pause()
        return

    orders = A_data.read_csv("orders.csv")
    order_id = A_data.generate_id(orders, "order_id", "ORD-", 2001)
    order = {
        "order_id": order_id,
        "customer_id": customer_id.upper(),
        "clothing_type": clothing_type,
        "fabric": fabric,
        "requirements": requirements,
        "tailor": tailor,
        "order_date": order_date.isoformat(),
        "delivery_date": delivery_date,
        "status": "Delivered",
        "chest": chest,
        "waist": waist,
        "shoulder": shoulder,
        "sleeve": sleeve,
        "length": length,
        "total": str(total),
        "advance": str(advance),
        "balance": str(total - advance)
    }
    # Save the new order so it is available to tracking and the staff backend.
    orders.append(order)
    A_data.write_csv("orders.csv", ORDER_FIELDS, orders)

    print("\nOrder created successfully.")
    print("Order ID:", order_id)
    print("Estimated delivery:", delivery_date)
    print("Demo delivery: this order is marked Delivered immediately.")
    print("Stitching charge: Rs.", total)
    print("Balance: Rs.", total - advance)
    A_data.pause()


def view_orders():
    A_data.header("All Orders")
    orders = A_data.read_csv("orders.csv")
    rows = []
    for order in orders:
        rows.append([
            order["order_id"], order["customer_id"], order["clothing_type"],
            order["tailor"], order["delivery_date"], order["status"],
            order["balance"]
        ])
    A_data.print_table(
        ["Order", "Customer", "Type", "Tailor", "Delivery", "Status", "Balance"],
        rows
    )
    A_data.pause()


def search_order():
    A_data.header("Search Order")
    term = A_data.ask("Enter order ID or customer ID: ").lower()
    rows = []
    for order in A_data.read_csv("orders.csv"):
        if term in order["order_id"].lower() or term in order["customer_id"].lower():
            rows.append([
                order["order_id"], order["customer_id"], order["clothing_type"],
                order["tailor"], order["delivery_date"], order["status"],
                order["balance"]
            ])
    A_data.print_table(
        ["Order", "Customer", "Type", "Tailor", "Delivery", "Status", "Balance"],
        rows
    )
    A_data.pause()


def update_status():
    A_data.header("Update Order Status")
    order_id = A_data.ask("Order ID: ")
    orders = A_data.read_csv("orders.csv")

    for order in orders:
        if order["order_id"].lower() == order_id.lower():
            print("Statuses: ordered, packed, shipped, out for delivery, delivered, cancelled")
            status = A_data.ask("New status: ").lower()
            if status not in STATUSES:
                print("Invalid status.")
                A_data.pause()
                return
            order["status"] = status.title()
            A_data.write_csv("orders.csv", ORDER_FIELDS, orders)
            print("Status updated.")
            A_data.pause()
            return
    print("Order not found.")
    A_data.pause()


def record_payment():
    A_data.header("Record Payment")
    order_id = A_data.ask("Order ID: ")
    orders = A_data.read_csv("orders.csv")

    for order in orders:
        if order["order_id"].lower() == order_id.lower():
            balance = float(order["balance"])
            print("Current balance: Rs.", balance)
            payment = A_data.ask_float("Payment amount: ")
            if payment > balance:
                print("Payment is more than the remaining balance.")
                A_data.pause()
                return
            order["advance"] = str(float(order["advance"]) + payment)
            order["balance"] = str(balance - payment)
            A_data.write_csv("orders.csv", ORDER_FIELDS, orders)
            print("Payment recorded. New balance: Rs.", balance - payment)
            A_data.pause()
            return
    print("Order not found.")
    A_data.pause()


def print_bill():
    A_data.header("Customer Bill")
    order_id = A_data.ask("Order ID: ")
    order = find_order(order_id)
    if order is None:
        print("Order not found.")
        A_data.pause()
        return

    customer = B_customers.find_customer(order["customer_id"])
    customer_name = customer["name"] if customer else "Unknown"
    print("Bill for:", customer_name)
    print("Customer ID:", order["customer_id"])
    print("Order ID:", order["order_id"])
    print("Clothing:", order["clothing_type"].title())
    print("Fabric:", order["fabric"])
    print("Tailor:", order["tailor"])
    print("-" * 45)
    print("Total charge: Rs.", order["total"])
    print("Advance paid: Rs.", order["advance"])
    print("Balance: Rs.", order["balance"])
    A_data.pause()


def print_delivery_receipt():
    A_data.header("Delivery Receipt")
    order_id = A_data.ask("Order ID: ")
    order = find_order(order_id)
    if order is None:
        print("Order not found.")
        A_data.pause()
        return

    customer = B_customers.find_customer(order["customer_id"])
    customer_name = customer["name"] if customer else "Unknown"
    print("=" * 45)
    print("TRYB - DELIVERY RECEIPT")
    print("=" * 45)
    print("Customer:", customer_name)
    print("Order:", order["order_id"])
    print("Item:", order["clothing_type"].title())
    print("Tailor:", order["tailor"])
    print("Delivery date:", order["delivery_date"])
    print("Final status:", order["status"])
    print("Balance: Rs.", order["balance"])
    print("=" * 45)
    A_data.pause()
