from services.file_service import encrypt_uploaded_file, decrypt_stored_file


input_file = "../sample.txt"
filename = "sample_file"

result = encrypt_uploaded_file(input_file, filename)

print("File Encrypted Successfully")
print("Encryption Time:", result["encryption_time"])


decrypt_stored_file(
    result["encrypted_file_path"],
    "../decrypted_temp/sample_decrypted.txt",
    result["encrypted_key"],
    result["private_key"]
)

print("File Decrypted Successfully")