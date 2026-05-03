import sys
import shutil
import uuid
from pathlib import Path
from PyQt5.QtWidgets import *
from PyQt5.QtGui import QFont, QColor, QPixmap
from PyQt5.QtCore import Qt
from PyQt5.QtWidgets import QHeaderView
from matcher import ItemMatcher

# ── Import backend ──────────────────────────
BACKEND_DIR = Path(__file__).resolve().parent / "backend"
sys.path.insert(0, str(BACKEND_DIR))

from backend import operations
from backend.database import APP_DIR, DB_PATH

CATEGORIES = ["Accessories", "Bags", "Cards", "Electronics", "Other"]
UPLOAD_DIR = APP_DIR / "static" / "uploads"


def clean_category(category):
    return category if category in CATEGORIES else "Other"


def save_uploaded_image(image_path):
    if not image_path:
        return ""

    source = Path(image_path)
    if not source.exists():
        raise FileNotFoundError(f"Image not found: {image_path}")

    UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
    target = UPLOAD_DIR / f"{uuid.uuid4().hex}{source.suffix.lower()}"
    shutil.copy2(source, target)
    return str(target)


def find_opposite_status_matches(item, item_status):
    candidates = operations.get_found_items() if item_status == "Lost" else operations.get_lost_items()
    return ItemMatcher(threshold=12).find_item_matches(item, candidates)


def show_match_result(parent, matches, success_prefix):
    if matches:
        best = matches[0]
        image_note = ""
        if best["image_distance"] is not None:
            image_note = f"\nImage distance: {best['image_distance']} (0 is identical)"
        QMessageBox.information(
            parent,
            "Match Found",
            f"{success_prefix}\n\nPossible match: {best['title']}\nContact: {best['contact']}\nConfidence: {best['confidence']}%{image_note}",
        )
    else:
        QMessageBox.information(
            parent,
            "No Match",
            f"{success_prefix}\n\nNo matching active item was found yet.",
        )
# ── Load data from backend ──────────────────
def load_items():
    items = []
    
    # Load lost items
    lost_items = operations.get_lost_items()
    for item in lost_items:
        items.append({
            "id": item.id,
            "title": item.title,
            "category": clean_category(item.category),
            "location": item.location or "",
            "status": "Lost",
            "contact": item.contact,
            "description": item.description or "",
            "image_path": item.image_path or "",
        })
    
    # Load found items
    found_items = operations.get_found_items()
    for item in found_items:
        items.append({
            "id": item.id,
            "title": item.title,
            "category": clean_category(item.category),
            "location": item.location or "",
            "status": "Found",
            "contact": item.contact,
            "description": item.description or "",
            "image_path": item.image_path or "",
        })
    
    return items

# ── Detail Popup Window ─────────────────────
# This opens when you double-click a row
class DetailWindow(QDialog):

    def __init__(self, item, parent=None):
        super().__init__(parent)
        self.item = item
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
        layout.addWidget(QLabel("Description: " + item["description"]))

        if item.get("image_path"):
            image_label = QLabel()
            image_label.setAlignment(Qt.AlignCenter)
            pixmap = QPixmap(item["image_path"])
            if not pixmap.isNull():
                image_label.setPixmap(pixmap.scaled(360, 180, Qt.KeepAspectRatio, Qt.SmoothTransformation))
                layout.addWidget(image_label)

        # Buttons
        btn_layout = QHBoxLayout()

        match_btn = QPushButton("Check Matches")
        match_btn.clicked.connect(self.check_matches)
        btn_layout.addWidget(match_btn)

        resolved_btn = QPushButton("Mark Recovered")
        resolved_btn.setStyleSheet("QPushButton { background: #16a34a; color: white; border: none; padding: 5px 10px; border-radius: 4px; } QPushButton:hover { background: #15803d; }")
        resolved_btn.clicked.connect(self.mark_recovered)
        btn_layout.addWidget(resolved_btn)
        
        delete_btn = QPushButton("Delete")
        delete_btn.setStyleSheet("QPushButton { background: #dc2626; color: white; border: none; padding: 5px 10px; border-radius: 4px; } QPushButton:hover { background: #b91c1c; }")
        delete_btn.clicked.connect(self.delete_item)
        btn_layout.addWidget(delete_btn)
        
        close_button = QPushButton("Close")
        close_button.clicked.connect(self.close)
        btn_layout.addWidget(close_button)
        
        layout.addLayout(btn_layout)

        self.setLayout(layout)

    def delete_item(self):
        reply = QMessageBox.question(self, "Confirm Delete", f"Are you sure you want to delete '{self.item['title']}'?", QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            try:
                if self.item["status"] == "Lost":
                    operations.delete_lost_item(self.item["id"])
                else:
                    operations.delete_found_item(self.item["id"])
                QMessageBox.information(self, "Success", "Item deleted successfully!")
                self.accept()  # Close dialog
                # Refresh parent table
                if self.parent():
                    self.parent().refresh_items()
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to delete item: {str(e)}")

    def mark_recovered(self):
        reply = QMessageBox.question(self, "Confirm Recovered", f"Mark '{self.item['title']}' as recovered?", QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            try:
                if self.item["status"] == "Lost":
                    operations.mark_lost_item_resolved(self.item["id"])
                else:
                    operations.mark_found_item_resolved(self.item["id"])
                QMessageBox.information(self, "Success", "Item marked as recovered.")
                self.accept()
                if self.parent():
                    self.parent().refresh_items()
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to update item: {str(e)}")

    def check_matches(self):
        matches = find_opposite_status_matches(self.item, self.item["status"])
        show_match_result(self, matches, "Match check complete.")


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

        # Category dropdown
        layout.addWidget(QLabel("Category:"))
        self.category_combo = QComboBox()
        self.category_combo.addItems(["Accessories", "Bags", "Cards", "Electronics", "Other"])
        layout.addWidget(self.category_combo)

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

        # Image upload
        layout.addWidget(QLabel("Image (optional):"))
        image_layout = QHBoxLayout()
        self.image_path = ""
        self.image_label = QLabel("No image selected")
        browse_btn = QPushButton("Browse")
        browse_btn.clicked.connect(self.choose_image)
        image_layout.addWidget(self.image_label)
        image_layout.addWidget(browse_btn)
        layout.addLayout(image_layout)

        self.image_preview = QLabel()
        self.image_preview.setFixedHeight(120)
        self.image_preview.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.image_preview)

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

    def choose_image(self):
        path, _ = QFileDialog.getOpenFileName(self, "Choose Image", "", "Images (*.png *.jpg *.jpeg *.bmp)")
        if path:
            self.image_path = path
            self.image_label.setText(Path(path).name)
            pixmap = QPixmap(path)
            if not pixmap.isNull():
                self.image_preview.setPixmap(pixmap.scaled(220, 120, Qt.KeepAspectRatio, Qt.SmoothTransformation))

    def save_item(self):
        title = self.title_input.text().strip()
        desc = self.desc_input.toPlainText().strip()
        status = self.status_combo.currentText()
        category = self.category_combo.currentText()
        location = self.location_input.text().strip()
        contact = self.contact_input.text().strip()

        if not title or not desc or not location or not contact:
            QMessageBox.warning(self, "Missing Fields", "Please fill in all fields.")
            return

        try:
            saved_image_path = save_uploaded_image(self.image_path)
            if status == "Lost":
                item_id = operations.add_lost_item(title, desc, contact, location, category, saved_image_path)
                lost_item = operations.get_lost_item(item_id)
                matches = find_opposite_status_matches(lost_item, "Lost")
                show_match_result(self, matches, "Lost item posted.")
            else:
                item_id = operations.add_found_item(title, desc, contact, location, category, saved_image_path)
                found_item = operations.get_found_item(item_id)
                matches = find_opposite_status_matches(found_item, "Found")
                show_match_result(self, matches, "Found item posted.")
            self.close()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to post item: {str(e)}")


# ── Main Window ─────────────────────────────
class MainWindow(QMainWindow):

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Lost & Found")
        self.setMinimumSize(800, 500)
        self.setStyleSheet("""
            QWidget {
                font-family: Helvetica, Arial, sans-serif;
                font-size: 14px;
            }
            QLineEdit, QComboBox {
                padding: 7px 9px;
                border: 1px solid #c9c9c9;
                border-radius: 4px;
                background: white;
            }
            QPushButton {
                padding: 8px 14px;
                border: 1px solid #b8b8b8;
                border-radius: 4px;
                background: white;
                font-weight: 600;
            }
            QPushButton:hover {
                background: #f3f4f6;
            }
            QTableWidget {
                gridline-color: #d7d7d7;
                selection-background-color: #e5e7eb;
                selection-color: #111827;
            }
            QHeaderView::section {
                padding: 8px;
                border: 0;
                border-right: 1px solid #d7d7d7;
                border-bottom: 1px solid #c9c9c9;
                background: #f3f4f6;
                font-weight: 700;
            }
        """)

        # Central widget — every QMainWindow needs one
        central = QWidget()
        self.setCentralWidget(central)

        # Main layout — everything stacks top to bottom
        layout = QVBoxLayout()
        central.setLayout(layout)

        # ── Header with title and post button ────
        header_layout = QHBoxLayout()
        header_layout.setContentsMargins(0, 8, 0, 8)
        
        title = QLabel("Lost & Found")
        title.setFont(QFont("Arial", 26, QFont.Bold))
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        post_btn = QPushButton("+ Post Item")
        post_btn.setFont(QFont("Helvetica", 11, QFont.Bold))
        post_btn.setFixedHeight(40)
        post_btn.setMinimumWidth(140)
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
        self.category_dropdown.addItems(["All"] + CATEGORIES)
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
        self.table.setAlternatingRowColors(True)
        self.table.setShowGrid(True)
        
        # Set proportional column sizing
        header = self.table.horizontalHeader()
        header.setFont(QFont("Helvetica", 11, QFont.Bold))
        self.table.verticalHeader().setDefaultSectionSize(42)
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

        admin_layout = QHBoxLayout()
        admin_layout.addStretch()
        delete_selected_btn = QPushButton("Admin Delete Selected")
        delete_selected_btn.clicked.connect(self.delete_selected_item)
        admin_layout.addWidget(delete_selected_btn)
        layout.addLayout(admin_layout)

        self.statusBar().showMessage(f"Loaded from {DB_PATH}")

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
            self.table.item(row, 0).setData(Qt.UserRole + 1, item["status"])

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
        item_status = self.table.item(row, 0).data(Qt.UserRole + 1)

        # Find the matching item from our list
        for item in self.items:
            if item["id"] == item_id and item["status"] == item_status:
                popup = DetailWindow(item, self)
                popup.exec_()   # show the popup and wait

    def delete_selected_item(self):
        row = self.table.currentRow()
        if row < 0:
            QMessageBox.warning(self, "No Selection", "Please select an item to delete.")
            return

        item_id = self.table.item(row, 0).data(Qt.UserRole)
        item_status = self.table.item(row, 0).data(Qt.UserRole + 1)
        selected = next((item for item in self.items if item["id"] == item_id and item["status"] == item_status), None)
        if not selected:
            QMessageBox.warning(self, "Not Found", "Selected item could not be found.")
            return

        reply = QMessageBox.question(self, "Confirm Delete", f"Delete '{selected['title']}'?", QMessageBox.Yes | QMessageBox.No)
        if reply != QMessageBox.Yes:
            return

        if selected["status"] == "Lost":
            operations.delete_lost_item(selected["id"])
        else:
            operations.delete_found_item(selected["id"])
        self.refresh_items()

    # ── Open post item dialog ──────────────────
    def open_post_dialog(self):
        dialog = PostItemWindow(self)
        dialog.exec_()
        # Refresh items after posting
        self.refresh_items()

    # ── Refresh items from backend ─────────────
    def refresh_items(self):
        self.items = load_items()
        self.statusBar().showMessage(f"{len(self.items)} active items | DB: {DB_PATH}")
        self.filter_table()  # Re-apply filters to show updated data


# ── Start the app ───────────────────────────
def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
