"""Isolated fixtures only; inventory is never a deletion capability."""
import json
import os
from pathlib import Path
import sqlite3
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))
from care_photos import inventory_local_photos, LocalPhotoInventoryMonitor


class InventoryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name) / "uploads"
        self.root.mkdir()
        self.path = Path(self.temp.name) / "snapshot.db"
        self.db = sqlite3.connect(self.path)
        self.addCleanup(self.db.close)
        self.db.executescript('''CREATE TABLE task_photos(storage_key TEXT);
            CREATE TABLE weekly_amendment_photos(storage_key TEXT);
            CREATE TABLE history(payload TEXT);''')
        self.env = patch.dict(os.environ, {"SHELTER_PHOTO_BUCKET": "", "VERCEL": "0", "SHELTER_REQUIRE_OBJECT_STORAGE": "0"})
        self.env.start()
        self.addCleanup(self.env.stop)

    def file(self, digit, age=100000):
        key = digit * 32 + ".jpg"
        p = self.root / key
        p.write_bytes(b"fixture")
        os.utime(p, (200000-age, 200000-age))
        return key

    def scan(self, **kwargs):
        self.db.commit()
        self.db.execute("PRAGMA query_only=ON")
        self.db.execute("BEGIN")
        before = self.path.read_bytes()
        result = inventory_local_photos(self.db, self.root, now=200000, **kwargs)
        self.assertFalse(result["delete_authorized"])
        self.assertEqual(before, self.path.read_bytes())
        return result

    def test_live_history_recent_and_unobserved(self):
        a,b,c,d = self.file('a'),self.file('b'),self.file('c', 20),self.file('d')
        missing = 'e'*32+'.jpg'
        self.db.execute('INSERT INTO task_photos VALUES (?)', (a,))
        self.db.execute('INSERT INTO weekly_amendment_photos VALUES (?)', (missing,))
        self.db.execute('INSERT INTO history VALUES (?)', (json.dumps({"nested": [b]}),))
        r = self.scan()
        self.assertEqual(r['incomplete_reasons'], [])
        self.assertEqual({e['key']:e['status'] for e in r['entries']}, {a:'direct_reference',b:'retained_reference',c:'recent',d:'not_observed_in_scan'})
        self.assertEqual(r['missing_direct_keys'], [missing])
        self.assertEqual(len(list(self.root.iterdir())), 4)

    def test_missing_schema_protects_unknown(self):
        a = self.file('a')
        self.db.execute('DROP TABLE weekly_amendment_photos')
        r = self.scan()
        self.assertIn('missing_photo_table', r['incomplete_reasons'])
        self.assertEqual(r['entries'][0]['status'], 'unknown')
        self.assertTrue((self.root/a).exists())

    def test_symlink_and_hardlink_never_followed(self):
        outside = Path(self.temp.name) / 'external'
        outside.write_bytes(b'private')
        (self.root / ('a'*32+'.jpg')).symlink_to(outside)
        os.link(outside, self.root / ('b'*32+'.jpg'))
        r = self.scan()
        self.assertEqual([x['status'] for x in r['entries']], ['unsupported_entry']*2)
        self.assertEqual([x['size_bytes'] for x in r['entries']], [None,None])
        self.assertEqual(outside.read_bytes(), b'private')

    def test_bounds_and_unscanned_value_protect_unknown(self):
        self.file('a')
        self.db.execute('INSERT INTO history VALUES (?)', ('x'*30,))
        r = self.scan(max_text_chars=10)
        self.assertIn('unscanned_value', r['incomplete_reasons'])
        self.assertEqual(r['entries'][0]['status'], 'unknown')

    def test_entry_limit_and_cell_limit(self):
        self.file('a'); self.file('b')
        self.db.executemany('INSERT INTO history VALUES (?)', [('one',),('two',)])
        r = self.scan(max_entries=1, max_cells=1)
        self.assertIn('entry_limit', r['incomplete_reasons'])
        self.assertIn('cell_limit', r['incomplete_reasons'])
        self.assertEqual(r['entries'][0]['status'], 'unknown')

    def test_aggregate_text_byte_limit(self):
        self.file("a")
        self.db.executemany("INSERT INTO history VALUES (?)", [("hello",), ("world",)])
        r = self.scan(max_total_text_bytes=5)
        self.assertIn("text_byte_limit", r["incomplete_reasons"])
        self.assertEqual(r["entries"][0]["status"], "unknown")

    def test_read_snapshot_required_remote_rejected(self):
        with self.assertRaises(ValueError):
            inventory_local_photos(self.db, self.root)
        self.db.commit()
        self.db.execute('PRAGMA query_only=ON')
        self.db.execute('BEGIN')
        with patch.dict(os.environ, {'SHELTER_PHOTO_BUCKET':'fake'}):
            with self.assertRaises(ValueError):
                inventory_local_photos(self.db, self.root)

    def test_root_symlink_rejected(self):
        alias = Path(self.temp.name) / 'alias'
        alias.symlink_to(self.root, target_is_directory=True)
        self.db.execute('PRAGMA query_only=ON')
        self.db.execute('BEGIN')
        with self.assertRaises(ValueError):
            inventory_local_photos(self.db, alias)


class AutomaticInventoryTests(unittest.TestCase):
    setUp = InventoryTests.setUp
    file = InventoryTests.file
    def test_automatic_daily_summary_is_read_only_and_has_no_keys(self):
        key = self.file('a')
        os.utime(self.root/key, (1, 1))
        self.db.commit()
        original = self.path.read_bytes()
        photos = {p.name: p.read_bytes() for p in self.root.iterdir()}
        clock = [100.0]
        monitor = LocalPhotoInventoryMonitor(clock=lambda: clock[0])
        with patch.dict(os.environ, {"SHELTER_PHOTO_INVENTORY_ENABLED":"1",
                "SHELTER_DB_PATH":str(self.path), "SHELTER_UPLOAD_DIR":str(self.root)}):
            result = monitor.maybe_scan(self.path)
            self.assertEqual(result["counts"], {"not_observed_in_scan":1})
            self.assertFalse(result["delete_authorized"])
            self.assertNotIn(key, json.dumps(result))
            self.assertIsNone(monitor.maybe_scan(self.path))
            clock[0] += 86399
            self.assertIsNone(monitor.maybe_scan(self.path))
            clock[0] += 1
            self.assertEqual(monitor.maybe_scan(self.path)["counts"], result["counts"])
        self.assertEqual(self.path.read_bytes(), original)
        self.assertEqual({p.name: p.read_bytes() for p in self.root.iterdir()}, photos)

    def test_automatic_scope_disabled_remote_and_missing_root(self):
        self.db.commit()
        monitor = LocalPhotoInventoryMonitor()
        missing = self.root/"not-created"
        with patch.dict(os.environ, {"SHELTER_PHOTO_INVENTORY_ENABLED":"0",
                "SHELTER_DB_PATH":str(self.path), "SHELTER_UPLOAD_DIR":str(missing)}):
            self.assertIsNone(monitor.maybe_scan(self.path))
            with patch.dict(os.environ, {"SHELTER_PHOTO_INVENTORY_ENABLED":"1","SHELTER_PHOTO_BUCKET":"remote"}):
                self.assertIsNone(monitor.maybe_scan(self.path))
            with patch.dict(os.environ, {"SHELTER_PHOTO_INVENTORY_ENABLED":"1"}):
                self.assertEqual(monitor.maybe_scan(self.path)["status"],"unavailable")
                self.assertIsNone(monitor.maybe_scan(self.path))
        self.assertFalse(missing.exists())

    def test_automatic_inventory_incomplete_scan_preserves_unknown(self):
        key = self.file('b')
        self.db.execute("INSERT INTO history VALUES (?)",(sqlite3.Binary(b"unknown"),))
        self.db.commit()
        with patch.dict(os.environ, {"SHELTER_PHOTO_INVENTORY_ENABLED":"1",
                "SHELTER_DB_PATH":str(self.path), "SHELTER_UPLOAD_DIR":str(self.root)}):
            result = LocalPhotoInventoryMonitor().maybe_scan(self.path)
            self.assertEqual(result["status"],"incomplete")
            self.assertEqual(result["counts"],{"unknown":1})
            self.assertFalse(result["delete_authorized"])
        self.assertTrue((self.root/key).exists())


if __name__ == '__main__':
    unittest.main()
