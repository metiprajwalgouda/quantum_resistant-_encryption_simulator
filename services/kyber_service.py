from pqcrypto.kem.ml_kem_512 import generate_keypair, encrypt, decrypt


# Generate ML-KEM public/private keys
def generate_kyber_keys():
    public_key, secret_key = generate_keypair()
    return public_key, secret_key


# Encrypt AES key using ML-KEM
def encrypt_aes_key(aes_key, public_key):
    ciphertext, shared_secret = encrypt(public_key)
    return ciphertext, shared_secret


# Decrypt AES key using ML-KEM
def decrypt_aes_key(ciphertext, secret_key):
    shared_secret = decrypt(secret_key,ciphertext)
    return shared_secret