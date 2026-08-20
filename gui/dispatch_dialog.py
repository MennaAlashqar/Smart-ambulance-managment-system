import sys
import os

# Add root directory to system path to import services safely
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from PyQt5.QtWidgets import (
    QWidget, QLabel, QVBoxLayout, QFormLayout, 
    QLineEdit, QComboBox, QPushButton, QMessageBox, QFrame, QTextEdit
)
from PyQt5.QtCore import Qt

# Import backend services for patients, emergencies, and dispatch
from services.patient_service import PatientService
from services.emergency_service import create_emergency, get_all_emergencies
from services.dispatch_service import create_dispatch, find_best_ambulance
from services.ambulance_service import get_all_ambulances

# Window for handling new emergency dispatch registrations
class DispatchDialog(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent, Qt.Window) 
        
        self.setWindowTitle("Emergency Dispatch Registration")
        self.resize(600, 740)
        self.setAttribute(Qt.WA_DeleteOnClose, True)
        
        # Apply custom red theme styling to the UI components
        self.setStyleSheet("""
            QWidget { background-color: #fdf2f2; color: #1e293b; font-family: 'Segoe UI', Arial, sans-serif; }
            QLabel { color: #7f1d1d; font-size: 13px; font-weight: bold; }
            QLineEdit, QComboBox, QTextEdit { 
                background-color: #ffffff; color: #1e293b; border: 1px solid #fecaca; 
                border-radius: 6px; padding: 8px 12px; font-size: 13px; 
            }
            QPushButton#SubmitBtn { 
                background-color: #991b1b; color: white; font-size: 14px; 
                font-weight: bold; border-radius: 6px; padding: 12px; border: none; 
            }
            QPushButton#SubmitBtn:hover { background-color: #7f1d1d; }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(15)

        # Header banner frame
        banner_frame = QFrame()
        banner_frame.setStyleSheet("QFrame { background-color: #991b1b; border-radius: 8px; padding: 15px; }")
        banner_layout = QVBoxLayout(banner_frame)
        banner_layout.setSpacing(4)

        banner_title = QLabel("New Emergency Dispatch Registration")
        banner_title.setStyleSheet("color: #ffffff; font-size: 16px; font-weight: bold;")
        banner_desc = QLabel("Please enter exact case parameters to ensure rapid response.")
        banner_desc.setStyleSheet("color: #fee2e2; font-size: 11px;")

        banner_layout.addWidget(banner_title)
        banner_layout.addWidget(banner_desc)
        layout.addWidget(banner_frame)

        # Form layout for collecting patient and emergency details
        form_layout = QFormLayout()
        self.patient_input = QLineEdit()
        
        self.requirement_combo = QComboBox()
        self.requirement_combo.addItems([
            "Standard", "Oxygen", "ICU", "Cardiac", "Trauma", "Pediatric"
        ])
        
        self.priority_combo = QComboBox()
        self.priority_combo.addItems(["Critical", "High", "Medium", "Low"])
        
        self.distance_input = QLineEdit()
        self.age_input = QLineEdit()
        
        self.gender_combo = QComboBox()
        self.gender_combo.addItems(["Male", "Female"])
        
        self.phone_input = QLineEdit()
        self.phone_input.setText("+20 ")
        
        self.address_input = QLineEdit()
        self.desc_input = QTextEdit()
        self.desc_input.setFixedHeight(70)

        # Add fields to the form layout
        form_layout.addRow("Patient Name:", self.patient_input)
        form_layout.addRow("Medical Requirements:", self.requirement_combo)
        form_layout.addRow("Priority Level:", self.priority_combo)
        form_layout.addRow("Distance (KM):", self.distance_input)
        form_layout.addRow("Age:", self.age_input)
        form_layout.addRow("Gender:", self.gender_combo)
        form_layout.addRow("Phone Number:", self.phone_input)
        form_layout.addRow("Patient Address:", self.address_input)
        form_layout.addRow("Case Description:", self.desc_input)

        layout.addLayout(form_layout)

        # Submit button to trigger dispatch process
        self.btn_submit = QPushButton("Confirm & Dispatch Emergency Unit")
        self.btn_submit.setObjectName("SubmitBtn")
        self.btn_submit.clicked.connect(self.process_dispatch)
        layout.addWidget(self.btn_submit)

    # Function to validate data and process the emergency dispatch
    def process_dispatch(self):
        # 1. Collect text data from inputs
        patient_name = self.patient_input.text().strip()
        distance = self.distance_input.text().strip()
        age = self.age_input.text().strip()
        phone = self.phone_input.text().strip()
        address = self.address_input.text().strip()
        description = self.desc_input.toPlainText().strip()

        # 2. Check for empty fields
        if not all([patient_name, distance, age, phone, address, description]):
            QMessageBox.warning(self, "Validation Error", "All fields are mandatory!")
            return

        # Validate numeric fields
        try:
            distance_val = float(distance)
            age_val = int(age)
        except ValueError:
            QMessageBox.warning(self, "Invalid Input", "Numeric fields are incorrect!")
            return

        try:
            # 3. Check if ambulances exist and a matching one is available
            ambulances = get_all_ambulances()
            if not ambulances:
                QMessageBox.warning(self, "Dispatch Error", "No ambulances available in the system!")
                return

            temp_emergency = {
                "emergency_type": self.requirement_combo.currentText(),
                "priority": self.priority_combo.currentText(),
                "location": str(distance_val)
            }
            
            ambulance, status_type = find_best_ambulance(temp_emergency, ambulances)

            if status_type == "NO_AMBULANCE" or not ambulance:
                QMessageBox.critical(self, "Error", "Could not find a suitable ambulance for this requirement.")
                return

            # 4. Save patient details to the system
            success, msg = PatientService.add_patient({
                "name": patient_name, 
                "age": age_val, 
                "gender": self.gender_combo.currentText(),
                "phone": phone, 
                "address": address
            })
            if not success: 
                raise Exception(msg)
            
            patients = PatientService.get_all_patients()
            if not patients:
                raise Exception("Failed to retrieve patient record.")
            
            last_patient = patients[-1]
            patient_id = last_patient.get("patient_id") if type(last_patient) == dict else getattr(last_patient, "patient_id", None)

            # 5. Create the emergency record
            emergency_data = {
                "patient_id": patient_id,
                "emergency_type": self.requirement_combo.currentText(),
                "description": description,
                "priority": self.priority_combo.currentText(),
                "location": str(distance_val),
                "status": "Pending"
            }
            create_emergency(emergency_data)
            
            # 6. Retrieve the latest emergency and execute dispatch
            emergencies = get_all_emergencies()
            if not emergencies:
                raise Exception("Failed to retrieve emergency record.")
                
            latest_emergency = emergencies[-1]
            dispatch_result = create_dispatch(latest_emergency)
            
            msg_text = dispatch_result.get("message", "Dispatched successfully!") if type(dispatch_result) == dict else "Dispatched successfully!"
            QMessageBox.information(self, "Success", msg_text)
            self.close()

        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))