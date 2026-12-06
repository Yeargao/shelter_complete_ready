"""Bounded, rebuildable cache of successful CLIP text projections."""
from contextlib import closing
import hashlib
import json
from pathlib import Path
import sqlite3
import struct
import time

from clip_index import normalize
from clip_onnx import REVISION, SPEC
from clip_text import TEXT_VERSION, prompt

CAPACITY = 256
TTL_SECONDS = 86400


def embedding(db_path, assets, text, run_worker):
    # Hash the actual encoder input and tokenizer contract, never store search text.
    query = prompt(text)
    manifest = (Path(assets) / "text_manifest.json").read_bytes()
    identity = ["clip-query-v1", TEXT_VERSION, REVISION, hashlib.sha256(manifest).hexdigest(),
                SPEC.model_version, SPEC.preprocess_version, SPEC.dimension, query]
    key = hashlib.sha256(json.dumps(identity, ensure_ascii=False).encode()).hexdigest()
    with closing(sqlite3.connect(str(db_path) + ".clip-text.sqlite3", timeout=5)) as db:
        db.execute("""CREATE TABLE IF NOT EXISTS clip_text_vectors(
            key TEXT PRIMARY KEY, created INTEGER NOT NULL, projection BLOB NOT NULL)""")
        now = int(time.time())
        row = db.execute("SELECT projection FROM clip_text_vectors WHERE key=? AND created>?",
                         (key, now - TTL_SECONDS)).fetchone()
        fmt = f"<{SPEC.dimension}d"
        if row and len(row[0]) == struct.calcsize(fmt):
            try:
                vector = struct.unpack(fmt, row[0])
                normalize(vector, SPEC)
                return vector
            except ValueError:
                pass
        values = run_worker("clip_text", {"assets": str(assets), "query": query})
        if len(values) != 1:
            raise ValueError("Incomplete text projection")
        vector = normalize(values[0], SPEC)
        with db:
            db.execute("INSERT OR REPLACE INTO clip_text_vectors VALUES(?,?,?)",
                       (key, now, struct.pack(fmt, *vector)))
            db.execute("DELETE FROM clip_text_vectors WHERE created <= ?", (now - TTL_SECONDS,))
            db.execute("""DELETE FROM clip_text_vectors WHERE key IN (
                          SELECT key FROM clip_text_vectors ORDER BY created DESC,rowid DESC LIMIT -1 OFFSET ?)""",
                       (CAPACITY,))
        return vector
