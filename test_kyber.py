from services.kyber_service import generate_kyber_keys, encrypt_aes_key, decrypt_aes_key


# Generate keys
public_key, secret_key = generate_kyber_keys()

print("Kyber Keys Generated")


# Simulate AES key
aes_key = b"this_is_sample_aes_key_32bytes!!"

# Encrypt AES key
ciphertext, shared_secret_enc = encrypt_aes_key(aes_key, public_key)

print("AES Key Encrypted Using Kyber")


# Decrypt AES key
shared_secret_dec = decrypt_aes_key(ciphertext, secret_key)

print("AES Key Decrypted Using Kyber")


# Verify secrets
if shared_secret_enc == shared_secret_dec:
    print("Kyber Encryption Successful")
else:
    print("Kyber Encryption Failed")