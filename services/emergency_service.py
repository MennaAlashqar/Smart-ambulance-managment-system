from utils.file_handler import load_data,save_data
from utils.validators import validate_required,validate_choice
from utils.helpers import  generate_id,  get_current_timestamp


EMERGENCY_FILE = "data/emergenccies.json"

status_value = ["Pending","Assigned","In Progress","Completed","Cancelled"]
priority_value =["Critical","High","Medium","Low"]

def create_emergency(data):
 # Validation
    if  validate_required(data.get("patient_id","")) == False:
      print("Please Enter The Patient Id")
      return
    
    if validate_required(data.get("emergency_type","")) == False:
      print("Please Enter The Emergency Type")
      return
    
    if validate_required(data.get("description","")) == False:
      print("Please Enter The Description")
      return
    
    if validate_required(data.get("priority","")) == False:
      print("Please Enter The Priority")
      return
    
    if validate_choice(data["priority"],priority_value )== False:
      print("Please Choice ONe Of These : ",priority_value)
      return
    
    if validate_required(data.get("location","")) == False:
       print("Please Enter The  Location")
       return
    
    if validate_required(data.get("status",""))== False:
       print("Please Enter The Status")
       return
    
    if validate_choice(data["status"],status_value)== False:
        print("Please Choice ONe Of These : ",status_value)
        return

 # Create
    emergencies = load_data(EMERGENCY_FILE)
    existing_ids = []

    for emergency in emergencies:
       existing_ids.append(emergency["emergency_id"])

    data["emergency_id"] = generate_id("E", existing_ids)
    data["created_at"] = get_current_timestamp()
    emergencies.append(data)

    save_data(EMERGENCY_FILE,emergencies)
    print("Emergency Request Created Sucessfully ")

def get_all_emergencies():
   return load_data(EMERGENCY_FILE)

def get_emergency_by_id(emergency_id):
   emergencies = load_data(EMERGENCY_FILE)
   for emergency in emergencies:
      if emergency["emergency_id"] == emergency_id:
       return  emergency 
   print("Not FOund")

def update_emergency(emergency_id,data):
    emergencies = load_data(EMERGENCY_FILE) 
    # update emergency_type and description and priority and location only
    for emergency in emergencies:
       
      if emergency["emergency_id"] == emergency_id:
        if "emergency_type" in  data :
           if validate_required(data.get("emergency_type","")) == False:
               print("Please Enter The Emergency Type")
               return
           emergency["emergency_type"] = data["emergency_type"]


        if "description" in  data :
            if validate_required(data.get("description","")) == False:
                  print("Please Enter The Description")
                  return
            emergency["description"] = data["description"]


        if "priority" in  data :
           if validate_choice(data["priority"],priority_value )== False:
              print("Please Choice ONe Of These : ",priority_value)
              return
           emergency["priority"] = data["priority"]

        if "location" in  data :
             if validate_required(data.get("location","")) == False:
                    print("Please Enter The  Location")
                    return
             emergency["location"] = data["location"]

      save_data(EMERGENCY_FILE,emergencies)
      print("Emergency Request updateing Sucessfully ")
      return True
    print("Not Found")
    return False

def cancel_emergency(emergency_id):
   emergencies = load_data(EMERGENCY_FILE) 
   for emergency in emergencies:
      if emergency["emergency_id"] == emergency_id:
          emergency["status"] = "Cancelled"
          save_data(EMERGENCY_FILE,emergencies)
          print("Emergency Request Cancelled Sucessfully ")
          return
   print("Not Found")

def update_emergency_status(emergency_id,status):
   if validate_choice(status,status_value) == False:
      print("Inviald Status")
      return
   
   emergencies = load_data(EMERGENCY_FILE) 
   for emergency in emergencies:
         if emergency["emergency_id"] == emergency_id:
             emergency["status"] = status
             save_data(EMERGENCY_FILE,emergencies)
             print("Emergency Request  updateing Status Sucessfully ")
             return
   print("Not Found")
                                 
def get_pending_emergencies():
   emergencies = load_data(EMERGENCY_FILE)
   pending =[] 
   for emergency in emergencies:
       if emergency["status"] == "Pending":
            pending.append(emergency)
   return pending