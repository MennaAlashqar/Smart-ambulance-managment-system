from PyQt5.QtWidgets import (
    QDialog, QLabel, QVBoxLayout, QHBoxLayout, 
    QPushButton, QLineEdit, QFormLayout, QMessageBox
)
from PyQt5.QtCore import Qt

# Dialog window for registering a new driver
class AddDriverDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent_window = parent
        self.is_submitted = False
        self.driver_data = {}

        # Set window title, size, and styling
        self.setWindowTitle("Add New Driver")
        self.setFixedSize(420, 360)
        self.setStyleSheet("""
            QDialog {
                background-color: #fdf2f2;
                font-family: 'Segoe UI', Arial, sans-serif;
            }
            QLabel {
                color: #7f1d1d;
                font-size: 13px;
                font-weight: bold;
            }
            QLineEdit {
                background-color: #ffffff;
                color: #1e293b;
                border: 1px solid #fecaca;
                border-radius: 6px;
                padding: 8px 12px;
                font-size: 13px;
            }
            QPushButton {
                font-size: 13px;
                font-weight: bold;
                border-radius: 6px;
                padding: 10px 20px;
            }
            QPushButton#SaveBtn {
                background-color: #991b1b;
                color: white;
                border: none;
            }
            QPushButton#CancelBtn {
                background-color: #fee2e2;
                color: #7f1d1d;
                border: none;
            }
        """)

        # Main layout of the dialog
        layout = QVBoxLayout(self)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(20)

        # Title label
        title_lbl = QLabel("Register New Driver")
        title_lbl.setStyleSheet("font-size: 16px; font-weight: bold; color: #991b1b;")
        layout.addWidget(title_lbl)

        # Form layout for inputs
        form_layout = QFormLayout()
        form_layout.setSpacing(16)

        # 1. Driver Full Name Input
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("e.g. Ahmed Mahmoud")
        form_layout.addRow("Full Name:", self.name_input)

        # 2. Phone Number Input (Starts with '01' by default)
        self.phone_input = QLineEdit()
        self.phone_input.setText("01")
        self.phone_input.setPlaceholderText("01011223344")
        form_layout.addRow("Phone Number:", self.phone_input)

        # 3. License Number Input
        self.license_input = QLineEdit()
        self.license_input.setPlaceholderText("e.g. LIC-98765")
        form_layout.addRow("License Number:", self.license_input)

        layout.addLayout(form_layout)
        layout.addStretch()

        # Action Buttons (Save and Cancel)
        btn_layout = QHBoxLayout()
        
        self.btn_save = QPushButton("Save Driver")
        self.btn_save.setObjectName("SaveBtn")
        self.btn_save.clicked.connect(self.save_driver)

        self.btn_cancel = QPushButton("Cancel")
        self.btn_cancel.setObjectName("CancelBtn")
        self.btn_cancel.clicked.connect(self.close)

        btn_layout.addStretch()
        btn_layout.addWidget(self.btn_cancel)
        btn_layout.addWidget(self.btn_save)

        layout.addLayout(btn_layout)

    # Function to validate inputs and save the driver data
    def save_driver(self):
        name = self.name_input.text().strip()
        phone = self.phone_input.text().strip().replace(" ", "")
        license_num = self.license_input.text().strip()

        # Check if any field is empty
        if not name or not phone or not license_num:
            QMessageBox.warning(self, "Missing Fields", "Please fill in all driver details.")
            return

        # Validate that phone number is exactly 11 digits and numeric
        if len(phone) != 11 or not phone.isdigit():
            QMessageBox.warning(self, "Invalid Phone", "Phone number must be exactly 11 digits.")
            return

        # Prepare dictionary containing driver data
        self.driver_data = {
            "driver_name": name,
            "driver_phone": phone,
            "license_number": license_num,
            "status": "available"
        }

        self.is_submitted = True
        self.accept()