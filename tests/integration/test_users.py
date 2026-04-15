# tests/integration/test_users.py
class TestGetCurrentUser:
    def test_get_current_user_success(self, client, auth_headers, registered_user):
        response = client.get("/api/users/me", headers=auth_headers)
        data = response.get_json()

        assert response.status_code == 200
        assert data["username"] == "testuser"
        assert data["email"] == "test@example.com"
        assert "password_hash" not in data

    def test_get_current_user_no_token(self, client):
        response = client.get("/api/users/me")
        assert response.status_code == 401

    def test_get_current_user_invalid_token(self, client):
        response = client.get("/api/users/me", headers={
            "Authorization": "Bearer invalidtoken"
        })
        assert response.status_code == 422