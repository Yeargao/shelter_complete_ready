"""Build-time isolated CPU adoption worker, never installs packages at request time."""
import json
import os
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
import subprocess
import sys
import venv

ROOT = Path(__file__).resolve().parent
DIRECTORY = ROOT / '.adoption-inference-venv'
PACKAGES = ('numpy', 'scipy', 'xgboost-cpu')
MARKER = 'worker-versions.json'


def pinned_versions():
    from adoption_speed import installed_xgboost_version
    if installed_xgboost_version() != '3.1.3' or version('xgboost-cpu') != '3.1.3':
        raise ValueError('CPU-only XGBoost 3.1.3 required')
    try:
        version('nvidia-nccl-cu12')
    except PackageNotFoundError:
        pass
    else:
        raise ValueError('Unexpected NVIDIA NCCL distribution')
    return {name: version(name) for name in PACKAGES}


def interpreter(directory=DIRECTORY):
    directory = Path(directory)
    if not directory.exists():
        # Development/research installations may run the existing shared worker.
        return sys.executable
    python = directory / 'bin' / 'python'
    if not python.is_file() or not os.access(python, os.X_OK) or not (directory/'pyvenv.cfg').is_file():
        raise ValueError('Incomplete adoption worker environment')
    if json.loads((directory/MARKER).read_text()) != pinned_versions():
        raise ValueError('Adoption worker version mismatch')
    # Do not resolve the executable symlink: Python needs the venv prefix.
    return str(python)


def verify(directory, expected):
    python = str(directory / 'bin' / 'python')
    probe = """
import importlib.metadata as m
import importlib.util
import json
import sys
assert sys.prefix != sys.base_prefix
actual = {name:m.version(name) for name in ('numpy','scipy','xgboost-cpu')}
assert actual == json.loads(sys.argv[1])
for name in ('pandas','sklearn'):
    assert importlib.util.find_spec(name) is None, name
for name in ('xgboost','nvidia-nccl-cu12'):
    try:
        m.version(name)
    except m.PackageNotFoundError:
        pass
    else:
        raise ValueError('Unexpected distribution: '+name)
"""
    subprocess.run([python, '-I', '-c', probe, json.dumps(expected)], check=True)
    subprocess.run([python, '-I', '-m', 'pip', 'check'], check=True)


def build(directory=DIRECTORY):
    directory = Path(directory)
    expected = pinned_versions()
    if directory.exists():
        interpreter(directory)
        verify(directory, expected)
        return
    # Keep the final venv path stable (pip entry points contain absolute paths).
    venv.EnvBuilder(with_pip=True, system_site_packages=False).create(directory)
    python = str(directory / 'bin' / 'python')
    subprocess.run([python, '-I', '-m', 'pip', 'install', '--no-cache-dir',
                    '--only-binary=:all:', '--no-deps',
                    *(name+'=='+expected[name] for name in PACKAGES)], check=True)
    verify(directory, expected)
    (directory/MARKER).write_text(json.dumps(expected, sort_keys=True))
    interpreter(directory)


if __name__ == '__main__':
    build()
