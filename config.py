import os

class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "quantum-shield-secret-key-change-in-production")
    MONGO_URI = os.environ.get("MONGO_URI", "mongodb://localhost:27017")
    DB_NAME = "quantum_resistant_encryption"

    BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    STORAGE_FOLDER = os.path.join(BASE_DIR, "storage", "encrypted_files")
    BACKUP_FOLDER  = os.path.join(BASE_DIR, "backup", "encrypted_backup")
    TEMP_DIR       = os.path.join(BASE_DIR, "decrypted_temp")

    # Create folders on import so they always exist
    for _folder in (STORAGE_FOLDER, BACKUP_FOLDER, TEMP_DIR):
        os.makedirs(_folder, exist_ok=True)