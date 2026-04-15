# routes/items.py
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from models import db, Item, User

items_bp = Blueprint("items", __name__, url_prefix="/api/items")


@items_bp.route("", methods=["GET"])
@jwt_required()
def get_items():
    user_id = int(get_jwt_identity())
    items = Item.query.filter_by(user_id=user_id).all()
    return jsonify({"items": [item.to_dict() for item in items]}), 200


@items_bp.route("/<int:item_id>", methods=["GET"])
@jwt_required()
def get_item(item_id):
    user_id = int(get_jwt_identity())
    item = Item.query.filter_by(id=item_id, user_id=user_id).first()
    
    if not item:
        return jsonify({"error": "Item not found"}), 404
    
    return jsonify(item.to_dict()), 200


@items_bp.route("", methods=["POST"])
@jwt_required()
def create_item():
    user_id = int(get_jwt_identity())
    data = request.get_json()
    
    if not data or not data.get("name"):
        return jsonify({"error": "'name' field is required"}), 400
    
    item = Item(
        name=data["name"],
        description=data.get("description", ""),
        user_id=user_id,
    )
    
    db.session.add(item)
    db.session.commit()
    
    return jsonify(item.to_dict()), 201


@items_bp.route("/<int:item_id>", methods=["PUT"])
@jwt_required()
def update_item(item_id):
    user_id = int(get_jwt_identity())
    item = Item.query.filter_by(id=item_id, user_id=user_id).first()
    
    if not item:
        return jsonify({"error": "Item not found"}), 404
    
    data = request.get_json()
    item.name = data.get("name", item.name)
    item.description = data.get("description", item.description)
    
    db.session.commit()
    
    return jsonify(item.to_dict()), 200


@items_bp.route("/<int:item_id>", methods=["DELETE"])
@jwt_required()
def delete_item(item_id):
    user_id = int(get_jwt_identity())
    item = Item.query.filter_by(id=item_id, user_id=user_id).first()
    
    if not item:
        return jsonify({"error": "Item not found"}), 404
    
    db.session.delete(item)
    db.session.commit()
    
    return jsonify({"message": "Item deleted successfully"}), 200