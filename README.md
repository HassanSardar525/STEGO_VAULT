# StegoVault 🔐

> Cipher-Powered Steganography Platform — Hide encrypted messages invisibly inside images.

StegoVault lets you encrypt a secret message using AES-256, then hide the ciphertext invisibly inside an ordinary image using LSB (Least Significant Bit) steganography. The image looks completely normal to anyone who sees it. Only someone with the decryption token can extract and read the hidden message.

---

## How It Works

```
Your message  →  AES-256 encrypt  →  ciphertext
ciphertext    →  LSB embed        →  stego-image  (looks normal)

stego-image + token  →  LSB extract  →  ciphertext
ciphertext   + token  →  AES decrypt  →  original message
```

1. **Sender** uploads an image, types a message, clicks Encrypt
2. System encrypts the message and hides it in the image pixels
3. Sender downloads the stego-image and receives a one-time token
4. Sender shares the image (email, WhatsApp, anything) and the token separately
5. **Recipient** uploads the image, enters the token, and reads the message
6. Token is permanently deleted after first use

---

## Features

- 🔐 **AES-256 encryption** (CBC mode) before embedding
- 🖼️ **LSB steganography** — hides data in pixel values, invisible to human eye
- 💣 **Single-use tokens** — token deleted immediately after first decryption
- 🛡️ **Tamper detection** — HMAC-SHA256 warns if image was modified after encoding
- 🎓 **Cipher visualizer** — see how AES, Vigenère, and Caesar scramble text differently

---

## Project Structure

```
stegovault/
├── backend/
│   ├── ciphers/
│   │   ├── base_cipher.py       # abstract base class
│   │   └── aes.py               # AES-256 CBC implementation
│   ├── steganography/
│   │   ├── lsb.py               # embed / extract bits in pixels
│   │   └── capacity.py          # max chars per image
│   ├── core/
│   │   ├── pipeline.py          # encrypt → embed / extract → decrypt
│   │   ├── key_manager.py       # token generation and single-use deletion
│   │   └── tamper.py            # HMAC-SHA256 tamper detection
│   ├── api/
│   │   ├── routes.py            # /api/encrypt and /api/decrypt endpoints
│   │   └── app.py               # Flask app factory
│   ├── tests/
│   │   ├── test_ciphers.py
│   │   ├── test_steganography.py
│   │   └── test_pipeline.py
│   └── requirements.txt
├── frontend/                    # React + TailwindCSS
├── docker-compose.yml
├── Dockerfile
├── .env.example
└── README.md
```

---

## Setup Guide

There are two ways to run StegoVault — using **Docker** (recommended, easiest) or **manually**.

---

### Option 1 — Docker (Recommended)

You only need Docker installed. Everything else is handled automatically.

#### Step 1 — Install Docker

- **Windows / Mac**: Download and install [Docker Desktop](https://www.docker.com/products/docker-desktop)
- **Linux**: Follow the [official install guide](https://docs.docker.com/engine/install/)

After installing, open a terminal and verify it works:

```bash
docker --version
```

You should see something like `Docker version 24.x.x`.

---

#### Step 2 — Clone the project

```bash
git clone https://github.com/yourusername/stegovault.git
cd stegovault
```

---

#### Step 3 — Set up environment variables

Copy the example env file:

```bash
cp .env.example .env
```

Open `.env` in any text editor and fill in:

```env
SECRET_KEY=any-random-string-you-make-up
FLASK_ENV=development
```

The `SECRET_KEY` can be anything — just make it long and random, like `my-super-secret-key-12345`.

---

#### Step 4 — Build the Docker containers

This step downloads dependencies and builds the app. Run it once (or again after any code change):

```bash
docker compose build
```

You will see a lot of output — this is normal. Wait for it to finish.

---

#### Step 5 — Start the app

```bash
docker compose up
```

You will see logs from both the backend and frontend starting up. Wait until you see something like:

```
backend   | * Running on http://0.0.0.0:5000
frontend  | Compiled successfully!
frontend  | Local: http://localhost:3000
```

---

#### Step 6 — Open the app

| Service | URL |
|---------|-----|
| Frontend (React UI) | http://localhost:3000 |
| Backend API | http://localhost:5000 |

Open **http://localhost:3000** in your browser. That's it — StegoVault is running.

---

#### Stopping the app

Press `Ctrl + C` in the terminal to stop. To remove containers completely:

```bash
docker compose down
```

---

### Option 2 — Manual Setup (Without Docker)

Use this if you prefer to run the backend and frontend separately.

#### Requirements

- Python 3.10 or higher
- Node.js 18 or higher
- npm

Check your versions:

```bash
python --version
node --version
npm --version
```

---

#### Backend Setup

```bash
# go into the backend folder
cd stegovault/backend

# create a virtual environment
python -m venv venv

# activate it
# on Windows:
venv\Scripts\activate
# on Mac / Linux:
source venv/bin/activate

# install dependencies
pip install -r requirements.txt

# create your .env file
cp ../.env.example ../.env
```

Start the Flask backend:

```bash
python api/app.py
```

Backend will run at **http://localhost:5000**

---

#### Frontend Setup

Open a **new terminal window** and run:

```bash
# go into the frontend folder
cd stegovault/frontend

# install dependencies
npm install

# start the React app
npm start
```

Frontend will run at **http://localhost:3000**

---

#### Running Tests

From the `backend/` folder (with virtual environment activated):

```bash
pytest tests/
```

You should see all tests passing:

```
test_ciphers.py         6 passed
test_steganography.py   4 passed
test_pipeline.py        5 passed
```

---

## API Reference

### `POST /api/encrypt`

Encrypts a message and hides it in an uploaded image.

**Request** (multipart/form-data):

| Field | Type | Description |
|-------|------|-------------|
| `image` | file | PNG or BMP image file |
| `message` | string | The secret message to hide |

**Response**:

```json
{
  "token": "550e8400-e29b-41d4-a716-446655440000",
  "output_image_base64": "iVBORw0KGgoAAAANSUhEUgAA..."
}
```

---

### `POST /api/decrypt`

Extracts and decrypts the hidden message from a stego-image.

**Request** (multipart/form-data):

| Field | Type | Description |
|-------|------|-------------|
| `image` | file | The stego-image received from sender |
| `token` | string | The one-time decryption token |

**Response**:

```json
{
  "message": "your original secret message",
  "tamper_warning": false
}
```

If the image was modified after encoding, `tamper_warning` will be `true` and a warning is shown.

---

## Testing Manually via CLI

If you want to test the pipeline without the UI, use `main.py` from the `backend/` folder:

```bash
# hide a message in an image
python main.py encode "hello this is secret" path/to/image.png path/to/output.png

# output will print:
# ✓ Message encrypted and hidden in output.png
# TOKEN: 550e8400-e29b-41d4-a716-446655440000
# This token can only be used ONCE.

# decrypt it back
python main.py decode path/to/output.png 550e8400-e29b-41d4-a716-446655440000

# output will print:
# ✓ Image integrity verified.
# ✓ Message: hello this is secret
```

---

## Technology Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| Backend language | Python | Core logic |
| Web framework | Flask | REST API |
| Encryption | PyCryptodome | AES-256 CBC |
| Image processing | Pillow | LSB steganography |
| Tamper detection | Hashlib (HMAC-SHA256) | Image integrity check |
| Token storage | JSON file (keys.json) | Single-use key store |
| Frontend | React + TailwindCSS | User interface |
| Containerization | Docker | Easy deployment |
| Production DB | Redis (future) | Replaces JSON key store |

---

## Common Issues

**Docker build fails with network error**
> Check your internet connection. Docker needs to download dependencies during build.

**Port already in use**
> Another app is using port 3000 or 5000. Stop it or change the port in `docker-compose.yml`.

**Image not supported**
> Use PNG or BMP format. JPEG is not recommended — its compression can corrupt hidden data.

**Token not found / already used**
> Tokens are single-use. Once decrypted, the token is permanently deleted. Ask the sender to re-encrypt.

**Tamper warning on decrypt**
> The image was likely re-saved or compressed (e.g. sent via WhatsApp which compresses images). Use a platform that preserves image quality like email or Google Drive.

---

## Future Improvements

- [ ] Redis for production token storage
- [ ] Time-based key expiry (1hr / 24hr)
- [ ] Vigenère and Caesar cipher support
- [ ] Audio and video carrier support
- [ ] Docker deployment to Render

---

## License

MIT License — free to use, modify, and distribute.
