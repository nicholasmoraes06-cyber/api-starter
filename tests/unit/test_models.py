# tests/unit/test_models.py
import pytest
from models import User, Item, db


class TestUserModel:
    def test_create_user(self, app, db):
        with app.app_context():
            user = User(username="john", email="john@example.com")
            user.set_password("password123")
            db.session.add(user)
            db.session.commit()

            assert user.id is not None
            assert user.username == "john"
            assert user.email == "john@example.com"

    def test_password_hashing(self, app, db):
        with app.app_context():
            user = User(username="john2", email="john2@example.com")
            user.set_password("password123")

            assert user.password_hash != "password123"
            assert user.check_password("password123") is True
            assert user.check_password("wrongpassword") is False

    def test_user_to_dict(self, app, db):
        with app.app_context():
            user = User(username="john3", email="john3@example.com")
            user.set_password("password123")
            db.session.add(user)
            db.session.commit()

            user_dict = user.to_dict()
            assert "id" in user_dict
            assert "username" in user_dict
            assert "email" in user_dict
            assert "created_at" in user_dict
            assert "password_hash" not in user_dict  # Password should not be exposed

    def test_unique_username(self, app, db):
        with app.app_context():
            user1 = User(username="duplicate", email="user1@example.com")
            user1.set_password("password123")
            db.session.add(user1)
            db.session.commit()

            user2 = User(username="duplicate", email="user2@example.com")
            user2.set_password("password123")
            db.session.add(user2)

            with pytest.raises(Exception):
                db.session.commit()
            db.session.rollback()


class TestItemModel:
    def test_create_item(self, app, db):
        with app.app_context():
            user = User(username="itemowner", email="itemowner@example.com")
            user.set_password("password123")
            db.session.add(user)
            db.session.commit()

            item = Item(name="Test Item", description="Test Description", user_id=user.id)
            db.session.add(item)
            db.session.commit()

            assert item.id is not None
            assert item.name == "Test Item"
            assert item.user_id == user.id

    def test_item_to_dict(self, app, db):
        with app.app_context():
            user = User(username="itemowner2", email="itemowner2@example.com")
            user.set_password("password123")
            db.session.add(user)
            db.session.commit()

            item = Item(name="Test Item", description="Test Description", user_id=user.id)
            db.session.add(item)
            db.session.commit()

            item_dict = item.to_dict()
            assert "id" in item_dict
            assert "name" in item_dict
            assert "description" in item_dict
            assert "user_id" in item_dict
            assert "created_at" in item_dict
            assert "updated_at" in item_dict

    def test_cascade_delete(self, app, db):
        with app.app_context():
            user = User(username="cascadeuser", email="cascade@example.com")
            user.set_password("password123")
            db.session.add(user)
            db.session.commit()

            item = Item(name="Cascade Item", user_id=user.id)
            db.session.add(item)
            db.session.commit()

            item_id = item.id
            db.session.delete(user)
            db.session.commit()

            # Item should be deleted when user is deleted
            assert db.session.get(Item, item_id) is None