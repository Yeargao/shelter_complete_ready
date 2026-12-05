import hashlib,json,sqlite3,sys,tempfile,unittest
from pathlib import Path
from zipfile import ZipFile
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from inspect_shelter_snapshot import inventory,model_inventory

class SnapshotTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)/'showcase.sqlite3'
        with sqlite3.connect(self.path) as c:
            c.execute('CREATE TABLE animals(id INTEGER PRIMARY KEY,species TEXT,breed TEXT,is_active INTEGER,photo_url TEXT)')
            c.executemany('INSERT INTO animals VALUES(?,?,?,?,?)',[(1,'dog','Mixed',1,None),(2,'cat',None,1,None),(3,'dog','unknown',0,None)])
    def test_read_only_and_counts(self):
        before=self.path.read_bytes();r=inventory(self.path)
        self.assertEqual(self.path.read_bytes(),before)
        self.assertEqual((r['total_animals'],r['active_animals']),(3,2))
        self.assertEqual(r['total_species'],{'dog':2,'cat':1})
        self.assertEqual(r['active_species'],{'dog':1,'cat':1})
        self.assertEqual(r['missing_or_unknown']['breed'],2)
        self.assertEqual(r['missing_or_unknown']['age_months'],3)
        self.assertFalse(r['private_adoption_bundle_proven'])
        self.assertTrue(r['quick_check_ok'])
    def test_no_implicit_active_claim(self):
        with sqlite3.connect(self.path) as c:c.execute('ALTER TABLE animals DROP COLUMN is_active')
        r=inventory(self.path);self.assertIsNone(r['active_animals']);self.assertIsNone(r['active_species'])
    def test_archive_manifest_and_tamper(self):
        p=Path(self.tmp.name)/'model.zip'
        members={'model.ubj':b'fixture-not-real-model','encoder.json':json.dumps({'columns':{'Breed1':{'1':0,'2':1}}}).encode()}
        m={'model_version':'fixture','features':['Breed1'],'xgboost_version':'fixture','sha256':{k:hashlib.sha256(v).hexdigest() for k,v in members.items()}}
        with ZipFile(p,'w') as z:
            for k,v in members.items():z.writestr(k,v)
            z.writestr('model-manifest.json',json.dumps(m))
        h=hashlib.sha256(p.read_bytes()).hexdigest();r=model_inventory(p,h)
        self.assertFalse(r['historical_demo_present']);self.assertFalse(r['golden_present']);self.assertEqual(r['encoded_category_counts'],{'Breed1':2})
        with self.assertRaises(ValueError):model_inventory(p,'0'*64)
    def test_missing_database_does_not_create_file(self):
        p=Path(self.tmp.name)/'absent.sqlite3'
        with self.assertRaises(FileNotFoundError):inventory(p)
        self.assertFalse(p.exists())

if __name__=='__main__':unittest.main()
