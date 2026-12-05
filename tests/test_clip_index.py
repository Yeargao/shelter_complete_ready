"""Deterministic index contract tests, NOT real-model acceptance."""
import hashlib
import sqlite3
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))
from clip_index import (ClipSpec, PhotoRef, IndexIncomplete, initialize,
                        normalize, cosine, store, cached, rank, source_photos)


def photo(key, animal, raw, source="animal"):
    return PhotoRef(source, str(key), animal, hashlib.sha256(raw).hexdigest())


class ClipIndexTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.addCleanup(self.db.close)
        self.db.execute("PRAGMA foreign_keys=ON")
        self.db.execute("CREATE TABLE animals(id INTEGER PRIMARY KEY,name TEXT,is_active INTEGER)")
        self.db.executemany("INSERT INTO animals VALUES(?,?,?)",
                            [(1,"active",1),(2,"exited",0),(3,"new",1)])
        initialize(self.db)
        self.db.commit()
        self.spec = ClipSpec("test-model", "test-preprocess", 3)

    def test_cosine_and_validation(self):
        self.assertAlmostEqual(cosine([1,2,3],[2,4,6],self.spec),1)
        self.assertAlmostEqual(cosine([1,0,0],[-1,0,0],self.spec),-1)
        for value in ([1,2], [0,0,0], [float("nan"),1,2], [float("inf"),1,2]):
            with self.assertRaises(ValueError):
                normalize(value,self.spec)

    def test_all_statuses_and_exact_hash_is_not_rank(self):
        p, q = photo(1,1,b"a"), photo(2,2,b"b")
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            store(self.db,p,b"a",self.spec,[0,1,0])
            store(self.db,q,b"b",self.spec,[1,0,0])
        result = rank(self.db,[p,q],self.spec,[1,0,0],p.sha256)
        self.assertEqual([r["animal_id"] for r in result],[2,1])
        self.assertFalse(result[0]["is_active"])
        self.assertTrue(result[1]["exact_sha256_match"])

    def test_missing_stale_and_wrong_version_fail_closed(self):
        p = photo(1,1,b"a")
        with self.assertRaises(IndexIncomplete):
            rank(self.db,[p],self.spec,[1,0,0],p.sha256)
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            store(self.db,p,b"a",self.spec,[1,0,0])
        self.assertIsNone(cached(self.db,photo(1,1,b"changed"),self.spec))
        self.assertIsNone(cached(self.db,p,ClipSpec("other","test-preprocess",3)))
        with self.assertRaises(IndexIncomplete):
            rank(self.db,[p],ClipSpec("test-model","changed",3),[1,0,0],p.sha256)

    def test_atomic_rollback_and_new_photo(self):
        p = photo(3,3,b"new")
        with self.assertRaises(RuntimeError):
            store(self.db,p,b"new",self.spec,[1,0,0])
        self.db.execute("BEGIN IMMEDIATE")
        store(self.db,p,b"new",self.spec,[1,0,0])
        self.db.rollback()
        self.assertIsNone(cached(self.db,p,self.spec))
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            store(self.db,p,b"new",self.spec,[1,0,0])
        self.assertEqual(rank(self.db,[p],self.spec,[1,0,0],p.sha256)[0]["animal_id"],3)
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM animals").fetchone()[0],3)

    def test_preserved_source_inventory_and_corruption(self):
        self.db.execute("CREATE TABLE bifor_showcase_photos(id INTEGER,animal_id INTEGER,sha256 TEXT,content BLOB)")
        p = photo(7,2,b"source","showcase")
        self.db.execute("INSERT INTO bifor_showcase_photos VALUES(?,?,?,?)",(7,2,p.sha256,b"source"))
        self.assertEqual(list(source_photos(self.db)),[(p,b"source")])
        self.db.execute("UPDATE bifor_showcase_photos SET content=?",(b"changed",))
        with self.assertRaises(IndexIncomplete):
            list(source_photos(self.db))

    def test_no_80_photo_limit(self):
        inventory = [photo(i,1,str(i).encode(),"task") for i in range(101)]
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            for i,p in enumerate(inventory):
                store(self.db,p,str(i).encode(),self.spec,[1,0,0] if i==100 else [0,1,0])
        result = rank(self.db,inventory,self.spec,[1,0,0],inventory[-1].sha256)
        self.assertEqual(result[0]["source_key"],"100")
        self.assertAlmostEqual(result[0]["score"],1)


if __name__ == "__main__":
    unittest.main()
