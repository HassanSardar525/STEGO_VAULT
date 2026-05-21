import base64
import os
import tempfile

from flask import Blueprint, jsonify, request

from core.key_manager import InvalidTokenError
from core.pipeline import decode, encode

api_bp = Blueprint("api", __name__, url_prefix="/api")


def _save_upload(file_storage, suffix=".png"):
    fd, path = tempfile.mkstemp(suffix=suffix)
    os.close(fd)
    file_storage.save(path)
    return path


@api_bp.post("/encrypt")
def encrypt_route():
    if "image" not in request.files:
        return jsonify({"error": "image file is required"}), 400
    message = request.form.get("message", "")
    if not message:
        return jsonify({"error": "message is required"}), 400

    in_path = _save_upload(request.files["image"])
    out_fd, out_path = tempfile.mkstemp(suffix=".png")
    os.close(out_fd)

    try:
        result = encode(message, in_path, out_path)
        with open(out_path, "rb") as f:
            b64 = base64.b64encode(f.read()).decode("ascii")
        return jsonify({"token": result["token"], "output_image_base64": b64})
    except FileNotFoundError as e:
        return jsonify({"error": str(e)}), 400
    except ValueError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        return jsonify({"error": f"{type(e).__name__}: {e}"}), 500
    finally:
        for p in (in_path, out_path):
            try:
                os.remove(p)
            except OSError:
                pass


@api_bp.post("/decrypt")
def decrypt_route():
    if "image" not in request.files:
        return jsonify({"error": "image file is required"}), 400
    token = request.form.get("token", "")
    if not token:
        return jsonify({"error": "token is required"}), 400

    in_path = _save_upload(request.files["image"])
    try:
        result = decode(in_path, token)
        return jsonify(
            {"message": result["message"], "tamper_warning": bool(result["tampered"])}
        )
    except InvalidTokenError as e:
        return jsonify({"error": str(e)}), 400
    except FileNotFoundError as e:
        return jsonify({"error": str(e)}), 400
    except Exception as e:
        return jsonify(
            {"error": f"could not decrypt (corrupted image or wrong token): {type(e).__name__}"}
        ), 400
    finally:
        try:
            os.remove(in_path)
        except OSError:
            pass


@api_bp.get("/health")
def health():
    return jsonify({"status": "ok"})
