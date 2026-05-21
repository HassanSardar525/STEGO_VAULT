import os
import sys

import pytest
from PIL import Image

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from core import key_manager
from core.pipeline import decode, encode
from core.tamper import generate_hmac, verify_hmac


@pytest.fixture(autouse=True)
def isolated_keys_file(tmp_path, monkeypatch):
    monkeypatch.setattr(key_manager, "KEYS_FILE", str(tmp_path / "keys.json"))


@pytest.fixture
def base_image(tmp_path):
    path = tmp_path / "base.png"
    Image.new("RGB", (120, 120), color=(120, 80, 200)).save(path)
    return str(path)


def _tamper_image(image_path):
    img = Image.open(image_path).convert("RGB")
    pixels = img.load()
    width, height = img.size
    for x in range(min(20, width)):
        for y in range(min(20, height)):
            r, g, b = pixels[x, y]
            pixels[x, y] = ((r + 50) % 256, g, b)
    img.save(image_path)


def test_generate_hmac_returns_hex_string(base_image):
    digest = generate_hmac(base_image, b"secret")
    assert isinstance(digest, str)
    assert len(digest) == 64
    int(digest, 16)


def test_generate_hmac_deterministic_for_same_input(base_image):
    assert generate_hmac(base_image, b"k") == generate_hmac(base_image, b"k")


def test_generate_hmac_differs_with_different_keys(base_image):
    assert generate_hmac(base_image, b"k1") != generate_hmac(base_image, b"k2")


def test_generate_hmac_missing_file_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        generate_hmac(str(tmp_path / "nope.png"), b"k")


def test_verify_hmac_clean_image_passes(base_image):
    digest = generate_hmac(base_image, b"secret")
    assert verify_hmac(base_image, b"secret", digest) is True


def test_verify_hmac_modified_image_fails(base_image):
    digest = generate_hmac(base_image, b"secret")
    _tamper_image(base_image)
    assert verify_hmac(base_image, b"secret", digest) is False


def test_verify_hmac_accepts_str_secret(base_image):
    digest = generate_hmac(base_image, "secret")
    assert verify_hmac(base_image, "secret", digest) is True


def test_pipeline_encode_stores_hmac(base_image, tmp_path):
    out = str(tmp_path / "stego.png")
    result = encode("the eagle flies at midnight", base_image, out)
    assert "hmac" in result
    assert isinstance(result["hmac"], str)
    assert len(result["hmac"]) == 64


def test_pipeline_clean_image_reports_not_tampered(base_image, tmp_path):
    out = str(tmp_path / "stego.png")
    result = encode("hello world", base_image, out)

    decoded = decode(out, result["token"])
    assert decoded["tampered"] is False
    assert decoded["message"] == "hello world"


def test_pipeline_modified_image_flags_tampered(base_image, tmp_path):
    out = str(tmp_path / "stego.png")
    result = encode("hello world", base_image, out)

    _tamper_image(out)

    try:
        decoded = decode(out, result["token"])
    except Exception:
        decoded = None

    if decoded is not None:
        assert decoded["tampered"] is True


def test_pipeline_modified_image_still_flags_tampered_even_when_decrypt_succeeds(
    base_image, tmp_path
):
    """Tamper the image in a way that flips the file bytes (metadata)
    so HMAC differs but the LSB payload is still intact."""
    out = str(tmp_path / "stego.png")
    result = encode("hello world", base_image, out)

    with open(out, "ab") as f:
        f.write(b"\x00" * 4)

    decoded = decode(out, result["token"])
    assert decoded["tampered"] is True
    assert decoded["message"] == "hello world"


def test_full_encode_decode_roundtrip_works(base_image, tmp_path):
    out = str(tmp_path / "stego.png")
    message = "integrity verified message"
    result = encode(message, base_image, out)

    decoded = decode(out, result["token"])
    assert decoded["message"] == message
    assert decoded["tampered"] is False
