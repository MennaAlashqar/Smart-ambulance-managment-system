def validate_required(value):
    if value !="":
        return True
    else:
        return False

def validate_phone(phone):
    if len(phone) ==11 and phone.isdigit():
        return True
    else :
        return False

def validate_positive_number (value):
    if value > 0:
        return True
    else :
        return False 

def validate_choice(value,choices):
    if value in choices:
        return True
    else:
        return False 
    

    