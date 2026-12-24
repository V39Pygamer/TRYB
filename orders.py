from datetime import date

from ui import show_header, get_choice, show_error, show_success, pause
from storage import read_data, append_data, write_data, search_order
from customers import get_customer, generate_order_id, get_latest_measurement

PRICE_LIST = {"Shirt": 500, "Pant": 600, "Blouse": 450, "Suit": 2000, "Dress": 1200}
STATUSES = ["Received", "Cutting", "Stitching", "Ready", "Delivered"]
OPTIONS = ("Create order", "View orders", "Update status", "Record payment",
           "Check balance", "Generate bill", "Delivery receipt", "Cancel order")


def find_order(order_id):
    order = search_order(order_id)
    if order is None:
        raise ValueError("Order not found")
    return order


def total_paid(order_id):
    total = 0
    for payment in read_data("payments.csv"):
        if payment["order_id"] == order_id:
            total += int(payment["amount"])
    return total


def save_payment(order_id, amount, payment_type):
    number = len(read_data("payments.csv")) + 1
    payment = {
        "payment_id": f"P{number:03d}",
        "order_id": order_id,
        "amount": str(amount),
        "payment_date": date.today().isoformat(),
        "payment_type": payment_type,
    }
    append_data("payments.csv", payment)
    return payment


def calculate_charges(clothing_type):
    garment = clothing_type.strip().title()
    if garment not in PRICE_LIST:
        raise ValueError("Invalid clothing type")
    return PRICE_LIST[garment]


def create_order(customer_id, clothing_type, fabric, requirements,
                 delivery_date, advance, tailor_name):
    # 1. Check everything before saving anything
    if get_customer(customer_id) is None:
        raise ValueError("Customer not found")

    price = calculate_charges(clothing_type)
    garment = clothing_type.strip().title()

    measurement = get_latest_measurement(customer_id, garment)
    if measurement is None:
        raise ValueError("No measurements found for this garment")
    if tailor_name.strip() == "":
        raise ValueError("Tailor name is required")

    due_date = date.fromisoformat(delivery_date)
    if due_date < date.today():
        raise ValueError("Delivery date cannot be in the past")

    advance = int(advance)
    if advance < 0 or advance > price:
        raise ValueError("Advance must be between 0 and the price")

    # 2. Save the order
    order = {
        "order_id": generate_order_id(),
        "customer_id": customer_id,
        "measurement_id": measurement["measurement_id"],
        "clothing_type": garment,
        "fabric": fabric,
        "requirements": requirements,
        "total_amount": str(price),
        "order_date": date.today().isoformat(),
        "delivery_date": due_date.isoformat(),
        "actual_delivery_date": "",
        "status": "Received",
        "tailor_name": tailor_name,
    }
    append_data("orders.csv", order)

    # 3. Save the advance, if any
    if advance > 0:
        payment_type = "Full" if advance == price else "Advance"
        save_payment(order["order_id"], advance, payment_type)
    return order


def update_order_status(order_id, status):
    status = status.strip().title()
    orders = read_data("orders.csv")

    for order in orders:
        if order["order_id"] == order_id:
            current = order["status"]
            if current in ("Delivered", "Cancelled"):
                raise ValueError("This order is already closed")

            if status != "Cancelled":
                next_status = STATUSES[STATUSES.index(current) + 1]
                if status != next_status:
                    raise ValueError(f"Next status must be {next_status}")

            order["status"] = status
            if status == "Delivered":
                order["actual_delivery_date"] = date.today().isoformat()
            write_data("orders.csv", orders)
            return order

    raise ValueError("Order not found")


def calculate_balance(order_id):
    order = find_order(order_id)
    return int(order["total_amount"]) - total_paid(order_id)


def record_payment(order_id, amount):
    order = find_order(order_id)
    if order["status"] == "Cancelled":
        raise ValueError("Order is cancelled")

    amount = int(amount)
    if amount <= 0:
        raise ValueError("Amount must be more than zero")
    if amount > calculate_balance(order_id):
        raise ValueError("Payment exceeds remaining balance")

    payment_type = "Full" if amount == int(order["total_amount"]) else "Balance"
    return save_payment(order_id, amount, payment_type)


def generate_bill(order_id):
    order = find_order(order_id)
    customer = get_customer(order["customer_id"])
    name = customer["name"] if customer else "Unknown"
    paid = total_paid(order_id)
    due = calculate_balance(order_id)
    return (f"{order_id} {order['customer_id']} {name} "
            f"{order['clothing_type']} {order['status']}\n"
            f"Total INR {order['total_amount']} Paid INR {paid} Due INR {due}")


def generate_delivery_receipt(order_id):
    order = find_order(order_id)
    if order["status"] != "Delivered":
        raise ValueError("Order is not delivered yet")
    return (f"DELIVERY RECEIPT\n{generate_bill(order_id)}\n"
            f"Delivered on: {order['actual_delivery_date']}")


def ask(question):
    return input(question + ": ").strip()


def order_menu():
    while True:
        show_header("Orders and billing")
        for number, label in enumerate(OPTIONS, 1):
            print(f"[{number}] {label}")
        print("[0] Back to main menu")
        choice = get_choice()

        if choice == "0":
            return

        try:
            if choice == "1":
                order = create_order(
                    ask("Customer ID"), ask("Clothing type"), ask("Fabric"),
                    ask("Requirements"), ask("Delivery date (YYYY-MM-DD)"),
                    ask("Advance"), ask("Tailor"))
                show_success(f"Order {order['order_id']} created")
            elif choice == "2":
                for order in read_data("orders.csv"):
                    print(order["order_id"], order["customer_id"],
                          order["clothing_type"], order["status"])
            elif choice == "3":
                update_order_status(ask("Order ID"), ask("New status"))
                show_success("Status updated")
            elif choice == "4":
                record_payment(ask("Order ID"), ask("Amount"))
                show_success("Payment recorded")
            elif choice == "5":
                print("Balance INR", calculate_balance(ask("Order ID")))
            elif choice == "6":
                print(generate_bill(ask("Order ID")))
            elif choice == "7":
                print(generate_delivery_receipt(ask("Order ID")))
            elif choice == "8":
                update_order_status(ask("Order ID"), "Cancelled")
                show_success("Order cancelled")
            else:
                show_error("Invalid option")
        except ValueError as error:
            show_error(str(error))
        pause()