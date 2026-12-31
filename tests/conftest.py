import os

import pytest

os.environ.setdefault(
    "DISPATCHLAB_DATABASE_URL",
    "postgresql+psycopg://dispatchlab:dispatchlab@localhost:5432/dispatchlab",
)
os.environ.setdefault("DISPATCHLAB_API_KEY", "test-api-key")
os.environ.setdefault("DISPATCHLAB_ALLOW_INSECURE_DEV_URLS", "true")
os.environ.setdefault("DISPATCHLAB_DEV_DESTINATION_HOSTS", "localhost,simulator")


@pytest.fixture(autouse=True)
def clean_database():
    import app.models  # noqa: F401
    from app.database.database import Base, engine

    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
