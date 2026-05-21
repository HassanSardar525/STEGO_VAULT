import os
import sys

import pytest
from PIL import Image

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from steganography.capacity import get_capacity, will_fit
from steganography.lsb import embed, extract


def _make_image(path, size, color=(128, 128, 128)):
    Image.new("RGB", size, color=color).save(path)
    return str(path)


@pytest.fixture
def small_image(tmp_path):
    return _make_image(tmp_path / "small.png", (50, 50))


@pytest.fixture
def medium_image(tmp_path):
    return _make_image(tmp_path / "medium.png", (200, 150), color=(64, 96, 192))


def test_embed_then_extract_returns_original_text(small_image, tmp_path):
    out = str(tmp_path / "stego.png")
    msg = "the eagle flies at midnight"
    key = b"secret-seed"

    embed(small_image, msg, out, key)

    assert extract(out, key) == msg


def test_extract_with_wrong_key_does_not_return_message(small_image, tmp_path):
    out = str(tmp_path / "stego.png")
    msg = "top secret"
    embed(small_image, msg, out, b"correct-key")

    with pytest.raises(Exception):
        result = extract(out, b"wrong-key")
        assert result != msg


def test_capacity_matches_expected_formula(small_image):
    expected = (50 * 50 * 3) // 8 - len(b"<<<EOM>>>")
    assert get_capacity(small_image) == expected


def test_will_fit_true_for_short_text(small_image):
    assert will_fit(small_image, "hi") is True


def test_will_fit_false_for_oversized_text(small_image):
    huge = "x" * (get_capacity(small_image) + 1)
    assert will_fit(small_image, huge) is False


def test_oversize_text_raises_clear_error(small_image, tmp_path):
    huge = "x" * (get_capacity(small_image) + 100)
    out = str(tmp_path / "stego.png")
    with pytest.raises(ValueError, match="too large"):
        embed(small_image, huge, out, b"key")


def test_different_images_give_different_capacities(small_image, medium_image):
    cap_small = get_capacity(small_image)
    cap_medium = get_capacity(medium_image)
    assert cap_small != cap_medium
    assert cap_medium > cap_small


def test_unicode_message_roundtrips(small_image, tmp_path):
    out = str(tmp_path / "stego.png")
    msg = "héllo wörld unicode"
    key = b"k"
    embed(small_image, msg, out, key)
    assert extract(out, key) == msg
