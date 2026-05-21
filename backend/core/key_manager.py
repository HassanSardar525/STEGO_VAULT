import json
import os
import uuid

KEYS_FILE = os.environ.get("KEYS_FILE") or os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "keys.json")
)


class InvalidTokenError(Exception):
    pass


def _load():
    if not os.path.exists(KEYS_FILE):
        return {}
    try:
        with open(KEYS_FILE, "r", encoding="utf-8") as f:
            content = f.read().strip()
            if not content:
                return {}
            return json.loads(content)
    except (json.JSONDecodeError, OSError):
        return {}


def _save(store):
    os.makedirs(os.path.dirname(KEYS_FILE), exist_ok=True)
    with open(KEYS_FILE, "w", encoding="utf-8") as f:
        json.dump(store, f, indent=2)


def store_key(key, iv, hmac=None):
    if not isinstance(key, (bytes, bytearray)) or not isinstance(iv, (bytes, bytearray)):
        raise TypeError("key and iv must be bytes")

    token = str(uuid.uuid4())
    store = _load()
    entry = {"key": bytes(key).hex(), "iv": bytes(iv).hex()}
    if hmac is not None:
        entry["hmac"] = hmac
    store[token] = entry
    _save(store)
    return token


def retrieve_key(token):
    store = _load()
    entry = store.pop(token, None)
    if entry is None:
        raise InvalidTokenError(
            f"Token {token!r} not found or already used. "
            "Tokens are single-use and deleted after retrieval."
        )
    _save(store)
    return {
        "key": bytes.fromhex(entry["key"]),
        "iv": bytes.fromhex(entry["iv"]),
        "hmac": entry.get("hmac"),
    }
