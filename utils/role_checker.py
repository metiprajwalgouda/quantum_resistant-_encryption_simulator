from functools import wraps
from flask import request, jsonify
from utils.jwt_handler import verify_token


def role_required(required_role):

    def decorator(func):

        @wraps(func)
        def wrapper(*args, **kwargs):

            token = request.headers.get("Authorization")

            if not token:
                return jsonify({"error": "Token missing"}), 401

            token = token.replace("Bearer ", "")

            decoded = verify_token(token)

            if not decoded:
                return jsonify({"error": "Invalid token"}), 401

            if decoded["role"] != required_role:
                return jsonify({"error": "Access denied"}), 403

            return func(*args, **kwargs)

        return wrapper

    return decorator