from models.ambulance import Ambulance
from utils.helpers import generate_id
from utils.file_handler import load_data , save_data
from utils.validators import(
validate_choice
)
FILE_PATH = "data/ambulances.json"
ambulances = []
#adding an ambulance
def add_ambulance(data):
    existing_data = load_data(FILE_PATH)
    existing_ids = [ambulance["ambulance_id"] for ambulance in existing_data]
    ambulance_id = generate_id("M", existing_ids)
    if not validate_choice(data["status"], ["available", "busy", "maintenance"]):
        raise ValueError("Invalid ambulance status")

    ambulance = Ambulance(
        ambulance_id ,
        data["ambulance_type"],
        data["location"],
        data["status"], 
        data["plate_number"],
        data["equipment"] ,
        data["driver_id"]
    )

    data_list = load_data(FILE_PATH)

    data_list.append({
        "ambulance_id": ambulance.ambulance_id,
        "ambulance_type": ambulance.ambulance_type,
        "location": ambulance.location,
        "status": ambulance.status,
        "plate_number": ambulance.plate_number,
        "equipment": ambulance.equipment,
        "driver_id": ambulance.driver_id
    })

    save_data(FILE_PATH, data_list)
    return ambulance

#listing all ambulances
def get_all_ambulances():
    return load_data(FILE_PATH)


#search an ambulance
def search_ambulances(keyword) :
    data = load_data(FILE_PATH)
    results = []
    for ambulance in data :
        if keyword.lower() in str(ambulance).lower():
            results.append(ambulance)
    return results

#updating ambulance
def update_ambulance(ambulance_id, updates):
    data = load_data(FILE_PATH)
    for ambulance in data:
        if ambulance["ambulance_id"] == ambulance_id :
            ambulance.update(updates)
            save_data(FILE_PATH,data)
            return ambulance
    return None


#updating ambulance status
def update_ambulance_status(ambulance_id , status):
    data = load_data(FILE_PATH)
    if not validate_choice(status,["available","busy","maintenance"]):
        raise ValueError("Invalid ambulance status")

    for ambulance in data :
        if ambulance ["ambulance_id"] == ambulance_id :
            ambulance["status"] = status
            save_data(FILE_PATH, data)
            return ambulance
    return None

#getting ambulance by id
def get_ambulance_by_id(ambulance_id):
    data = load_data(FILE_PATH)

    for ambulance in data:
        if ambulance ["ambulance_id"] == ambulance_id:
            return ambulance
    return None

#deleting ambulance
def delete_ambulance(ambulance_id):
    data = load_data(FILE_PATH)

    for ambulance in data:
        if ambulance["ambulance_id"] == ambulance_id:
            data.remove(ambulance)
            save_data(FILE_PATH, data)
            return ambulance

    return None


#Retrieve only available ambulances
def get_available_ambulances():
    data = load_data(FILE_PATH)

    available_ambulances = []
    for ambulance in data :
        if ambulance["status"] == "available":
            available_ambulances.append(ambulance)
    return available_ambulances





