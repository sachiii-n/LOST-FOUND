from email import header
import sys
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout,
    QTableWidget, QTableWidgetItem, QLineEdit,
    QComboBox, QLabel, QDialog, QPushButton,QSizePolicy)

from PyQt5.QtCore import Qt
from PyQt5.QtGui import QColor

# TEMP DATA (replace with DB later)
items_data = [
    {"title": "Wallet", "category": "wallets", "type": "Lost", "description": "Black leather wallet", "email": "user1@gmail.com"},
    {"title": "Phone", "category": "electronics", "type": "Found", "description": "iPhone near library", "email": "user2@gmail.com"},
    {"title": "Bag", "category": "bags", "type": "Lost", "description": "Blue backpack", "email": "user3@gmail.com"},
]


# ---------------- DETAIL WINDOW ----------------
class DetailDialog(QDialog):
    def __init__(self, item):
        super().__init__()
        self.setWindowTitle("Item Details")
        self.setGeometry(200, 200, 300, 250)

        #changes
        layout = QVBoxLayout()

        layout.addWidget(self.search_bar)
        layout.addWidget(self.category_filter)
        layout.addWidget(self.table)

        layout.setStretch(0, 0)  # search bar (small)
        layout.setStretch(1, 0)  # filter (small)
        layout.setStretch(2, 1)  # table (takes all space)

        close_btn = QPushButton("Close")
        close_btn.clicked.connect(self.close)

        layout.addWidget(close_btn)
        self.setLayout(layout)


# ---------------- MAIN WINDOW ----------------
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Lost & Found")
        self.setGeometry(100, 100, 700, 450)

        self.all_items = items_data

        # MAIN WIDGET
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        layout = QVBoxLayout()

        # SEARCH BAR
        self.search_bar = QLineEdit()
        self.search_bar.setPlaceholderText("Search...")
        self.search_bar.textChanged.connect(self.filter_items)

        # CATEGORY FILTER
        self.category_filter = QComboBox()
        self.category_filter.addItems(["All", "wallets", "stationary", "electronics", "bags"])
        self.category_filter.currentTextChanged.connect(self.filter_items)

        # TABLE
        self.table = QTableWidget()

        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["Title", "Category", "Type", "Description", "Email"])
        self.table.cellDoubleClicked.connect(self.open_detail)
        #  Make table responsive
        self.table.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

        header = self.table.horizontalHeader()
        header.setStretchLastSection(True)
        header.setSectionResizeMode(header.Stretch)
        
        #changes
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.horizontalHeader().setSectionResizeMode(
        self.table.horizontalHeader().Stretch
)

        layout.addWidget(self.search_bar)
        layout.addWidget(self.category_filter)
        layout.addWidget(self.table)
        layout.setStretch(0, 0)
        layout.setStretch(1, 0)
        layout.setStretch(2, 1)

        central_widget.setLayout(layout)

        self.apply_theme()
        self.load_data(self.all_items)

    # THEME (ORANGE + BLACK)
    def apply_theme(self):
        self.setStyleSheet("""
            QMainWindow {
                background-color: #000000;
                color: white;
            }
            QLineEdit, QComboBox {
                background-color: #1a1a1a;
                color: white;
                border: 1px solid orange;
                padding: 5px;
            }
            QTableWidget {
                background-color: #111;
                color: white;
                gridline-color: orange;
            }
            QHeaderView::section {
                background-color: orange;
                color: black;
                font-weight: bold;
            }
        """)

    # LOAD DATA INTO TABLE
    def load_data(self, items):
        self.table.setRowCount(len(items))

        for row, item in enumerate(items):
            self.table.setItem(row, 0, QTableWidgetItem(item["title"]))
            self.table.setItem(row, 1, QTableWidgetItem(item["category"]))

            # TYPE WITH COLOR
            type_item = QTableWidgetItem(item["type"])
            if item["type"] == "Lost":
                type_item.setForeground(QColor("red"))
            else:
                type_item.setForeground(QColor("green"))

            self.table.setItem(row, 2, type_item)
            self.table.setItem(row, 3, QTableWidgetItem(item["description"]))
            self.table.setItem(row, 4, QTableWidgetItem(item["email"]))

    # FILTER FUNCTION
    def filter_items(self):
        keyword = self.search_bar.text().lower()
        category = self.category_filter.currentText()

        filtered = []

        for item in self.all_items:
            if (keyword in item["title"].lower() or
                keyword in item["description"].lower() or
                keyword in item["email"].lower()):

                if category == "All" or item["category"] == category:
                    filtered.append(item)

        self.load_data(filtered)

    # OPEN DETAIL WINDOW
    def open_detail(self, row, column):
        title = self.table.item(row, 0).text()

        for item in self.all_items:
            if item["title"] == title:
                dialog = DetailDialog(item)
                dialog.exec_()


# ---------------- RUN APP ----------------
if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MainWindow()
    window.showMaximized()
    sys.exit(app.exec_())