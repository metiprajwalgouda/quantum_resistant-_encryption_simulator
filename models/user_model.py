import bcrypt
from database.db import users_collection


def create_user(username, email, password, role="user"):
    """Insert a new user. Returns True on success, False if email already exists."""

    if users_collection.find_one({"email": email}):
        return False

    hashed_pw = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt())

    users_collection.insert_one({
        "username": username,
        "email": email,
        "password": hashed_pw,
        "role": role,
    })
    return True


def authenticate_user(email, password):
    """Return the user document if credentials are valid, else None."""

    user = users_collection.find_one({"email": email})
    if not user:
        return None

    stored_pw = user["password"]
    # Guard: if accidentally stored as str, re-encode
    if isinstance(stored_pw, str):
        stored_pw = stored_pw.encode("utf-8")

    if bcrypt.checkpw(password.encode("utf-8"), stored_pw):
        return user

    return None