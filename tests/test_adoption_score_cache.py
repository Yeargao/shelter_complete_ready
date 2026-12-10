import os
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from contextlib import closing, contextmanager
from pathlib import Path
from unittest.mock import Mock, patch

BACKEND = Path(__file__).resolve().parents[1] / "backend"
sys.path.insert(0, str(BACKEND))

from adoption_only_runtime import provision
from adoption_priority_policy import QUESTIONS
from adoption_score_cache import CachedAdoptionPredictor, refresh_showcase_scores, feature_key
from adoption_showcase import ARCHIVE, MODEL_SHA
from adoption_speed import AdoptionSpeedPredictor
from bifor_showcase_seed import SyntheticShowcaseAdoptionService


class Scores(unittest.TestCase):
    def test_seed_parity_invalidation_and_restart(self):
        native = AdoptionSpeedPredictor(ARCHIVE, MODEL_SHA)
        native.digest = MODEL_SHA
        with tempfile.TemporaryDirectory() as directory:
            path = provision(Path(directory) / "adoption-only-demo-test.sqlite3")
            answers = dict.fromkeys(QUESTIONS, 2)
            def read(predictor):
                with closing(sqlite3.connect(path)) as db:
                    db.row_factory = sqlite3.Row
                    return SyntheticShowcaseAdoptionService(predictor).recommendations(db, answers)
            expected = read(native)
            native.predict = Mock(wraps=native.predict)
            cache = CachedAdoptionPredictor(native, path)
            self.assertEqual(read(cache), expected)
            native.predict.assert_not_called()
            with sqlite3.connect(path) as db:
                db.execute("UPDATE animals SET name='updated' WHERE id=1")
            self.assertEqual(read(cache), read(CachedAdoptionPredictor(native, path)))
            native.predict.assert_not_called()
            with sqlite3.connect(path) as db:
                db.execute("UPDATE animals SET age_months=299 WHERE id=1")
            changed = read(cache)
            native.predict.assert_called_once()
            self.assertEqual([p["Age"] for p in native.predict.call_args.args[0]], [299])
            self.assertEqual(read(CachedAdoptionPredictor(native, path)), changed)
            native.predict.assert_called_once()
            self.assertEqual(changed, read(native))

    def test_post_write_warm_and_isolation(self):
        native = AdoptionSpeedPredictor(ARCHIVE, MODEL_SHA)
        native.digest = MODEL_SHA
        with tempfile.TemporaryDirectory() as directory:
            path = provision(Path(directory) / "adoption-only-demo-warm.sqlite3")
            @contextmanager
            def connect():
                with closing(sqlite3.connect(path)) as db, db:
                    db.row_factory = sqlite3.Row
                    yield db
            native.predict = Mock(wraps=native.predict)
            with patch.dict(os.environ, {"ADOPTION_ONLY_MODE":"1","SHELTER_LOW_MEMORY_MODE":"1",
                    "ADOPTION_EXPERIMENTAL_ENABLED":"1","ADOPTION_SHOWCASE_ENABLED":"1",
                    "ADOPTION_SHOWCASE_ISOLATED_ACK":"1","SHELTER_DB_PATH":str(path)}):
                self.assertTrue(refresh_showcase_scores(path, connect, native))
                native.predict.assert_not_called()
                sidecar = CachedAdoptionPredictor(native, path).path
                self.assertFalse(sidecar.exists())
                self.assertFalse(Path(str(sidecar) + ".lock").exists())
                with connect() as db:
                    original_age = db.execute("SELECT age_months FROM animals WHERE id=1").fetchone()[0]
                    db.execute("UPDATE animals SET name='warm fixture' WHERE id=1")
                self.assertTrue(refresh_showcase_scores(path, connect, native))
                native.predict.assert_not_called()
                with connect() as db:
                    db.execute("UPDATE animals SET age_months=299 WHERE id=1")
                self.assertTrue(refresh_showcase_scores(path, connect, native))
                native.predict.assert_called_once()
                self.assertEqual([p["Age"] for p in native.predict.call_args.args[0]], [299])
                with connect() as db:
                    self.assertTrue(SyntheticShowcaseAdoptionService(
                        CachedAdoptionPredictor(native,path)).recommendations(db,dict.fromkeys(QUESTIONS,2))["recommendations"])
                native.predict.assert_called_once()
                live_key = feature_key(native.predict.call_args.args[0][0])
                def cache_rows():
                    with closing(sqlite3.connect(sidecar)) as db:
                        return db.execute("SELECT model_sha,feature_key FROM adoption_scores ORDER BY 1,2").fetchall()
                with closing(sqlite3.connect(sidecar)) as db, db:
                    db.execute("INSERT INTO adoption_scores VALUES (?,?,?)", ("0"*64, live_key, 1.0))
                    db.execute("INSERT INTO adoption_scores VALUES (?,?,?)", (MODEL_SHA, "f"*64, 1.0))
                self.assertTrue(refresh_showcase_scores(path, connect, native))
                self.assertEqual(cache_rows(), [(MODEL_SHA, live_key)])
                native.predict.assert_called_once()
                # Failed refresh must not prune the previously valid snapshot.
                with connect() as db:
                    db.execute("UPDATE animals SET age_months=298 WHERE id=1")
                native.predict.side_effect = RuntimeError("fixture failure")
                with self.assertRaises(RuntimeError):
                    refresh_showcase_scores(path, connect, native)
                self.assertEqual(cache_rows(), [(MODEL_SHA, live_key)])
                native.predict.side_effect = None
                with connect() as db:
                    db.execute("UPDATE animals SET age_months=? WHERE id=1", (original_age,))
                self.assertTrue(refresh_showcase_scores(path, connect, native))
                self.assertEqual(cache_rows(), [])
                self.assertEqual(native.predict.call_count, 2)
                with patch.dict(os.environ, ADOPTION_SHOWCASE_ISOLATED_ACK="0"):
                    self.assertFalse(refresh_showcase_scores(path, connect, native))
                self.assertEqual(native.predict.call_count, 2)

    @unittest.skipUnless(sys.platform.startswith("linux"), "Linux low-memory runtime")
    def test_worker_lock_spans_processes(self):
        import fcntl
        import low_memory_runtime as rt
        # Probe only the single-attempt boundary: public run_worker retries
        # temporary contention, and adoption is not a supported native worker.
        check = """import low_memory_runtime as rt
import sys
class AdmissionReached(Exception): pass
def stop(kind):
    assert kind == 'clip'
    raise AdmissionReached()
rt.admit = stop
try: rt._execute_worker('clip', {})
except rt.TemporaryPressure as exc:
    assert sys.argv[1] == 'held' and str(exc) == 'Model worker busy', str(exc)
except AdmissionReached:
    assert sys.argv[1] == 'released', 'admission entered while external lock held'
else: raise AssertionError('unexpected worker execution')
assert not rt.WORKER_LOCK.locked(), 'process lock leaked'
"""
        env = {**os.environ, "PYTHONPATH": str(BACKEND)}
        with open(rt.__file__, "rb") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            subprocess.run([sys.executable, "-c", check, "held"], check=True,
                           env=env, timeout=10)
        subprocess.run([sys.executable, "-c", check, "released"], check=True,
                       env=env, timeout=10)


if __name__ == "__main__":
    unittest.main()
