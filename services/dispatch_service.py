import heapq

from services.emergency_service import get_all_emergencies, update_emergency_status
from services.ambulance_service import get_all_ambulances, update_ambulance_status
from services.driver_service import get_available_drivers, update_driver_status
from services.mission_service import MissionService

PRIORITY_WEIGHTS = {
    "Critical": 1,
    "High": 2,
    "Medium": 3,
    "Low": 4
}

def calculate_priority(emergency):

    if type(emergency) == list:
        if len(emergency) > 0:
            emergency = emergency[-1]
        else:
            emergency = {}
            
    priority_str = emergency.get("priority", "Low")
    return PRIORITY_WEIGHTS.get(priority_str, 4)

def get_pending_emergencies():

    all_emergencies = get_all_emergencies()
    pending_list = []
    
    if type(all_emergencies) == list:
        for emergency in all_emergencies:
            if type(emergency) == dict:
                status = str(emergency.get("status", "")).strip().lower()
                if status == "pending":
                    pending_list.append(emergency)
                    
    return pending_list

def prioritize_emergencies(emergencies):
    heap = []
    
    if type(emergencies) != list:
        emergencies = [emergencies]
        
    for emergency in emergencies:
        if type(emergency) == list:
            if len(emergency) > 0:
                emergency = emergency[-1]
            else:
                emergency = {}
                
        priority_str = emergency.get("priority", "Low")
        priority_weight = PRIORITY_WEIGHTS.get(priority_str, 4)
        
        try:
            loc = emergency.get("location", 0)
            distance = float(loc)
        except:
            distance = 0.0
            
        created_at = emergency.get("created_at", "")
        
        heapq.heappush(heap, (priority_weight, distance, created_at, emergency))
        
    sorted_emergencies = []
    while len(heap) > 0:
        priority_weight, distance, created_at, emergency = heapq.heappop(heap)
        sorted_emergencies.append(emergency)
        
    return sorted_emergencies

def find_best_ambulance(emergency, ambulances):
    if not ambulances:
        return None, "NO_AMBULANCE"
        
    if type(emergency) == list:
        if len(emergency) > 0:
            emergency = emergency[-1]
        else:
            emergency = {}
            
    required_equipment = str(emergency.get("emergency_type", "")).strip().lower()
    
    for ambulance in ambulances:
        if type(ambulance) == dict:
            status = str(ambulance.get("status", "")).strip().lower()
            equipment = str(ambulance.get("equipment", "")).strip().lower()
            
            if status == "available" and equipment == required_equipment:
                return ambulance, "READY"
                
    for ambulance in ambulances:
        if type(ambulance) == dict:
            equipment = str(ambulance.get("equipment", "")).strip().lower()
            if equipment == required_equipment:
                return None, "WAIT_FOR_EQUIPMENT"
                
    return None, "NO_AMBULANCE"

def find_available_driver():
    available_drivers = get_available_drivers()
    if not available_drivers:
        return None
    return available_drivers[0]

def assign_ambulance(emergency, ambulance):
    if type(emergency) == list:
        emergency = emergency[-1] if len(emergency) > 0 else {}
    if type(ambulance) == list:
        ambulance = ambulance[-1] if len(ambulance) > 0 else {}
        
    emergency_id = emergency.get("emergency_id")
    ambulance_id = ambulance.get("ambulance_id")
    
    update_emergency_status(emergency_id, "Assigned")
    update_ambulance_status(ambulance_id, "busy")  
    
    return True

def create_dispatch(emergency):
    if type(emergency) == list:
        emergency = emergency[-1] if len(emergency) > 0 else {}
        
    emergency_id = emergency.get("emergency_id")
    patient_id = emergency.get("patient_id")
    
    all_ambulances = get_all_ambulances()
    if not all_ambulances:
        raise ValueError("Error: No ambulances available in the system.")
        
    driver = find_available_driver()
    if not driver:
        raise ValueError("Error: No available drivers at the moment.")
        
    driver_id = driver.get("driver_id")
    
    ambulance, status_type = find_best_ambulance(emergency, all_ambulances)
    
    if status_type == "WAIT_FOR_EQUIPMENT":
        update_emergency_status(emergency_id, "Pending")
        return {
            "message": "All specialized ambulances are busy. Emergency placed in waiting queue.",
            "status": "Pending",
            "emergency_id": emergency_id
        }
        
    if status_type == "NO_AMBULANCE" or not ambulance:
        raise ValueError("Error: Could not find a suitable ambulance with exact requirements.")
        
    ambulance_id = ambulance.get("ambulance_id")
    
    assign_ambulance(emergency, ambulance)
    update_driver_status(driver_id, "busy")
    
    mission_data = {
        "emergency_id": emergency_id,
        "patient_id": patient_id,
        "ambulance_id": ambulance_id,
        "driver_id": driver_id
    }
    
    success, message = MissionService.create_mission(mission_data)
    if not success:
        raise ValueError("Failed to create mission: " + str(message))
    
    return {
        "message": "Dispatch process completed and mission created successfully.",
        "emergency_id": emergency_id,
        "ambulance_id": ambulance_id,
        "driver_id": driver_id
    }