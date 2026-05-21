import os
import sys

import pytest
from PIL import Image

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from core import key_manager
from core.key_manager import InvalidTokenError
from core.pipeline import decode, encode


@pytest.fixture(autouse=True)
def isolated_keys_file(tmp_path, monkeypatch):
    monkeypatch.setattr(key_manager, "KEYS_FILE", str(tmp_path / "keys.json"))


@pytest.fixture
def base_image(tmp_path):
    path = tmp_path / "base.png"
    Image.new("RGB", (120, 120), color=(120, 80, 200)).save(path)
    return str(path)


def test_full_roundtrip_returns_original_message(base_image, tmp_path):
    out = str(tmp_path / "stego.png")
    message = "the eagle flies at midnight"

    result = encode(message, base_image, out)

    assert decode(out, result["token"])["message"] == message


def test_encode_returns_token_and_output_path(base_image, tmp_path):
    out = str(tmp_path / "stego.png")
    result = encode("hi", base_image, out)

    assert {"token", "output_path", "hmac"} <= set(result)
    assert isinstance(result["token"], str)
    assert len(result["token"]) == 36
    assert result["output_path"] == out


def test_token_is_single_use(base_image, tmp_path):
    out = str(tmp_path / "stego.png")
    result = encode("top secret", base_image, out)

    assert decode(out, result["token"])["message"] == "top secret"

    with pytest.raises(InvalidTokenError):
        decode(out, result["token"])


def test_invalid_token_raises_clear_error(base_image, tmp_path):
    out = str(tmp_path / "stego.png")
    encode("hi", base_image, out)

    with pytest.raises(InvalidTokenError, match="not found or already used"):
        decode(out, "bogus-token")


def test_encode_missing_input_raises_filenotfound(tmp_path):
    out = str(tmp_path / "stego.png")
    with pytest.raises(FileNotFoundError):
        encode("hi", str(tmp_path / "does-not-exist.png"), out)


def test_decode_missing_image_raises_filenotfound(tmp_path):
    with pytest.raises(FileNotFoundError):
        decode(str(tmp_path / "missing.png"), "any-token")


def test_output_image_is_saved(base_image, tmp_path):
    out = str(tmp_path / "stego.png")
    encode("hi", base_image, out)
    assert os.path.exists(out)
    assert os.path.getsize(out) > 0


def test_unsupported_cipher_raises(base_image, tmp_path):
    out = str(tmp_path / "stego.png")
    with pytest.raises(ValueError, match="Unsupported cipher"):
        encode("hi", base_image, out, cipher="rot13")
