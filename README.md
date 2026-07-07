# Signal — QR Generator (Flask)

A small Flask web app that turns text or a URL into a QR code, with custom
fill/background colors, adjustable error-correction tiers, and an optional
logo dropped into the center.

## Setup

```bash
python -m venv venv
source venv/bin/activate      # on Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Run

```bash
python app.py
```

Then open **http://127.0.0.1:5000** in your browser.

## How it works

- `app.py` — Flask backend. `POST /generate` accepts the text, colors,
  error-correction level, and an optional logo file, builds the QR with
  `qrcode` + Pillow, and returns it as a base64 PNG.
- `templates/index.html` — single-page UI. Submits the form via `fetch`,
  no page reloads. Uses your browser's native color picker for fill/backdrop.
- If you attach a logo, the app automatically forces the **H** (highest)
  error-correction tier, since covering part of the code with an image
  needs more redundancy to stay scannable.

## Notes

- Colors accept any hex value — try a dark backdrop with a bright fill for
  a "negative" look, just make sure the contrast stays high enough for
  scanners to read reliably.
- Very long payloads (long URLs, big blocks of text) will produce a denser
  grid automatically — the module count shown next to "Output" updates
  each time you generate.
