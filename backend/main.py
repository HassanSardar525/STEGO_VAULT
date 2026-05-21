import sys

try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except (AttributeError, ValueError):
    pass

from core.key_manager import InvalidTokenError
from core.pipeline import decode, encode

USAGE = (
    "Usage:\n"
    '  python main.py encode "<message>" <input.png> <output.png>\n'
    "  python main.py decode <stego.png> <token>"
)


def cmd_encode(args):
    if len(args) != 3:
        print(USAGE)
        return 1
    message, input_path, output_path = args
    try:
        result = encode(message, input_path, output_path)
    except FileNotFoundError as e:
        print(f"✗ ERROR: {e}")
        return 1
    except ValueError as e:
        print(f"✗ ERROR: {e}")
        return 1
    except Exception as e:
        print(f"✗ ERROR: {type(e).__name__}: {e}")
        return 1

    print(f"✓ Message encrypted and hidden in {result['output_path']}")
    print(f"TOKEN: {result['token']}")
    print("This token can only be used ONCE. Share it with recipient.")
    return 0


def cmd_decode(args):
    if len(args) != 2:
        print(USAGE)
        return 1
    image_path, token = args

    try:
        result = decode(image_path, token)
    except FileNotFoundError as e:
        print(f"✗ ERROR: {e}")
        return 1
    except InvalidTokenError as e:
        print(f"✗ ERROR: {e}")
        return 1
    except Exception as e:
        print(f"✗ ERROR: could not decrypt (corrupted image or wrong token): {type(e).__name__}")
        return 1

    message = result["message"]
    if result.get("tampered"):
        print("⚠  WARNING: Image appears to have been modified.")
        print(f'✓  Decrypted anyway: "{message}"')
    else:
        print("✓  Image integrity verified.")
        print(f'✓  Decrypted: "{message}"')
    return 0


def main(argv):
    if len(argv) < 2:
        print(USAGE)
        return 1
    cmd, rest = argv[1], argv[2:]
    if cmd == "encode":
        return cmd_encode(rest)
    if cmd == "decode":
        return cmd_decode(rest)
    print(f"Unknown command: {cmd}")
    print(USAGE)
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
