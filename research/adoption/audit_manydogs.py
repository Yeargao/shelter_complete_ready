"""Pinned ManyDogs 1 data audit. Never writes to SQLite or exposes guardian data."""
import argparse
import csv
import hashlib
import io
import json
import urllib.request
from pathlib import Path

VERSION = "dea6fde4439a6936f23c271005fa511a2707f95e"
FILES = {
    "manydogs_etal_2024_data.csv": "6865045ab06558dab3bcc47cf8ca81f2c7871117",
    "manydogs_etal_2024_codebook.csv": "676a8b47aa7ab0234bb1f5c445ac1cc93b3571ee",
}
ROOT = "https://raw.githubusercontent.com/ManyDogsProject/md1_data/" + VERSION + "/"
MISSING = {"", "na", "not observed"}
FREQUENCY = {"never", "seldom", "sometimes", "usually", "always"}
LEVELS = {
    "aggression": {"no aggression", "mild aggression", "moderate aggression", "high aggression", "serious aggression"},
    "fear": {"no fear", "mild fear", "moderate fear", "high fear", "extreme fear"},
    "excitability": {"no excitability", "mild excitability", "moderate excitability", "high excitability", "extreme excitability"},
}

def verified_bytes(directory, filename, download=False):
    path = directory / filename
    if download and not path.exists():
        with urllib.request.urlopen(ROOT + filename, timeout=60) as response:
            data = response.read(5_000_001)
        if len(data) > 5_000_000:
            raise ValueError("Oversized source file")
    else:
        data = path.read_bytes()
    blob = hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()
    if blob != FILES[filename]:
        raise ValueError("Pinned source blob mismatch: " + filename)
    if download and not path.exists():
        directory.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as handle:
            handle.write(data)
    return data

def csv_rows(data):
    reader = csv.DictReader(io.StringIO(data.decode("utf-8-sig"), newline=""))
    names = reader.fieldnames or []
    if len(names) != len(set(names)):
        raise ValueError("Duplicate CSV column")
    rows = list(reader)
    if any(None in row or any(v is None for v in row.values()) for row in rows):
        raise ValueError("Ragged CSV row")
    return names, rows

def normalized(value):
    return value.strip().casefold()

def audit(data, required=None):
    columns, rows = csv_rows(data)
    all_items = [c for c in columns if c.startswith("cbarq_")]
    if not all_items or "subject_id" not in columns:
        raise ValueError("Missing C-BARQ or subject_id")
    features = list(all_items if required is None else required)
    if not features or len(features) != len(set(features)) or not set(features).issubset(all_items):
        raise ValueError("Required items must be unique actual C-BARQ columns")
    ids = [row["subject_id"].strip() for row in rows]
    if any(normalized(i) in MISSING for i in ids) or len(ids) != len(set(ids)):
        raise ValueError("Missing or duplicate subject_id")
    counts = {}
    for col in all_items:
        category = col.split("_")[1]
        allowed = LEVELS.get(category, FREQUENCY)
        values = [normalized(row[col]) for row in rows]
        invalid = sorted(set(values) - MISSING - allowed)
        if invalid:
            raise ValueError("Unexpected response in " + col + ": " + repr(invalid))
        counts[col] = sum(v in MISSING for v in values)
    complete = sum(all(normalized(row[c]) not in MISSING for c in features) for row in rows)
    return {"rows": len(rows), "columns": len(columns), "unique_subjects": len(ids),
            "cbarq_items": len(all_items), "required_items": features,
            "complete_rows": complete, "at_least_80": complete >= 80,
            "missing_by_item": counts,
            "model_compatibility_verified": False}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--download", action="store_true")
    parser.add_argument("--features", nargs="+", help="Explicit raw item names; not a validated model mapping")
    args = parser.parse_args()
    data = {name: verified_bytes(args.data, name, args.download) for name in FILES}
    result = audit(data["manydogs_etal_2024_data.csv"], args.features)
    result["source_version"] = VERSION
    result["source_files"] = {name: {"url": ROOT + name, "sha256": hashlib.sha256(raw).hexdigest(),
                              "git_blob_sha1": FILES[name], "license": "CC-BY-4.0"} for name, raw in data.items()}
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0 if result["at_least_80"] else 2

if __name__ == "__main__":
    raise SystemExit(main())
