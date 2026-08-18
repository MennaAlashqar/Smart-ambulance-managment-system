class Mission:
    def __init__(self, mission_id, emergency_id, patient_id, ambulance_id, driver_id, status="Assigned", start_time=None, end_time=None):
        self.mission_id = mission_id
        self.emergency_id = emergency_id
        self.patient_id = patient_id
        self.ambulance_id = ambulance_id
        self.driver_id = driver_id
        self.status = status
        self.start_time = start_time
        self.end_time = end_time

    def to_dict(self):
        return {
            "mission_id": self.mission_id,
            "emergency_id": self.emergency_id,
            "patient_id": self.patient_id,
            "ambulance_id": self.ambulance_id,
            "driver_id": self.driver_id,
            "status": self.status,
            "start_time": self.start_time,
            "end_time": self.end_time
        }

    @staticmethod
    def from_dict(data):
        return Mission(
            mission_id=data.get("mission_id"),
            emergency_id=data.get("emergency_id"),
            patient_id=data.get("patient_id"),
            ambulance_id=data.get("ambulance_id"),
            driver_id=data.get("driver_id"),
            status=data.get("status", "Assigned"),
            start_time=data.get("start_time"),
            end_time=data.get("end_time")
        )