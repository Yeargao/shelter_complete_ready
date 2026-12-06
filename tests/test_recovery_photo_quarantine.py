"""Fixture-only crash/concurrency contract; no actual shelter storage."""
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import time
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'backend'))
from care_photos import plan_local_photo_quarantine, quarantine_local_photo, restore_local_photo


@unittest.skipUnless(os.name=='posix' and hasattr(os,'O_NOFOLLOW'), 'POSIX recovery only')
class QuarantineSafety(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory(); self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)/'photos';self.root.mkdir(mode=0o700)
        self.db=Path(self.temp.name)/'fixture.sqlite3'
        with sqlite3.connect(self.db) as con:
            con.executescript('CREATE TABLE task_photos(storage_key TEXT); CREATE TABLE weekly_amendment_photos(storage_key TEXT); CREATE TABLE history(payload TEXT);')
        self.env=patch.dict(os.environ, {'SHELTER_PHOTO_RECOVERY_ENABLED':'1','SHELTER_PHOTO_RECOVERY_OFFLINE_ACK':'1',
            'SHELTER_PHOTO_RECOVERY_DB':str(self.db),'SHELTER_DB_PATH':str(self.db),
            'SHELTER_UPLOAD_DIR':str(self.root),'SHELTER_PHOTO_BUCKET':'','VERCEL':'0','SHELTER_REQUIRE_OBJECT_STORAGE':'0'})
        self.env.start();self.addCleanup(self.env.stop)
        self.key='a'*32+'.jpg';self.live=self.root/self.key
        self.live.write_bytes(b'original fixture bytes');old=time.time()-100000;os.utime(self.live,(old,old))
        self.receipt_dir=self.root/'.photo-quarantine'/self.key
        self.payload=self.receipt_dir/'payload.jpg'

    def plan(self): return plan_local_photo_quarantine(self.db,self.root,self.key)
    def move(self,plan): return quarantine_local_photo(self.db,self.root,plan,approved_exclusive_namespace=True)
    def restore(self): return restore_local_photo(self.db,self.root,self.key,approved_exclusive_namespace=True)

    def test_move_restore_and_retry_preserve_bytes_and_db(self):
        before=self.db.read_bytes(); plan=self.plan()
        self.assertTrue(self.live.exists()); self.assertFalse(self.receipt_dir.exists())
        self.assertEqual(self.move(plan)['status'],'quarantined')
        self.assertFalse(self.live.exists());self.assertEqual(self.payload.read_bytes(),b'original fixture bytes')
        self.assertEqual(json.loads((self.receipt_dir/'receipt.json').read_text()),plan)
        self.assertEqual(self.restore()['status'],'restored')
        self.assertEqual(self.restore()['status'],'already_restored')
        self.assertEqual(self.live.read_bytes(),b'original fixture bytes');self.assertFalse(self.payload.exists())
        self.assertEqual(self.db.read_bytes(),before)

    def test_writer_lock_cross_process(self):
        code='import sqlite3,sys; db=sqlite3.connect(sys.argv[1]); db.execute("BEGIN IMMEDIATE"); print("locked",flush=True); sys.stdin.readline(); db.rollback()'
        process=subprocess.Popen([sys.executable,'-c',code,str(self.db)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
        try:
            self.assertEqual(process.stdout.readline().strip(),'locked')
            with self.assertRaises(sqlite3.OperationalError): self.plan()
            self.assertFalse(self.receipt_dir.exists());self.assertTrue(self.live.exists())
        finally:
            process.communicate('\n',timeout=5)
        self.assertEqual(process.returncode,0);self.assertEqual(self.plan()['key'],self.key)

    def test_reference_committed_after_plan_blocks_move(self):
        plan=self.plan()
        with sqlite3.connect(self.db) as con:
            con.execute('INSERT INTO weekly_amendment_photos VALUES (?)',(self.key,))
        with self.assertRaises(ValueError): self.move(plan)
        self.assertTrue(self.live.exists());self.assertFalse(self.receipt_dir.exists())

    def test_replaced_inode_blocks_move(self):
        plan=self.plan(); replacement=self.root/'replacement'
        replacement.write_bytes(b'new data');old=time.time()-100000;os.utime(replacement,(old,old));os.replace(replacement,self.live)
        with self.assertRaises(ValueError): self.move(plan)
        self.assertEqual(self.live.read_bytes(),b'new data');self.assertFalse(self.receipt_dir.exists())

    def test_same_inode_size_and_mtime_but_changed_bytes_block(self):
        plan=self.plan(); original=self.live.stat()
        self.live.write_bytes(b'x'*original.st_size)
        os.utime(self.live,ns=(original.st_atime_ns,original.st_mtime_ns))
        with self.assertRaises(ValueError): self.move(plan)
        self.assertTrue(self.live.exists());self.assertFalse(self.receipt_dir.exists())

    def test_missing_referenced_photo_blocks_unrelated_quarantine(self):
        with sqlite3.connect(self.db) as con:
            con.execute('INSERT INTO task_photos VALUES (?)',('b'*32+'.jpg',))
        with self.assertRaises(ValueError): self.plan()
        self.assertTrue(self.live.exists())

    def test_unknown_references_and_recent_file_block(self):
        with sqlite3.connect(self.db) as con:
            con.execute('INSERT INTO history VALUES (?)',(sqlite3.Binary(b'unknown'),))
        with self.assertRaises(ValueError): self.plan()
        with sqlite3.connect(self.db) as con: con.execute('DELETE FROM history')
        os.utime(self.live,None)
        with self.assertRaises(ValueError): self.plan()
        self.assertFalse(self.receipt_dir.exists())

    def test_restore_conflict_never_overwrites(self):
        self.move(self.plan());self.live.write_bytes(b'new unrelated contents')
        with self.assertRaises(ValueError): self.restore()
        self.assertEqual(self.live.read_bytes(),b'new unrelated contents');self.assertEqual(self.payload.read_bytes(),b'original fixture bytes')

    def test_interrupted_restore_link_is_recoverable(self):
        self.move(self.plan())
        os.link(self.payload,self.live)  # crash after live link, before unlink
        self.assertEqual(self.restore()['status'],'restored');self.assertFalse(self.payload.exists())
        self.assertEqual(self.live.read_bytes(),b'original fixture bytes')

    def test_interrupted_rename_retains_durable_receipt(self):
        plan=self.plan(); actual=os.rename
        def crash_after_rename(*args,**kwargs):
            actual(*args,**kwargs)
            raise OSError('simulated interruption after rename')
        with patch('care_photos.os.rename',side_effect=crash_after_rename),self.assertRaises(OSError):self.move(plan)
        self.assertEqual(json.loads((self.receipt_dir/'receipt.json').read_text()),plan)
        self.assertFalse(self.live.exists());self.assertEqual(self.restore()['status'],'restored')

    def test_process_exit_after_rename_and_restore_link(self):
        # Real independent process termination, not a simulated exception/unwind.
        # This is not a physical power-loss or production-filesystem durability proof.
        code = """
import json, os, sys
sys.path.insert(0, sys.argv[1])
import care_photos as cp
db, root, key, phase, raw = sys.argv[2:]
name = 'rename' if phase == 'quarantine' else 'link'
actual = getattr(os, name)
def interrupt(*args, **kwargs):
    actual(*args, **kwargs)
    os._exit(71)
setattr(cp.os, name, interrupt)
if phase == 'quarantine':
    cp.quarantine_local_photo(db, root, json.loads(raw), approved_exclusive_namespace=True)
else:
    cp.restore_local_photo(db, root, key, approved_exclusive_namespace=True)
"""
        plan=self.plan()
        base=[sys.executable,'-c',code,str(Path(__file__).resolve().parents[1]/'backend'),
              str(self.db),str(self.root),self.key]
        child=subprocess.run(base+['quarantine',json.dumps(plan)],timeout=10,capture_output=True)
        self.assertEqual(child.returncode,71,child.stderr.decode(errors='replace'))
        self.assertEqual(json.loads((self.receipt_dir/'receipt.json').read_text()),plan)
        self.assertFalse(self.live.exists())
        self.assertEqual(self.payload.read_bytes(),b'original fixture bytes')
        child=subprocess.run(base+['restore','{}'],timeout=10,capture_output=True)
        self.assertEqual(child.returncode,71,child.stderr.decode(errors='replace'))
        self.assertEqual(self.live.stat().st_ino,self.payload.stat().st_ino)
        self.assertEqual(self.restore()['status'],'restored')
        self.assertEqual(self.restore()['status'],'already_restored')
        self.assertEqual(self.live.read_bytes(),b'original fixture bytes')
        self.assertFalse(self.payload.exists())

    def test_wal_reader_does_not_prove_quiescence(self):
        # A writer reservation can coexist with an older reader; do not move any photo.
        with sqlite3.connect(self.db) as setup:
            self.assertEqual(setup.execute('PRAGMA journal_mode=WAL').fetchone()[0],'wal')
        reader=sqlite3.connect(self.db,isolation_level=None)
        try:
            reader.execute('BEGIN')
            reader.execute('SELECT * FROM task_photos').fetchall()
            self.assertTrue(reader.in_transaction)
            self.assertEqual(self.plan()['key'],self.key)
            self.assertTrue(reader.in_transaction)
            self.assertTrue(self.live.exists())
            self.assertFalse(self.receipt_dir.exists())
        finally:
            reader.rollback();reader.close()

    def test_disabled_scope_permissions_and_approval(self):
        with patch.dict(os.environ,{'SHELTER_PHOTO_RECOVERY_ENABLED':'0'}),self.assertRaises(ValueError):self.plan()
        with patch.dict(os.environ,{'SHELTER_DB_PATH':str(self.db)+'-other'}),self.assertRaises(ValueError):self.plan()
        with patch.dict(os.environ,{'SHELTER_PHOTO_RECOVERY_OFFLINE_ACK':'0'}),self.assertRaises(ValueError):self.plan()
        with patch.dict(os.environ,{'SHELTER_PHOTO_BUCKET':'remote'}),self.assertRaises(ValueError):self.plan()
        with self.assertRaises(ValueError):quarantine_local_photo(self.db,self.root,self.plan())
        self.root.chmod(0o755)
        with self.assertRaises(ValueError):self.plan()
        self.assertFalse(self.receipt_dir.exists())

    def test_quarantine_dir_symlink_rejected(self):
        outside=Path(self.temp.name)/'outside';outside.mkdir(mode=0o700)
        (self.root/'.photo-quarantine').symlink_to(outside,target_is_directory=True)
        with self.assertRaises(OSError):self.move(self.plan())
        self.assertEqual(list(outside.iterdir()),[]);self.assertTrue(self.live.exists())


if __name__=='__main__':unittest.main()
