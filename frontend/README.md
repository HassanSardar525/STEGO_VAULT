# StegoVault Frontend

Plain static HTML + vanilla JS + Tailwind (CDN). No build step.

## Run

1. Start the Flask API:
   ```
   cd backend
   .venv/Scripts/python.exe api/app.py
   ```
   API runs at `http://localhost:5000`.

2. Open `frontend/index.html` in a browser.
   (or serve the directory: `python -m http.server 8080` from `frontend/`).

The frontend calls `http://localhost:5000/api/*` directly; CORS is enabled
in the Flask app, so no proxy is needed.

## Pages
- `index.html` — landing
- `encrypt.html` — upload image + message → token + stego download
- `decrypt.html` — upload stego + token → message + tamper banner
