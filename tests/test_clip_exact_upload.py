import base64
from contextlib import closing, contextmanager
from datetime import date
import io
import os
from pathlib import Path
import sqlite3
import sys
import tempfile
import threading
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from fastapi import FastAPI
from fastapi.testclient import TestClient
from PIL import Image
from pydantic import BaseModel

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))
from adoption_only_runtime import provision
import clip_intake


class Animal(BaseModel):
    photo_url: str
    intake_date: date
    description: str | None = None


class ExactUpload(unittest.TestCase):
    def test_source_without_index_or_weights_and_changed_gallery(self):
        with tempfile.TemporaryDirectory() as folder, patch.dict(os.environ, SHELTER_CLIP_ENABLED="1"):
            path = provision(Path(folder) / "adoption-only-demo-test.sqlite3")
            @contextmanager
            def connect():
                with closing(sqlite3.connect(path)) as db, db:
                    db.row_factory = sqlite3.Row
                    yield db
            with connect() as db:
                clip_intake.initialize(db)
                aid, raw = db.execute("SELECT animal_id,content FROM bifor_showcase_photos ORDER BY id LIMIT 1").fetchone()
                db.execute("ALTER TABLE animals ADD COLUMN description TEXT NOT NULL DEFAULT ''")
                db.execute("UPDATE animals SET description=? WHERE id=?", ("黑白短毛左耳缺口",aid))
            url = "data:image/jpeg;base64," + base64.b64encode(raw).decode()
            app = FastAPI()
            @app.middleware("http")
            async def auth(request, call_next):
                request.state.user_id = 1
                return await call_next(request)
            app.include_router(clip_intake.mount(SimpleNamespace(AnimalInput=Animal, connect=connect,
                lock=threading.RLock(), get_animal=lambda i: {"id": i})))
            prefix = "/api/animals/clip"
            with TestClient(app) as client, patch.object(clip_intake, "embed", side_effect=AssertionError) as embed:
                def check():
                    response = client.post(prefix + "/check-preview", json={"photo_url": url})
                    self.assertEqual(response.status_code, 200, response.text)
                    return response.json()
                d = check()
                self.assertEqual(d["mode"], "sha256")
                self.assertTrue(all(c["exact_sha256_match"] and c["score"] is None for c in d["candidates"]))
                body = dict(check_id=d["check_id"], animal=dict(photo_url=url, intake_date="2026-01-01"),
                            decision="existing", existing_id=aid, reason="isolated fixture")
                self.assertFalse(client.post(prefix + "/confirm", json=body).json()["changed"])
                described = client.post(prefix + "/check-preview", json={"photo_url":url,"description":"黑白短毛左耳缺口"})
                self.assertEqual(described.status_code,200,described.text)
                candidate=next(x for x in described.json()["candidates"] if x["animal_id"]==aid)
                self.assertTrue(candidate["exact_sha256_match"])
                self.assertEqual(candidate["description_score"],1.0)
                self.assertEqual(candidate["description"],"黑白短毛左耳缺口")
                body["check_id"]=described.json()["check_id"]
                body["animal"]["description"]="different description"
                self.assertEqual(client.post(prefix + "/confirm",json=body).status_code,409)
                body["animal"]["description"]="黑白短毛左耳缺口"
                with connect() as db:
                    db.execute("UPDATE animals SET description='new evidence' WHERE id=?",(aid,))
                self.assertEqual(client.post(prefix + "/confirm",json=body).status_code,409)
                body["animal"].pop("description")
                body["check_id"] = check()["check_id"]
                with connect() as db:
                    db.execute("UPDATE animals SET name='updated' WHERE id=?", (aid,))
                self.assertEqual(client.post(prefix + "/confirm", json=body).status_code, 409)
                embed.assert_not_called()
                resized = io.BytesIO()
                with Image.open(io.BytesIO(raw)) as im:
                    im.resize((32,32)).save(resized, "JPEG")
                embed.side_effect = clip_intake.MemoryUnavailable("test worker unavailable")
                changed = "data:image/jpeg;base64," + base64.b64encode(resized.getvalue()).decode()
                self.assertEqual(client.post(prefix + "/check-preview", json={"photo_url":changed}).status_code,503)
                embed.assert_called_once()


if __name__ == "__main__":
    unittest.main()
