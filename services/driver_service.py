from models.driver import Driver
from utils.file_handler import load_data, save_data
from utils.helpers import generate_id
from utils.validators import(
    validate_positive_number,
    validate_choice,
    validate_phone
)
FILE_PATH = "data/drivers.json"
drivers = []

def add_driver(data):
    existing_data = load_data(FILE_PATH)
    existing_ids = [driver["driver_id"] for driver in existing_data]
    driver_id = generate_id("D", existing_ids)
    if not validate_phone(data["driver_phone"]):
        raise ValueError("invalid phone number")
    if not validate_choice(data["status"],["available","busy","off duty"]):
        raise ValueError("Invalid driver status")

    driver = Driver(
        driver_id ,
        data["driver_name"],
        data["driver_phone"],
        data["license_number"],
        data["status"]
    )

    data_list = load_data(FILE_PATH)

    data_list.append({
        "driver_id": driver.driver_id,
        "driver_name": driver.driver_name,
        "driver_phone": driver.driver_phone,
        "license_number": driver.license_number,
        "status": driver.status
    })

    save_data(FILE_PATH, data_list)
    return driver


def get_all_drivers():
    return load_data(FILE_PATH)

def search_drivers(keyword):
    data = load_data(FILE_PATH)
    results = []
    for driver in data :
        if keyword.lower() in str(driver).lower():
            results.append(driver)
    return results

def get_driver_by_id(driver_id):
    data = load_data(FILE_PATH)

    for driver in data:
        if driver["driver_id"] == driver_id:
            return driver
    return None

def update_driver(driver_id,updates):
    data = load_data(FILE_PATH)

    for driver in data:
        if driver["driver_id"] == driver_id:
            driver.update(updates)
            save_data(FILE_PATH, data)
            return driver
    return None

def delete_driver(driver_id):
    data = load_data(FILE_PATH)

    for driver in data:
        if driver["driver_id"] == driver_id :
            data.remove(driver)
            save_data(FILE_PATH, data)
            return driver
    return None

def update_driver_status(driver_id, status):
    data = load_data(FILE_PATH)

    if not validate_choice(status, ["available","busy","off duty"]):
        raise ValueError("Invalid driver status")
    for driver in data :
        if driver["driver_id"] == driver_id:
            driver["status"] = status
            save_data(FILE_PATH, data)
            return driver
    return None

def get_available_drivers():
    data = load_data(FILE_PATH)

    available_drivers = []
    for driver in data:
        if driver["status"] == "available":
            available_drivers.append(driver)
    return available_drivers

def get_unassigned_drivers():
    drivers = load_data(FILE_PATH)
    
    from services.ambulance_service import get_all_ambulances
    ambulances = get_all_ambulances()
    
    assigned_driver_ids = {str(amb.get("driver_id")) for amb in ambulances if amb.get("driver_id")}
    
    unassigned_drivers = []
    for driver in drivers:
        driver_id = str(driver.get("driver_id"))

        if driver_id not in assigned_driver_ids:
            unassigned_drivers.append(driver)
            
    return unassigned_drivers