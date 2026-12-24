"""TRYB staff/backend CLI.

This terminal is separate from the customer interface.
Run with: python3 backend.py
"""

import A_data
import B_customers
import C_orders
import D_analytics
import E_services


def backend_menu():
    A_data.ensure_storage()

    # Staff use this separate menu to manage records and update order statuses.
    while True:
        A_data.header("Staff / Backend Menu")
        print("1. Customer and Measurement Management")
        print("2. Order and Billing Management")
        print("3. Analytics and Reports")
        print("4. Alterations, Alerts and Feedback")
        print("5. Exit")

        choice = A_data.ask("\nChoose module: ")
        if choice == "1":
            B_customers.customer_menu()
        elif choice == "2":
            C_orders.order_menu()
        elif choice == "3":
            D_analytics.analytics_menu()
        elif choice == "4":
            E_services.services_menu()
        elif choice == "5":
            A_data.header("Backend Closed")
            print("Staff session ended.")
            return
        else:
            print("Invalid option.")
            A_data.pause()


if __name__ == "__main__":
    A_data.loading("Opening TRYB Backend")
    backend_menu()
