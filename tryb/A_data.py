"""A - Shared storage and CLI helper functions.

This module contains functions used by all other modules.  Keeping it separate
makes CSV handling and screen formatting easy to explain and avoids repeating
the same code in five files.
"""

import csv
import os
import sys
import time


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
# Store data beside the program so it works from any cloned project folder.
DATA_DIR = os.path.join(BASE_DIR, "data")


def ensure_storage():
    """Create the data folder and empty CSV files when the app is first opened."""
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)

    files = {
        "customers.csv": ["customer_id", "name", "phone", "address"],
        "measurements.csv": [
            "customer_id", "clothing_type", "chest", "waist",
            "shoulder", "sleeve", "length", "saved_date"
        ],
        "orders.csv": [
            "order_id", "customer_id", "clothing_type", "fabric",
            "requirements", "tailor", "order_date", "delivery_date",
            "status", "chest", "waist", "shoulder", "sleeve", "length",
            "total", "advance", "balance"
        ],
        "alterations.csv": [
            "alteration_id", "order_id", "alteration_type",
            "charge", "alteration_date"
        ],
        "feedback.csv": [
            "order_id", "rating", "comment", "feedback_date"
        ],
    }

    for filename, fields in files.items():
        path = os.path.join(DATA_DIR, filename)
        if not os.path.exists(path):
            with open(path, "w", newline="", encoding="utf-8") as csvfile:
                writer = csv.DictWriter(csvfile, fieldnames=fields)
                writer.writeheader()


def file_path(filename):
    """Return a portable full path for a file in the data folder."""
    return os.path.join(DATA_DIR, filename)


def read_csv(filename):
    """Read a CSV file and return a list of dictionaries."""
    ensure_storage()
    rows = []
    # DictReader lets other modules access a cell by its column name.
    with open(file_path(filename), "r", newline="", encoding="utf-8") as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            rows.append(row)
    return rows


def write_csv(filename, fieldnames, rows):
    """Replace a CSV file with a list of dictionaries."""
    ensure_storage()
    with open(file_path(filename), "w", newline="", encoding="utf-8") as csvfile:
        # Rewrite the file with the header and the full current record list.
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def clear_screen():
    """Clear the terminal on Windows, macOS, or Linux."""
    os.system("cls" if os.name == "nt" else "clear")


def header(title):
    """Print a polished title box at the top of a screen."""
    clear_screen()
    print("\n" + "=" * 72)
    print(" TRYB  |  " + title.upper())
    print("=" * 72)


def pause(message="Press Enter to continue"):
    input("\n" + message + "... ")


def loading(message="Loading", seconds=0.25):
    """Display a small CLI loading bar without using any external package."""
    print("\n" + message)
    width = 24
    for i in range(width + 1):
        filled = "#" * i
        empty = "-" * (width - i)
        sys.stdout.write("\r[" + filled + empty + "] " + str(i * 100 // width) + "%")
        sys.stdout.flush()
        time.sleep(seconds / (width + 1))
    print()


def ask(text):
    """Ask a question and remove extra spaces from the user's answer."""
    return input(text).strip()


def ask_float(text):
    """Ask for a decimal number and reject invalid input."""
    while True:
        value = ask(text)
        try:
            number = float(value)
            if number < 0:
                print("Please enter a value of zero or more.")
            else:
                return number
        except ValueError:
            print("Invalid number. Example: 120.50")


def ask_float_or_default(text, old_value):
    """Allow Enter to keep an old measurement value."""
    while True:
        value = ask(text)
        if value == "":
            return float(old_value)
        try:
            number = float(value)
            if number < 0:
                print("Please enter a value of zero or more.")
            else:
                return number
        except ValueError:
            print("Invalid number. Example: 120.50")


def ask_int(text, minimum=1, maximum=5):
    """Ask for an integer within a specified range."""
    while True:
        value = ask(text)
        try:
            number = int(value)
            if minimum <= number <= maximum:
                return number
            print("Enter a number from " + str(minimum) + " to " + str(maximum) + ".")
        except ValueError:
            print("Invalid number. Please try again.")


def print_table(headers, rows):
    """Print a simple table.  Every row is converted to text for formatting."""
    if not rows:
        print("No records found.")
        return

    widths = []
    for index in range(len(headers)):
        values = [str(headers[index])]
        for row in rows:
            values.append(str(row[index]))
        widths.append(max(len(value) for value in values) + 2)

    total_width = sum(widths) + len(widths) + 1
    print("-" * total_width)
    print("|" + "|".join(str(headers[i]).ljust(widths[i]) for i in range(len(headers))) + "|")
    print("-" * total_width)

    for row in rows:
        print("|" + "|".join(str(row[i]).ljust(widths[i]) for i in range(len(row))) + "|")
    print("-" * total_width)


def generate_id(rows, id_field, prefix, start_number):
    """Generate the next unique ID by examining existing records."""
    # Find the largest existing numeric suffix, then use the next number.
    highest = start_number - 1
    for row in rows:
        value = row.get(id_field, "")
        if value.startswith(prefix):
            number_text = value[len(prefix):]
            if number_text.isdigit():
                number = int(number_text)
                if number > highest:
                    highest = number
    return prefix + str(highest + 1)
