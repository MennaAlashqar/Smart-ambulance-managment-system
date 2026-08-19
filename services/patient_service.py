from models.patient import Patient
from utils.file_handler import load_data, save_data
from utils.helpers import generate_id

DATA_FILE = "data/patients.json"

class PatientService:
    @staticmethod
    def get_all_patients():
        data = load_data(DATA_FILE)
        return [Patient.from_dict(item) for item in data]

    @staticmethod
    def get_patient_by_id(patient_id):
        patients = PatientService.get_all_patients()
        for patient in patients:
            if str(patient.patient_id) == str(patient_id):
                return patient
        return None

    @staticmethod
    def add_patient(data):
        patients_data = load_data(DATA_FILE)
        
        existing_ids = [item.get("patient_id") for item in patients_data]
        
        patient_id = data.get("patient_id")
        if not patient_id:
            patient_id = generate_id("P", existing_ids)
            
        if patient_id in existing_ids:
            return False, "Patient ID already exists."

        new_patient = Patient(
            patient_id=patient_id,
            name=data.get("name"),
            age=data.get("age"),
            gender=data.get("gender"),
            phone=data.get("phone"),
            address=data.get("address")
        )
        
        patients_data.append(new_patient.to_dict())
        save_data(DATA_FILE, patients_data)
        return True, "Patient added successfully."

    @staticmethod
    def update_patient(patient_id, update_data):
        patients = load_data(DATA_FILE)
        updated = False
        
        for p in patients:
            if str(p.get("patient_id")) == str(patient_id):
                p["name"] = update_data.get("name", p["name"])
                p["age"] = update_data.get("age", p["age"])
                p["gender"] = update_data.get("gender", p["gender"])
                p["phone"] = update_data.get("phone", p["phone"])
                p["address"] = update_data.get("address", p["address"])
                updated = True
                break
                
        if updated:
            save_data(DATA_FILE, patients)
            return True, "Patient updated successfully."
        return False, "Patient not found."

    @staticmethod
    def delete_patient(patient_id):
        patients = load_data(DATA_FILE)
        initial_count = len(patients)
        patients = [p for p in patients if str(p.get("patient_id")) != str(patient_id)]
        
        if len(patients) < initial_count:
            save_data(DATA_FILE, patients)
            return True, "Patient deleted successfully."
        return False, "Patient not found."

    @staticmethod
    def search_patients(keyword):
        patients = PatientService.get_all_patients()
        keyword = str(keyword).lower()
        return [
            p for p in patients 
            if keyword in p.name.lower() or keyword in str(p.phone)
        ]