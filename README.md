# Cipher Building

A small web app for exploring five historical ciphers. The ciphers run in the browser (`static/js/ciphers.js`, a port of the Python cipher modules with identical inputs, outputs, and error messages), so the same page works as a static GitHub Pages site and when served locally by Flask. No database or external service is needed, and your text and key never leave your device.

> These historical ciphers are for learning and are not suitable for protecting real secrets.

The cyber-themed interface is responsive for narrow mobile screens, tablets, laptops, and desktop displays.

For step-by-step Roman Urdu instructions and worked encrypt/decrypt examples, see [CIPHER_GUIDE.txt](./CIPHER_GUIDE.txt).

## Live demo (GitHub Pages)

Live site: <https://muhammad-ahsan730.github.io/CipherBuilding/>

GitHub Pages only serves static files and cannot run Flask, so the ciphers run in the browser and the published site is the committed `docs/` folder. `scripts/build_pages.py` assembles it from `templates/index.html` and `static/` (rewriting Flask's `url_for` asset paths to relative ones). Whenever the page or assets change, refresh it and commit the result:

```powershell
py scripts/build_pages.py docs
```

One-time setup: in the repository's **Settings -> Pages**, set **Source** to **Deploy from a branch**, choose branch `main` and folder `/docs`, then **Save**. Every later push to `main` republishes the site.

## Project files

```text
.
├── app.py
├── serve.py
├── fractionated_cipher.py
├── running_key_cipher.py
├── nihilist_cipher.py
├── bazeries_cipher.py
├── homophonic_substitution_cipher.py
├── CIPHER_GUIDE.txt
├── requirements.txt
├── scripts/
│   └── build_pages.py
├── docs/                  (built GitHub Pages site; do not edit by hand)
│   ├── index.html
│   └── static/
├── tests/
│   ├── __init__.py
│   ├── ciphers.test.js
│   └── test_app.py
├── .gitignore
├── templates/
│   └── index.html
└── static/
    ├── css/
    │   └── styles.css
    └── js/
        ├── app.js
        └── ciphers.js
```

## Run locally (Windows)

1. Install Python 3.9 or newer and open PowerShell in this project folder.
2. Create and activate a virtual environment:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

   If PowerShell blocks activation, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` in that terminal, then activate again.
3. Install Flask:

   ```powershell
   py -m pip install -r requirements.txt
   ```
4. Start the development server:

   ```powershell
   py app.py
   ```
5. Open <http://127.0.0.1:5000> in your browser. Press `Ctrl+C` in PowerShell to stop the server.

## Production server

The Flask development server (`py app.py`) is only for local development. For a production-style run, install the requirements and start Waitress:

```powershell
py serve.py
```

Waitress listens on `0.0.0.0` and uses the `PORT` environment variable when provided (otherwise port 5000). Configure the hosting platform to run `py serve.py`, install dependencies from `requirements.txt`, and provide HTTPS through the platform or its reverse proxy. The exact startup and HTTPS steps depend on the hosting provider.

The `/healthz` endpoint returns `{"status":"ok"}` for hosting-platform health checks.

## Tests

Run the built-in test suite from the project folder:

```powershell
py -m unittest discover -v
```

The browser cipher port has its own tests (expected values come from the Python modules):

```powershell
node --test tests/ciphers.test.js
```

## Cipher keys and notes

| Cipher | Key format | Example |
| --- | --- | --- |
| Fractionated Morse | A permutation of all 26 English letters; maps Morse trigrams to letters | `QWERTYUIOPASDFGHJKLZXCVBNM` |
| Running Key | A passage with at least as many English letters as the message; it is not repeated | `THE QUICK BROWN FOX JUMPS OVER...` |
| Nihilist | Two English words separated by a comma: square keyword, repeating key word | `ZEBRA,SECRET` |
| Bazeries | Positive number containing only digits 1–9; each digit sets the next reversed alphabet-group size | `375` |
| Homophonic Substitution | Numeric seed from 0 to 9999999999; the same seed rebuilds the symbol table | `42` |

Fractionated Morse, Nihilist, and Homophonic Substitution accept English letters and spaces and display their results in uppercase. A slash separates words in their ciphertext. Fractionated Morse adds a `~0`, `~1`, or `~2` suffix to each word to record Morse padding. The Nihilist square combines I and J, so decryption returns J as I. Running Key and Bazeries preserve case, punctuation, and spaces. The Bazeries implementation is a beginner-friendly group-reversal variant: key digits repeatedly determine the lengths of alphabet groups, each of which is reversed. The homophonic table assigns more two-digit symbols to common English letters; the numeric seed reconstructs the same table during decryption.

## API (Flask only)

The GitHub Pages site does not use this API; it runs the ciphers in the browser. When the app is served by Flask, the API is still available:

`POST /api/cipher` accepts JSON with `action` (`encrypt` or `decrypt`), `algorithm` (`fractionated`, `running-key`, `nihilist`, `bazeries`, or `homophonic`), `text`, and `key`. It returns `{"result": "..."}` on success, or `{"error": "..."}` with HTTP 400 for invalid input.
