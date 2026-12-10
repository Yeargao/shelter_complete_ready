"""Guard the lightweight cold-start path in a fresh Python interpreter."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]


class ColdStartTests(unittest.TestCase):
    def test_retired_assets_are_absent_from_current_tree(self):
        for path in ('models', 'stage2_training', 'backend/stage2_service.py',
                     'backend/occupancy_dashboard.py', 'tests/test_stage2_integration.py',
                     'tests/test_resource_coverage.py',
                     'backend/animal_needs_preview.csv',
                     'backend/enrich_animal_needs.py',
                     'backend/tools/demo_animals_baseline_manifest.json',
                     'backend/tools/reset_demo_animals_80_82.py',
                     'backend/tools/reset_showcase_tasks.py',
                     'tests/test_task_demo_reset.py'):
            self.assertFalse((ROOT / path).exists(), path)

    def test_retired_demo_assets_have_no_current_code_reference(self):
        # Repository-scoped, read-only: do not scan databases, historical docs,
        # generated graph or installed dependency trees.
        paths=subprocess.check_output(
            ['git','ls-files','-z','backend','frontend/src','tests','scripts','.github/workflows'],
            cwd=ROOT).decode().split('\0')
        names=('animal_needs_preview.csv', 'enrich_animal_needs.py', 'demo_animals_baseline_manifest.json', 'reset_demo_animals_80_82.py', 'reset_showcase_tasks.py', 'test_task_demo_reset.py', 'reset_demo_tasks')
        hits=[]
        for name in paths:
            path=ROOT/name
            if path == Path(__file__).resolve() or path.suffix not in {'.py','.ts','.tsx','.js','.jsx','.yml','.yaml','.ps1','.sh','.json'}:
                continue
            for retired in names:
                if retired in path.read_text(encoding='utf-8',errors='replace'):
                    hits.append((name,retired))
        self.assertEqual(hits,[])

    def test_health_and_login_do_not_import_prediction_or_solver_libraries(self):
        with tempfile.TemporaryDirectory() as directory:
            env={**os.environ,'SHELTER_DB_PATH':str(Path(directory)/'startup.sqlite3'),
                 'SHELTER_UPLOAD_DIR':str(Path(directory)/'uploads'),
                 'SHELTER_MODEL_MODE':'demo','SHELTER_AUTH_PASSWORDS':'',
                 'ADOPTION_EXPERIMENTAL_ENABLED':'0','SHELTER_BIFOR_ENABLED':'0',
                 'LLM_ENABLED':'0','PYTHONDONTWRITEBYTECODE':'1'}
            script="""
import sys
sys.path.insert(0, 'backend')
import main
from fastapi.testclient import TestClient
with TestClient(main.app) as client:
    health=client.get('/healthz')
    assert health.status_code==200, health.text
    assert health.json()['status']=='ok'
    login=client.post('/api/auth/login',json={'password':'01'})
    assert login.status_code==200,login.text
    assert login.json()['role']=='manager'
    assert client.post('/api/auth/login',json={'password':'wrong'}).status_code==401
    headers={'Authorization':'Bearer '+login.json()['token']}
    overview=client.get('/api/schedule/overview',headers=headers)
    assert overview.status_code==200,overview.text
    usage=client.get('/api/llm/usage',headers=headers)
    assert usage.status_code==200,usage.text
    assert health.json()['health_catboost']==health.json()['adoption_catboost']==health.json()['occupancy_catboost']=='retired'
    staff_login=client.post('/api/auth/login',json={'password':'02'})
    assert staff_login.status_code==200,staff_login.text
    staff={'Authorization':'Bearer '+staff_login.json()['token']}
    routes=(
        ('POST','/api/health/assess?animal_id=1',403),
        ('GET','/api/health/batch',410),
        ('POST','/api/adoption/predict?animal_id=1',403),
        ('GET','/api/occupancy/forecast?days=30',410),
        ('GET','/api/resources/animal-needs',410),
        ('GET','/api/resources/needs-forecast?days=30',410),
        ('GET','/api/model/evaluation',410),
        ('GET','/api/stage2/counts',410),
        ('GET','/api/stage2/evaluation',410),
        ('POST','/api/stage2/answer',410),
        ('GET','/api/stage2/animal/1/risks',410),
        ('GET','/api/demo/snapshot',410),
        ('POST','/api/demo/reset',403),
        ('POST','/api/demo/reset/A',403),
        ('POST','/api/demo/reset/a',403),
        ('POST','/api/tasks/reset-pending',403),
    )
    with main.connect() as db: before=tuple(db.iterdump())
    for method,path,staff_status in routes:
        assert client.request(method,path).status_code==401,(method,path)
        response=client.request(method,path,headers=headers)
        assert response.status_code==410,(path,response.text)
        response=client.request(method,path,headers=staff)
        assert response.status_code==staff_status,(path,response.text)
    with main.connect() as db: assert tuple(db.iterdump())==before
    paths=main.app.openapi()['paths']
    assert not any(p.startswith(('/api/stage2/','/api/occupancy/')) for p in paths)
    assert {p for p in paths if p.startswith('/api/adoption/')}=={'/api/adoption/questionnaire','/api/adoption/recommendations','/api/adoption/browse','/api/adoption/criteria-preview','/api/adoption/browse-page','/api/adoption/analysis/{animal_id}'}
    assert client.get('/api/adoption/analysis/1').status_code==401
    assert client.get('/api/adoption/analysis/1',headers=staff).status_code==403
    assert client.get('/api/adoption/analysis/1',headers=headers).status_code==503
    assert client.get('/api/adoption/questionnaire',headers=headers).status_code==503
    assert client.get('/api/adoption/questionnaire',headers=staff).status_code==403
    assert client.post('/api/adoption/recommendations',headers=headers,json={'questionnaire_version':'unverified','answers':{'1':3}}).status_code==503
    assert client.post('/api/adoption/browse',headers=headers,json={'query':'dog'}).status_code==503
    assert client.post('/api/adoption/browse',headers=staff,json={'query':'dog'}).status_code==403
    assert client.post('/api/adoption/browse',json={'query':'dog'}).status_code==401
    with main.connect() as db: preview_before=tuple(db.iterdump())
    for auth,status in ((headers,503),(staff,403),({},401)):
        response=client.post('/api/adoption/browse-page',headers=auth,json={'snapshot_id':'0'*48,'page':{}})
        assert response.status_code==status,(status,response.text)
    for auth,status in ((headers,503),(staff,403),({},401)):
        response=client.post('/api/adoption/criteria-preview',headers=auth,json={'criteria_text':'打過針且狗'})
        assert response.status_code==status,(status,response.text)
    with main.connect() as db: assert tuple(db.iterdump())==preview_before
    assert client.get('/api/animals/bifor/status',headers=headers).json()['enabled'] is False
    assert client.get('/api/animals/bifor/status',headers=staff).status_code==403
    assert client.get('/api/animals/bifor/status').status_code==401
    assert '/api/model/evaluation' not in paths
    assert not any(p.startswith('/api/demo/') or p=='/api/tasks/reset-pending' for p in paths)
    assert '/api/agent/care-guide' in paths
    assert '/api/schedule/overview' in paths
heavy=('torch','torchvision','numpy','pandas','catboost','ortools','google.genai','lightgbm','sklearn','xgboost','onnxruntime','ctranslate2','sentencepiece')
loaded=[name for name in heavy if name in sys.modules]
assert not loaded, loaded
assert 'stage2_service' not in sys.modules
assert 'occupancy_dashboard' not in sys.modules
assert not hasattr(main,'optional_model')
"""
            result=subprocess.run([sys.executable,'-c',script],cwd=ROOT,env=env,
                                  capture_output=True,text=True,timeout=90)
            self.assertEqual(result.returncode,0,result.stdout+result.stderr)


if __name__=='__main__':
    unittest.main()
