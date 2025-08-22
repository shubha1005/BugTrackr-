from flask import Blueprint, request, jsonify
from services.db import get_db
from bson import ObjectId
from datetime import datetime

db = get_db()
users_bp = Blueprint("users", __name__, url_prefix="/users")

#  Create User
@users_bp.route("", methods=["POST"])
def create_user():
    data = request.get_json()
    user = {
        "name": data.get("name"),
        "email": data.get("email"),
        "role": data.get("role", "QA"),  # default role QA
        "created_at": datetime.utcnow()
    }
    result = db.users.insert_one(user)
    user["_id"] = str(result.inserted_id)
    return jsonify(user), 201

# 🟡 Get All Users
@users_bp.route("", methods=["GET"])
def get_users():
    users = []
    for u in db.users.find():
        u["_id"] = str(u["_id"])
        users.append(u)
    return jsonify(users), 200

# 🟡 Get Single User
@users_bp.route("/<user_id>", methods=["GET"])
def get_user(user_id):
    user = db.users.find_one({"_id": ObjectId(user_id)})
    if not user:
        return jsonify({"error": "User not found"}), 404
    user["_id"] = str(user["_id"])
    return jsonify(user), 200

# 🟠 Update User
@users_bp.route("/<user_id>", methods=["PUT"])
def update_user(user_id):
    data = request.get_json()
    update_data = {k: v for k, v in data.items() if k in ["name", "email", "role"]}
    result = db.users.update_one({"_id": ObjectId(user_id)}, {"$set": update_data})
    if result.matched_count == 0:
        return jsonify({"error": "User not found"}), 404
    return jsonify({"message": "User updated"}), 200

# 🔴 Delete User
@users_bp.route("/<user_id>", methods=["DELETE"])
def delete_user(user_id):
    result = db.users.delete_one({"_id": ObjectId(user_id)})
    if result.deleted_count == 0:
        return jsonify({"error": "User not found"}), 404
    return jsonify({"message": "User deleted"}), 200
