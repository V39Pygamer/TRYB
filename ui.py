def show_header(title):
    print("\n" + "=" * 50)
    print(title.center(50))
    print("=" * 50)


def show_success(message):
    print("[SUCCESS]", message)


def show_error(message):
    print("[ERROR]", message)


def pause():
    input("Press Enter to continue...")


def get_choice():
    return input("Enter your choice: ").strip()


def get_input(prompt):
    return input(prompt)
