import hashlib
import hmac
import os


def _coerce_secret(secret_key):
    if isinstance(secret_key, str):
        return secret_key.encode("utf-8")
    if isinstance(secret_key, (bytes, bytearray)):
        return bytes(secret_key)
    raise TypeError("secret_key must be bytes or str")


def generate_hmac(image_path, secret_key):
    if not os.path.exists(image_path):
        raise FileNotFoundError(f"Image not found: {image_path}")

    secret = _coerce_secret(secret_key)
    with open(image_path, "rb") as f:
        image_bytes = f.read()
    return hmac.new(secret, image_bytes, hashlib.sha256).hexdigest()


def verify_hmac(image_path, secret_key, original_hmac):
    current = generate_hmac(image_path, secret_key)
    return hmac.compare_digest(current, original_hmac)
