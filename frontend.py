import sys
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout,
    QHBoxLayout, QTableWidget, QTableWidgetItem, QLineEdit,
    QComboBox, QPushButton, QLabel, QDialog, QFormLayout,
    QHeaderView, QMessageBox
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QColor


# ─────────────────────────────────────────────
#  DUMMY DATA (replace with DB query from models.py)
# ─────────────────────────────────────────────
DUMMY_ITEMS = [
    {"id": 1, "title": "Black Wallet",      "category": "Accessories", "location": "Library",    "status": "Lost",  "description": "Black leather wallet with student ID inside.", "contact": "alice@college.edu"},
    {"id": 2, "title": "Red Backpack",      "category": "Bags",        "location": "Canteen",    "status": "Found", "description": "Red Nike backpack found near the canteen.",    "contact": "bob@college.edu"},
    {"id": 3, "title": "Student ID Card",   "category": "Cards",       "location": "Lab Block",  "status": "Lost",  "description": "Student ID for Priya Sharma, 3rd year CSE.",   "contact": "priya@college.edu"},
    {"id": 4, "title": "Water Bottle",      "category": "Other",       "location": "Gym",        "status": "Found", "description": "Blue Decathlon bottle found in the gym.",      "contact": "raj@college.edu"},
    {"id": 5, "title": "Airpods Case",      "category": "Electronics", "location": "Classroom 4","status": "Lost",  "description": "White Airpods Pro case, no earbuds inside.",   "contact": "dev@college.edu"},
    {"id": 6, "title": "Umbrella",          "category": "Other",       "location": "Main Gate",  "status": "Found", "description": "Black umbrella found near main gate security.", "contact": "sec@college.edu"},
    {"id": 7, "title": "Scientific Calculator","category": "Electronics","location": "Exam Hall", "status": "Lost",  "description": "Casio fx-991ES Plus, name written inside.",    "contact": "sam@college.edu"},
]

CATEGORIES = ["All Categories", "Accessories", "Bags", "Cards", "Electronics", "Other"]


# ─────────────────────────────────────────────
#  DETAIL DIALOG — opens when a row is clicked
# ─────────────────────────────────────────────
class DetailDialog(QDialog):
    def __init__(self, item, parent=None):
        super().__init__(parent)
        self.setWindowTitle(f"Item Detail — {item['title']}")
        self.setMinimumWidth(400)
        self.setModal(True)

        layout = QVBoxLayout()
        layout.setSpacing(12)
        layout.setContentsMargins(20, 20, 20, 20)

        # Title
        title_label = QLabel(item["title"])
        title_label.setFont(QFont("Helvetica", 24, QFont.Bold))
        layout.addWidget(title_label)

        # Status badge
        status_label = QLabel(f"  {item['status']}  ")
        status_label.setFixedWidth(80)
        status_label.setAlignment(Qt.AlignCenter)
        if item["status"] == "Lost":
            status_label.setStyleSheet("background:#f97316; color:white; border-radius:4px; padding:2px;")
        else:
            status_label.setStyleSheet("background:#22c55e; color:white; border-radius:4px; padding:2px;")
        layout.addWidget(status_label)

        # Details form
        form = QFormLayout()
        form.setSpacing(10)

        def make_value(text):
            lbl = QLabel(text)
            lbl.setWordWrap(True)
            return lbl

        form.addRow(QLabel("<b>Category:</b>"),    make_value(item["category"]))
        form.addRow(QLabel("<b>Location:</b>"),     make_value(item["location"]))
        form.addRow(QLabel("<b>Description:</b>"),  make_value(item["description"]))
        form.addRow(QLabel("<b>Contact:</b>"),      make_value(item["contact"]))

        layout.addLayout(form)
        layout.addSpacing(8)

        # Close button
        close_btn = QPushButton("Close")
        close_btn.setFixedHeight(36)
        close_btn.setStyleSheet("""
            QPushButton {
                background: #3b82f6;
                color: white;
                border: none;
                border-radius: 6px;
                font-size: 13px;
                font-weight: bold;
            }
            QPushButton:hover { background: #2563eb; }
        """)
        close_btn.clicked.connect(self.close)
        layout.addWidget(close_btn)

        self.setLayout(layout)


# ─────────────────────────────────────────────
#  MAIN WINDOW
# ─────────────────────────────────────────────
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Lost & Found — College System")
        self.setMinimumSize(860, 560)

        # Store all items (later: load from DB via models.py)
        self.all_items = DUMMY_ITEMS

        self._build_ui()
        self._load_table(self.all_items)

    # ── Build the full UI layout ──────────────
    def _build_ui(self):
        central = QWidget()
        self.setCentralWidget(central)

        root = QVBoxLayout()
        root.setSpacing(14)
        root.setContentsMargins(20, 20, 20, 20)
        central.setLayout(root)

        # ── Header row ──────────────────────────
        header_row = QHBoxLayout()

        app_title = QLabel("📋  Lost & Found")
        app_title.setFont(QFont("Arial", 18, QFont.Bold))
        header_row.addWidget(app_title)

        header_row.addStretch()

        # "Post Item" button
        self.post_btn = QPushButton("+ Post Item")
        self.post_btn.setFixedHeight(36)
        self.post_btn.setStyleSheet("""
            QPushButton {
                background: #3b82f6;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 0 16px;
                font-size: 13px;
                font-weight: bold;
            }
            QPushButton:hover { background: #2563eb; }
        """)
        # TODO: connect to Person 02's post_form.py
        # self.post_btn.clicked.connect(self.open_post_form)
        header_row.addWidget(self.post_btn)

        root.addLayout(header_row)

        # ── Filter row ───────────────────────────
        filter_row = QHBoxLayout()
        filter_row.setSpacing(10)

        # Search bar
        self.search_bar = QLineEdit()
        self.search_bar.setPlaceholderText("🔍  Search by keyword...")
        self.search_bar.setFixedHeight(36)
        self.search_bar.setStyleSheet("""
            QLineEdit {
                border: 1px solid #d1d5db;
                border-radius: 6px;
                padding: 0 12px;
                font-size: 13px;
            }
            QLineEdit:focus { border-color: #3b82f6; }
        """)
        # Live search — fires on every keypress
        self.search_bar.textChanged.connect(self._apply_filters)
        filter_row.addWidget(self.search_bar, stretch=2)

        # Category dropdown
        self.category_box = QComboBox()
        self.category_box.addItems(CATEGORIES)
        self.category_box.setFixedHeight(36)
        self.category_box.setStyleSheet("""
            QComboBox {
                border: 1px solid #d1d5db;
                border-radius: 6px;
                padding: 0 12px;
                font-size: 13px;
            }
            QComboBox:focus { border-color: #3b82f6; }
        """)
        self.category_box.currentTextChanged.connect(self._apply_filters)
        filter_row.addWidget(self.category_box, stretch=1)

        # Status filter
        self.status_box = QComboBox()
        self.status_box.addItems(["All Status", "Lost", "Found"])
        self.status_box.setFixedHeight(36)
        self.status_box.setStyleSheet("""
            QComboBox {
                border: 1px solid #d1d5db;
                border-radius: 6px;
                padding: 0 12px;
                font-size: 13px;
            }
        """)
        self.status_box.currentTextChanged.connect(self._apply_filters)
        filter_row.addWidget(self.status_box, stretch=1)

        root.addLayout(filter_row)

        # ── Results count label ──────────────────
        self.count_label = QLabel()
        self.count_label.setStyleSheet("color: #6b7280; font-size: 12px;")
        root.addWidget(self.count_label)

        # ── Table ────────────────────────────────
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["Title", "Category", "Location", "Status", "Contact"])

        # Column sizing
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.Stretch)          # Title stretches
        header.setSectionResizeMode(1, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(2, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(3, QHeaderView.ResizeToContents)
        header.setSectionResizeMode(4, QHeaderView.ResizeToContents)

        self.table.setEditTriggers(QTableWidget.NoEditTriggers)  # read-only
        self.table.setSelectionBehavior(QTableWidget.SelectRows)  # select full row
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)
        self.table.setShowGrid(False)
        self.table.setStyleSheet("""
            QTableWidget {
                border: 1px solid #e5e7eb;
                border-radius: 8px;
                font-size: 13px;
                gridline-color: #f3f4f6;
            }
            QTableWidget::item { padding: 8px 12px; }
            QTableWidget::item:selected { background: #eff6ff; color: #1e40af; }
            QHeaderView::section {
                background: #f9fafb;
                border: none;
                border-bottom: 1px solid #e5e7eb;
                padding: 8px 12px;
                font-weight: bold;
                font-size: 12px;
                color: #374151;
            }
            QTableWidget::item:alternate { background: #f9fafb; }
        """)

        # Click a row → open detail dialog
        self.table.cellDoubleClicked.connect(self._open_detail)

        root.addWidget(self.table)

        # ── Bottom hint ──────────────────────────
        hint = QLabel("Double-click any row to view full details")
        hint.setStyleSheet("color: #9ca3af; font-size: 11px;")
        hint.setAlignment(Qt.AlignCenter)
        root.addWidget(hint)

    # ── Load items into the table ─────────────
    def _load_table(self, items):
        self.table.setRowCount(0)  # clear existing rows

        for row_idx, item in enumerate(items):
            self.table.insertRow(row_idx)

            # Store item id in first column for reference
            title_cell = QTableWidgetItem(item["title"])
            title_cell.setData(Qt.UserRole, item["id"])  # hidden id
            self.table.setItem(row_idx, 0, title_cell)
            self.table.setItem(row_idx, 1, QTableWidgetItem(item["category"]))
            self.table.setItem(row_idx, 2, QTableWidgetItem(item["location"]))

            # Status cell with color
            status_cell = QTableWidgetItem(item["status"])
            status_cell.setTextAlignment(Qt.AlignCenter)
            if item["status"] == "Lost":
                status_cell.setForeground(QColor("#f97316"))
            else:
                status_cell.setForeground(QColor("#22c55e"))
            self.table.setItem(row_idx, 3, status_cell)
            self.table.setItem(row_idx, 4, QTableWidgetItem(item["contact"]))

            # Row height
            self.table.setRowHeight(row_idx, 44)

        # Update count label
        self.count_label.setText(f"Showing {len(items)} item(s)")

    # ── Apply search + filters ─────────────────
    def _apply_filters(self):
        keyword  = self.search_bar.text().lower().strip()
        category = self.category_box.currentText()
        status   = self.status_box.currentText()

        filtered = []
        for item in self.all_items:
            # Keyword check
            if keyword and keyword not in item["title"].lower() \
                       and keyword not in item["description"].lower() \
                       and keyword not in item["location"].lower():
                continue

            # Category check
            if category != "All Categories" and item["category"] != category:
                continue

            # Status check
            if status != "All Status" and item["status"] != status:
                continue

            filtered.append(item)

        self._load_table(filtered)

    # ── Open detail dialog on double-click ────
    def _open_detail(self, row, _col):
        item_id = self.table.item(row, 0).data(Qt.UserRole)

        # Find the full item from our list
        item = next((i for i in self.all_items if i["id"] == item_id), None)
        if item:
            dialog = DetailDialog(item, parent=self)
            dialog.exec_()

    # ─────────────────────────────────────────
    # HOW TO CONNECT TO YOUR REAL DATABASE
    # Replace DUMMY_ITEMS above with:
    #
    #   from models import LostItem, FoundItem, Session
    #   session = Session()
    #   lost  = session.query(LostItem).all()
    #   found = session.query(FoundItem).all()
    #   self.all_items = [
    #       {"id": i.id, "title": i.title, ...} for i in lost + found
    #   ]
    # ─────────────────────────────────────────


# ─────────────────────────────────────────────
#  RUN
# ─────────────────────────────────────────────
if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")  # consistent look across Windows/Mac/Linux
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())