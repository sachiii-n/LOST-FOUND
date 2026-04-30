import sys
from pathlib import Path
from PyQt5.QtWidgets import *
from PyQt5.QtGui import QFont, QColor
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QHeaderView

# ── Import backend ──────────────────────────
BACKEND_DIR = Path(__file__).resolve().parent / "backend"
sys.path.insert(0, str(BACKEND_DIR))

import operations

# ── Load data from backend ──────────────────
def load_items():
    items = []
    
    # Load lost items
    lost_items = operations.get_lost_items()
    for item in lost_items:
        items.append({
            "id": item.id,
            "title": item.title,
            "category": "Lost",
            "location": "",
            "status": "Lost",
            "email": item.contact,
        })
    
    # Load found items
    found_items = operations.get_found_items()
    for item in found_items:
        items.append({
            "id": item.id,
            "title": item.title,
            "category": "Found",
            "location": "",
            "status": "Found",
            "email": item.contact,
        })
    
    return items

items = load_items()


# ── Detail Popup Window ─────────────────────
# This opens when you double-click a row
class DetailWindow(QDialog):

    def __init__(self, item):
        super().__init__()
        self.setWindowTitle("Item Details")
        self.setFixedWidth(400)

        # Layout — arranges widgets top to bottom
        layout = QVBoxLayout()

        # Show each field as a simple label
        layout.addWidget(QLabel("Title:       " + item["title"]))
        layout.addWidget(QLabel("Category:    " + item["category"]))
        layout.addWidget(QLabel("Location:    " + item["location"]))
        layout.addWidget(QLabel("Status:      " + item["status"]))
        layout.addWidget(QLabel("Email:       " + item["contact"]))

        # Close button
        close_button = QPushButton("Close")
        close_button.clicked.connect(self.close)
        layout.addWidget(close_button)

        self.setLayout(layout)


# ── Main Window ─────────────────────────────
class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Lost & Found")
        self.setMinimumSize(800, 500)

        # Central widget — every QMainWindow needs one
        central = QWidget()
        self.setCentralWidget(central)

        # Main layout — everything stacks top to bottom
        layout = QVBoxLayout()
        central.setLayout(layout)

        # ── Page title ───────────────────────────
        title = QLabel("Lost & Found")
        title.setFont(QFont("Arial", 28, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        # ── Search bar ──────────────────────────
        self.search_bar = QLineEdit()
        self.search_bar.setFont(QFont("Helvetica", 11))
        self.search_bar.setPlaceholderText("Search by title or location...")
        self.search_bar.textChanged.connect(self.filter_table)
        layout.addWidget(self.search_bar)

        # ── Category dropdown ───────────────────
        self.category_dropdown = QComboBox()
        self.category_dropdown.setFont(QFont("Helvetica", 11))
        self.category_dropdown.addItems(["All", "Accessories", "Bags", "Cards", "Electronics", "Other"])
        self.category_dropdown.currentTextChanged.connect(self.filter_table)
        layout.addWidget(self.category_dropdown)

        # ── Status dropdown ─────────────────────
        self.status_dropdown = QComboBox()
        self.status_dropdown.setFont(QFont("Helvetica", 11))
        self.status_dropdown.addItems(["All Status", "Lost", "Found"])
        self.status_dropdown.currentTextChanged.connect(self.filter_table)
        layout.addWidget(self.status_dropdown)

        # ── Table ───────────────────────────────
        self.table = QTableWidget()
        self.table.setFont(QFont("Helvetica", 11))
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["Title", "Category", "Location", "Status", "Contact"])
        
        # Set proportional column sizing
        header = self.table.horizontalHeader()
        header.setFont(QFont("Helvetica", 11, QFont.Bold))
        header.setSectionResizeMode(0, QHeaderView.Stretch)  # Title — flexible
        header.setSectionResizeMode(1, QHeaderView.ResizeToContents)  # Category
        header.setSectionResizeMode(2, QHeaderView.ResizeToContents)  # Location
        header.setSectionResizeMode(3, QHeaderView.ResizeToContents)  # Status
        header.setSectionResizeMode(4, QHeaderView.Stretch)  # Email — flexible
        
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)   # read only
        self.table.setSelectionBehavior(QTableWidget.SelectRows)  # select full row
        self.table.verticalHeader().setVisible(False)
        self.table.cellDoubleClicked.connect(self.open_detail)
        layout.addWidget(self.table)

        # Fill the table with all items on startup
        self.fill_table(items)

    # ── Fill table with a list of items ────────
    def fill_table(self, data):
        self.table.setRowCount(0)  # clear table first

        for row, item in enumerate(data):
            self.table.insertRow(row)

            # Put each value into the right column
            self.table.setItem(row, 0, QTableWidgetItem(item["title"]))
            self.table.setItem(row, 1, QTableWidgetItem(item["category"]))
            self.table.setItem(row, 2, QTableWidgetItem(item["location"]))
            self.table.setItem(row, 3, QTableWidgetItem(item["status"]))
            self.table.setItem(row, 4, QTableWidgetItem(item["email"]))

            # Store the item id invisibly in column 0 for later lookup
            self.table.item(row, 0).setData(Qt.UserRole, item["id"])

            # Colour the status cell — orange for Lost, green for Found
            if item["status"] == "Lost":
                self.table.item(row, 3).setForeground(QColor("orange"))
            else:
                self.table.item(row, 3).setForeground(QColor("green"))

    # ── Filter table based on search + dropdowns
    def filter_table(self):
        keyword  = self.search_bar.text().lower()
        category = self.category_dropdown.currentText()
        status   = self.status_dropdown.currentText()

        # Go through every item and keep only the ones that match
        filtered = []
        for item in items:
            if keyword and keyword not in item["title"].lower() and keyword not in item["location"].lower():
                continue
            if category != "All" and item["category"] != category:
                continue
            if status != "All Status" and item["status"] != status:
                continue
            filtered.append(item)

        self.fill_table(filtered)

    # ── Open detail popup on double-click ──────
    def open_detail(self, row, column):
        # Get the hidden item id from column 0
        item_id = self.table.item(row, 0).data(Qt.UserRole)

        # Find the matching item from our list
        for item in items:
            if item["id"] == item_id:
                popup = DetailWindow(item)
                popup.exec_()   # show the popup and wait


# ── Start the app ───────────────────────────
app = QApplication(sys.argv)
window = MainWindow()
window.show()
sys.exit(app.exec_())