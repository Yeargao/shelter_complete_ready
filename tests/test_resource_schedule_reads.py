"""SQLite query parity, role scoping, no photo selection for pure computation."""
from contextlib import closing
from pathlib import Path
import sqlite3
import sys
import unittest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
from resource_schedule_reads import population_animals,overview_animals,schedule_tasks

DAYS=['2026-12-08','2026-12-09']
CATALOG={'基礎驅蟲':None,'照護':None}

class ScheduleReadTests(unittest.TestCase):
    def setUp(self):
        self.db=sqlite3.connect(':memory:');self.addCleanup(self.db.close)
        self.db.row_factory=sqlite3.Row
        self.db.executescript('''CREATE TABLE animals(id INTEGER PRIMARY KEY,name TEXT,health_status TEXT,intake_date TEXT,dewormed TEXT,sterilized TEXT,is_active INTEGER,species TEXT,breed TEXT,age_months INTEGER,food_grams_per_day REAL,routine_care_hours_per_day REAL,photo_url TEXT);
        CREATE TABLE weekly_tasks(task_id TEXT PRIMARY KEY,animal_id INTEGER,label TEXT,day TEXT,earliest TEXT,staff_id INTEGER,priority INTEGER);''')
        self.db.executemany('INSERT INTO animals VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?)',[(1,'one','healthy','2026-11-01','no','yes',1,'dog','mixed',12,300,.5,'X'*100000),(2,'two','injured','2026-11-02','yes','no',1,'cat',None,None,None,None,'Y'*100000),(3,'inactive','healthy','2026-11-03','yes','yes',0,'dog',None,5,200,.25,'Z'*100000)])
        self.db.executemany('INSERT INTO weekly_tasks VALUES(?,?,?,?,?,?,?)',[("a",1,'基礎驅蟲',DAYS[0],DAYS[0],1,0),("b",2,'照護',DAYS[1],DAYS[0],2,1),("c",1,'照護',None,DAYS[0],None,2),("d",3,'照護',DAYS[0],DAYS[0],1,2),("e",2,'照護','2026-12-10',DAYS[0],1,0),("f",2,'retired',DAYS[0],DAYS[0],1,0)])
    def original(self):
        marks=','.join('?' for _ in CATALOG)
        tasks=[dict(r) for r in self.db.execute(f'''SELECT t.*, a.name AS animal_name, a.is_active,a.species,a.breed,a.age_months,a.health_status,a.photo_url,a.intake_date FROM weekly_tasks t JOIN animals a ON a.id=t.animal_id WHERE t.label IN ({marks}) AND (t.day BETWEEN ? AND ? OR (t.day IS NULL AND t.earliest<=?)) ORDER BY t.priority,t.task_id''',(*CATALOG,DAYS[0],DAYS[-1],DAYS[-1]))]
        for task in tasks:
            if task['label']=='基礎驅蟲':task['priority']=3
        return sorted(tasks,key=lambda task:(task['priority'],task['task_id']))
    def test_display_unchanged(self):
        self.assertEqual(schedule_tasks(self.db,DAYS,CATALOG),self.original())
    def test_compute_parity_without_photo(self):
        expected=[{**r,'photo_url':None} for r in self.original()]
        self.assertEqual(schedule_tasks(self.db,DAYS,CATALOG,include_photo=False),expected)
    def test_staff_scope_before_photo_selection(self):
        for sid in (1,2,999):
            self.assertEqual(schedule_tasks(self.db,DAYS,CATALOG,staff_id=sid),[r for r in self.original() if r['staff_id']==sid])
    def test_population_projection(self):
        old=[dict(r) for r in self.db.execute('SELECT * FROM animals WHERE is_active=1')]
        fields=('id','name','health_status','intake_date','dewormed','sterilized')
        self.assertEqual(population_animals(self.db),[{k:r[k] for k in fields} for r in old])
    def test_overview_projection_keeps_null_and_count(self):
        self.assertEqual(overview_animals(self.db),[{'food_grams_per_day':300,'routine_care_hours_per_day':.5},{'food_grams_per_day':None,'routine_care_hours_per_day':None}])
    def test_sql_never_reads_photo_for_computation(self):
        def deny_photo(action,table,column,*_):
            if action==sqlite3.SQLITE_READ and table=='animals' and column=='photo_url':return sqlite3.SQLITE_DENY
            return sqlite3.SQLITE_OK
        self.db.set_authorizer(deny_photo)
        population_animals(self.db);overview_animals(self.db)
        schedule_tasks(self.db,DAYS,CATALOG,include_photo=False)
        with self.assertRaises(sqlite3.DatabaseError):schedule_tasks(self.db,DAYS,CATALOG)

if __name__=='__main__':unittest.main(verbosity=2)
