from pathlib import Path
import sqlite3
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))
import clip_query_cache as cache


class TextCache(unittest.TestCase):
    def test_semantics_versions_expiration_and_capacity(self):
        worker = Mock(return_value=[[0.123] * cache.SPEC.dimension])
        with tempfile.TemporaryDirectory() as folder, patch.object(cache, "CAPACITY", 2):
            root = Path(folder)
            manifest = root / "text_manifest.json"
            manifest.write_text("version1")
            db = root / "fixture.sqlite3"
            def encode(q):
                return cache.embedding(db, root, q, worker)
            with patch.object(cache.time, "time", return_value=100):
                first = encode("black  dog")
                self.assertEqual(first, encode("black dog"))
                worker.assert_called_once()
                encode("not black dog")
                encode("black cat")
                encode("black dog")
                self.assertEqual(worker.call_count, 4)
                manifest.write_text("version2")
                encode("black dog")
                self.assertEqual(worker.call_count, 5)
            with patch.object(cache.time, "time", return_value=100 + cache.TTL_SECONDS):
                encode("black dog")
                self.assertEqual(worker.call_count, 6)
            with sqlite3.connect(str(db) + ".clip-text.sqlite3") as conn:
                self.assertEqual(conn.execute("SELECT count(*) FROM clip_text_vectors").fetchone(), (1,))
            worker.side_effect = RuntimeError("worker failed")
            with self.assertRaises(RuntimeError):
                encode("without stripes")
            worker.side_effect = None
            encode("without stripes")
            self.assertEqual(worker.call_count, 8)


if __name__ == "__main__":
    unittest.main()
