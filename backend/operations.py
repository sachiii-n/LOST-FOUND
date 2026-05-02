from sqlalchemy import text
from database import engine, SessionLocal, Base
from models import User, LostItem, FoundItem


def init_db():
    Base.metadata.create_all(bind=engine)

    with engine.connect() as conn:
        for table_name in ("lost_items", "found_items"):
            result = conn.execute(text(f"PRAGMA table_info({table_name})")).fetchall()
            columns = [row[1] for row in result]
            if "location" not in columns:
                conn.execute(text(f"ALTER TABLE {table_name} ADD COLUMN location VARCHAR"))


# Ensure the database schema exists and includes the location field.
init_db()


# -------------------------
# USER FUNCTIONS
# -------------------------
def register_user(username, password):
    session = SessionLocal()

    user = User(username=username, password=password)
    session.add(user)

    try:
        session.commit()
        return True
    except:
        session.rollback()
        return False
    finally:
        session.close()


def login_user(username, password):
    session = SessionLocal()

    user = session.query(User).filter_by(
        username=username,
        password=password
    ).first()

    session.close()
    return user


# -------------------------
# LOST ITEM FUNCTIONS
# -------------------------
def add_lost_item(title, description, contact, location):
    session = SessionLocal()

    item = LostItem(title=title, description=description, contact=contact, location=location)
    session.add(item)

    session.commit()
    session.close()


def get_lost_items():
    session = SessionLocal()

    items = session.query(LostItem).all()

    session.close()
    return items


# -------------------------
# FOUND ITEM FUNCTIONS
# -------------------------
def add_found_item(title, description, contact, location):
    session = SessionLocal()

    item = FoundItem(title=title, description=description, contact=contact, location=location)
    session.add(item)

    session.commit()
    session.close()


def get_found_items():
    session = SessionLocal()

    items = session.query(FoundItem).all()

    session.close()
    return items