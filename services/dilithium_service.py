from pqcrypto.sign.ml_dsa_44 import generate_keypair, sign, verify


def generate_signature_keys():
    public_key, private_key = generate_keypair()
    return public_key, private_key


def sign_file(file_path, private_key):

    with open(file_path, "rb") as f:
        data = f.read()

    signature = sign(private_key, data)
    return signature


def verify_signature(file_path, signature, public_key):

    with open(file_path, "rb") as f:
        data = f.read()

    try:
        verify(public_key, data, signature)
        return True
    except:
        return False