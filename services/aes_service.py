import os
from Crypto.Cipher import AES
from Crypto.Random import get_random_bytes


# Generate AES-256 key
def generate_aes_key():
    return get_random_bytes(32)   # 256-bit key


# Encrypt file
def encrypt_file(input_path, output_path, key):

    cipher = AES.new(key, AES.MODE_GCM)

    with open(input_path, "rb") as f:
        data = f.read()

    ciphertext, tag = cipher.encrypt_and_digest(data)

    with open(output_path, "wb") as f:
        f.write(cipher.nonce)
        f.write(tag)
        f.write(ciphertext)

    return True


# Decrypt file
def decrypt_file(input_path, output_path, key):

    with open(input_path, "rb") as f:
        nonce = f.read(16)
        tag = f.read(16)
        ciphertext = f.read()

    cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)

    data = cipher.decrypt_and_verify(ciphertext, tag)

    with open(output_path, "wb") as f:
        f.write(data)

    return True