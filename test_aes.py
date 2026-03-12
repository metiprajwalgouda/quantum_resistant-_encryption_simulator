from services.aes_service import generate_aes_key, encrypt_file, decrypt_file

key = generate_aes_key()

input_file = "../sample.txt"
encrypted_file = "../storage/encrypted_files/sample.enc"
decrypted_file = "../decrypted_temp/sample_decrypted.txt"


encrypt_file(input_file, encrypted_file, key)

print("File Encrypted Successfully")


decrypt_file(encrypted_file, decrypted_file, key)

print("File Decrypted Successfully")