from unittest.mock import MagicMock

import jwt
from fastapi.testclient import TestClient

from app.core.config import config
from app.core.database import get_db
from app.core.models import User
from app.core.utils import hash_password
from app.main import app


def _client_with_user(user):
    db = MagicMock()
    db.query.return_value.filter.return_value.first.return_value = user
    app.dependency_overrides[get_db] = lambda: db
    return TestClient(app)


def teardown_function():
    app.dependency_overrides.clear()


def test_login_returns_jwt():
    user = User(id=7, username="asha", role="student", email="a@x.com", password=hash_password("pw"))
    r = _client_with_user(user).post("/api/verify-user", json={"username": "asha", "password": "pw"})
    assert r.status_code == 200
    claims = jwt.decode(r.json()["token"], config.JWT_SECRET, algorithms=["HS256"])
    assert claims["sub"] == "7" and claims["role"] == "student"


def test_login_wrong_password():
    user = User(id=7, username="asha", role="student", email="a@x.com", password=hash_password("pw"))
    r = _client_with_user(user).post("/api/verify-user", json={"username": "asha", "password": "nope"})
    assert r.status_code == 401


def test_login_unknown_user_is_401_not_500():
    r = _client_with_user(None).post("/api/verify-user", json={"username": "ghost", "password": "pw"})
    assert r.status_code == 401
