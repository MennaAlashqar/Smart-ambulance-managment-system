# 🚑 Smart Emergency Ambulance Management System (Enterprise PyQt5 Edition)

> A robust, full-stack desktop Emergency Fleet & Triage Control System engineered with Python, PyQt5, and structured JSON persistence. Designed to automate emergency medical dispatching, real-time vehicle tracking, driver allocation, and patient record management.

---

## 🌟 Key Features & Highlights

- **Live Triage Dashboard:** Centralized command unit for tracking active emergency missions with instant priority classification.
- **Ambulance Fleet Control:** Real-time monitoring of vehicle operational statuses, plate numbers, types, and base locations.
- **Drivers & Patients Directory:** Complete lifecycle management for medical personnel, contact numbers, licenses, and patient history.
- **Interactive PyQt5 Desktop GUI:** Built with a custom enterprise design system, responsive grid tables, live status animations, and safe error-handling dialogs.
- **Robust Backend Core:** Implements specialized file handlers, helper utilities, and core algorithmic dispatch logic.
- **End-to-End Integration:** Seamless communication between UI views and backend persistence layers.

---

## 🛠️ Tech Stack

- **Language:** Python 
- **GUI Framework:** PyQt5 (Widgets, Layouts, QTimer, Custom Stylesheets)
- **Architecture:** Object-Oriented Programming (OOP), Modular Services & Handlers
- **Data Persistence:** JSON-based local storage

---

## 📂 Project Architecture

```text
├── gui/                  # PyQt5 graphical user interfaces, main window & dialogs
├── services/             # Core business logic (Dispatch, Mission, Patient, Ambulance, Driver services)
├── models/               # Data structures and entities
├── utils/                # Shared utilities, file handlers, and helper modules
├── data/                 # JSON structured data storage files
├── tests/                # System integrity and end-to-end testing modules
├── main.py               # Application entry point
└── requirements.txt      # Project dependencies
