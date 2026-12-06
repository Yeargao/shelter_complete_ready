"""Research-only full-body MPDD metric pilot; never changes release assets.

Predeclared: 60 train / 30 calibration / 60 held-out source labels, three
distinct images each. Compare frozen CLIP cosine with fixed shrinkage
within-class whitening. No use of observed DogFaceNet holdouts for training.
"""
import argparse
from collections import Counter, defaultdict
from contextlib import closing
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import re
import resource
import sqlite3
import time
import zipfile

import numpy as np
from clip_independent_dogfacenet import (ClipOnnx, SPEC, SEED, DIGEST,
                                       digest_file, calibrate, metrics, score_matrix)

SALT = "shelter-mpdd-whiten-v1"
N_TRAIN, N_CAL, N_TEST = 60, 30, 60
LIMIT = 100 * 1024 * 1024
SOURCE = "https://data.mendeley.com/datasets/v5j6m8dzhv/1"

def order(key):
    return hashlib.sha256((SALT + "\0" + str(key)).encode()).hexdigest()

def member_ok(entry, limit):
    p = PurePosixPath(entry.filename)
    return (not p.is_absolute() and ".." not in p.parts and
            "\\" not in entry.filename and 0 < entry.file_size <= limit)

def inventory(z, prior):
    groups, counts, paths = defaultdict(list), Counter(), set()
    for entry in z.infolist():
        p = PurePosixPath(entry.filename)
        if entry.is_dir() or p.suffix.lower() not in (".jpg", ".jpeg", ".png"):
            continue
        if any(part.startswith(".") or part == "__MACOSX" for part in p.parts):
            continue
        if not member_ok(entry, 5 * 1024 * 1024) or entry.filename in paths:
            raise ValueError("Invalid or duplicate archive image path")
        paths.add(entry.filename)
        # Publisher's filename identity convention, also used by WildlifeDatasets.
        match = re.match(r"^(\d+)_", p.name)
        if not match:
            raise ValueError("Unexpected MPDD filename identity")
        label = str(int(match.group(1)))
        sha = hashlib.sha256(z.read(entry)).hexdigest()
        counts[sha] += 1
        groups[label].append((entry, sha))
    if (len(groups), len(paths)) != (192, 1657):
        raise ValueError(f"MPDD inventory mismatch: {len(groups)} identities, {len(paths)} images")
    eligible = {k: sorted((v for v in vs if counts[v[1]] == 1 and v[1] not in prior),
                          key=lambda v: order(v[0].filename))
                for k, vs in groups.items()}
    ids = sorted((k for k, vs in eligible.items() if len(vs) >= 3), key=order)
    needed = N_TRAIN + N_CAL + N_TEST
    if len(ids) < needed:
        raise ValueError(f"Insufficient eligible identities: {len(ids)} < {needed}")
    return [(k, eligible[k][:3]) for k in ids[:needed]], len(ids)

def fit_whitener(train):
    x = np.asarray(train, dtype=np.float64)
    if x.shape != (N_TRAIN, 3, SPEC.dimension) or not np.isfinite(x).all():
        raise ValueError("Invalid training embeddings")
    residual = (x - x.mean(axis=1, keepdims=True)).reshape(-1, SPEC.dimension)
    cov = residual.T @ residual / len(residual)
    scale = float(np.trace(cov) / SPEC.dimension)
    if not np.isfinite(scale) or scale <= 0:
        raise ValueError("Degenerate within-class covariance")
    # Fixed strong shrinkage, selected before accessing MPDD images.
    eigenvalues, basis = np.linalg.eigh(0.5 * cov + 0.5 * scale * np.eye(SPEC.dimension))
    if not np.isfinite(eigenvalues).all() or np.any(eigenvalues <= 0):
        raise ValueError("Invalid covariance spectrum")
    matrix = (basis * np.sqrt(scale / eigenvalues)) @ basis.T
    if not np.isfinite(matrix).all():
        raise ValueError("Invalid whitening matrix")
    return matrix

def evaluate(e):
    train, cal, test = e[:N_TRAIN], e[N_TRAIN:N_TRAIN+N_CAL], e[N_TRAIN+N_CAL:]
    if len(test) != N_TEST:
        raise ValueError("Unexpected held-out count")
    w = fit_whitener(train)
    out = {}
    for name, transform in (("native_cosine", None), ("shrinkage_whitening", w)):
        def scores(x):
            return score_matrix(x if transform is None else x @ transform)
        cs = scores(cal)
        threshold = calibrate(cs)
        ts = scores(test)
        out[name] = dict(threshold=threshold, calibration=metrics(cs, threshold),
                         heldout=metrics(ts, threshold))
    a, b = out["native_cosine"]["heldout"], out["shrinkage_whitening"]["heldout"]
    return dict(results=out, heldout_delta={k: b[k]-a[k] for k in
                ("rank1","rank5","mAP","precision","recall","fpr","fnr")})

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--weights", type=Path, required=True)
    ap.add_argument("--archive", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    ap.add_argument("--expected-archive-sha256", default=None,
                    help="Optional independently verified outer archive digest.")
    args = ap.parse_args()
    if not 0 < args.archive.stat().st_size <= LIMIT:
        raise ValueError("Unexpected archive size")
    sha = digest_file(args.archive)
    if args.expected_archive_sha256 and sha != args.expected_archive_sha256:
        raise ValueError("Archive checksum mismatch")
    if digest_file(SEED) != DIGEST.read_text().strip():
        raise ValueError("Seed checksum mismatch")
    with closing(sqlite3.connect(SEED.as_uri()+"?mode=ro", uri=True)) as db:
        prior = {hashlib.sha256(row[0]).hexdigest() for row in
                 db.execute("SELECT content FROM bifor_showcase_photos")}
    if len(prior) != 240:
        raise ValueError("Unexpected original seed digest count")
    with zipfile.ZipFile(args.archive) as outer:
        nested = [e for e in outer.infolist() if PurePosixPath(e.filename).name == "MPDD.zip"]
        if len(nested) > 1 or (nested and not member_ok(nested[0], LIMIT)):
            raise ValueError("Unexpected nested archive")
        inner_bytes = outer.read(nested[0]) if nested else None
        with zipfile.ZipFile(io.BytesIO(inner_bytes) if inner_bytes is not None else args.archive) as z:
            selected, eligible = inventory(z, prior)
            model = ClipOnnx(args.weights)
            manifest, embeddings, durations = [], [], []
            start = time.perf_counter()
            for i, (identity, entries) in enumerate(selected):
                split = "train" if i < N_TRAIN else ("calibration" if i < N_TRAIN+N_CAL else "heldout")
                vecs = []
                for role, (entry, digest) in zip(("gallery","query1","query2"), entries):
                    t = time.perf_counter()
                    vecs.append(model.embed([z.read(entry)])[0])
                    durations.append(time.perf_counter()-t)
                    manifest.append(dict(identity=identity, path=entry.filename, sha256=digest,
                                         split=split, role=role))
                embeddings.append(vecs)
            seconds = time.perf_counter()-start
    split_ids = [{m["identity"] for m in manifest if m["split"]==s}
                 for s in ("train","calibration","heldout")]
    if ([len(s) for s in split_ids] != [N_TRAIN,N_CAL,N_TEST] or
        len(set.union(*split_ids)) != N_TRAIN+N_CAL+N_TEST or
        len({m["sha256"] for m in manifest}) != 3*(N_TRAIN+N_CAL+N_TEST) or
        model.inference_calls != len(manifest)):
        raise ValueError("Identity/digest/inference count mismatch")
    result = dict(protocol=SALT, source=SOURCE, dataset="Multi-pose dog dataset v1",
                  citation="He, Zhimin (2023), DOI 10.17632/v5j6m8dzhv.1", license="CC BY 4.0",
                  archive_sha256=sha, archive_expected_digest_verified=bool(args.expected_archive_sha256),
                  inner_sha256=hashlib.sha256(inner_bytes).hexdigest() if inner_bytes is not None else None,
                  model_version=SPEC.model_version, preprocess=SPEC.preprocess_version,
                  eligible_identities=eligible, native_inference_calls=model.inference_calls,
                  native_seconds=seconds, median_native_image_seconds=float(np.median(durations)),
                  peak_runner_rss_mib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss/1024,
                  manifest=manifest, metric_learning=evaluate(np.asarray(embeddings)),
                  operational_release=False,
                  limitations=["First acquisition may have no independently pinned archive digest; exploratory only.",
                    "Source label disjointness does not prove biological identity across datasets or long-term shelter performance.",
                    "Short-span multi-pose data; no prospective full-body field validation or model-card clearance.",
                    "No heldout selection, release threshold, production change, or Render RAM measurement."])
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print(json.dumps({k:v for k,v in result.items() if k!="manifest"}, indent=2))

if __name__ == "__main__":
    main()
