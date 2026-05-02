from database import engine, Base
from operations import (
    register_user,
    add_lost_item,
    add_found_item
)


def seed():
    # Create tables
    Base.metadata.create_all(bind=engine)

    # Add users
    register_user("admin", "1234")
    register_user("user1", "1111")

    # Add lost items
    add_lost_item("Wallet", "Black leather wallet", "tanu@gmail.com", "Library")
    add_lost_item("Phone", "Samsung Galaxy", "sakshi@gmail.com", "Canteen")

    # Add found items
    add_found_item("Keys", "Car keys found in parking", "vivi@gmail.com", "Parking")
    add_found_item("Bag", "Blue backpack", "raj@gmail.com", "Classroom")

    print("Dummy data inserted!")


if __name__ == "__main__":
    seed()