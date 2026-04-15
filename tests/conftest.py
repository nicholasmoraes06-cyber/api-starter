# tests/conftest.py
import sys
from pathlib import Path

# Add parent directory to Python path
sys.path.insert(0, str(Path(__file__).parent.parent))

import pytest
from app import create_app
from models import db as _db


@pytest.fixture(scope="session")
def app():
    app = create_app()
    app.config.update({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        "JWT_SECRET_KEY": "test-secret-key-that-is-long-enough-for-sha256-minimum-32-bytes",
    })
    return app


@pytest.fixture(scope="session")
def client(app):
    return app.test_client()


@pytest.fixture(scope="session")
def db(app):
    with app.app_context():
        _db.create_all()
        yield _db
        _db.drop_all()


@pytest.fixture(autouse=True)
def clean_db(db):
    """Clean all tables between tests"""
    yield
    for table in reversed(db.metadata.sorted_tables):
        db.session.execute(table.delete())
    db.session.commit()


@pytest.fixture
def registered_user(client):
    """Register a user and return the response data"""
    response = client.post("/api/auth/register", json={
        "username": "testuser",
        "email": "test@example.com",
        "password": "password123"
    })
    return response.get_json()


@pytest.fixture
def auth_token(client, registered_user):
    """Login and return the JWT token"""
    response = client.post("/api/auth/login", json={
        "username": "testuser",
        "password": "password123"
    })
    return response.get_json()["access_token"]


@pytest.fixture
def auth_headers(auth_token):
    """Return headers with JWT token"""
    return {"Authorization": f"Bearer {auth_token}"}