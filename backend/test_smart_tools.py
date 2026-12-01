"""Focused tests of deterministic helpers; run against a disposable in-memory DB."""
import sqlite3
import unittest
from smart_tools import report

class SmartToolsTest(unittest.TestCase):
    def setUp(self):
        self.db=sqlite3.connect(':memory:')
        self.db.row_factory=sqlite3.Row
        self.db.execute('CREATE TABLE animals(id INTEGER,name TEXT,is_active INTEGER,health_status TEXT,species TEXT)')
        self.db.execute("INSERT INTO animals VALUES (1,'A',1,'unknown','dog'),(2,'B',0,'healthy','cat')")
    def tearDown(self):
        self.db.close()
    def test_current_health_excludes_exited(self):
        self.assertEqual(report(self.db,'health','2026-11-01','2026-11-28')['rows'],[{'label':'unknown','value':1}])

if __name__=='__main__':
    unittest.main()
