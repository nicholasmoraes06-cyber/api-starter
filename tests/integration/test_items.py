# tests/integration/test_items.py

class TestGetItems:
    def test_get_items_success(self, client, auth_headers):
        response = client.get("/api/items", headers=auth_headers)
        data = response.get_json()

        assert response.status_code == 200
        assert "items" in data
        assert isinstance(data["items"], list)

    def test_get_items_no_token(self, client):
        response = client.get("/api/items")
        assert response.status_code == 401

    def test_get_items_structure(self, client, auth_headers):
        create_response = client.post("/api/items", json={"name": "My Item"}, headers=auth_headers)
        assert create_response.status_code == 201

        response = client.get("/api/items", headers=auth_headers)
        data = response.get_json()

        assert response.status_code == 200
        assert "items" in data
        assert isinstance(data["items"], list)
        assert len(data["items"]) >= 1


class TestGetSingleItem:
    def test_get_item_success(self, client, auth_headers):
        create_response = client.post("/api/items", json={"name": "Test Item"}, headers=auth_headers)
        item_id = create_response.get_json()["id"]

        response = client.get(f"/api/items/{item_id}", headers=auth_headers)
        data = response.get_json()

        assert response.status_code == 200
        assert data["name"] == "Test Item"

    def test_get_item_not_found(self, client, auth_headers):
        response = client.get("/api/items/9999", headers=auth_headers)
        assert response.status_code == 404

    def test_get_item_no_token(self, client):
        response = client.get("/api/items/1")
        assert response.status_code == 401


class TestCreateItem:
    def test_create_item_success(self, client, auth_headers):
        response = client.post("/api/items", json={
            "name": "New Item",
            "description": "Item description"
        }, headers=auth_headers)
        data = response.get_json()

        assert response.status_code == 201
        assert data["name"] == "New Item"
        assert data["description"] == "Item description"

    def test_create_item_missing_name(self, client, auth_headers):
        response = client.post("/api/items", json={
            "description": "No name item"
        }, headers=auth_headers)
        assert response.status_code == 400

    def test_create_item_no_token(self, client):
        response = client.post("/api/items", json={"name": "Item"})
        assert response.status_code == 401


class TestUpdateItem:
    def test_update_item_success(self, client, auth_headers):
        create_response = client.post("/api/items", json={"name": "Old Name"}, headers=auth_headers)
        item_id = create_response.get_json()["id"]

        response = client.put(f"/api/items/{item_id}", json={
            "name": "New Name",
            "description": "New Description"
        }, headers=auth_headers)
        data = response.get_json()

        assert response.status_code == 200
        assert data["name"] == "New Name"
        assert data["description"] == "New Description"

    def test_update_item_not_found(self, client, auth_headers):
        response = client.put("/api/items/9999", json={"name": "New Name"}, headers=auth_headers)
        assert response.status_code == 404

    def test_update_item_no_token(self, client):
        response = client.put("/api/items/1", json={"name": "New Name"})
        assert response.status_code == 401


class TestDeleteItem:
    def test_delete_item_success(self, client, auth_headers):
        create_response = client.post("/api/items", json={"name": "To Delete"}, headers=auth_headers)
        item_id = create_response.get_json()["id"]

        response = client.delete(f"/api/items/{item_id}", headers=auth_headers)
        assert response.status_code == 200

        get_response = client.get(f"/api/items/{item_id}", headers=auth_headers)
        assert get_response.status_code == 404

    def test_delete_item_not_found(self, client, auth_headers):
        response = client.delete("/api/items/9999", headers=auth_headers)
        assert response.status_code == 404

    def test_delete_item_no_token(self, client):
        response = client.delete("/api/items/1")
        assert response.status_code == 401