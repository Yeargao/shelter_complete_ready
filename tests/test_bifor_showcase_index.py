"""Dynamic gallery transaction tests; fixture vectors, not research accuracy."""
import json
import sqlite3
from contextlib import closing
from datetime import date
from pathlib import Path
import tempfile
import unittest
from test_bifor_dataset import archive, photo
from bifor_inference import VerifiedCrop, DIMENSION, PREPROCESS
from bifor_retrieval import EmbeddingSpec, retrieve_candidates
from bifor_showcase_seed import create_showcase
from bifor_showcase_index import build_index, load_index, preview, append_confirmed_photos
from bifor_intake import CheckConflict

class Model:
    spec=EmbeddingSpec('bifor-f2:'+'b'*64,PREPROCESS,DIMENSION)
    def embed(self,crops):return [[1.0]+[0.0]*(DIMENSION-1) for _ in crops]

class DynamicIndexTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        root=Path(self.tmp.name)
        s=archive(root/'s.zip','Sibetan',{str(i):[2*i+1,2*i+2] for i in range(59)},{str(i):[i] for i in range(59)})
        y=archive(root/'y.zip','YT-BB-Dog',{str(i):[200+2*i,201+2*i] for i in range(21)})
        self.path=root/'bifor-demo-showcase-index.sqlite3'
        create_showcase(s,y,self.path,date(2026,12,5))
        self.model=Model()

    def test_gallery_preview_and_atomic_append(self):
        result=build_index(self.path,self.model)
        self.assertEqual((result['dogs'],result['photos']),(80,160))
        with closing(sqlite3.connect(self.path)) as db:
            db.row_factory=sqlite3.Row
            g=load_index(db,self.model.spec)
            candidates=retrieve_candidates(self.model.embed([VerifiedCrop(photo(600),1)]),g.embeddings,g.spec)
            self.assertEqual(len(candidates),5)
            c=candidates[0]
            p=preview(db,c.image_id,c.animal_id,g.photo_hashes[c.image_id])
            self.assertTrue(p['photo_preview'].startswith('data:image/jpeg;base64,'))
            crop=VerifiedCrop(photo(600),1);vec=self.model.embed([crop])
            db.execute('BEGIN IMMEDIATE')
            new_id=db.execute("INSERT INTO animals(name,species) VALUES('new','dog')").lastrowid
            append_confirmed_photos(db,new_id,[crop],vec,g.spec,'fixture',1)
            self.assertEqual(len(load_index(db,g.spec).embeddings),161)
            db.rollback()
            self.assertEqual(load_index(db,g.spec).digest,g.digest)
            db.execute('BEGIN IMMEDIATE')
            new_id=db.execute("INSERT INTO animals(name,species) VALUES('new','dog')").lastrowid
            append_confirmed_photos(db,new_id,[crop],vec,g.spec,'fixture',1)
            db.commit()
            self.assertEqual(len(load_index(db,g.spec).embeddings),161)
            self.assertNotEqual(load_index(db,g.spec).digest,g.digest)
            db.execute('BEGIN IMMEDIATE')
            with self.assertRaises(CheckConflict):append_confirmed_photos(db,1,[crop],vec,g.spec,'fixture',1)
            db.rollback()

    def test_rejects_stale_and_tampered(self):
        build_index(self.path,self.model)
        with closing(sqlite3.connect(self.path)) as db:
            db.row_factory=sqlite3.Row
            db.execute("UPDATE bifor_showcase_vectors SET model_version='stale' WHERE photo_id=1")
            with self.assertRaises(ValueError):load_index(db,self.model.spec)
            db.rollback()
            db.execute("UPDATE bifor_showcase_photos SET content=? WHERE id=1",(b'bad',))
            with self.assertRaises(ValueError):load_index(db,self.model.spec)
            db.rollback()

if __name__=='__main__':unittest.main()
