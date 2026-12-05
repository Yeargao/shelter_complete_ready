"""Read-only source audit for the Dog Adoption Success migration (no training).
Run with the original CSV and its publisher-supplied data_dictionary.csv.
"""
import argparse
import csv
import hashlib
import io
import json
from collections import Counter
from pathlib import Path

SOURCE = "https://www.kaggle.com/datasets/sergionefedov/dog-adoption-success-does-the-match-last"

def read_csv(path):
    raw = Path(path).read_bytes()
    reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig"), newline=""))
    fields = reader.fieldnames or []
    if not fields or any(not f or f != f.strip() for f in fields) or len(fields) != len(set(fields)):
        raise ValueError("Missing, blank, or duplicate CSV column")
    rows = []
    for row in reader:
        if None in row or any(v is None for v in row.values()):
            raise ValueError("Malformed CSV record")
        rows.append(row)
    if not rows:
        raise ValueError("Empty CSV")
    return fields, rows, hashlib.sha256(raw).hexdigest()

def audit(csv_path, dictionary_path, version, license_reference):
    if not version.strip() or not license_reference.strip():
        raise ValueError("Record source version and license reference")
    fields, rows, digest = read_csv(csv_path)
    df, descriptions, dictionary_digest = read_csv(dictionary_path)
    if not {"column", "type", "description"}.issubset(df):
        raise ValueError("Publisher dictionary schema mismatch")
    names = [r["column"] for r in descriptions]
    if len(names) != len(set(names)) or set(names) != set(fields):
        raise ValueError("Dictionary and event CSV columns differ")
    if not {"adoption_id", "returned"}.issubset(fields):
        raise ValueError("Required event identifier or binary target missing")
    targets = Counter(r["returned"].strip() for r in rows)
    if set(targets) != {"0", "1"}:
        raise ValueError("Expected both binary target values 0 and 1; unknown is invalid")
    ids = [r["adoption_id"].strip() for r in rows]
    if any(not v for v in ids):
        raise ValueError("Missing adoption identifier")
    distinct = len({tuple(r[f] for f in fields) for r in rows})
    metadata = {r["column"]: {"declared_type": r["type"], "description": r["description"]} for r in descriptions}
    columns = {}
    for f in fields:
        values = [r[f].strip() for r in rows]
        counts = Counter(v for v in values if v)
        columns[f] = {**metadata[f], "blank_count": len(values)-sum(counts.values()),
                      "distinct_nonblank": len(counts)}
        if f not in {"adoption_id", "returned"} and metadata[f]["declared_type"].lower() == "string" and len(counts) <= 30:
            # Values deliberately omitted: license and privacy review precede any publication.
            columns[f]["categorical_review_required"] = True
    return {"source": SOURCE, "version": version, "license_reference": license_reference,
            "license_review_verified": False, "synthetic": True,
            "csv_sha256": digest, "dictionary_sha256": dictionary_digest,
            "row_count": len(rows), "column_count": len(fields), "columns": columns,
            "target_counts": dict(targets), "duplicate_row_count": len(rows)-distinct,
            "duplicate_id_count": len(ids)-len(set(ids)),
            "possible_group_identifiers": [f for f in fields if f != "adoption_id" and "id" in f.lower().split("_")],
            "status": "audit_only_not_training_approved"}

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, required=True)
    parser.add_argument("--dictionary", type=Path, required=True)
    parser.add_argument("--version", required=True)
    parser.add_argument("--license-reference", required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    report = audit(args.csv, args.dictionary, args.version, args.license_reference)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("x", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2, sort_keys=True)
        f.write("\n")

if __name__ == "__main__":
    main()
