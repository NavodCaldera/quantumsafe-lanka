import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from advisor import load_kb  # noqa: E402
from advisor.demo import load_cases  # noqa: E402


@pytest.fixture(scope="session")
def kb():
    return load_kb()


@pytest.fixture(scope="session")
def cases(kb):
    return {c["id"]: c for c in load_cases(kb)}
