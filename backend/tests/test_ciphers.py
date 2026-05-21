import os
import sys

import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from ciphers.aes import AESCipher


def test_roundtrip_returns_original_message():
    cipher = AESCipher()
    key = cipher.generate_key()
    message = "the eagle flies at midnight"

    ciphertext, iv = cipher.encrypt(message, key)
    plaintext = cipher.decrypt(ciphertext, key, iv)

    assert plaintext == message


def test_wrong_key_fails_decryption():
    cipher = AESCipher()
    real_key = cipher.generate_key()
    wrong_key = cipher.generate_key()
    message = "the eagle flies at midnight"

    ciphertext, iv = cipher.encrypt(message, real_key)

    with pytest.raises(Exception):
        result = cipher.decrypt(ciphertext, wrong_key, iv)
        assert result != message


def test_empty_message_handled_gracefully():
    cipher = AESCipher()
    key = cipher.generate_key()

    ciphertext, iv = cipher.encrypt("", key)
    plaintext = cipher.decrypt(ciphertext, key, iv)

    assert plaintext == ""


def test_generate_key_returns_32_bytes():
    key = AESCipher.generate_key()
    assert isinstance(key, bytes)
    assert len(key) == 32


def test_generate_key_returns_unique_keys():
    assert AESCipher.generate_key() != AESCipher.generate_key()


def test_ciphertext_differs_each_call_due_to_iv():
    cipher = AESCipher()
    key = cipher.generate_key()
    message = "same message"

    ct1, iv1 = cipher.encrypt(message, key)
    ct2, iv2 = cipher.encrypt(message, key)

    assert iv1 != iv2
    assert ct1 != ct2
