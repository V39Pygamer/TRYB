from storage import data_menu, initialize_files
from ui import get_choice, show_error, show_header


def main():
    initialize_files()
    actions = {"4": data_menu}
    while True:
        show_header("TRYB SMARTTAILOR")
        print("[1] Customers [2] Orders [3] Analytics")
        print("[4] Data        [5] Exit")
        choice = get_choice()
        if choice == "5":
            return
        if choice in actions:
            actions[choice]()
        elif choice in ("1", "2", "3"):
            expected_module = {"1": "customers", "2": "orders", "3": "analytics"}[
                choice
            ]
            try:
                if choice == "1":
                    from customers import customer_menu

                    customer_menu()
                elif choice == "2":
                    from orders import order_menu

                    order_menu()
                else:
                    from analytics import analytics_menu

                    analytics_menu()
            except ModuleNotFoundError as exc:
                if exc.name != expected_module:
                    raise
                show_error(f"{expected_module}.py is not available yet")
        else:
            show_error("Invalid choice")


if __name__ == "__main__":
    main()
