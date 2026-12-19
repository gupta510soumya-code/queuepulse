import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from src.db.session import engine, get_db
from src.main import app
from src.queues.models import Queue


@pytest.fixture()
def db_session():
    connection = engine.connect()
    transaction = connection.begin()
    session = Session(bind=connection, join_transaction_mode="create_savepoint")

    try:
        yield session
    finally:
        session.close()
        transaction.rollback()
        connection.close()


@pytest.fixture()
def client(db_session):
    def _override_get_db():
        yield db_session

    app.dependency_overrides[get_db] = _override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


@pytest.fixture()
def test_queue(db_session) -> Queue:
    queue = Queue(name="Test Counter", location="Platform 1")
    db_session.add(queue)
    db_session.flush()
    return queue