"""The USDA extract tool refuses what it can't read. (A full rebuild needs the
whole USDA database, so that was checked by hand: see tools/README.md.)"""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOOL = ROOT / "tools" / "extract_usda_sr28.py"


def run(*args):
    return subprocess.run([sys.executable, str(TOOL), *map(str, args)],
                          capture_output=True, text=True, timeout=60)


class ExtractTool(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_missing_files(self):
        result = run(self.tmp, "--out", self.tmp / "out.csv")
        self.assertEqual(result.returncode, 2)
        self.assertIn("not found", result.stderr)

    def test_wrong_layout(self):
        for name in ("FOOD_DES.txt", "NUT_DATA.txt", "NUTR_DEF.txt"):
            (self.tmp / name).write_text("<html>not a USDA file</html>\n", encoding="utf-8")
        result = run(self.tmp, "--out", self.tmp / "out.csv")
        self.assertEqual(result.returncode, 2)
        self.assertIn("not in the SR28 layout", result.stderr)
        self.assertFalse((self.tmp / "out.csv").exists())

    def test_foods_not_in_database(self):
        (self.tmp / "FOOD_DES.txt").write_text("~99999~^~9999~^~Test food~^^^^^^^0\n", encoding="latin-1")
        (self.tmp / "NUT_DATA.txt").write_text("~99999~^~208~^100\n", encoding="latin-1")
        (self.tmp / "NUTR_DEF.txt").write_text("~208~^~kcal~^~ENERC_KCAL~^~Energy~^~0~^~300~\n", encoding="latin-1")
        result = run(self.tmp, "--out", self.tmp / "out.csv")
        self.assertEqual(result.returncode, 2)
        self.assertIn("Not in SR28", result.stderr)

    def test_no_overwrite_without_flag(self):
        for name in ("FOOD_DES.txt", "NUT_DATA.txt", "NUTR_DEF.txt"):
            (self.tmp / name).write_text("", encoding="utf-8")
        (self.tmp / "out.csv").write_text("keep me", encoding="utf-8")
        result = run(self.tmp, "--out", self.tmp / "out.csv")
        self.assertEqual(result.returncode, 3)
        self.assertEqual((self.tmp / "out.csv").read_text(encoding="utf-8"), "keep me")


if __name__ == "__main__":
    unittest.main()
