import os
from pathlib import Path
import tempfile

_test_db = Path(tempfile.gettempdir()) / f"accountable-tests-{os.getpid()}.db"
os.environ['ACCOUNTABLE_DATABASE_URL'] = f"sqlite:///{_test_db.as_posix()}"

import pytest

@pytest.fixture(autouse=True)
def clean_database():
    from backend.database import engine, metadata
    from backend.seed import seed
    metadata.drop_all(engine)
    metadata.create_all(engine)
    seed()
    yield
