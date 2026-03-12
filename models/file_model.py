import base64
from database.db import files_collection


def save_file_metadata(data):

    result = files_collection.insert_one(data)

    data["_id"] = str(result.inserted_id)

    return data


def get_user_files(user_id):

    files = list(files_collection.find({"user_id": user_id}))

    for file in files:

        file["_id"] = str(file["_id"])

        # convert bytes fields to safe strings
        if "encrypted_key" in file and isinstance(file["encrypted_key"], bytes):
            file["encrypted_key"] = base64.b64encode(file["encrypted_key"]).decode()

        if "private_key" in file and isinstance(file["private_key"], bytes):
            file["private_key"] = base64.b64encode(file["private_key"]).decode()

    return files