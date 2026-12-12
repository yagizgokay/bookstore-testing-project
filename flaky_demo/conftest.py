"""Shuffle the order of the demo tests to expose order dependence.

Applies only to tests inside flaky_demo/. The seed comes from the
FLAKY_SEED environment variable so every run is reproducible; it is printed
in the pytest header.
"""
import os
import random
from pathlib import Path

HERE = Path(__file__).parent.resolve()


def _seed():
    return int(os.environ.get('FLAKY_SEED', '0'))


def pytest_report_header(config):
    return f'flaky_demo order seed: FLAKY_SEED={_seed()}'


def pytest_collection_modifyitems(session, config, items):
    demo = [i for i in items if HERE in Path(str(i.fspath)).resolve().parents]
    if not demo:
        return
    rest = [i for i in items if i not in demo]
    random.Random(_seed()).shuffle(demo)
    items[:] = rest + demo
