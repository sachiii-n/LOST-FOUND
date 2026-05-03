from database import engine, Base
from operations import (
    register_user,
    login_user,
    add_lost_item,
    add_found_item
)

# Create tables
Base.metadata.create_all(bind=engine)


def main():
    while True:
        print("\n==== LOST & FOUND SYSTEM ====")
        print("1. Register")
        print("2. Login")
        print("3. Add Lost Item")
        print("4. Add Found Item")
        print("5. Exit")

        choice = input("Enter choice: ")

        if choice == "1":
            username = input("Enter username: ")
            password = input("Enter password: ")

            if register_user(username, password):
                print("User registered successfully!")
            else:
                print("Username already exists!")

        elif choice == "2":
            username = input("Enter username: ")
            password = input("Enter password: ")

            user = login_user(username, password)

            if user:
                print("Login successful!")
            else:
                print("Invalid credentials")

        elif choice == "3":
            title = input("Enter item title: ")
            desc = input("Enter description: ")
            contact = input("Enter contact: ")
            location = input("Enter location: ")
            category = input("Enter category: ")

            add_lost_item(title, desc, contact, location, category)
            print("Lost item added!")

        elif choice == "4":
            title = input("Enter item title: ")
            desc = input("Enter description: ")
            contact = input("Enter contact: ")
            location = input("Enter location: ")
            category = input("Enter category: ")

            add_found_item(title, desc, contact, location, category)
            print("Found item added!")

        elif choice == "5":
            print("Exiting...")
            break

        else:
            print("Invalid choice")


if __name__ == "__main__":
    main()