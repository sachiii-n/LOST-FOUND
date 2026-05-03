try:
    from .database import engine, Base
    from .operations import register_user, add_lost_item, add_found_item
    from .database import SessionLocal
    from .models import LostItem, FoundItem
except ImportError:
    from database import engine, Base
    from operations import register_user, add_lost_item, add_found_item
    from database import SessionLocal
    from models import LostItem, FoundItem


SEED_LOST_ITEMS = [
    ("Wallet", "Black leather wallet", "tanu@gmail.com", "Library", "Accessories"),
    ("Phone", "Samsung Galaxy", "sakshi@gmail.com", "Canteen", "Electronics"),
]

SEED_FOUND_ITEMS = [
    ("Keys", "Car keys found in parking", "vivi@gmail.com", "Parking", "Other"),
    ("Bag", "Blue backpack", "raj@gmail.com", "Classroom", "Bags"),
]


def find_seed_item(session, model, title, description, contact, location, category):
    return (
        session.query(model)
        .filter_by(
            title=title,
            description=description,
            contact=contact,
            location=location,
            category=category,
            status="active",
        )
        .order_by(model.id)
        .all()
    )


def cleanup_seed_duplicates():
    session = SessionLocal()
    try:
        for model, seed_items in ((LostItem, SEED_LOST_ITEMS), (FoundItem, SEED_FOUND_ITEMS)):
            for seed_item in seed_items:
                matches = find_seed_item(session, model, *seed_item)
                for duplicate in matches[1:]:
                    session.delete(duplicate)
        session.commit()
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def seed_item_exists(model, seed_item):
    session = SessionLocal()
    try:
        return bool(find_seed_item(session, model, *seed_item))
    finally:
        session.close()


def seed():
    # Create tables
    Base.metadata.create_all(bind=engine)
    cleanup_seed_duplicates()

    # Add users
    register_user("admin", "1234")
    register_user("user1", "1111")

    # Add lost items
    for seed_item in SEED_LOST_ITEMS:
        if not seed_item_exists(LostItem, seed_item):
            add_lost_item(*seed_item)

    # Add found items
    for seed_item in SEED_FOUND_ITEMS:
        if not seed_item_exists(FoundItem, seed_item):
            add_found_item(*seed_item)

    print("Dummy data ready!")


if __name__ == "__main__":
    seed()
