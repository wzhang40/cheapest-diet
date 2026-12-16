"""The documents, page, picture and committed results must match the code."""
import csv
import math
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
from diet import data  # noqa: E402
from diet.data import build_food_table, build_limits, load_scenario  # noqa: E402
from diet.model import Limit, solve_diet  # noqa: E402
from diet.report import scenario_files  # noqa: E402
import draw_tiny_example  # noqa: E402
import make_page  # noqa: E402

SCENARIOS = ["raw_ingredients", "ready_to_eat", "any_food"]


def fresh(name):
    scenario = load_scenario(ROOT / "scenarios" / f"{name}.json")
    table = build_food_table(scenario)
    limits, infos, profile = build_limits(scenario, table)
    sol = solve_diet(table.foods, limits)
    return table, limits, sol, scenario_files(scenario, table, limits, infos, profile, sol)


def variant(name, drop=(), fat_limit=False, whole_tablet=False, free_cooking=False):
    """Solve a scenario with a what-if change, the way TUTORIAL.md section 11 describes."""
    scenario = load_scenario(ROOT / "scenarios" / f"{name}.json")
    if free_cooking:
        scenario.electricity_usd_per_kwh = scenario.time_value_usd_per_hour = 0.0
    table = build_food_table(scenario)
    limits, infos, profile = build_limits(scenario, table)
    foods = [f for f in table.foods if f.id not in drop]
    if whole_tablet:
        next(f for f in foods if f.id == "multivitamin").min_units = 1
    if fat_limit:
        limits = limits + [Limit("fat_energy_over_35pct", None, 0)]
    sol = solve_diet(foods, limits)
    return f"${sol.cost:.2f}"


class CommittedFiles(unittest.TestCase):
    def test_results_folders_are_current(self):
        for name in SCENARIOS:
            *_, files = fresh(name)
            folder = ROOT / "results" / name
            self.assertEqual(sorted(p.name for p in folder.iterdir()), sorted(files), name)
            for file_name, text in files.items():
                self.assertEqual((folder / file_name).read_text(encoding="utf-8"), text,
                                 f"results/{name}/{file_name} is out of date: run run.py solve again")

    def test_matrix_files_add_up(self):
        """Read only matrix.csv: each row times the amounts, added up, is the total, inside its range."""
        for name in SCENARIOS:
            with open(ROOT / "results" / name / "matrix.csv", encoding="utf-8", newline="") as fh:
                rows = list(csv.reader(fh))
            header, body = rows[0], {r[0]: r for r in rows[1:]}
            foods = header[2:-4]
            x = [float(v) for v in body["amount"][2:-4]]
            self.assertEqual(len(foods), len(x))
            for key, r in body.items():
                if key in ("unit_of_food", "amount", "amount_min", "amount_max"):
                    continue
                values = [float(v) for v in r[2:-4]]
                total, lo, hi = (float(v) if v else None for v in r[-4:-1])
                self.assertAlmostEqual(math.fsum(a * b for a, b in zip(values, x)), total,
                                       delta=2e-5 * max(1.0, abs(total)), msg=(name, key))
                if lo is not None:
                    self.assertGreaterEqual(total, lo * (1 - 1e-5), (name, key))
                if hi is not None:
                    self.assertLessEqual(total, hi * (1 + 1e-5), (name, key))

    def test_page_is_current(self):
        self.assertEqual((ROOT / "index.html").read_text(encoding="ascii"), make_page.build(),
                         "index.html is out of date: run tools/make_page.py --overwrite")

    def test_picture_is_current(self):
        self.assertEqual((ROOT / "img/tiny_example.svg").read_text(encoding="utf-8"), draw_tiny_example.draw())


class Claims(unittest.TestCase):
    """Numbers quoted in README.md and TUTORIAL.md come from the code."""

    def assertIn(self, needle, text, msg=None):   # short failure messages: don't print the whole document
        self.assertTrue(needle in text, f"{needle!r} not found ({msg})" if msg else f"{needle!r} not found")

    @classmethod
    def setUpClass(cls):
        cls.readme = (ROOT / "README.md").read_text(encoding="utf-8")
        cls.tutorial = (ROOT / "TUTORIAL.md").read_text(encoding="utf-8")
        cls.results = {name: fresh(name) for name in SCENARIOS}

    def test_costs(self):
        for name in SCENARIOS:
            cost = f"${self.results[name][2].cost:.2f}"
            self.assertIn(cost, self.readme, name)
            self.assertIn(cost, self.tutorial, name)

    def test_counts(self):
        table, limits, sol, _ = self.results["raw_ingredients"]
        chosen = sum(1 for v in sol.amounts.values() if v > 1e-9)
        self.assertIn(f"{len(table.foods)} foods", self.tutorial)
        self.assertIn(f"{len(limits)} nutrient rules", self.tutorial)
        self.assertIn(f"only {chosen} of the {len(table.foods)} foods", self.tutorial)

    def test_eaten_amounts_in_tutorial(self):
        for name, fids in [("raw_ingredients", ("peanut_butter", "lentils_dry", "cabbage")),
                           ("ready_to_eat", ("milk_powder_nonfat", "salmon_canned", "oats_rolled")),
                           ("any_food", ("flour_white", "beans_pinto_dry", "eggs", "oranges"))]:
            table, _, sol, _ = self.results[name]
            for fid in fids:
                self.assertIn(f"| {100 * sol.amounts[fid]:.0f} g", self.tutorial, (name, fid))

    def test_example_3_comparison(self):
        """Section 9: free cooking, not the extra foods, explains the saving."""
        raw_free = variant("raw_ingredients", free_cooking=True)
        self.assertEqual(raw_free, f"${self.results['any_food'][2].cost:.2f}")
        self.assertIn(f"{100 * (self.results['raw_ingredients'][2].cost - self.results['any_food'][2].cost):.0f} cents",
                      self.tutorial)

    def test_hand_checks_in_tutorial(self):
        """Section 10.1: each food's share of a nutrient, as printed."""
        cases = [("raw_ingredients", "protein_g", "{:.1f} g |"),
                 ("raw_ingredients", "vitamin_c_mg", "{:.2f} ("),
                 ("ready_to_eat", "choline_mg", "{:.2f} (")]
        for name, comp, pattern in cases:
            table, _, sol, _ = self.results[name]
            for f in table.foods:
                share = sol.amounts[f.id] * f.amounts[comp]
                if share > 0.004 and f.id != "multivitamin":
                    self.assertIn(pattern.format(share), self.tutorial, (name, comp, f.id))
            self.assertIn(pattern.format(sol.totals[comp]).split()[0], self.tutorial, (name, comp))

    def test_what_if_results(self):
        """Sections 8 and 11: each what-if, solved again."""
        self.assertEqual(variant("raw_ingredients", drop={"peanut_butter", "eggs"}), "$3.20")
        self.assertEqual(variant("raw_ingredients", drop={"multivitamin"}), "$4.04")
        self.assertEqual(variant("raw_ingredients", fat_limit=True), "$2.62")
        self.assertEqual(variant("ready_to_eat", whole_tablet=True), "$4.43")
        for cost in ("$3.20", "$4.04", "$2.62", "$4.43", "$2.07"):
            self.assertIn(cost, self.tutorial)

    def test_stated_limits_match_code(self):
        for value in (data.MAX_FOODS, data.MAX_COMPONENTS, data.MAX_FILE_BYTES, data.MAX_FOOD_FILES):
            self.assertIn(f"{value:,}", self.readme)

    def test_every_tutorial_link_target_exists(self):
        for target in re.findall(r"\]\(((?!https?:)[^)#]+)\)", self.tutorial + self.readme):
            self.assertTrue((ROOT / target).exists(), target)


if __name__ == "__main__":
    unittest.main()
