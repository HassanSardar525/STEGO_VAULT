from PIL import Image

from .lsb import CHANNELS, DELIMITER


def get_capacity(image_path):
    img = Image.open(image_path).convert("RGB")
    width, height = img.size
    total_bytes = (width * height * CHANNELS) // 8
    return total_bytes - len(DELIMITER)


def will_fit(image_path, text):
    payload = text.encode("utf-8") if isinstance(text, str) else bytes(text)
    return len(payload) <= get_capacity(image_path)
