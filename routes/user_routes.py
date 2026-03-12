from flask import Blueprint, request, jsonify
from bson import ObjectId
import bcrypt

from database.db import users_collection, files_collection
from utils.jwt_handler import generate_token, verify_token

user_routes = Blueprint("user_routes", __name__)


# ─── Register ─────────────────────────────────────────────────────────────────
@user_routes.route("/api/user/register", methods=["POST"])
def register():
    try:
        data = request.get_json(silent=True) or {}

        # FIX: Accept both 'username' and 'name' so old & new frontend work
        username = (data.get("username") or data.get("name") or "").strip()
        email    = (data.get("email") or "").strip()
        password = data.get("password") or ""

        if not username or not email or not password:
            return jsonify({"error": "All fields required"}), 400

        if users_collection.find_one({"email": email}):
            return jsonify({"error": "User already exists"}), 400

        hashed_pw = bcrypt.hashpw(password.encode(), bcrypt.gensalt())

        users_collection.insert_one({
            "username": username,
            "email":    email,
            "password": hashed_pw,
            "role":     "user",
        })

        return jsonify({"message": "User registered successfully"}), 201

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ─── Login ────────────────────────────────────────────────────────────────────
@user_routes.route("/api/user/login", methods=["POST"])
def login():
    try:
        data = request.get_json(silent=True) or {}

        email    = (data.get("email") or "").strip()
        password = data.get("password") or ""

        if not email or not password:
            return jsonify({"error": "Email and password required"}), 400

        user = users_collection.find_one({"email": email})
        if not user:
            return jsonify({"error": "Invalid credentials"}), 401

        stored_pw = user["password"]
        if isinstance(stored_pw, str):
            stored_pw = stored_pw.encode()

        if not bcrypt.checkpw(password.encode(), stored_pw):
            return jsonify({"error": "Invalid credentials"}), 401

        token = generate_token(str(user["_id"]), user.get("role", "user"))

        return jsonify({
            "token":    token,
            "username": user.get("username", user.get("name", "")),
            "role":     user.get("role", "user"),
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ─── Profile ──────────────────────────────────────────────────────────────────
@user_routes.route("/api/user/profile", methods=["GET"])
def get_profile():
    try:
        token = request.headers.get("Authorization", "").replace("Bearer ", "").strip()
        decoded = verify_token(token)
        if not decoded:
            return jsonify({"error": "Invalid token"}), 401

        user = users_collection.find_one({"_id": ObjectId(decoded["user_id"])})
        if not user:
            return jsonify({"error": "User not found"}), 404

        file_count = files_collection.count_documents({"user_id": decoded["user_id"]})

        return jsonify({
            "username":   user.get("username", user.get("name", "")),
            "email":      user.get("email", ""),
            "role":       user.get("role", "user"),
            "file_count": file_count,
            "created_at": str(user["_id"].generation_time),
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ─── Update profile ───────────────────────────────────────────────────────────
@user_routes.route("/api/user/profile/update", methods=["PUT"])
def update_profile():
    try:
        token = request.headers.get("Authorization", "").replace("Bearer ", "").strip()
        decoded = verify_token(token)
        if not decoded:
            return jsonify({"error": "Invalid token"}), 401

        data     = request.get_json(silent=True) or {}
        new_name = data.get("username", data.get("name", "")).strip()
        if not new_name:
            return jsonify({"error": "Username cannot be empty"}), 400

        users_collection.update_one(
            {"_id": ObjectId(decoded["user_id"])},
            {"$set": {"username": new_name}},
        )
        return jsonify({"message": "Profile updated successfully"})

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ─── Change password ──────────────────────────────────────────────────────────
@user_routes.route("/api/user/password/change", methods=["PUT"])
def change_password():
    try:
        token = request.headers.get("Authorization", "").replace("Bearer ", "").strip()
        decoded = verify_token(token)
        if not decoded:
            return jsonify({"error": "Invalid token"}), 401

        data             = request.get_json(silent=True) or {}
        current_password = data.get("current_password", "")
        new_password     = data.get("new_password", "")

        if not current_password or not new_password:
            return jsonify({"error": "Both current and new password required"}), 400
        if len(new_password) < 6:
            return jsonify({"error": "New password must be at least 6 characters"}), 400

        user = users_collection.find_one({"_id": ObjectId(decoded["user_id"])})
        if not user:
            return jsonify({"error": "User not found"}), 404

        stored_pw = user["password"]
        if isinstance(stored_pw, str):
            stored_pw = stored_pw.encode()

        if not bcrypt.checkpw(current_password.encode(), stored_pw):
            return jsonify({"error": "Current password is incorrect"}), 401

        users_collection.update_one(
            {"_id": ObjectId(decoded["user_id"])},
            {"$set": {"password": bcrypt.hashpw(new_password.encode(), bcrypt.gensalt())}},
        )
        return jsonify({"message": "Password changed successfully"})

    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ─── Delete account ───────────────────────────────────────────────────────────
@user_routes.route("/api/user/account/delete", methods=["DELETE"])
def delete_account():
    try:
        token = request.headers.get("Authorization", "").replace("Bearer ", "").strip()
        decoded = verify_token(token)
        if not decoded:
            return jsonify({"error": "Invalid token"}), 401

        user_id = decoded["user_id"]
        files_collection.delete_many({"user_id": user_id})
        users_collection.delete_one({"_id": ObjectId(user_id)})

        return jsonify({"message": "Account deleted successfully"})

    except Exception as e:
        return jsonify({"error": str(e)}), 500