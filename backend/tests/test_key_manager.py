import os
import sys

import pytest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from core import key_manager
from core.key_manager import InvalidTokenError, retrieve_key, store_key


@pytest.fixture(autouse=True)
def isolated_keys_file(tmp_path, monkeypatch):
    monkeypatch.setattr(key_manager, "KEYS_FILE", str(tmp_path / "keys.json"))


def test_store_key_returns_unique_uuid_token():
    key = b"\x01" * 32
    iv = b"\x02" * 16
    token1 = store_key(key, iv)
    token2 = store_key(key, iv)
    assert isinstance(token1, str)
    assert len(token1) == 36
    assert token1 != token2


def test_retrieve_key_returns_stored_key_and_iv():
    key = b"\xAB" * 32
    iv = b"\xCD" * 16
    token = store_key(key, iv)

    creds = retrieve_key(token)

    assert creds["key"] == key
    assert creds["iv"] == iv


def test_token_works_once_then_fails_on_second_use():
    token = store_key(b"\x01" * 32, b"\x02" * 16)
    retrieve_key(token)

    with pytest.raises(InvalidTokenError):
        retrieve_key(token)


def test_invalid_token_raises_clear_error():
    with pytest.raises(InvalidTokenError, match="not found or already used"):
        retrieve_key("not-a-real-token")


def test_keys_file_persists_across_calls(tmp_path):
    key = b"\x10" * 32
    iv = b"\x20" * 16
    token = store_key(key, iv)

    assert os.path.exists(key_manager.KEYS_FILE)

    creds = retrieve_key(token)
    assert creds["key"] == key


def test_store_key_rejects_non_bytes():
    with pytest.raises(TypeError):
        store_key("not bytes", b"\x00" * 16)
    with pytest.raises(TypeError):
        store_key(b"\x00" * 32, "not bytes")


def test_token_removed_from_storage_after_retrieval():
    token = store_key(b"\x01" * 32, b"\x02" * 16)
    retrieve_key(token)

    import json
    with open(key_manager.KEYS_FILE, "r", encoding="utf-8") as f:
        store = json.load(f)
    assert token not in store
