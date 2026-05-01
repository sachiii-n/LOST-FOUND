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
            "location": item.location or "",
            "status": "Lost",
            "contact": item.contact,
        })
    
    # Load found items
    found_items = operations.get_found_items()
    for item in found_items:
        items.append({
            "id": item.id,
            "title": item.title,
            "category": "Found",
            "location": item.location or "",
            "status": "Found",
            "contact": item.contact,
        })
    
    return items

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
        layout.addWidget(QLabel("Contact:     " + item["contact"]))

        # Close button
        close_button = QPushButton("Close")
        close_button.clicked.connect(self.close)
        layout.addWidget(close_button)

        self.setLayout(layout)


# ── Post Item Popup Window ──────────────────
# This opens when you click "Post Item" button
class PostItemWindow(QDialog):

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Post Lost/Found Item")
        self.setFixedWidth(400)

        layout = QVBoxLayout()

        # Title input
        layout.addWidget(QLabel("Item Title:"))
        self.title_input = QLineEdit()
        self.title_input.setPlaceholderText("e.g., Black Wallet")
        layout.addWidget(self.title_input)

        # Description input
        layout.addWidget(QLabel("Description:"))
        self.desc_input = QTextEdit()
        self.desc_input.setPlaceholderText("Describe the item...")
        self.desc_input.setFixedHeight(80)
        layout.addWidget(self.desc_input)

        # Status dropdown
        layout.addWidget(QLabel("Status:"))
        self.status_combo = QComboBox()
        self.status_combo.addItems(["Lost", "Found"])
        layout.addWidget(self.status_combo)

        # Location input
        layout.addWidget(QLabel("Location:"))
        self.location_input = QLineEdit()
        self.location_input.setPlaceholderText("e.g., Library")
        layout.addWidget(self.location_input)

        # Contact input
        layout.addWidget(QLabel("Contact:"))
        self.contact_input = QLineEdit()
        self.contact_input.setPlaceholderText("phone or email")
        layout.addWidget(self.contact_input)

        # Buttons
        btn_layout = QHBoxLayout()
        
        save_btn = QPushButton("Post Item")
        save_btn.clicked.connect(self.save_item)
        btn_layout.addWidget(save_btn)
        
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.close)
        btn_layout.addWidget(cancel_btn)
        
        layout.addLayout(btn_layout)
        self.setLayout(layout)

    def save_item(self):
        title = self.title_input.text().strip()
        desc = self.desc_input.toPlainText().strip()
        status = self.status_combo.currentText()
        location = self.location_input.text().strip()
        contact = self.contact_input.text().strip()

        if not title or not desc or not location or not contact:
            QMessageBox.warning(self, "Missing Fields", "Please fill in all fields.")
            return

        try:
            if status == "Lost":
                operations.add_lost_item(title, desc, contact, location)
            else:
                operations.add_found_item(title, desc, contact, location)
            
            QMessageBox.information(self, "Success", "Item posted successfully!")
            self.close()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to post item: {str(e)}")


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

        # ── Header with title and post button ────
        header_layout = QHBoxLayout()
        
        title = QLabel("Lost & Found")
        title.setFont(QFont("Arial", 28, QFont.Bold))
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        post_btn = QPushButton("+ Post Item")
        post_btn.setFont(QFont("Helvetica", 11, QFont.Bold))
        post_btn.setFixedHeight(40)
        post_btn.setFixedWidth(120)
        post_btn.clicked.connect(self.open_post_dialog)
        header_layout.addWidget(post_btn)
        
        layout.addLayout(header_layout)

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
        header.setSectionResizeMode(4, QHeaderView.Stretch)  # Contact — flexible
        
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)   # read only
        self.table.setSelectionBehavior(QTableWidget.SelectRows)  # select full row
        self.table.verticalHeader().setVisible(False)
        self.table.cellDoubleClicked.connect(self.open_detail)
        layout.addWidget(self.table)

        # Load the table with live database items on startup
        self.items = []
        self.refresh_items()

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
            self.table.setItem(row, 4, QTableWidgetItem(item["contact"]))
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
        for item in self.items:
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
        for item in self.items:
            if item["id"] == item_id:
                popup = DetailWindow(item)
                popup.exec_()   # show the popup and wait

    # ── Open post item dialog ──────────────────
    def open_post_dialog(self):
        dialog = PostItemWindow(self)
        dialog.exec_()
        # Refresh items after posting
        self.refresh_items()

    # ── Refresh items from backend ─────────────
    def refresh_items(self):
        self.items = load_items()
        self.filter_table()  # Re-apply filters to show updated data


# ── Start the app ───────────────────────────
app = QApplication(sys.argv)
window = MainWindow()
window.show()
sys.exit(app.exec_())