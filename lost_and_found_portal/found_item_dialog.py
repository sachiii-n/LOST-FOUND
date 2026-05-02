from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout,QLabel, QLineEdit, QTextEdit, QDateEdit, QPushButton, QFileDialog, QMessageBox)
from PyQt5.QtCore import QDate
from PyQt5.QtGui import QPixmap
import os

class FoundItemDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.image_path = None
        self.setWindowTitle("Report Found Item")
        self.setMinimumWidth(450)
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout()

        layout.addWidget(QLabel("Item Name *"))
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("e.g. Blue Umbrella")
        layout.addWidget(self.name_input)

        layout.addWidget(QLabel("Description *"))
        self.desc_input = QTextEdit()
        self.desc_input.setPlaceholderText("Describe what you found...")
        self.desc_input.setMaximumHeight(80)
        layout.addWidget(self.desc_input)

        layout.addWidget(QLabel("Date Found"))
        self.date_input = QDateEdit()
        self.date_input.setDate(QDate.currentDate())
        self.date_input.setCalendarPopup(True)
        layout.addWidget(self.date_input)

        layout.addWidget(QLabel("Location Found"))
        self.location_input = QLineEdit()
        self.location_input.setPlaceholderText("e.g. Cafeteria, Table 5")
        layout.addWidget(self.location_input)

        layout.addWidget(QLabel("Your Contact Info"))
        self.contact_input = QLineEdit()
        self.contact_input.setPlaceholderText("Email or phone number")
        layout.addWidget(self.contact_input)

        layout.addWidget(QLabel("Upload Photo (optional)"))
        upload_row = QHBoxLayout()
        self.upload_btn = QPushButton("Choose Image...")
        self.upload_btn.clicked.connect(self.upload_image)
        upload_row.addWidget(self.upload_btn)
        self.image_label = QLabel("No image selected")
        upload_row.addWidget(self.image_label)
        layout.addLayout(upload_row)

        self.preview_label = QLabel()
        self.preview_label.setFixedHeight(120)
        layout.addWidget(self.preview_label)
        btn_row = QHBoxLayout()
        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        submit_btn = QPushButton("Submit Report")
        submit_btn.clicked.connect(self.submit)
        btn_row.addWidget(cancel_btn)
        btn_row.addWidget(submit_btn)
        layout.addLayout(btn_row)
        self.setLayout(layout)

    def upload_image(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Select Image", "",
            "Images (*.png *.jpg *.jpeg *.bmp)")
        if path:
            self.image_path = path
            self.image_label.setText(os.path.basename(path))
            pixmap = QPixmap(path).scaled(200, 120)
            self.preview_label.setPixmap(pixmap)

    def submit(self):
        if not self.name_input.text().strip():
            QMessageBox.warning(self, "Missing Info", "Please enter the item name.")
            return
        
        self.result_data = {
            "type": "found",
            "name": self.name_input.text().strip(),
            "description": self.desc_input.toPlainText().strip(),
            "date": self.date_input.date().toString("yyyy-MM-dd"),
            "location": self.location_input.text().strip(),
            "contact": self.contact_input.text().strip(),
            "image_path": self.image_path}
        self.accept() 