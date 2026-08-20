from enum import Enum
import time
from PyQt5.QtWidgets import (
    QDialog, QWidget, QLabel, QVBoxLayout, QHBoxLayout, 
    QPushButton, QLineEdit, QComboBox, QFormLayout, QMessageBox
)
from PyQt5.QtCore import Qt

# Import the service to get unassigned drivers
from services.driver_service import get_unassigned_drivers

# Define different equipment types for ambulances using Enum
class EquipmentType(Enum):
    STANDARD = "Standard"
    OXYGEN = "Oxygen"
    ICU = "ICU"
    CARDIAC = "Cardiac"
    TRAUMA = "Trauma"
    PEDIATRIC = "Pediatric"

# Dialog window for registering a new ambulance unit
class AddAmbulanceDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent_window = parent
        self.is_submitted = False
        self.ambulance_data = {}

        # Set window title, size, and styling
        self.setWindowTitle("Add New Ambulance Unit")
        self.setFixedSize(450, 420)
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
            QLineEdit, QComboBox {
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
        title_lbl = QLabel("Register New Ambulance Unit")
        title_lbl.setStyleSheet("font-size: 16px; font-weight: bold; color: #991b1b;")
        layout.addWidget(title_lbl)

        # Form layout for inputs
        form_layout = QFormLayout()
        form_layout.setSpacing(16)

        # 1. Plate Number Inputs (Letters and Numbers)
        plate_widget = QWidget()
        plate_layout = QHBoxLayout(plate_widget)
        plate_layout.setContentsMargins(0, 0, 0, 0)
        
        self.plate_letters = QLineEdit()
        self.plate_letters.setPlaceholderText("Letters (e.g. ABC)")
        self.plate_letters.setMaxLength(4)
        
        self.plate_numbers = QLineEdit()
        self.plate_numbers.setPlaceholderText("Numbers (e.g. 1234)")
        self.plate_numbers.setMaxLength(6)
        
        plate_layout.addWidget(self.plate_letters, 1)
        plate_layout.addWidget(self.plate_numbers, 2)
        form_layout.addRow("Plate Number:", plate_widget)

        # 2. Equipment Type Dropdown
        self.equipment_combo = QComboBox()
        for eq in EquipmentType:
            self.equipment_combo.addItem(eq.value, eq)
        form_layout.addRow("Ambulance Equipment:", self.equipment_combo)

        # 3. Assign Driver Dropdown
        self.driver_combo = QComboBox()
        self.load_available_drivers()
        form_layout.addRow("Assign Driver:", self.driver_combo)

        layout.addLayout(form_layout)
        layout.addStretch()

        # Action Buttons (Save and Cancel)
        btn_layout = QHBoxLayout()
        
        self.btn_save = QPushButton("Save Ambulance")
        self.btn_save.setObjectName("SaveBtn")
        self.btn_save.clicked.connect(self.save_ambulance)

        self.btn_cancel = QPushButton("Cancel")
        self.btn_cancel.setObjectName("CancelBtn")
        self.btn_cancel.clicked.connect(self.close)

        btn_layout.addStretch()
        btn_layout.addWidget(self.btn_cancel)
        btn_layout.addWidget(self.btn_save)

        layout.addLayout(btn_layout)

    # Function to fetch and load unassigned drivers into the combobox
    def load_available_drivers(self):
        self.driver_combo.clear() 
        self.driver_combo.addItem("-- Select Unassigned Driver --", None)
        try:
            drivers = get_unassigned_drivers()
            if drivers:
                for driver in drivers:
                    # Safe extraction of driver details whether it's a dictionary or object
                    if isinstance(driver, dict):
                        d_id = driver.get("driver_id") or driver.get("id", "")
                        d_name = (
                            driver.get("name") or 
                            driver.get("full_name") or 
                            driver.get("driver_name") or 
                            f"{driver.get('first_name', '')} {driver.get('last_name', '')}".strip() or 
                            "Unknown Driver"
                        )
                        d_phone = driver.get("phone") or driver.get("phone_number", "")
                    else:
                        d_id = getattr(driver, "driver_id", getattr(driver, "id", ""))
                        d_name = (
                            getattr(driver, "name", None) or 
                            getattr(driver, "full_name", None) or 
                            getattr(driver, "driver_name", None) or 
                            "Unknown Driver"
                        )
                        d_phone = getattr(driver, "phone", getattr(driver, "phone_number", ""))
                    
                    display_text = f"{d_name} ({d_phone})" if d_phone else d_name
                    self.driver_combo.addItem(display_text, d_id)
        except Exception as e:
            print(f"Error loading drivers: {e}")


    # Function to validate inputs and save the new ambulance data
    def save_ambulance(self):
        letters = self.plate_letters.text().strip().upper()
        numbers = self.plate_numbers.text().strip()
        equipment_enum = self.equipment_combo.currentData()
        driver_id = self.driver_combo.currentData()

        # Validate that plate number fields are not empty
        if not letters or not numbers:
            QMessageBox.warning(self, "Missing Fields", "Please fill in both letters and numbers.")
            return

        # Validate that a driver is selected
        if not driver_id:
            QMessageBox.warning(self, "Driver Required", "Please select an assigned driver.")
            return

        combined_plate = f"{letters}-{numbers}"
        eq_value = equipment_enum.value if type(equipment_enum) == EquipmentType else str(equipment_enum)
        
        # Prepare data dictionary to send back
        self.ambulance_data = {
            "location": "Main Branch",
            "status": "available",
            "plate_number": combined_plate,
            "equipment": eq_value,
            "driver_id": driver_id
        }

        self.is_submitted = True
        self.accept()