import heapq

from services.emergency_service import get_all_emergencies, update_emergency_status
from services.ambulance_service import get_available_ambulances, update_ambulance_status
from services.driver_service import get_available_drivers, update_driver_status
from services.mission_service import create_mission

PRIORITY_WEIGHTS = {
    "Critical": 1,
    "High": 2,
    "Medium": 3,
    "Low": 4
}

def calculate_priority(emergency):
    """
    تستقبل قاموس حالة الطوارئ وتعيد الوزن الرقمي الخاص بأولويتها بناءً على البيانات المؤكدة.
    """
    priority_str = emergency.get("priority")
    return PRIORITY_WEIGHTS[priority_str]

def get_pending_emergencies():
    """
    تجلب كل حالات الطوارئ التي لم يتم معالجتها بعد (Pending).
    """
    # 1. هات كل الحالات المسجلة
    all_emergencies = get_all_emergencies()
    
    # 2. أنشئ قائمة فاضية هنحط فيها الحالات الـ Pending
    pending_list = []
    
    # 3. مر على كل حالة بـ for loop عادية خالص
    for emergency in all_emergencies:
        # لو حالة الطوارئ دي Pending، ضيفها للقائمة
        if emergency.get("status") == "Pending":
            pending_list.append(emergency)
            
    # 4. رجع القائمة النهائية
    return pending_list


def prioritize_emergencies(emergencies):
    # 1. بنعمل صندوق فاضي اسمه heap
    heap = []
    
    # 2. بنعدي على كل حالات الطوارئ اللي جالعة لنا في اللستة
    for emergency in emergencies:
        # بنحسب وزن الحالة (مثلاً Critical يطلع وزنها 1)
        weight = calculate_priority(emergency)
        
        # بنحط جوه الصندوق (الوزن + حالة الطوارئ مع بعض في زوج/Tuple)
        # الصندوق لوحده أول ما يششوف الرقم (1) هيحطه فوق خالص قبل رقم 2 و 3 و 4
        heapq.heappush(heap, (weight, emergency))
        
    # 3. دلوقتي الصندوق رتبهم لوحده (الأهم فوق خالص)
    # فبنعمل لستة فاضية عشان نطلعهم منها مترتبيين وجاهزين
    sorted_emergencies = []
    
    # طول ما الصندوق فيه حالات، نطلع الحالة اللي عليها الدور (الأعلى أهمية) ونحطها في اللستة الجديدة
    while heap:
        weight, emergency = heapq.heappop(heap) # بيسحب أقل رقم (أعلى أولوية)
        sorted_emergencies.append(emergency)    # بيحطها في اللستة الجديدة المترتبة
        
    # 4. بنرجع اللستة الجديدة وهي مترتبة وجاهزة تماماً
    return sorted_emergencies


def find_best_ambulance(emergency, ambulances):
    if not ambulances:
        return None
    
    emergency_location = emergency.get("location")
    
    # لو عندنا إحداثيات، نقدر نحسب أقرب إسعاف بالحسابات الرياضية (مثل Euclidean Distance)
    # مثلاً:
    # best_ambulance = min(ambulances, key=lambda amb: calculate_distance(emergency_location, amb.get("location")))
    
    # حالياً كبداية متوافقة مع النظام:
    return ambulances[0]

def find_available_driver():
    """
    تجلب قائمة السائقين المتاحين من خدمة السائقين وتختار أول سائق متاح.
    """
    available_drivers = get_available_drivers()
    
    # لو مفيش سائقين متاحين، نرجع None عشان الـ Dispatch يعرف إن فيه مشكلة
    if not available_drivers:
        return None
    
    # اختيار أول سائق متاح من القائمة
    return available_drivers[0]

def assign_ambulance(emergency, ambulance):
    """
    تقوم بعملية تعيين سيارة الإسعاف لحالة الطوارئ وتحديث حالاتهم:
    1. تغيير حالة الطوارئ إلى Assigned.
    2. تغيير حالة سيارة الإسعاف إلى Busy.
    """
    emergency_id = emergency.get("emergency_id")
    ambulance_id = ambulance.get("ambulance_id")
    
    # 1. تحديث حالة الطوارئ عبر خدمة آلاء
    update_emergency_status(emergency_id, "Assigned")
    
    # 2. تحديث حالة سيارة الإسعاف عبر خدمة منة
    update_ambulance_status(ambulance_id, "Busy")
    
    return True

def create_dispatch(emergency):
    """
    الدالة الرئيسية لإدارة الـ Dispatch:
    1. التحقق من توفر سيارات الإسعاف والسائقين.
    2. اختيار أفضل إسعاف وسائق متاح.
    3. تحديث حالاتهم وربطهم بالحالة (Assignment).
    4. إنشاء مهمة جديدة (Mission) عبر خدمة آية.
    """
    emergency_id = emergency.get("emergency_id")
    patient_id = emergency.get("patient_id")
    
    # 1. البحث عن سيارات الإسعاف المتاحة
    available_ambulances = get_available_ambulances()
    if not available_ambulances:
        raise ValueError("عذراً، لا توجد سيارات إسعاف متاحة حالياً.")
    
    # 2. البحث عن سائق متاح
    driver = find_available_driver()
    if not driver:
        raise ValueError("عذراً، لا توجد سائقون متاحون حالياً.")
    
    driver_id = driver.get("driver_id")
    
    # 3. اختيار أفضل إسعاف للحالة
    ambulance = find_best_ambulance(emergency, available_ambulances)
    ambulance_id = ambulance.get("ambulance_id")
    
    # 4. تنفيذ الـ Assignment وتغيير الحالات (إسعاف، طوارئ، سائق)
    assign_ambulance(emergency, ambulance)
    update_driver_status(driver_id, "Busy")
    
    # 5. إنشاء Mission جديدة ترتبط بالعملية (عبر MissionService لـ آية)
    mission_data = {
        "emergency_id": emergency_id,
        "patient_id": patient_id,
        "ambulance_id": ambulance_id,
        "driver_id": driver_id
    }
    
    created_mission = create_mission(mission_data)
    
    return {
        "message": "تمت عملية الـ Dispatch وإنشاء المهمة بنجاح.",
        "mission": created_mission
    }

