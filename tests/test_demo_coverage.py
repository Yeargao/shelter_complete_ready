import sys,sqlite3,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
from audit_demo_coverage import audit

class CoverageTests(unittest.TestCase):
    def setUp(self):
        self.db=sqlite3.connect(':memory:');self.db.execute('CREATE TABLE animals(id INTEGER PRIMARY KEY,species TEXT)')
        self.db.executemany('INSERT INTO animals VALUES (?,?)',[(i,'dog' if i<=41 else 'cat') for i in range(1,81)])
    def tearDown(self):self.db.close()
    def test_coverage_no_fabricated_ready(self):
        before=list(self.db.iterdump());rows,s=audit(self.db,list(range(1,81)))
        self.assertEqual(len(rows),160);self.assertEqual(s['status_counts'],{'READY':0,'N/A':39,'BLOCKED':121})
        self.assertFalse(s['all_model_acceptance']);self.assertEqual(list(self.db.iterdump()),before)
    def test_missing_and_unexpected(self):
        self.db.execute('DELETE FROM animals WHERE id=1');self.db.execute("INSERT INTO animals VALUES(81,'dog')")
        rows,s=audit(self.db,list(range(1,81)));self.assertEqual(s['missing_ids'],[1]);self.assertEqual(s['unexpected_ids'],[81]);self.assertEqual(sum(x['animal_id']==1 and x['status']=='BLOCKED' for x in rows),2)
    def test_invalid_original_id_manifest(self):
        for ids in (list(range(1,80)),[1]*80,[True]+list(range(2,81))):
            with self.assertRaises(ValueError):audit(self.db,ids)
    def test_unknown_species(self):
        self.db.execute("UPDATE animals SET species='unknown' WHERE id=80")
        rows,s=audit(self.db,list(range(1,81)));self.assertEqual(s['status_counts']['N/A'],38);self.assertEqual(s['status_counts']['BLOCKED'],122)

if __name__=='__main__':unittest.main()
