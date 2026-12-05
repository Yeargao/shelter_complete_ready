"""Versioned, intentionally synthetic feature contract. No real-risk interpretation."""
import math
VERSION = "synthetic-return-risk-v1"
SOURCE = "Shelter synthetic adoption events"
DOG = {
    "age": ("integer", 2, 216), # months
    "size": ("category", "small", "medium", "large"),
    "weight": ("number", 2, 65), # kg
    "breed_group": ("category", "mixed", "herding", "sporting", "working", "toy", "hound", "other"),
    "length_of_stay": ("integer", 1, 730), # days
    "medical_needs": ("integer", 0, 1),
    "previous_return": ("integer", 0, 1),
    "neutered": ("integer", 0, 1),
    "aggression": ("integer", 0, 4),
    "separation_anxiety": ("integer", 0, 4),
    "dog_reactivity": ("integer", 0, 4),
    "energy_level": ("integer", 0, 4),
    "training_level": ("integer", 0, 4),
    "house_trained": ("integer", 0, 1),
}
ADOPTER = {
    "first_time_owner": ("integer", 0, 1),
    "has_children": ("integer", 0, 1),
    "has_other_pets": ("integer", 0, 1),
    "home_type": ("category", "apartment", "house", "other"),
    "yard": ("integer", 0, 1),
    "alone_hours": ("integer", 0, 24),
    "activity_minutes": ("integer", 0, 240),
}
FEATURES = {**DOG, **ADOPTER}
CATEGORICAL = [k for k,v in FEATURES.items() if v[0]=="category"]
NUMERIC = [k for k in FEATURES if k not in CATEGORICAL]
TARGET = "returned"
LIMITATIONS = ["完全由模擬規則生成，非真實領養紀錄或成功率。", "分數只供研究展示，不核准或拒絕領養。", "行為分數不代表與孩童或其他寵物安全相容，須人工確認。"]

def validate(values, fields):
    if not isinstance(values, dict) or set(values)!=set(fields):
        raise ValueError("Feature keys mismatch")
    for k,(kind,*bounds) in fields.items():
        v=values[k]
        if kind=="category":
            ok=type(v) is str and v in bounds
        else:
            ok=(type(v) is int if kind=="integer" else type(v) in (int,float)) and math.isfinite(v) and bounds[0]<=v<=bounds[1]
        if not ok:
            raise ValueError("Invalid feature: "+k)
    return dict(values)
