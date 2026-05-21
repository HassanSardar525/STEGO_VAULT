import hashlib
import random

from PIL import Image

DELIMITER = b"<<<EOM>>>"
CHANNELS = 3


def _seed_from_key(key):
    if isinstance(key, str):
        key = key.encode("utf-8")
    elif not isinstance(key, (bytes, bytearray)):
        key = bytes(key)
    return int.from_bytes(hashlib.sha256(key).digest()[:8], "big")


def _bits_from_bytes(data):
    for byte in data:
        for shift in range(7, -1, -1):
            yield (byte >> shift) & 1


def _shuffled_slot_order(width, height, key):
    total = width * height * CHANNELS
    indices = list(range(total))
    random.Random(_seed_from_key(key)).shuffle(indices)
    return indices


def _slot_to_xy_channel(slot, width):
    c = slot % CHANNELS
    pixel = slot // CHANNELS
    return pixel % width, pixel // width, c


def embed(image_path, text, output_path, key):
    payload = (text.encode("utf-8") if isinstance(text, str) else bytes(text)) + DELIMITER
    bits = list(_bits_from_bytes(payload))

    img = Image.open(image_path).convert("RGB")
    width, height = img.size
    capacity_bits = width * height * CHANNELS
    if len(bits) > capacity_bits:
        raise ValueError(
            f"Payload too large for image: needs {len(bits)} bits, "
            f"capacity is {capacity_bits} bits"
        )

    pixels = img.load()
    order = _shuffled_slot_order(width, height, key)

    for slot, bit in zip(order, bits):
        x, y, c = _slot_to_xy_channel(slot, width)
        pixel = list(pixels[x, y])
        pixel[c] = (pixel[c] & ~1) | bit
        pixels[x, y] = tuple(pixel)

    img.save(output_path)


def extract(image_path, key, as_bytes=False):
    img = Image.open(image_path).convert("RGB")
    width, height = img.size
    pixels = img.load()

    order = _shuffled_slot_order(width, height, key)
    delim_len = len(DELIMITER)
    out = bytearray()
    byte = 0
    bit_count = 0

    for slot in order:
        x, y, c = _slot_to_xy_channel(slot, width)
        byte = (byte << 1) | (pixels[x, y][c] & 1)
        bit_count += 1
        if bit_count == 8:
            out.append(byte)
            byte = 0
            bit_count = 0
            if len(out) >= delim_len and out[-delim_len:] == DELIMITER:
                payload = bytes(out[:-delim_len])
                return payload if as_bytes else payload.decode("utf-8")

    raise ValueError("No hidden message found (wrong key or no payload)")
