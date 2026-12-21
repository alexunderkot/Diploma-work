import importlib.util
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope='session')
def web_app():
    return _load('web_app', ROOT / 'web' / 'app.py')


@pytest.fixture(scope='session')
def api_app():
    return _load('api_app', ROOT / 'api' / 'app.py')