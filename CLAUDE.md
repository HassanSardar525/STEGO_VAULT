Update CLAUDE.md with the following content exactly:

# StegoVault — Project Context

## What is this project
A web-based steganography tool where users encrypt a secret 
message using a cipher, then hide the ciphertext invisibly 
inside an image using LSB steganography. Recipient uploads 
the image, enters the key and PIN to decrypt and reveal 
the message.

## Core Rule
ALWAYS encrypt the message first, THEN embed into image.
Never embed plaintext directly.

## Stack
- Backend: Python, Flask
- Ciphers: AES-256
- Steganography: LSB pixel manipulation via Pillow
- Key storage: JSON file (keys.json)
- Frontend: Static HTML + vanilla JS + TailwindCSS (CDN)
- Deployment: Run locally

## Project Phases
Phase 1 — Core Cipher Engine ✅ COMPLETE
AES-256 encryption/decryption with key generation.

Phase 2 — Steganography Engine ✅ COMPLETE
LSB embed/extract pipeline with capacity checker.

Phase 3 — Connect Cipher + Steganography ✅ COMPLETE
Full loop: message → encrypt → embed → extract → decrypt → message
CLI in main.py for manual testing.

Phase 4 — Self-Destructing Keys ✅ COMPLETE
Single-use keys only stored in keys.json.
Token-based system — encode returns token, decode takes token.
Token deleted immediately after first use.

Phase 5 — Tamper Detection
HMAC-SHA256 image integrity verification.
Hash at embed time, verify at decrypt time.
Warn user if image was modified.

Phase 6 — Frontend UI ✅ COMPLETE
Static HTML + vanilla JS + Tailwind (CDN) — no build step.
Encrypt page: drag/drop image, enter message, get token + stego download.
Decrypt page: drag/drop image, enter token, see message + tamper banner.
Flask API (backend/api/) with CORS connecting frontend to backend.

## Architecture Rules
- base_cipher.py defines abstract base class all ciphers must follow
- Every cipher must implement encrypt() and decrypt() methods
- pipeline.py connects ciphers and steganography together
- Never break existing tests when adding new features
- Write tests for every file created

## Current Status
Phase 6 complete. Project done.