from datetime import datetime
from models.mission import Mission
from utils.file_handler import load_data, save_data
from utils.helpers import generate_id

DATA_FILE = "data/missions.json"

class MissionService:
    @staticmethod
    def get_all_missions():
        data = load_data(DATA_FILE)
        return [Mission.from_dict(item) for item in data]

    @staticmethod
    def get_mission_by_id(mission_id):
        missions = MissionService.get_all_missions()
        for mission in missions:
            if str(mission.mission_id) == str(mission_id):
                return mission
        return None

    @staticmethod
    def create_mission(data):
        missions_data = load_data(DATA_FILE)
        
        existing_ids = [item.get("mission_id") for item in missions_data]
        
        mission_id = data.get("mission_id")
        if not mission_id:
            mission_id = generate_id("M", existing_ids)
        
        if mission_id in existing_ids:
            return False, "Mission ID already exists."

        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        new_mission = Mission(
            mission_id=mission_id,
            emergency_id=data.get("emergency_id"),
            patient_id=data.get("patient_id"),
            ambulance_id=data.get("ambulance_id"),
            driver_id=data.get("driver_id"),
            status="Assigned",
            start_time=current_time,  
            end_time=None
        )
        
        missions_data.append(new_mission.to_dict())
        save_data(DATA_FILE, missions_data)
        return True, "Mission created successfully."

    @staticmethod
    def start_mission(mission_id):
        missions = load_data(DATA_FILE)
        for m in missions:
            if str(m.get("mission_id")) == str(mission_id):
                if m["status"] in ["Cancelled", "Completed"]:
                    return False, f"Cannot start a mission with status: {m['status']}"
                
                m["status"] = "In Progress"
                m["start_time"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                save_data(DATA_FILE, missions)
                return True, "Mission status updated to In Progress."
        return False, "Mission not found."

    @staticmethod
    def complete_mission(mission_id):
        missions = load_data(DATA_FILE)
        for m in missions:
            if str(m.get("mission_id")) == str(mission_id):

                if m["status"] not in ["Assigned", "In Progress"]:
                    return False, "Mission must be Assigned or In Progress to be completed."
                
                if not m.get("start_time"):
                    m["start_time"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                m["end_time"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                m["status"] = "Completed"
                
                from services.emergency_service import update_emergency_status
                update_emergency_status(m.get("emergency_id"), "Completed")
                
                from services.ambulance_service import update_ambulance_status
                update_ambulance_status(m.get("ambulance_id"), "available")
                
                from services.driver_service import update_driver_status
                update_driver_status(m.get("driver_id"), "available")
                
                save_data(DATA_FILE, missions)
                return True, "Mission, Ambulance, and Driver updated successfully."
        return False, "Mission not found."

    @staticmethod
    def cancel_mission(mission_id):
        missions = load_data(DATA_FILE)
        for m in missions:
            if str(m.get("mission_id")) == str(mission_id):
                if m["status"] == "Completed":
                    return False, "Cannot cancel a completed mission."
                
                m["status"] = "Cancelled"
                save_data(DATA_FILE, missions)
                return True, "Mission cancelled successfully."
        return False, "Mission not found."

    @staticmethod
    def get_active_missions():
        missions = MissionService.get_all_missions()
        return [m for m in missions if m.status in ["Assigned", "In Progress"]]

    @staticmethod
    def get_mission_history():
        missions = MissionService.get_all_missions()
        return [m for m in missions if m.status in ["Completed", "Cancelled"]]