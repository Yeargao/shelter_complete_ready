"""Hosted activation guard tests; actual model provisioning exercised in separate CI."""
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'backend'))
from render_showcase import activate,check_auth
from provision_render_showcase import extract_member,verify_assets
from zipfile import ZipFile

def valid():
    return {'SHELTER_RENDER_SHOWCASE':'1','SHELTER_MODEL_DEPLOYMENT_ACK':'1',
            'SHELTER_AUTH_SECRET':'a'*40,'SHELTER_AUTH_PASSWORDS':json.dumps({'1':'manager-strong-test-123','2':'worker-strong-test-456'})}
class ActivationTests(unittest.TestCase):
    def test_default_is_untouched(self):
        env={'SHELTER_DB_PATH':'original.sqlite3'}
        before=dict(env)
        self.assertFalse(activate(env))
        self.assertEqual(env,before)
    def test_auth_and_permission_guard(self):
        for change in ({'SHELTER_MODEL_DEPLOYMENT_ACK':'0'},{'SHELTER_AUTH_PASSWORDS':''},{'SHELTER_AUTH_PASSWORDS':'{"1":"01"}'},{'SHELTER_AUTH_SECRET':'local-demo-change-me'},{'SHELTER_DB_PATH':'original.sqlite3'}):
            env={**valid(),**change}
            with patch('render_showcase.verify_assets') as verify:
                with self.assertRaises(RuntimeError):activate(env)
                verify.assert_not_called()
    def test_missing_assets_no_config_mutation(self):
        with tempfile.TemporaryDirectory() as td:
            env=valid();before=dict(env)
            with self.assertRaises(FileNotFoundError):activate(env,td)
            self.assertEqual(env,before)
    def test_safe_zip_member_and_limit(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td);z=p/'nested.zip'
            with ZipFile(z,'w') as f:f.writestr('folder/f(2).zip',b'bytes')
            extract_member(z,'f(2).zip',p/'out',5)
            self.assertEqual((p/'out').read_bytes(),b'bytes')
            with self.assertRaises(ValueError):extract_member(z,'f(2).zip',p/'other',4)
            with ZipFile(z,'a') as f:f.writestr('other/f(2).zip',b'bytes')
            with self.assertRaises(ValueError):extract_member(z,'f(2).zip',p/'other',5)
    def test_corrupt_receipt(self):
        with tempfile.TemporaryDirectory() as td:
            (Path(td)/'receipt.json').write_text('{}')
            with self.assertRaises(ValueError):verify_assets(td)
if __name__=='__main__':unittest.main()
