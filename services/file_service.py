import os
import shutil
import time
import hashlib

from config import Config
from services.aes_service import encrypt_file, decrypt_file
from services.kyber_service import generate_kyber_keys, encrypt_aes_key, decrypt_aes_key


def generate_file_hash(file_path: str) -> str:
    sha256 = hashlib.sha256()
    with open(file_path, "rb") as f:
        while chunk := f.read(4096):
            sha256.update(chunk)
    return sha256.hexdigest()


def encrypt_uploaded_file(input_file_path: str, filename: str) -> dict:
    start_time = time.time()

    encrypted_path = os.path.join(Config.STORAGE_FOLDER, filename + ".enc")

    public_key, private_key     = generate_kyber_keys()
    ciphertext, shared_secret   = encrypt_aes_key(None, public_key)
    aes_key                     = shared_secret[:32]

    encrypt_file(input_file_path, encrypted_path, aes_key)

    backup_path = os.path.join(Config.BACKUP_FOLDER, filename + ".enc")
    shutil.copy(encrypted_path, backup_path)

    file_hash      = generate_file_hash(encrypted_path)
    encryption_time = round(time.time() - start_time, 4)

    return {
        "encrypted_file_path": encrypted_path,
        "backup_path":         backup_path,
        "encrypted_key":       ciphertext,
        "private_key":         private_key,
        "file_hash":           file_hash,
        "encryption_time":     encryption_time,
    }


def decrypt_stored_file(encrypted_file_path: str, output_path: str,
                        ciphertext: bytes, private_key: bytes) -> bool:
    shared_secret = decrypt_aes_key(ciphertext, private_key)
    aes_key       = shared_secret[:32]
    decrypt_file(encrypted_file_path, output_path, aes_key)
    return True