import importlib.util
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location(
    "build_pages", ROOT / "scripts" / "build_pages.py"
)
build_pages = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build_pages)


class PagesBuildTests(unittest.TestCase):
    def test_build_produces_static_site_with_relative_assets(self):
        with tempfile.TemporaryDirectory() as tmp:
            site = build_pages.build(Path(tmp) / "_site")
            html = (site / "index.html").read_text(encoding="utf-8")

            self.assertNotIn("{{", html)
            self.assertNotIn("/api/cipher", html)
            self.assertIn('href="static/css/styles.css"', html)
            self.assertIn('src="static/js/ciphers.js"', html)
            self.assertIn('src="static/js/app.js"', html)
            # Relative home link keeps working under /CipherBuilding/.
            self.assertIn('href="."', html)

            for asset in (
                "static/css/styles.css",
                "static/js/ciphers.js",
                "static/js/app.js",
                ".nojekyll",
            ):
                self.assertTrue((site / asset).is_file(), asset)


    def test_committed_docs_site_is_up_to_date(self):
        docs = ROOT / "docs"
        with tempfile.TemporaryDirectory() as tmp:
            site = build_pages.build(Path(tmp) / "_site")
            built = sorted(
                path.relative_to(site) for path in site.rglob("*") if path.is_file()
            )
            committed = sorted(
                path.relative_to(docs) for path in docs.rglob("*") if path.is_file()
            )
            self.assertEqual(committed, built)
            for relative in built:
                self.assertEqual(
                    (docs / relative).read_bytes(),
                    (site / relative).read_bytes(),
                    str(relative),
                )


if __name__ == "__main__":
    unittest.main()
