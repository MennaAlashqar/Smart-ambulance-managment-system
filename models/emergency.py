class Emergency :

    # Constractour
    def __init__(self,emergency_id, patient_id,emergency_type ,description ,priority,location,status,created_at):
       self.__emergency_id =emergency_id
       self.__patient_id =patient_id
       self.__emergency_type=emergency_type
       self.__description=description
       self.__priority=priority
       self.__location=location
       self.__status=status
       self.__created_at= created_at

    # Getters
    def get_emergency_id(self):
        return self.__emergency_id

    def get_patient_id(self):
        return self.__patient_id

    def get_emergency_type(self):
        return self.__emergency_type

    def get_description(self):
        return self.__description

    def get_priority(self):
        return self.__priority

    def get_location(self):
        return self.__location

    def get_status(self):
        return self.__status

    def get_created_at(self):
        return self.__created_at

    # Setters
    # change emergency_type and description and priority and location only 
    def set_emergency_type(self, emergency_type):
        self.__emergency_type = emergency_type

    def set_description(self, description):
        self.__description = description

    def set_priority(self, priority):
        self.__priority = priority

    def set_location(self, location):
        self.__location = location

    