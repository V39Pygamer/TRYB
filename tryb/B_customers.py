"""B - Customer and measurement management."""

from datetime import date

import A_data


CUSTOMER_FIELDS = ["customer_id", "name", "phone", "address"]
MEASURE_FIELDS = [
    "customer_id", "clothing_type", "chest", "waist",
    "shoulder", "sleeve", "length", "saved_date"
]


def customer_menu():
    while True:
        A_data.clear_screen()
        A_data.header("Customer and Measurements")
        print("1. Register customer")
        print("2. View all customers")
        print("3. Search customer")
        print("4. Update customer")
        print("5. Delete customer")
        print("6. Add measurement")
        print("7. View measurement history")
        print("8. Back")

        choice = A_data.ask("\nChoose option: ")
        if choice == "1":
            register_customer()
        elif choice == "2":
            view_customers()
        elif choice == "3":
            search_customer()
        elif choice == "4":
            update_customer()
        elif choice == "5":
            delete_customer()
        elif choice == "6":
            add_measurement()
        elif choice == "7":
            measurement_history()
        elif choice == "8":
            return
        else:
            print("Invalid option.")
            A_data.pause()


def find_customer(customer_id):
    customers = A_data.read_csv("customers.csv")
    for customer in customers:
        if customer["customer_id"].lower() == customer_id.lower():
            return customer
    return None


def register_customer():
    A_data.header("Register Customer")
    customers = A_data.read_csv("customers.csv")
    customer_id = A_data.generate_id(customers, "customer_id", "CUST-", 1001)

    name = A_data.ask("Full name: ")
    phone = A_data.ask("Phone number: ")
    address = A_data.ask("Address: ")
    # Check both the length and that every character is a digit.
    if len(phone) != 10 or not phone.isdigit():
        print("Phone number must contain exactly 10 digits.")
        A_data.pause()
        return
    if name == "" or phone == "":
        print("Name and phone number are required.")
        A_data.pause()
        return

    customer = {
        "customer_id": customer_id,
        "name": name,
        "phone": phone,
        "address": address
    }
    customers.append(customer)
    A_data.write_csv("customers.csv", CUSTOMER_FIELDS, customers)
    print("\nCustomer registered successfully.")
    print("Customer ID:", customer_id)
    A_data.pause()


def view_customers():
    A_data.header("Customer Directory")
    customers = A_data.read_csv("customers.csv")
    rows = []
    for customer in customers:
        rows.append([
            customer["customer_id"], customer["name"],
            customer["phone"], customer["address"]
        ])
    A_data.print_table(["ID", "Name", "Phone", "Address"], rows)
    A_data.pause()


def search_customer():
    A_data.header("Search Customer")
    term = A_data.ask("Enter ID or name: ").lower()
    customers = A_data.read_csv("customers.csv")
    rows = []
    for customer in customers:
        if term in customer["customer_id"].lower() or term in customer["name"].lower():
            rows.append([
                customer["customer_id"], customer["name"],
                customer["phone"], customer["address"]
            ])
    A_data.print_table(["ID", "Name", "Phone", "Address"], rows)
    A_data.pause()


def update_customer():
    A_data.header("Update Customer")
    customer_id = A_data.ask("Customer ID: ")
    customers = A_data.read_csv("customers.csv")

    for customer in customers:
        if customer["customer_id"].lower() == customer_id.lower():
            print("Leave a line empty to keep the old value.")
            name = A_data.ask("New name [" + customer["name"] + "]: ")
            phone = A_data.ask("New phone [" + customer["phone"] + "]: ")
            address = A_data.ask("New address [" + customer["address"] + "]: ")
            if phone and (len(phone) != 10 or not phone.isdigit()):
                print("Phone number must contain exactly 10 digits.")
                A_data.pause()
                return
            if name:
                customer["name"] = name
            if phone:
                customer["phone"] = phone
            if address:
                customer["address"] = address
            A_data.write_csv("customers.csv", CUSTOMER_FIELDS, customers)
            print("Customer updated.")
            A_data.pause()
            return
    print("Customer not found.")
    A_data.pause()


def delete_customer():
    A_data.header("Delete Customer")
    customer_id = A_data.ask("Customer ID: ")
    customers = A_data.read_csv("customers.csv")
    new_customers = []

    found = False
    for customer in customers:
        if customer["customer_id"].lower() == customer_id.lower():
            found = True
        else:
            new_customers.append(customer)

    if found:
        confirm = A_data.ask("Type YES to confirm deletion: ").upper()
        if confirm == "YES":
            A_data.write_csv("customers.csv", CUSTOMER_FIELDS, new_customers)
            print("Customer deleted.")
        else:
            print("Deletion cancelled.")
    else:
        print("Customer not found.")
    A_data.pause()


def add_measurement():
    A_data.header("Add Measurement")
    customer_id = A_data.ask("Customer ID: ")
    if find_customer(customer_id) is None:
        print("Customer not found.")
        A_data.pause()
        return

    clothing_type = A_data.ask("Clothing type (shirt/pant/blouse/suit/dress): ").lower()
    if clothing_type not in ["shirt", "pant", "blouse", "suit", "dress"]:
        print("Please enter one of the listed clothing types.")
        A_data.pause()
        return

    print("Enter measurements in inches.")
    measurement = {
        "customer_id": customer_id.upper(),
        "clothing_type": clothing_type,
        "chest": str(A_data.ask_float("Chest: ")),
        "waist": str(A_data.ask_float("Waist: ")),
        "shoulder": str(A_data.ask_float("Shoulder: ")),
        "sleeve": str(A_data.ask_float("Sleeve: ")),
        "length": str(A_data.ask_float("Length: ")),
        "saved_date": date.today().isoformat()
    }

    # Append rather than replace, so older measurements remain in the history.
    measurements = A_data.read_csv("measurements.csv")
    measurements.append(measurement)
    A_data.write_csv("measurements.csv", MEASURE_FIELDS, measurements)
    print("Measurement saved to history.")
    A_data.pause()


def latest_measurements(customer_id, clothing_type=None):
    """Return the newest saved measurement for a customer and optional type."""
    measurements = A_data.read_csv("measurements.csv")
    matches = []
    for measurement in measurements:
        if measurement["customer_id"].lower() == customer_id.lower():
            if clothing_type is None or measurement["clothing_type"].lower() == clothing_type.lower():
                matches.append(measurement)
    if not matches:
        return None
    # Entries are appended by date, so the final match is the newest one.
    return matches[-1]


def measurement_history():
    A_data.header("Measurement History")
    customer_id = A_data.ask("Customer ID: ")
    measurements = A_data.read_csv("measurements.csv")
    rows = []
    for measurement in measurements:
        if measurement["customer_id"].lower() == customer_id.lower():
            rows.append([
                measurement["clothing_type"], measurement["chest"],
                measurement["waist"], measurement["shoulder"],
                measurement["sleeve"], measurement["length"],
                measurement["saved_date"]
            ])
    A_data.print_table(
        ["Type", "Chest", "Waist", "Shoulder", "Sleeve", "Length", "Date"],
        rows
    )
    A_data.pause()
