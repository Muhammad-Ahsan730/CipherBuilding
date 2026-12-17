"""Assemble the static GitHub Pages site (default: ``_site/``).

GitHub Pages serves static files only; it cannot run the Flask app. The
ciphers therefore run in the browser (``static/js/ciphers.js``), and this
script reuses the Flask template and static assets as the single source of
truth: it rewrites Flask's ``url_for('static', ...)`` references to relative
paths (so the site also works under the ``/CipherBuilding/`` project path)
and copies ``static/`` alongside the generated ``index.html``.

Run from anywhere:
    python scripts/build_pages.py          # build into _site/
    python scripts/build_pages.py docs     # refresh the committed docs/ site

The repository publishes GitHub Pages from the ``docs/`` folder on ``main``
(Settings -> Pages -> Deploy from a branch -> main -> /docs), so run the
second form and commit the result whenever the page or assets change.
"""

import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "_site"

URL_FOR_STATIC = re.compile(
    r"\{\{\s*url_for\(\s*'static'\s*,\s*filename='([^']+)'\s*\)\s*\}\}"
)


def build(site_dir=SITE):
    template = (ROOT / "templates" / "index.html").read_text(encoding="utf-8")
    html = URL_FOR_STATIC.sub(r"static/\1", template)

    if "{{" in html or "}}" in html:
        raise SystemExit("Unrendered template syntax left in index.html")
    for required in ("static/css/styles.css", "static/js/ciphers.js", "static/js/app.js"):
        if required not in html:
            raise SystemExit(f"index.html does not reference {required}")

    site_dir = Path(site_dir)
    if not site_dir.is_absolute():
        site_dir = ROOT / site_dir
    # This script deletes the output folder before rebuilding it, so only
    # ever allow the two known output folders inside the repository.
    if site_dir.resolve() not in {(ROOT / "_site").resolve(), (ROOT / "docs").resolve()}:
        # Tests build into a temporary directory outside the repository.
        if ROOT.resolve() in site_dir.resolve().parents:
            raise SystemExit(f"Refusing to delete unexpected folder: {site_dir}")
    if site_dir.exists():
        shutil.rmtree(site_dir)
    site_dir.mkdir(parents=True)
    (site_dir / "index.html").write_text(html, encoding="utf-8")
    shutil.copytree(ROOT / "static", site_dir / "static")
    # Stop GitHub Pages from running the files through Jekyll.
    (site_dir / ".nojekyll").write_text("", encoding="utf-8")
    return site_dir


if __name__ == "__main__":
    output = sys.argv[1] if len(sys.argv) > 1 else SITE
    print(f"Built {build(output)}")
