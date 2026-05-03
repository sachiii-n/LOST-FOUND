from sqlalchemy import text
try:
    from .database import engine, SessionLocal, Base
    from .models import User, LostItem, FoundItem
except ImportError:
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
            if "category" not in columns:
                conn.execute(text(f"ALTER TABLE {table_name} ADD COLUMN category VARCHAR"))
            if "image_path" not in columns:
                conn.execute(text(f"ALTER TABLE {table_name} ADD COLUMN image_path VARCHAR"))
            if "status" not in columns:
                conn.execute(text(f"ALTER TABLE {table_name} ADD COLUMN status VARCHAR DEFAULT 'active'"))
            conn.execute(text(f"UPDATE {table_name} SET status = 'active' WHERE status IS NULL"))
            conn.execute(text(f"UPDATE {table_name} SET category = 'Other' WHERE category IS NULL OR category IN ('Lost', 'Found', '')"))
        conn.commit()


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
def add_lost_item(title, description, contact, location, category, image_path=None):
    session = SessionLocal()

    item = LostItem(
        title=title,
        description=description,
        contact=contact,
        location=location,
        category=category,
        image_path=image_path,
        status="active",
    )
    session.add(item)

    session.commit()
    session.refresh(item)
    item_id = item.id
    session.close()
    return item_id


def get_lost_items(active_only=True):
    session = SessionLocal()

    query = session.query(LostItem)
    if active_only:
        query = query.filter(LostItem.status != "resolved")
    items = query.all()

    session.close()
    return items


# -------------------------
# FOUND ITEM FUNCTIONS
# -------------------------
def add_found_item(title, description, contact, location, category, image_path=None):
    session = SessionLocal()

    item = FoundItem(
        title=title,
        description=description,
        contact=contact,
        location=location,
        category=category,
        image_path=image_path,
        status="active",
    )
    session.add(item)

    session.commit()
    session.refresh(item)
    item_id = item.id
    session.close()
    return item_id


def get_found_items(active_only=True):
    session = SessionLocal()

    query = session.query(FoundItem)
    if active_only:
        query = query.filter(FoundItem.status != "resolved")
    items = query.all()

    session.close()
    return items


def get_lost_item(item_id):
    session = SessionLocal()
    item = session.query(LostItem).filter_by(id=item_id).first()
    if item:
        session.expunge(item)
    session.close()
    return item


def get_found_item(item_id):
    session = SessionLocal()
    item = session.query(FoundItem).filter_by(id=item_id).first()
    if item:
        session.expunge(item)
    session.close()
    return item


def mark_lost_item_resolved(item_id):
    session = SessionLocal()
    item = session.query(LostItem).filter_by(id=item_id).first()
    if item:
        item.status = "resolved"
        session.commit()
    session.close()


def mark_found_item_resolved(item_id):
    session = SessionLocal()
    item = session.query(FoundItem).filter_by(id=item_id).first()
    if item:
        item.status = "resolved"
        session.commit()
    session.close()


def delete_lost_item(item_id):
    session = SessionLocal()

    item = session.query(LostItem).filter_by(id=item_id).first()
    if item:
        session.delete(item)
        session.commit()

    session.close()


def delete_found_item(item_id):
    session = SessionLocal()

    item = session.query(FoundItem).filter_by(id=item_id).first()
    if item:
        session.delete(item)
        session.commit()

    session.close()
