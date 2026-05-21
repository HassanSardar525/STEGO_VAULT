import os

from cryptography.hazmat.primitives import padding
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

from .base_cipher import BaseCipher

KEY_SIZE = 32
IV_SIZE = 16
BLOCK_SIZE = 128


class AESCipher(BaseCipher):
    @staticmethod
    def generate_key():
        return os.urandom(KEY_SIZE)

    def encrypt(self, message, key):
        if isinstance(message, str):
            message = message.encode("utf-8")
        if len(key) != KEY_SIZE:
            raise ValueError(f"AES-256 requires a {KEY_SIZE}-byte key")

        iv = os.urandom(IV_SIZE)
        padder = padding.PKCS7(BLOCK_SIZE).padder()
        padded = padder.update(message) + padder.finalize()

        encryptor = Cipher(algorithms.AES(key), modes.CBC(iv)).encryptor()
        ciphertext = encryptor.update(padded) + encryptor.finalize()
        return ciphertext, iv

    def decrypt(self, ciphertext, key, iv):
        if len(key) != KEY_SIZE:
            raise ValueError(f"AES-256 requires a {KEY_SIZE}-byte key")
        if len(iv) != IV_SIZE:
            raise ValueError(f"IV must be {IV_SIZE} bytes")

        decryptor = Cipher(algorithms.AES(key), modes.CBC(iv)).decryptor()
        padded = decryptor.update(ciphertext) + decryptor.finalize()

        unpadder = padding.PKCS7(BLOCK_SIZE).unpadder()
        plaintext = unpadder.update(padded) + unpadder.finalize()
        return plaintext.decode("utf-8")
