"""SmartTailor, Part A. Only the menu functions interact with the user."""

from datetime import date

from ui import show_header, get_choice, get_input, show_error, show_success, pause
from storage import read_data, append_data, write_data


GARMENTS = ("Shirt", "Pant", "Blouse", "Suit", "Dress")
FIELDS = ("chest", "waist", "shoulder", "sleeve", "length")


def _next_id(filename, field, prefix):
    # Include inactive customers and cancelled orders so IDs are never reused.
    largest = 0
    for row in read_data(filename):
        old_id = row[field]
        number = int(old_id[1:])  # Skip the letter before comparing numbers.
        if number > largest:
            largest = number
    return prefix + str(largest + 1).zfill(3)


def generate_customer_id():
    return _next_id("customers.csv", "customer_id", "C")


def generate_order_id():
    # Part B saves the order before requesting another ID.
    return _next_id("orders.csv", "order_id", "O")


def _check_details(name, phone, address):
    if not name.strip() or not phone.strip() or not address.strip():
        raise ValueError("Name, phone and address are required.")


def add_customer(name, phone, address):
    _check_details(name, phone, address)
    record = {
        "customer_id": generate_customer_id(),
        "name": name.strip(),
        "phone": phone.strip(),  # Keep leading zeros.
        "address": address.strip(),
        "active": "1"
    }
    append_data("customers.csv", record)
    return record


def get_customer(customer_id):
    customer_id = customer_id.strip().upper()
    for row in read_data("customers.csv"):
        if row["customer_id"] == customer_id and row["active"] == "1":
            return row
    return None


def search_customer(keyword):
    keyword = keyword.strip().lower()
    matches = []
    for row in read_data("customers.csv"):
        if row["active"] != "1":
            continue
        same_id = keyword == row["customer_id"].lower()
        in_name = keyword in row["name"].lower()
        in_phone = keyword in row["phone"].lower()
        if not keyword or same_id or in_name or in_phone:
            matches.append(row)
    return matches


def update_customer(customer_id, name, phone, address):
    _check_details(name, phone, address)
    customer_id = customer_id.strip().upper()
    customers = read_data("customers.csv")
    for row in customers:
        if row["customer_id"] == customer_id and row["active"] == "1":
            row["name"] = name.strip()
            row["phone"] = phone.strip()
            row["address"] = address.strip()
            write_data("customers.csv", customers)
            return row
    raise ValueError("Active customer not found.")


def delete_customer(customer_id):
    customer_id = customer_id.strip().upper()
    customers = read_data("customers.csv")
    for row in customers:
        if row["customer_id"] == customer_id and row["active"] == "1":
            row["active"] = "0"  # Preserve references from previous orders.
            write_data("customers.csv", customers)
            return True
    return False


def add_measurement(customer_id, clothing_type, chest,
                    waist, shoulder, sleeve, length):
    customer = get_customer(customer_id)
    if customer is None:
        raise ValueError("Active customer not found.")
    garment = clothing_type.strip().title()
    if garment not in GARMENTS:
        raise ValueError("Choose Shirt, Pant, Blouse, Suit or Dress.")

    record = {
        "measurement_id": _next_id("measurements.csv", "measurement_id", "M"),
        "customer_id": customer["customer_id"],
        "clothing_type": garment,
        "chest": str(chest).strip(),
        "waist": str(waist).strip(),
        "shoulder": str(shoulder).strip(),
        "sleeve": str(sleeve).strip(),
        "length": str(length).strip(),
        "measurement_date": date.today().isoformat()
    }
    has_value = False
    for field in FIELDS:
        if record[field] == "":
            continue
        try:
            number = float(record[field])
        except ValueError:
            raise ValueError(field.title() + " must be a number in cm.") from None
        if not 0 < number < float("inf"):
            raise ValueError(field.title() + " must be positive and finite.")
        has_value = True
    if not has_value:
        raise ValueError("Enter at least one positive measurement.")

    # Updates also append. An old order must keep its original measurement ID.
    append_data("measurements.csv", record)
    return record


def get_measurement_history(customer_id):
    customer_id = customer_id.strip().upper()
    history = []
    for row in read_data("measurements.csv"):
        if row["customer_id"] == customer_id:
            history.append(row)
    return history


def get_latest_measurement(customer_id, clothing_type):
    garment = clothing_type.strip().title()
    latest = None
    for row in get_measurement_history(customer_id):
        if row["clothing_type"].title() == garment:
            latest = row  # The last match wins, even on the same day.
    return latest


OPTIONS = (
    "Register customer",
    "View customers",
    "Search customers",
    "Update customer",
    "Delete customer",
    "Add measurements",
    "Update measurements",
    "Measurement history",
)


def _customer_form(choice):
    if choice == "4":
        code = get_input("Customer ID: ")
    name = get_input("Name: ")
    phone = get_input("Phone: ")
    address = get_input("Address: ")
    if choice == "1":
        row = add_customer(name, phone, address)
        show_success(f"Customer {row['customer_id']} registered")
    else:
        row = update_customer(code, name, phone, address)
        show_success(f"Customer {row['customer_id']} updated")


def _show_customers(keyword):
    matches = search_customer(keyword)
    if not matches:
        print("No active customers found.")
    for row in matches:
        print(row["customer_id"], row["name"], row["phone"], row["address"])


def _measurement_form():
    code = get_input("Customer ID: ")
    garment = get_input("Clothing type (Shirt, Pant, Blouse, Suit, Dress): ")
    print("Enter a complete version in cm. Leave unused fields blank.")
    chest = get_input("Chest: ")
    waist = get_input("Waist: ")
    shoulder = get_input("Shoulder: ")
    sleeve = get_input("Sleeve: ")
    length = get_input("Length: ")
    row = add_measurement(code, garment, chest, waist, shoulder, sleeve, length)
    show_success(f"Measurement {row['measurement_id']} saved")


def _show_history():
    history = get_measurement_history(get_input("Customer ID: "))
    if not history:
        print("No measurement history for this ID.")
    for row in history:
        print(row["measurement_id"], row["measurement_date"], row["clothing_type"], end="")
        for field in FIELDS:
            if row[field] != "":
                print("  ", field.title(), row[field], "cm", end="")
        print()


def customer_menu():
    while True:
        show_header("Customers and measurements")
        for number, label in enumerate(OPTIONS, 1):
            print(f"[{number}] {label}")
        print("[0] Back to main menu")
        choice = get_choice()
        if choice == "0":
            return
        try:
            if choice in ("1", "4"):
                _customer_form(choice)
            elif choice == "2":
                _show_customers("")
            elif choice == "3":
                _show_customers(get_input("ID, name or phone: "))
            elif choice == "5":
                code = get_input("Customer ID: ").strip().upper()
                if not delete_customer(code):
                    raise ValueError("Active customer not found.")
                show_success(f"Customer {code} deactivated")
            elif choice in ("6", "7"):
                _measurement_form()
            elif choice == "8":
                _show_history()
            else:
                show_error("Invalid option")
        except ValueError as error:
            show_error(str(error))
        pause()
