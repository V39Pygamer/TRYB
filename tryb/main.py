"""TRYB customer CLI.

Run with: python3 main.py
"""

import A_data
import B_customers
import C_orders
import E_services


def track_order():
    A_data.header("Track My Order")
    order_id = A_data.ask("Order ID: ")
    order = C_orders.find_order(order_id)
    if order is None:
        print("Order not found.")
        A_data.pause()
        return

    customer = B_customers.find_customer(order["customer_id"])
    name = customer["name"] if customer else "Customer"
    status = order["status"].strip().lower()
    # Accept old CSV records while keeping the new customer-friendly names.
    # Translate statuses saved by earlier app versions to their closest new stage.
    old_statuses = {
        "ordered": "received",
        "packed": "cutting",
        "shipped": "stitching",
        "out for delivery": "ready"
    }
    if status in old_statuses:
        status = old_statuses[status]

    stages = [
        ("Received", "Shop received your tailoring request"),
        ("Cutting", "Fabric is being cut to your measurements"),
        ("Stitching", "Your clothing is being stitched"),
        ("Ready", "Your order is ready for delivery"),
        ("Delivered", "Order received successfully"),
    ]
    stage_index = {
        "received": 0,
        "cutting": 1,
        "stitching": 2,
        "ready": 3,
        "delivered": 4
    }

    # Five steps means each completed step contributes 20 percent.
    if status == "cancelled":
        progress = 0
        current_index = -1
    else:
        current_index = stage_index.get(status, 0)
        progress = (current_index + 1) * 20

    rows = [
        ["Customer", name],
        ["Clothing", order["clothing_type"].title()],
        ["Tailor", order["tailor"]],
        ["Order date", order["order_date"]],
        ["Delivery date", order["delivery_date"]],
        ["Status", order["status"].title()],
        ["Balance", "Rs. " + order["balance"]],
    ]
    A_data.print_table(["Detail", "Value"], rows)

    print("\nORDER PROGRESS")
    print("[ " + "#" * (progress // 10) + "-" * (10 - progress // 10) + " ] " + str(progress) + "%")
    if status == "cancelled":
        print("\n[ X ] Cancelled")
    else:
        for index, stage in enumerate(stages):
            if index < current_index:
                marker = "[DONE]"
            elif index == current_index:
                marker = "[NOW ]"
            else:
                marker = "[    ]"
            print(marker, stage[0], "-", stage[1])
    A_data.pause()


def customer_menu():
    A_data.ensure_storage()

    # Repeat the menu until the customer chooses Exit.
    while True:
        A_data.header("Customer Menu")
        print("1. Register / Update My Customer Profile")
        print("2. Save My Measurements")
        print("3. Place a Tailoring Order")
        print("4. Track an Order")
        print("5. View My Bill")
        print("6. Request an Alteration")
        print("7. Give Delivered-Order Feedback")
        print("8. Exit")

        choice = A_data.ask("\nChoose option: ")
        if choice == "1":
            A_data.header("Customer Profile")
            print("1. Register new customer")
            print("2. Update existing customer")
            profile_choice = A_data.ask("\nChoose: ")
            if profile_choice == "1":
                B_customers.register_customer()
            elif profile_choice == "2":
                B_customers.update_customer()
            else:
                print("Invalid option.")
                A_data.pause()
        elif choice == "2":
            B_customers.add_measurement()
        elif choice == "3":
            C_orders.create_order()
        elif choice == "4":
            track_order()
        elif choice == "5":
            C_orders.print_bill()
        elif choice == "6":
            E_services.record_alteration()
        elif choice == "7":
            E_services.record_feedback()
        elif choice == "8":
            A_data.header("Goodbye")
            print("Thank you for using TRYB.")
            return
        else:
            print("Invalid option.")
            A_data.pause()


if __name__ == "__main__":
    A_data.loading("Starting TRYB")
    customer_menu()
