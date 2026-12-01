"""Guard the lightweight cold-start path in a fresh Python interpreter."""
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[1]


class ColdStartTests(unittest.TestCase):
    def test_retired_model_assets_are_absent_from_current_tree(self):
        for path in ('models', 'stage2_training', 'backend/stage2_service.py',
                     'backend/occupancy_dashboard.py', 'tests/test_stage2_integration.py',
                     'tests/test_resource_coverage.py'):
            self.assertFalse((ROOT / path).exists(), path)

    def test_health_and_login_do_not_import_prediction_or_solver_libraries(self):
        with tempfile.TemporaryDirectory() as directory:
            env={**os.environ,'SHELTER_DB_PATH':str(Path(directory)/'startup.sqlite3'),
                 'SHELTER_UPLOAD_DIR':str(Path(directory)/'uploads'),
                 'SHELTER_MODEL_MODE':'demo','SHELTER_AUTH_PASSWORDS':'',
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
    assert not any(p.startswith(('/api/stage2/','/api/occupancy/','/api/adoption/')) for p in paths)
    assert '/api/model/evaluation' not in paths
    assert '/api/agent/care-guide' in paths
    assert '/api/schedule/overview' in paths
heavy=('numpy','pandas','catboost','ortools','google.genai','lightgbm','sklearn')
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
