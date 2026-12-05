"""Prepare verified CLIP assets during build; copy indexed seed only to a fresh demo DB.

No native runtime initialization in the HTTP process. No network access on
startup. Never overwrite an existing database or published build artifact.
"""
import argparse
from contextlib import closing
import json
import os
from pathlib import Path
import shutil
import sqlite3
import subprocess
import tempfile
from adoption_only_runtime import SEED,DIGEST,is_path,validate_db
from clip_onnx import SPEC,REPOSITORY,REVISION,WEIGHT_SHA256,digest_file

DEFAULT=Path(__file__).resolve().parent/"clip_assets"
NAME="adoption-only-demo-clip-prepared.sqlite3"


def assets_dir():
    return Path(os.getenv("SHELTER_CLIP_ASSETS_DIR") or DEFAULT).resolve()


def verify(root):
    from clip_intake import snapshot
    doc=json.loads((root/"manifest.json").read_text())
    expected={"schema":"clip-release-v1","model_version":SPEC.model_version,
              "preprocess_version":SPEC.preprocess_version,"weight_sha256":WEIGHT_SHA256,
              "source_seed_sha256":DIGEST.read_text().strip()}
    if any(doc.get(k)!=v for k,v in expected.items()):
        raise ValueError("CLIP release manifest mismatch")
    if digest_file(SEED)!=expected["source_seed_sha256"] or digest_file(root/"clip.onnx")!=WEIGHT_SHA256:
        raise ValueError("CLIP source or model digest mismatch")
    source=root/NAME
    if digest_file(source)!=doc["indexed_seed_sha256"]:
        raise ValueError("CLIP prepared seed digest mismatch")
    validate_db(source)
    with closing(sqlite3.connect(source.as_uri()+"?mode=ro",uri=True)) as db:
        refs,revision=snapshot(db)
        if len(refs)!=240 or revision!=doc["gallery_sha"] or db.execute("SELECT COUNT(*) FROM animals").fetchone()[0]!=80:
            raise ValueError("Prepared CLIP gallery mismatch")
        if db.execute("SELECT COUNT(*) FROM clip_intake_checks").fetchone()[0]:
            raise ValueError("Prepared seed must not contain reviews")
    return source,doc


def build(root):
    from clip_intake import prepare,snapshot
    root=Path(root).resolve()
    if root.exists():
        verify(root)
        print("Verified existing CLIP build assets")
        return
    root.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".clip-build-",dir=root.parent) as directory:
        stage=Path(directory)/"assets"
        stage.mkdir()
        model=stage/"clip.onnx"
        subprocess.run(["curl","--fail","--location","--proto","=https",
            "--connect-timeout","15","--max-time","180","--max-filesize","104857600",
            "--output",str(model),f"https://huggingface.co/{REPOSITORY}/resolve/{REVISION}/onnx/vision_model_quantized.onnx"],check=True)
        if digest_file(model)!=WEIGHT_SHA256:raise ValueError("CLIP weight digest mismatch")
        prepare(stage/NAME,model)
        with closing(sqlite3.connect((stage/NAME).as_uri()+"?mode=ro",uri=True)) as db:
            refs,revision=snapshot(db)
        doc={"schema":"clip-release-v1","model_version":SPEC.model_version,
             "preprocess_version":SPEC.preprocess_version,"weight_sha256":WEIGHT_SHA256,
             "source_seed_sha256":DIGEST.read_text().strip(),
             "indexed_seed_sha256":digest_file(stage/NAME),"gallery_sha":revision}
        (stage/"manifest.json").write_text(json.dumps(doc,sort_keys=True,indent=2)+"\n")
        verify(stage)
        if root.exists():raise FileExistsError("CLIP build destination exists")
        stage.rename(root)
    print("Verified CLIP release assets:",len(refs),"photos")


def provision_prepared(destination):
    destination=Path(destination).resolve()
    if not is_path(destination) or destination==SEED.resolve():
        raise ValueError("An independent demo DB is required")
    if destination.exists():
        validate_db(destination)
        return
    source,doc=verify(assets_dir())
    if source.resolve()==destination:raise ValueError("Cannot use build seed as live DB")
    destination.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".clip-provision-",dir=destination.parent) as directory:
        temp=Path(directory)/"indexed.sqlite3"
        shutil.copyfile(source,temp)
        if digest_file(temp)!=doc["indexed_seed_sha256"]:raise ValueError("CLIP seed copy digest mismatch")
        os.link(temp,destination)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build",action="store_true",required=True)
    parser.add_argument("--assets",type=Path,default=assets_dir())
    args=parser.parse_args()
    build(args.assets)
