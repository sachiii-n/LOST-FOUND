from pathlib import Path
import sys

from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker


def get_app_dir():
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent.parent


# In source runs this is the project folder. In a PyInstaller .exe this is
# the folder containing display.exe, so the database stays visible/editable.
APP_DIR = get_app_dir()
DB_PATH = APP_DIR / "lost_found.db"
engine = create_engine(f"sqlite:///{DB_PATH}", echo=False)

SessionLocal = sessionmaker(bind=engine)

Base = declarative_base()
