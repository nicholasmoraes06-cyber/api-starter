# tests/integration/test_auth.py
class TestRegister:
    def test_register_success(self, client):
        response = client.post("/api/auth/register", json={
            "username": "newuser",
            "email": "newuser@example.com",
            "password": "password123"
        })
        data = response.get_json()

        assert response.status_code == 201
        assert data["user"] ["username"] == "newuser"
        assert data["user"] ["email"] == "newuser@example.com"
        assert "password_hash" not in data["user"]

    def test_register_missing_fields(self, client):
        response = client.post("/api/auth/register", json={
            "username": "newuser"
        })
        assert response.status_code == 400

    def test_register_duplicate_username(self, client, registered_user):
        response = client.post("/api/auth/register", json={
            "username": "testuser",  # Already registered in fixture
            "email": "other@example.com",
            "password": "password123"
        })
        assert response.status_code == 409

    def test_register_duplicate_email(self, client, registered_user):
        response = client.post("/api/auth/register", json={
            "username": "otheruser",
            "email": "test@example.com",  # Already registered in fixture
            "password": "password123"
        })
        assert response.status_code == 409


class TestLogin:
    def test_login_success(self, client, registered_user):
        response = client.post("/api/auth/login", json={
            "username": "testuser",
            "password": "password123"
        })
        data = response.get_json()

        assert response.status_code == 200
        assert "access_token" in data
        assert data["user"] ["username"] == "testuser"

    def test_login_wrong_password(self, client, registered_user):
        response = client.post("/api/auth/login", json={
            "username": "testuser",
            "password": "wrongpassword"
        })
        assert response.status_code == 401

    def test_login_wrong_username(self, client):
        response = client.post("/api/auth/login", json={
            "username": "nonexistent",
            "password": "password123"
        })
        assert response.status_code == 401

    def test_login_missing_fields(self, client):
        response = client.post("/api/auth/login", json={
            "username": "testuser"
        })
        assert response.status_code == 400