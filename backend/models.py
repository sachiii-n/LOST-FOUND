from sqlalchemy import Column, Integer, String
from database import Base


# -------------------------
# USER MODEL
# -------------------------
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    username = Column(String, unique=True)
    password = Column(String)


# -------------------------
# LOST ITEM MODEL
# -------------------------
class LostItem(Base):
    __tablename__ = "lost_items"

    id = Column(Integer, primary_key=True)
    title = Column(String)
    description = Column(String)
    contact = Column(String)
    location = Column(String)


# -------------------------
# FOUND ITEM MODEL
# -------------------------
class FoundItem(Base):
    __tablename__ = "found_items"

    id = Column(Integer, primary_key=True)
    title = Column(String)
    description = Column(String)
    contact = Column(String)
    location = Column(String)