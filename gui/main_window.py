import sys
import os
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QLabel, QVBoxLayout, QHBoxLayout, 
    QPushButton, QTableWidget, QTableWidgetItem, QHeaderView, 
    QGroupBox, QMessageBox, QStackedWidget, QFrame, QAbstractItemView,
    QDialog
)
from PyQt5.QtCore import Qt, QTimer

# Import other custom GUI dialog windows
from gui.dispatch_dialog import DispatchDialog
from gui.add_ambulance_dialog import AddAmbulanceDialog
from gui.add_driver_dialog import AddDriverDialog

# Import backend services for managing data
from services.patient_service import PatientService
from services.emergency_service import get_all_emergencies
from services.ambulance_service import get_all_ambulances
from services.driver_service import get_all_drivers, add_driver
from services.mission_service import MissionService

# Main window of the Smart Ambulance Management System
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        
        self.setWindowTitle("Smart Ambulance Management System - Enterprise Edition")
        self.setGeometry(30, 30, 1400, 800)
        
        # Apply unified red theme stylesheet to the main window and components
        self.setStyleSheet("""
            QMainWindow {
                background-color: #fdf2f2;
                font-family: 'Segoe UI', Arial, sans-serif;
            }
            QGroupBox#SidebarBox {
                background-color: #ffffff;
                border: 1px solid #fecaca;
                border-radius: 12px;
                padding: 15px;
            }
            QPushButton.SidebarBtn {
                background-color: transparent;
                color: #7f1d1d;
                font-size: 13px;
                font-weight: 600;
                text-align: left;
                padding: 14px 18px;
                border: none;
                border-radius: 8px;
                margin-bottom: 4px;
            }
            QPushButton.SidebarBtn:hover {
                background-color: #fee2e2;
                color: #991b1b;
            }
            QPushButton.SidebarBtn:checked {
                background-color: #991b1b;
                color: white;
                font-weight: bold;
            }
            QFrame.CardFrame {
                background-color: #ffffff;
                border: 1px solid #fecaca;
                border-radius: 12px;
                padding: 20px;
            }
            QTableWidget {
                background-color: #ffffff;
                color: #1e293b;
                border: 1px solid #fecaca;
                border-radius: 8px;
                gridline-color: #fef2f2;
                selection-background-color: #fee2e2;
                selection-color: #7f1d1d;
                outline: none;
            }
            QHeaderView::section {
                background-color: #991b1b;
                color: white;
                font-weight: bold;
            }
            QTableWidget::item {
                padding: 10px;
                border-bottom: 1px solid #fef2f2;
            }
            QPushButton.EmergencyBtn {
                background-color: #991b1b;
                color: white;
                font-size: 13px;
                font-weight: bold;
                padding: 12px 22px;
                border-radius: 8px;
                border: 2px solid #7f1d1d;
            }
            QPushButton.EmergencyBtn:hover {
                background-color: #7f1d1d;
            }
            QPushButton.ActionBtn {
                background-color: #991b1b;
                color: white;
                font-size: 13px;
                font-weight: bold;
                padding: 10px 18px;
                border-radius: 6px;
            }
            QPushButton.ActionBtn:hover {
                background-color: #7f1d1d;
            }
        """)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(20)

        # Sidebar navigation panel
        sidebar_box = QGroupBox()
        sidebar_box.setObjectName("SidebarBox")
        sidebar_box.setFixedWidth(270)
        
        sidebar_layout = QVBoxLayout(sidebar_box)
        sidebar_layout.setContentsMargins(10, 15, 10, 10)
        sidebar_layout.setSpacing(8)

        ambulance_icon_lbl = QLabel("🚑")
        ambulance_icon_lbl.setStyleSheet("font-size: 48px; background: transparent; border: none; margin-bottom: 4px;")
        ambulance_icon_lbl.setAlignment(Qt.AlignLeft)
        sidebar_layout.addWidget(ambulance_icon_lbl)

        brand_container = QVBoxLayout()
        brand_container.setSpacing(2)
        brand_label = QLabel("MED-DISPATCH")
        brand_label.setStyleSheet("color: #991b1b; font-size: 18px; font-weight: bold; letter-spacing: 1.5px;")
        sub_brand = QLabel("Emergency Fleet & Triage Control")
        sub_brand.setStyleSheet("color: #7f1d1d; font-size: 11px; font-weight: bold; margin-bottom: 15px;")
        brand_container.addWidget(brand_label)
        brand_container.addWidget(sub_brand)
        sidebar_layout.addLayout(brand_container)

        # Create navigation buttons for different views
        self.nav_buttons = []
        self.btn_active_missions = self.create_nav_button("Active Missions", 0)
        self.btn_ambulances = self.create_nav_button("Ambulance Fleet", 1)
        self.btn_drivers = self.create_nav_button("Drivers Directory", 2)
        self.btn_patients = self.create_nav_button("Patients Records", 3)
        self.btn_all_emerg = self.create_nav_button("Emergency Logs", 4)

        sidebar_layout.addWidget(self.btn_active_missions)
        sidebar_layout.addWidget(self.btn_ambulances)
        sidebar_layout.addWidget(self.btn_drivers)
        sidebar_layout.addWidget(self.btn_patients)
        sidebar_layout.addWidget(self.btn_all_emerg)

        self.btn_active_missions.setChecked(True)
        sidebar_layout.addStretch()
        
        # System status indicator card with pulse animation
        emergency_anim_card = QFrame()
        emergency_anim_card.setStyleSheet("background-color: #fff1f2; border: 1px solid #fecaca; border-radius: 8px; padding: 10px;")
        anim_layout = QVBoxLayout(emergency_anim_card)
        anim_layout.setContentsMargins(5, 5, 5, 5)
        anim_layout.setSpacing(6)

        top_row = QHBoxLayout()
        top_row.setSpacing(8)
        
        self.pulse_dot = QLabel()
        self.pulse_dot.setFixedSize(12, 12)
        self.pulse_dot.setStyleSheet("background-color: #dc2626; border-radius: 6px;")
        
        sys_status_lbl = QLabel("Emergency Triage: Active")
        sys_status_lbl.setStyleSheet("color: #991b1b; font-size: 11px; font-weight: bold; border: none;")
        
        top_row.addWidget(self.pulse_dot)
        top_row.addWidget(sys_status_lbl)
        anim_layout.addLayout(top_row)

        self.anim_text_lbl = QLabel("Processing Critical Cases...")
        self.anim_text_lbl.setStyleSheet("color: #7f1d1d; font-size: 10px; font-weight: bold; border: none;")
        anim_layout.addWidget(self.anim_text_lbl)

        sidebar_layout.addWidget(emergency_anim_card)

        # Timer to animate the status indicator
        self.anim_state = 0
        self.pulse_timer = QTimer(self)
        self.pulse_timer.timeout.connect(self.update_emergency_animation)
        self.pulse_timer.start(800)

        main_layout.addWidget(sidebar_box)

        # Stacked widget to hold multiple workspace views
        self.stacked_widget = QStackedWidget()
        self.stacked_widget.addWidget(self.create_active_missions_view())
        self.stacked_widget.addWidget(self.create_ambulances_view())
        self.stacked_widget.addWidget(self.create_drivers_view())
        self.stacked_widget.addWidget(self.create_patients_view())
        self.stacked_widget.addWidget(self.create_emergency_logs_view())

        main_layout.addWidget(self.stacked_widget)

        # Load real data upon startup
        self.refresh_all_data()

    # Function to animate the status badge
    def update_emergency_animation(self):
        if self.anim_state == 0:
            self.pulse_dot.setStyleSheet("background-color: #ef4444; border-radius: 6px; border: 2px solid #b91c1c;")
            self.anim_text_lbl.setText("🚨 Dispatched Units En Route...")
            self.anim_state = 1
        elif self.anim_state == 1:
            self.pulse_dot.setStyleSheet("background-color: #991b1b; border-radius: 6px;")
            self.anim_text_lbl.setText("⚡ Triage: Treating Patients...")
            self.anim_state = 2
        else:
            self.pulse_dot.setStyleSheet("background-color: #dc2626; border-radius: 6px; border: none;")
            self.anim_text_lbl.setText("🏥 ICU Support Connected...")
            self.anim_state = 0

    # Helper function to create navigation buttons
    def create_nav_button(self, text, index):
        btn = QPushButton(text)
        btn.setProperty("class", "SidebarBtn")
        btn.setCheckable(True)
        btn.setCursor(Qt.PointingHandCursor)
        btn.clicked.connect(lambda checked, idx=index, b=btn: self.handle_nav_click(idx, b))
        self.nav_buttons.append(btn)
        return btn

    # Handle switching between views
    def handle_nav_click(self, index, clicked_button):
        for btn in self.nav_buttons:
            btn.setChecked(False)
        clicked_button.setChecked(True)
        self.stacked_widget.setCurrentIndex(index)
        self.refresh_all_data()

    # Make table read-only and handle cell double clicks
    def set_table_read_only(self, table):
        table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        table.itemDoubleClicked.connect(self.show_full_cell_content)

    # Show full content of a table cell in a message box when double-clicked
    def show_full_cell_content(self, item):
        if item and item.text():
            header_text = item.tableWidget().horizontalHeaderItem(item.column()).text()
            msg_box = QMessageBox(self)
            msg_box.setWindowTitle(f"Full Details - {header_text}")
            msg_box.setText(item.text())
            msg_box.setIcon(QMessageBox.Information)
            msg_box.setStandardButtons(QMessageBox.Ok)
            msg_box.exec_()

    # --- 1. Active Missions View ---
    def create_active_missions_view(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(20)

        header_card = QFrame()
        header_card.setProperty("class", "CardFrame")
        h_layout = QHBoxLayout(header_card)
        
        title_container = QVBoxLayout()
        title_lbl = QLabel("Live Emergency Operations & Dispatch")
        title_lbl.setStyleSheet("font-size: 18px; font-weight: bold; color: #7f1d1d; border: none;")
        desc_lbl = QLabel("Central command unit for real-time ambulance tracking and priority dispatch")
        desc_lbl.setStyleSheet("font-size: 12px; font-weight: bold; color: #991b1b; border: none;")
        title_container.addWidget(title_lbl)
        title_container.addWidget(desc_lbl)
        
        self.btn_open_dialog = QPushButton("Add New Emergency Case")
        self.btn_open_dialog.setProperty("class", "EmergencyBtn")
        self.btn_open_dialog.setCursor(Qt.PointingHandCursor)
        self.btn_open_dialog.clicked.connect(self.open_dispatch_dialog)
        
        h_layout.addLayout(title_container)
        h_layout.addStretch()
        h_layout.addWidget(self.btn_open_dialog)
        layout.addWidget(header_card)

        table_card = QFrame()
        table_card.setProperty("class", "CardFrame")
        t_layout = QVBoxLayout(table_card)
        
        t_label = QLabel("Currently Active Missions (In Progress) — (Double-click any cell to view full text)")
        t_label.setStyleSheet("font-size: 12px; font-weight: bold; color: #7f1d1d; border: none; margin-bottom: 5px;")
        t_layout.addWidget(t_label)

        self.mission_table = QTableWidget()
        self.mission_table.setColumnCount(7)
        self.mission_table.setHorizontalHeaderLabels([
            "Patient Name", "Required Service", "Priority Level", "Distance", "Assigned Vehicle", "Dispatch Time", "Action"
        ])
        self.set_table_read_only(self.mission_table)
        t_layout.addWidget(self.mission_table)
        
        table_card.setLayout(t_layout)
        layout.addWidget(table_card)
        return widget

    # --- 2. Ambulances View ---
    def create_ambulances_view(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(20)

        header_card = QFrame()
        header_card.setProperty("class", "CardFrame")
        h_layout = QHBoxLayout(header_card)
        
        title_container = QVBoxLayout()
        title_lbl = QLabel("Ambulance Fleet Management")
        title_lbl.setStyleSheet("font-size: 18px; font-weight: bold; color: #7f1d1d; border: none;")
        desc_lbl = QLabel("Manage hospital vehicles, tracking statuses and on-board medical equipment")
        desc_lbl.setStyleSheet("font-size: 12px; font-weight: bold; color: #991b1b; border: none;")
        title_container.addWidget(title_lbl)
        title_container.addWidget(desc_lbl)

        self.btn_add_ambulance = QPushButton("Add New Ambulance")
        self.btn_add_ambulance.setProperty("class", "ActionBtn")
        self.btn_add_ambulance.setCursor(Qt.PointingHandCursor)
        self.btn_add_ambulance.clicked.connect(self.open_add_ambulance_dialog)

        h_layout.addLayout(title_container)
        h_layout.addStretch()
        h_layout.addWidget(self.btn_add_ambulance)
        layout.addWidget(header_card)

        table_card = QFrame()
        table_card.setProperty("class", "CardFrame")
        t_layout = QVBoxLayout(table_card)

        self.ambulance_table = QTableWidget()
        self.ambulance_table.setColumnCount(4)
        self.ambulance_table.setHorizontalHeaderLabels(["Plate Number", "Ambulance Type", "Duty Status", "Current Location"])
        self.set_table_read_only(self.ambulance_table)

        t_layout.addWidget(self.ambulance_table)
        table_card.setLayout(t_layout)
        layout.addWidget(table_card)
        return widget

    # --- 3. Drivers View ---
    def create_drivers_view(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(20)

        header_card = QFrame()
        header_card.setProperty("class", "CardFrame")
        h_layout = QHBoxLayout(header_card)
        
        title_container = QVBoxLayout()
        title_lbl = QLabel("Drivers Directory")
        title_lbl.setStyleSheet("font-size: 18px; font-weight: bold; color: #7f1d1d; border: none;")
        desc_lbl = QLabel("Manage ambulance drivers, contact information and license statuses")
        desc_lbl.setStyleSheet("font-size: 12px; font-weight: bold; color: #991b1b; border: none;")
        title_container.addWidget(title_lbl)
        title_container.addWidget(desc_lbl)

        self.btn_add_driver = QPushButton("Add New Driver")
        self.btn_add_driver.setProperty("class", "ActionBtn")
        self.btn_add_driver.setCursor(Qt.PointingHandCursor)
        self.btn_add_driver.clicked.connect(self.open_add_driver_dialog)

        h_layout.addLayout(title_container)
        h_layout.addStretch()
        h_layout.addWidget(self.btn_add_driver)
        layout.addWidget(header_card)

        table_card = QFrame()
        table_card.setProperty("class", "CardFrame")
        t_layout = QVBoxLayout(table_card)

        self.driver_table = QTableWidget()
        self.driver_table.setColumnCount(4)
        self.driver_table.setHorizontalHeaderLabels(["Full Name", "Phone Number", "License Number", "Availability Status"])
        self.set_table_read_only(self.driver_table)

        t_layout.addWidget(self.driver_table)
        table_card.setLayout(t_layout)
        layout.addWidget(table_card)
        return widget

    # --- 4. Patients View ---
    def create_patients_view(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(20)

        header_card = QFrame()
        header_card.setProperty("class", "CardFrame")
        h_layout = QHBoxLayout(header_card)
        title_lbl = QLabel("Patients Database (Double-click any cell for full text)")
        title_lbl.setStyleSheet("font-size: 16px; font-weight: bold; color: #7f1d1d; border: none;")
        h_layout.addWidget(title_lbl)
        layout.addWidget(header_card)

        table_card = QFrame()
        table_card.setProperty("class", "CardFrame")
        t_layout = QVBoxLayout(table_card)

        self.patient_table = QTableWidget()
        self.patient_table.setColumnCount(5)
        self.patient_table.setHorizontalHeaderLabels(["Full Name", "Age", "Gender", "Contact Phone", "Patient Address"])
        self.set_table_read_only(self.patient_table)

        t_layout.addWidget(self.patient_table)
        table_card.setLayout(t_layout)
        layout.addWidget(table_card)
        return widget

    # --- 5. Emergency Logs View ---
    def create_emergency_logs_view(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(20)

        header_card = QFrame()
        header_card.setProperty("class", "CardFrame")
        h_layout = QHBoxLayout(header_card)
        title_lbl = QLabel("Complete Emergency Logs (Double-click any cell for full text)")
        title_lbl.setStyleSheet("font-size: 16px; font-weight: bold; color: #7f1d1d; border: none;")
        h_layout.addWidget(title_lbl)
        layout.addWidget(header_card)

        table_card = QFrame()
        table_card.setProperty("class", "CardFrame")
        t_layout = QVBoxLayout(table_card)

        self.emergency_table = QTableWidget()
        self.emergency_table.setColumnCount(6)
        self.emergency_table.setHorizontalHeaderLabels(["Emergency Type", "Case Description", "Priority Level", "Location", "Status", "Created Time"])
        self.set_table_read_only(self.emergency_table)

        t_layout.addWidget(self.emergency_table)
        table_card.setLayout(t_layout)
        layout.addWidget(table_card)
        return widget

    # Helper function to safely extract values from dictionaries or objects
    def get_val(self, obj, key, default=""):
        if isinstance(obj, dict):
            return obj.get(key, default)
        return getattr(obj, key, default)

    # Refresh data across all tables from backend services
    def refresh_all_data(self):
        self.load_real_patients()
        self.load_real_ambulances()
        self.load_real_drivers()
        self.load_real_emergencies()
        self.load_real_missions()

    def load_real_patients(self):
        patients = PatientService.get_all_patients()
        self.patient_table.setRowCount(len(patients))
        for r, p in enumerate(patients):
            name = self.get_val(p, "name")
            age = str(self.get_val(p, "age"))
            gender = self.get_val(p, "gender")
            phone = self.get_val(p, "phone")
            address = self.get_val(p, "address")

            row_vals = [name, age, gender, phone, address]
            for c, val in enumerate(row_vals):
                item = QTableWidgetItem(str(val))
                item.setFlags(item.flags() & ~Qt.ItemIsEditable)
                self.patient_table.setItem(r, c, item)

    def load_real_ambulances(self):
        ambulances = get_all_ambulances()
        self.ambulance_table.setRowCount(len(ambulances))
        for r, a in enumerate(ambulances):
            plate = self.get_val(a, "plate_number")
            amb_type = self.get_val(a, "type", self.get_val(a, "equipment", ""))
            status = self.get_val(a, "status")
            location = self.get_val(a, "location", "Base Station")

            row_vals = [plate, amb_type, status, location]
            for c, val in enumerate(row_vals):
                item = QTableWidgetItem(str(val))
                item.setFlags(item.flags() & ~Qt.ItemIsEditable)
                self.ambulance_table.setItem(r, c, item)

    def load_real_drivers(self):
        drivers = get_all_drivers()
        self.driver_table.setRowCount(len(drivers))
        for r, d in enumerate(drivers):
            name = self.get_val(d, "driver_name")
            phone = self.get_val(d, "driver_phone", "N/A")
            lic = self.get_val(d, "license_number", "N/A")
            status = self.get_val(d, "status")

            row_vals = [name, phone, lic, status]
            for c, val in enumerate(row_vals):
                item = QTableWidgetItem(str(val))
                item.setFlags(item.flags() & ~Qt.ItemIsEditable)
                self.driver_table.setItem(r, c, item)

    def load_real_emergencies(self):
        emergencies = get_all_emergencies()
        self.emergency_table.setRowCount(len(emergencies))
        for r, e in enumerate(emergencies):
            e_type = self.get_val(e, "emergency_type")
            desc = self.get_val(e, "description")
            priority = self.get_val(e, "priority")
            loc = self.get_val(e, "location")
            status = self.get_val(e, "status")
            created_at = self.get_val(e, "created_at")

            row_vals = [e_type, desc, priority, loc, status, created_at]
            for c, val in enumerate(row_vals):
                item = QTableWidgetItem(str(val))
                item.setFlags(item.flags() & ~Qt.ItemIsEditable)
                self.emergency_table.setItem(r, c, item)

    def load_real_missions(self):
        missions = MissionService.get_active_missions()
        patients = PatientService.get_all_patients()
        ambulances = get_all_ambulances()
        emergencies = get_all_emergencies()
        
        patient_map = {}
        for p in patients:
            p_id = self.get_val(p, "patient_id")
            p_name = self.get_val(p, "name")
            patient_map[p_id] = p_name

        ambulance_map = {}
        for a in ambulances:
            a_id = self.get_val(a, "ambulance_id")
            a_plate = self.get_val(a, "plate_number")
            ambulance_map[a_id] = a_plate

        emergency_map = {}
        for e in emergencies:
            e_id = self.get_val(e, "emergency_id")
            emergency_map[e_id] = e

        self.mission_table.setRowCount(len(missions))
        for r, m in enumerate(missions):
            mission_id = self.get_val(m, "mission_id")
            
            p_id = self.get_val(m, "patient_id")
            patient_name = patient_map.get(p_id, self.get_val(m, "patient_name", f"Patient #{p_id}"))
            
            emerg_id = self.get_val(m, "emergency_id")
            emerg_obj = emergency_map.get(emerg_id, {})
            
            req_service = self.get_val(emerg_obj, "emergency_type", "Standard")
            priority = self.get_val(emerg_obj, "priority", "High")
            dist = self.get_val(emerg_obj, "location", "N/A")
            
            if dist != "N/A" and not str(dist).endswith("km"):
                dist = f"{dist} km"

            ambulance_id = self.get_val(m, "ambulance_id")
            vehicle_plate = ambulance_map.get(ambulance_id, ambulance_id)

            disp_time = self.get_val(m, "start_time", self.get_val(m, "status", "Active"))

            row_vals = [patient_name, req_service, priority, dist, vehicle_plate, disp_time]
            
            for c, val in enumerate(row_vals):
                item = QTableWidgetItem(str(val))
                item.setFlags(item.flags() & ~Qt.ItemIsEditable)
                self.mission_table.setItem(r, c, item)

            # Add finish mission button in the last column
            btn_finish = QPushButton("Finish")
            btn_finish.setStyleSheet("""
                background-color: #dc2626; 
                color: white; 
                font-weight: bold; 
                border-radius: 4px; 
                padding: 4px 10px;
            """)
            btn_finish.setCursor(Qt.PointingHandCursor)
            btn_finish.clicked.connect(lambda checked, mid=mission_id: self.finish_mission_action(mid))
            
            self.mission_table.setCellWidget(r, 6, btn_finish)

    # Action to complete an active mission
    def finish_mission_action(self, mission_id):
        success, message = MissionService.complete_mission(mission_id)
        if success:
            QMessageBox.information(self, "Success", message)
            self.refresh_all_data()
        else:
            QMessageBox.warning(self, "Error", message)

    # Open dialog windows and refresh data upon closure
    def open_dispatch_dialog(self):
        self.dispatch_window = DispatchDialog(self)
        self.dispatch_window.destroyed.connect(self.refresh_all_data)
        self.dispatch_window.show()

    def open_add_ambulance_dialog(self):
        self.ambulance_dialog = AddAmbulanceDialog(self)
        result = self.ambulance_dialog.exec_()
        
        if result == QDialog.Accepted and self.ambulance_dialog.is_submitted:
            if self.ambulance_dialog.ambulance_data:
                try:
                    from services.ambulance_service import add_ambulance
                    add_ambulance(self.ambulance_dialog.ambulance_data)
                    self.refresh_all_data()
                    QMessageBox.information(self, "Success", "Ambulance added successfully!")
                except Exception as e:
                    QMessageBox.critical(self, "Error", f"Failed to save ambulance:\n{str(e)}")

    def open_add_driver_dialog(self):
        self.driver_dialog = AddDriverDialog(self)
        result = self.driver_dialog.exec_()
        
        if result == QDialog.Accepted and self.driver_dialog.is_submitted:
            if self.driver_dialog.driver_data:
                try:
                    from services.driver_service import add_driver
                    add_driver(self.driver_dialog.driver_data)
                    self.refresh_all_data()
                    QMessageBox.information(self, "Success", "Driver added successfully!")
                except Exception as e:
                    QMessageBox.critical(self, "Error", f"Failed to save driver:\n{str(e)}")