"""CLIP-only photo embedding storage and exact cosine ranking.

This module performs no model inference or identity decisions. The caller must
provide a complete, current photo inventory and independently produced CLIP
vectors. It never changes an animal or a source photograph.
"""
from dataclasses import dataclass
import hashlib
import math
import re
import struct


@dataclass(frozen=True)
class ClipSpec:
    model_version: str
    preprocess_version: str
    dimension: int

    def __post_init__(self):
        if not self.model_version or not self.preprocess_version:
            raise ValueError("Missing CLIP version")
        if type(self.dimension) is not int or not 1 <= self.dimension <= 8192:
            raise ValueError("Invalid CLIP dimension")


@dataclass(frozen=True)
class PhotoRef:
    source: str
    key: str
    animal_id: int
    sha256: str

    def __post_init__(self):
        if self.source not in {"animal", "task", "showcase"} or not self.key:
            raise ValueError("Invalid photo reference")
        if type(self.animal_id) is not int or self.animal_id < 1:
            raise ValueError("Invalid animal ID")
        if not re.fullmatch(r"[0-9a-f]{64}", self.sha256):
            raise ValueError("Invalid photo SHA-256")


class IndexIncomplete(RuntimeError):
    """A complete, current model check cannot be claimed."""


def normalize(vector, spec):
    values = tuple(float(x) for x in vector)
    if len(values) != spec.dimension or not all(math.isfinite(x) for x in values):
        raise ValueError("Invalid CLIP vector")
    norm = math.hypot(*values)
    if not math.isfinite(norm) or norm == 0:
        raise ValueError("Invalid CLIP vector norm")
    return tuple(x / norm for x in values)


def cosine(left, right, spec):
    a, b = normalize(left, spec), normalize(right, spec)
    return max(-1.0, min(1.0, math.fsum(x*y for x, y in zip(a, b))))


def initialize(db):
    db.execute("""CREATE TABLE IF NOT EXISTS clip_photo_embeddings (
        source TEXT NOT NULL CHECK(source IN ('animal','task','showcase')),
        source_key TEXT NOT NULL,
        animal_id INTEGER NOT NULL REFERENCES animals(id),
        photo_sha256 TEXT NOT NULL,
        model_version TEXT NOT NULL,
        preprocess_version TEXT NOT NULL,
        dimension INTEGER NOT NULL CHECK(dimension > 0),
        vector BLOB NOT NULL,
        PRIMARY KEY(source, source_key)
    )""")


def store(db, photo, raw, spec, vector):
    if not db.in_transaction:
        raise RuntimeError("Embedding write requires caller transaction")
    if hashlib.sha256(raw).hexdigest() != photo.sha256:
        raise ValueError("Photo digest mismatch")
    normalized = normalize(vector, spec)
    packed = struct.pack(f"<{spec.dimension}f", *normalized)
    db.execute("""INSERT INTO clip_photo_embeddings VALUES (?,?,?,?,?,?,?,?)
        ON CONFLICT(source,source_key) DO UPDATE SET
        animal_id=excluded.animal_id,photo_sha256=excluded.photo_sha256,
        model_version=excluded.model_version,
        preprocess_version=excluded.preprocess_version,
        dimension=excluded.dimension,vector=excluded.vector""",
        (photo.source, photo.key, photo.animal_id, photo.sha256,
         spec.model_version, spec.preprocess_version, spec.dimension, packed))


def cached(db, photo, spec):
    row = db.execute("""SELECT animal_id,photo_sha256,model_version,
        preprocess_version,dimension,vector FROM clip_photo_embeddings
        WHERE source=? AND source_key=?""", (photo.source, photo.key)).fetchone()
    if row is None or tuple(row[:5]) != (photo.animal_id, photo.sha256,
            spec.model_version, spec.preprocess_version, spec.dimension):
        return None
    if len(row[5]) != 4 * spec.dimension:
        raise IndexIncomplete("Invalid cached CLIP vector length")
    try:
        return normalize(struct.unpack(f"<{spec.dimension}f", row[5]), spec)
    except (TypeError, ValueError, struct.error) as exc:
        raise IndexIncomplete("Invalid cached CLIP vector") from exc


def rank(db, inventory, spec, query_vector, query_sha256):
    """Rank ALL inventory animals, including exited animals; never decide identity.

    The inventory must be constructed by the authorized caller in a consistent
    database snapshot. A missing/stale embedding fails the entire check.
    Exact byte matches are evidence only, not a substitute for vector inference.
    """
    query = normalize(query_vector, spec)
    best = {}
    exact = set()
    seen = set()
    for photo in inventory:
        identity = (photo.source, photo.key)
        if identity in seen:
            raise IndexIncomplete("Duplicate photo reference in inventory")
        seen.add(identity)
        value = cached(db, photo, spec)
        if value is None:
            raise IndexIncomplete("Missing or stale CLIP embedding")
        animal = db.execute("SELECT name,is_active FROM animals WHERE id=?",
                            (photo.animal_id,)).fetchone()
        if animal is None:
            raise IndexIncomplete("Missing animal")
        score = max(-1.0, min(1.0, math.fsum(x*y for x, y in zip(query, value))))
        if photo.sha256 == query_sha256:
            exact.add(photo.animal_id)
        previous = best.get(photo.animal_id)
        if previous is None or (-score, photo.source, photo.key) < (
                -previous["score"], previous["source"], previous["source_key"]):
            best[photo.animal_id] = {"animal_id": photo.animal_id,
                "name": animal[0], "is_active": bool(animal[1]), "score": score,
                "source": photo.source, "source_key": photo.key,
                "photo_sha256": photo.sha256}
    result = sorted(best.values(), key=lambda row: (-row["score"], row["animal_id"]))
    for row in result:
        row["exact_sha256_match"] = row["animal_id"] in exact
    return result


def source_photos(db):
    """Yield preserved original source bytes without BIFOR model imports."""
    exists = db.execute("SELECT 1 FROM sqlite_master WHERE type='table' "
                        "AND name='bifor_showcase_photos'").fetchone()
    if not exists:
        return
    for key, animal_id, sha, raw in db.execute(
            "SELECT id,animal_id,sha256,content FROM bifor_showcase_photos ORDER BY id"):
        if hashlib.sha256(raw).hexdigest() != sha:
            raise IndexIncomplete("Source photograph digest mismatch")
        yield PhotoRef("showcase", str(key), animal_id, sha), raw
