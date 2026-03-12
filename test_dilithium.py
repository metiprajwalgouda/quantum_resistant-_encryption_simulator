from services.dilithium_service import generate_signature_keys, sign_file, verify_signature

file_path = "../sample.txt"

public_key, private_key = generate_signature_keys()

print("Dilithium Keys Generated")

signature = sign_file(file_path, private_key)

print("File Signed Successfully")

valid = verify_signature(file_path, signature, public_key)

if valid:
    print("Signature Verification Successful")
else:
    print("Signature Verification Failed")