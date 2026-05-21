import os

from ciphers.aes import AESCipher
from core.key_manager import retrieve_key, store_key
from core.tamper import generate_hmac, verify_hmac
from steganography.lsb import embed, extract

_CIPHERS = {"aes": AESCipher}


def _get_cipher(name):
    if name not in _CIPHERS:
        raise ValueError(f"Unsupported cipher: {name!r}. Available: {sorted(_CIPHERS)}")
    return _CIPHERS[name]()


def encode(message, image_path, output_path, cipher="aes"):
    if not os.path.exists(image_path):
        raise FileNotFoundError(f"Input image not found: {image_path}")

    engine = _get_cipher(cipher)
    key = engine.generate_key()
    ciphertext, iv = engine.encrypt(message, key)
    embed(image_path, ciphertext, output_path, key)

    image_hmac = generate_hmac(output_path, key)
    token = store_key(key, iv, hmac=image_hmac)
    return {"token": token, "output_path": output_path, "hmac": image_hmac}


def decode(image_path, token, cipher="aes"):
    if not os.path.exists(image_path):
        raise FileNotFoundError(f"Stego-image not found: {image_path}")

    creds = retrieve_key(token)
    key, iv = creds["key"], creds["iv"]
    stored_hmac = creds.get("hmac")

    tampered = False
    if stored_hmac is not None:
        tampered = not verify_hmac(image_path, key, stored_hmac)

    ciphertext = extract(image_path, key, as_bytes=True)
    engine = _get_cipher(cipher)
    message = engine.decrypt(ciphertext, key, iv)
    return {"message": message, "tampered": tampered}
