"""The command line: exit codes, no overwriting, and nothing half-written."""
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def run(*args):
    """Run run.py with a list of arguments (no shell is involved)."""
    return subprocess.run([sys.executable, str(ROOT / "run.py"), *map(str, args)],
                          capture_output=True, text=True, timeout=120, cwd=ROOT)


class CommandLine(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def test_solve_writes_results_then_refuses_to_overwrite(self):
        out = self.tmp / "result"
        first = run("solve", ROOT / "scenarios/ready_to_eat.json", "--out", out)
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertTrue((out / "summary.md").is_file())
        before = (out / "summary.md").read_text(encoding="utf-8")
        second = run("solve", ROOT / "scenarios/ready_to_eat.json", "--out", out)
        self.assertEqual(second.returncode, 3)
        self.assertEqual((out / "summary.md").read_text(encoding="utf-8"), before)
        third = run("solve", ROOT / "scenarios/ready_to_eat.json", "--out", out, "--overwrite")
        self.assertEqual(third.returncode, 0, third.stderr)

    def test_core_reproduces_the_scenario_cost(self):
        out = self.tmp / "result"
        self.assertEqual(run("solve", ROOT / "scenarios/raw_ingredients.json", "--out", out).returncode, 0)
        core = run("core", out / "food_table.csv", out / "limits.csv", "--out", self.tmp / "core")
        self.assertEqual(core.returncode, 0, core.stderr)
        self.assertIn("Lowest cost: 2.52", core.stdout)
        self.assertIn("The solution as a matrix", core.stdout)
        self.assertTrue((self.tmp / "core" / "matrix.csv").is_file())

    def test_bad_input_gives_code_2_and_writes_nothing(self):
        bad = self.tmp / "bad.json"
        bad.write_text("{not json")
        result = run("solve", bad, "--out", self.tmp / "never")
        self.assertEqual(result.returncode, 2)
        self.assertIn("not valid JSON", result.stderr)
        self.assertFalse((self.tmp / "never").exists())
        self.assertEqual([p.name for p in self.tmp.iterdir()], ["bad.json"])   # no temp folders left

    def test_impossible_limits_give_code_1(self):
        limits = self.tmp / "limits.csv"
        limits.write_text("component,min,max\nenergy_kcal,,500\nprotein_g,56,\n")   # 56 g protein needs > 500 kcal
        result = run("core", ROOT / "examples/tiny/food_table.csv", limits, "--out", self.tmp / "x")
        self.assertEqual(result.returncode, 1)
        self.assertIn("missed by", result.stdout)

    def test_contradictory_limits_give_code_2(self):
        limits = self.tmp / "limits.csv"
        limits.write_text("component,min,max\nprotein_g,56,40\n")
        result = run("core", ROOT / "examples/tiny/food_table.csv", limits, "--out", self.tmp / "x")
        self.assertEqual(result.returncode, 2)
        self.assertIn("min is above max", result.stderr)

    def test_missing_arguments_give_code_2(self):
        self.assertEqual(run("solve").returncode, 2)
        self.assertEqual(run("explode").returncode, 2)


if __name__ == "__main__":
    unittest.main()
