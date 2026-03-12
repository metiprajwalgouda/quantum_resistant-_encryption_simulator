import os
import base64
import tempfile
from flask import Blueprint, request, jsonify, send_file, after_this_request
from werkzeug.utils import secure_filename
from bson import ObjectId

from config import Config
from database.db import files_collection
from models.file_model import save_file_metadata, get_user_files
from services.file_service import encrypt_uploaded_file, decrypt_stored_file
from utils.jwt_handler import verify_token

file_routes = Blueprint("file_routes", __name__)

TEMP_DIR = Config.TEMP_DIR


def _get_token(req):
    return req.headers.get("Authorization", "").replace("Bearer ", "").strip()


# ─── Upload ───────────────────────────────────────────────────────────────────
@file_routes.route("/api/file/upload", methods=["POST"])
def upload_file():
    token = _get_token(request)
    if not token:
        return jsonify({"error": "Token missing"}), 401

    decoded = verify_token(token)
    if not decoded:
        return jsonify({"error": "Invalid token"}), 401

    user_id = decoded["user_id"]

    if "file" not in request.files:
        return jsonify({"error": "No file uploaded"}), 400

    file = request.files["file"]
    if not file.filename:
        return jsonify({"error": "Empty filename"}), 400

    filename    = secure_filename(file.filename)
    upload_path = os.path.join(TEMP_DIR, filename)

    try:
        file.save(upload_path)
        encryption_result = encrypt_uploaded_file(upload_path, filename)
    except Exception as e:
        return jsonify({"error": f"File processing failed: {str(e)}"}), 500
    finally:
        if os.path.exists(upload_path):
            os.remove(upload_path)

    metadata = {
        "user_id":        user_id,
        "filename":       filename,
        "encrypted_path": encryption_result["encrypted_file_path"],
        "backup_path":    encryption_result["backup_path"],
        "file_hash":      encryption_result["file_hash"],
        "encryption_time": encryption_result["encryption_time"],
        "encrypted_key":  base64.b64encode(encryption_result["encrypted_key"]).decode(),
        "private_key":    base64.b64encode(encryption_result["private_key"]).decode(),
    }

    try:
        saved = save_file_metadata(metadata)
    except Exception as e:
        return jsonify({"error": f"Failed to save metadata: {str(e)}"}), 500

    return jsonify({"message": "File uploaded and encrypted successfully", "data": saved}), 201


# ─── List files ───────────────────────────────────────────────────────────────
@file_routes.route("/api/file/list", methods=["GET"])
def list_files():
    token = _get_token(request)
    if not token:
        return jsonify({"error": "Token missing"}), 401

    decoded = verify_token(token)
    if not decoded:
        return jsonify({"error": "Invalid token"}), 401

    try:
        files = get_user_files(decoded["user_id"])
    except Exception as e:
        return jsonify({"error": f"Failed to retrieve files: {str(e)}"}), 500

    return jsonify({"files": files}), 200


# ─── Download ─────────────────────────────────────────────────────────────────
@file_routes.route("/api/file/download/<file_id>", methods=["GET"])
def download_file(file_id):
    token = _get_token(request)
    if not token:
        return jsonify({"error": "Token missing"}), 401

    decoded = verify_token(token)
    if not decoded:
        return jsonify({"error": "Invalid token"}), 401

    try:
        file_doc = files_collection.find_one({"_id": ObjectId(file_id)})
    except Exception:
        return jsonify({"error": "Invalid file ID"}), 400

    if not file_doc:
        return jsonify({"error": "File not found"}), 404

    if str(file_doc["user_id"]) != str(decoded["user_id"]):
        return jsonify({"error": "Unauthorized"}), 403

    try:
        encrypted_key = base64.b64decode(file_doc["encrypted_key"])
        private_key   = base64.b64decode(file_doc["private_key"])

        with tempfile.NamedTemporaryFile(delete=False, dir=TEMP_DIR, suffix=".dec") as tmp:
            output_path = tmp.name

        decrypt_stored_file(
            file_doc["encrypted_path"],
            output_path,
            encrypted_key,
            private_key,
        )
    except Exception as e:
        return jsonify({"error": f"Decryption failed: {str(e)}"}), 500

    @after_this_request
    def cleanup(response):
        try:
            os.remove(output_path)
        except Exception:
            pass
        return response

    return send_file(output_path, as_attachment=True, download_name=file_doc["filename"])


# ─── Delete ───────────────────────────────────────────────────────────────────
@file_routes.route("/api/file/delete/<file_id>", methods=["DELETE"])
def delete_file(file_id):
    token = _get_token(request)
    if not token:
        return jsonify({"error": "Token missing"}), 401

    decoded = verify_token(token)
    if not decoded:
        return jsonify({"error": "Invalid token"}), 401

    try:
        file_doc = files_collection.find_one({"_id": ObjectId(file_id)})
    except Exception:
        return jsonify({"error": "Invalid file ID"}), 400

    if not file_doc:
        return jsonify({"error": "File not found"}), 404

    if str(file_doc["user_id"]) != str(decoded["user_id"]):
        return jsonify({"error": "Unauthorized"}), 403

    for path_key in ("encrypted_path", "backup_path"):
        path = file_doc.get(path_key)
        if path and os.path.exists(path):
            try:
                os.remove(path)
            except Exception:
                pass

    files_collection.delete_one({"_id": ObjectId(file_id)})
    return jsonify({"message": "File deleted successfully"}), 200