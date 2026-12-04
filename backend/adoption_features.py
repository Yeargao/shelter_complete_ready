"""Shared C-BARQ schema and ManyDogs 1 scoring, no ML dependencies."""
import math

SCHEMA_VERSION = "cbarq14-md1-v1"
# 100-item C-BARQ numbering, verified against the pinned ManyDogs codebook.
# https://datacommons.morrisanimalfoundation.org/artisanal_dataset/121
GROUPS = {
    "strangeraggr": (10,11,12,15,16,18,20,21,22,28),
    "owneraggr": (9,13,14,17,19,25,30,31),
    "dogaggr": (23,24,26,29),
    "dogfear": (45,46,52,53),
    "dogrivalry": (32,33,34,35),
    "trainability": (1,2,3,4,5,6,7,8),
    "chasing": (27,74,75,76),
    "strangerfear": (36,37,39,40),
    "nonsocialfear": (38,41,42,44,47,48),
    "sepprobs": (54,55,56,57,58,59,60,61),
    "touchsens": (43,49,50,51),
    "excitability": (62,63,64,65,66,67),
    "attachatten": (68,69,70,71,72,73),
    "energy": (91,92),
}
FEATURE_NAMES = tuple(GROUPS)
SECTIONS = ((8,0,"train"),(35,8,"aggression"),(53,35,"fear"),
            (61,53,"separation"),(67,61,"excitability"),
            (73,67,"attachment"),(100,73,"miscellaneous"))
FREQUENCY = ("never","seldom","sometimes","usually","always")
LEVELS = {
    "aggression": ("no aggression","mild aggression","moderate aggression","high aggression","serious aggression"),
    "fear": ("no fear","mild fear","moderate fear","high fear","extreme fear"),
    "excitability": ("no excitability","mild excitability","moderate excitability","high excitability","extreme excitability"),
}
MISSING = {"", "na", "not observed"}
REVERSE = {5,6,7}

def item_column(number):
    for end, start, name in SECTIONS:
        if start < number <= end:
            return f"cbarq_{name}_{number-start}"
    raise ValueError("Invalid C-BARQ item number")

def item_value(number, raw):
    if not isinstance(raw, str):
        raise ValueError("Raw C-BARQ answer must be text")
    value = raw.strip().casefold()
    if value in MISSING:
        return None
    name = item_column(number).split("_")[1]
    options = LEVELS.get(name, FREQUENCY)
    if value not in options:
        raise ValueError("Invalid C-BARQ response for item " + str(number))
    score = options.index(value)
    return 4 - score if number in REVERSE else score

def score_row(row, *, min_fraction=0.8):
    """Use observed item mean, no item imputation; report denominators."""
    if min_fraction not in (0.75,0.8,1.0):
        raise ValueError("Unsupported completeness policy")
    scores, coverage = {}, {}
    for name, numbers in GROUPS.items():
        values = [item_value(n, row[item_column(n)]) for n in numbers]
        present = [v for v in values if v is not None]
        coverage[name] = {"observed":len(present),"total":len(numbers)}
        scores[name] = sum(present)/len(present) if len(present)>=math.ceil(min_fraction*len(numbers)) else None
    return scores, coverage

def vector(features):
    if set(features) != set(FEATURE_NAMES):
        raise ValueError("C-BARQ feature names mismatch")
    values = []
    for name in FEATURE_NAMES:
        v = features[name]
        if isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) or not 0 <= v <= 4:
            raise ValueError("Missing or invalid feature: " + name)
        values.append(float(v))
    return values
