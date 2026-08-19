from enum import Enum

class EquipmentType(Enum):
    STANDARD = "Standard"       # إسعافات أولية عادية (BLS)
    OXYGEN = "Oxygen"           # مدعومة بأنظمة أكسجين إضافية
    ICU = "ICU"                 # عناية مركزة متنقلة (Advanced Life Support)
    CARDIAC = "Cardiac"         # مخصصة لحالات القلب والصدمات الكهربائية
    TRAUMA = "Trauma"           # مخصصة لحوادث الطرق والنزيف والكسور البالغة
    PEDIATRIC = "Pediatric"     # مجهزة خصيصاً للأطفال وحديثي الولادة
    