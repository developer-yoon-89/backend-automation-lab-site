import json
import pathlib
import subprocess
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
DATA = json.loads((ROOT / "data/products.json").read_text(encoding="utf-8"))


class Products(unittest.TestCase):
    def test_every_product_is_complete(self):
        groups = {g["id"] for g in DATA["groups"]}
        for p in DATA["products"]:
            with self.subTest(p["name"]):
                self.assertIn(p["group"], groups)
                self.assertTrue(all(p[k] for k in ("tag", "kind", "summary", "includes", "requires", "note")))
                self.assertGreaterEqual(p["price"], 0)
                self.assertTrue(p["url"].startswith("https://"))

    def test_covers_exist(self):
        for p in DATA["products"]:
            self.assertTrue((ROOT / f"covers/{p['cover']}.png").is_file(), p["cover"])
            self.assertTrue((ROOT / f"covers/thumbs/{p['cover']}.webp").is_file(), p["cover"])

    def test_links_are_unique(self):
        urls = [p["url"] for p in DATA["products"]]
        self.assertEqual(len(urls), len(set(urls)))

    def test_page_matches_data(self):
        run = subprocess.run([sys.executable, ROOT / "scripts/build.py", "--check"], capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stderr)


if __name__ == "__main__":
    unittest.main()
