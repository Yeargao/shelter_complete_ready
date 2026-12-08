"""Distribution resolution regression tests; no native import in parent."""
import sys
import unittest
from importlib.metadata import PackageNotFoundError
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'backend'))
from adoption_speed import installed_xgboost_version, native_xgboost

class DistributionTests(unittest.TestCase):
    def check(self, installed):
        def version(name):
            if name not in installed:
                raise PackageNotFoundError(name)
            return installed[name]
        return patch('importlib.metadata.version', side_effect=version)

    def test_full_and_cpu(self):
        for name in ('xgboost','xgboost-cpu'):
            with self.subTest(name=name), self.check({name:'3.1.3'}):
                self.assertEqual(installed_xgboost_version(),'3.1.3')

    def test_missing_and_conflict_fail_closed(self):
        with self.check({}), self.assertRaises(PackageNotFoundError):
            installed_xgboost_version()
        with self.check({'xgboost':'3.1.3','xgboost-cpu':'3.1.3'}), self.assertRaises(ValueError):
            installed_xgboost_version()

    def test_native_version_mismatch(self):
        from types import SimpleNamespace
        with self.check({'xgboost-cpu':'3.1.3'}), patch.dict(sys.modules,{'xgboost':SimpleNamespace(__version__='3.1.2')}), self.assertRaises(ValueError):
            native_xgboost()

if __name__=='__main__':
    unittest.main()
