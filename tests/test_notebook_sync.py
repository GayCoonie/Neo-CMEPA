import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class NotebookSyncTests(unittest.TestCase):
    def test_notebook_core_matches_packaged_converter(self):
        notebook = json.loads(
            (ROOT / "notebooks" / "neo_cmepa_from_ipa.ipynb").read_text(
                encoding="utf-8"
            )
        )
        notebook_core = "".join(notebook["cells"][1]["source"]).rstrip() + "\n"
        package_core = (ROOT / "src" / "neo_cmepa" / "converter.py").read_text(
            encoding="utf-8"
        )
        self.assertEqual(notebook_core, package_core)

    def test_root_notebook_is_the_current_notebook(self):
        self.assertEqual(
            (ROOT / "neo_cmepa_from_ipa.ipynb").read_bytes(),
            (ROOT / "notebooks" / "neo_cmepa_from_ipa.ipynb").read_bytes(),
        )


if __name__ == "__main__":
    unittest.main()
