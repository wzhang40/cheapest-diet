"""Bad input is refused with a clear message, and text never runs as code."""
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from diet.data import (InputError, build_food_table, build_limits, load_scenario,  # noqa: E402
                       number, parse_linear_expression)
from diet.report import safe_cell  # noqa: E402


class Numbers(unittest.TestCase):
    def test_refuses_non_numbers_and_infinities(self):
        for bad in ["abc", "nan", "inf", "-inf", "1e999", "1,5", ""]:
            with self.assertRaises(InputError):
                number(bad, "here", "price")

    def test_ranges(self):
        self.assertEqual(number("0.5", "here", "x", low=0, high=1), 0.5)
        with self.assertRaises(InputError):
            number("0", "here", "x", low=0, low_open=True)
        with self.assertRaises(InputError):
            number("2", "here", "x", high=1)
        self.assertIsNone(number(" ", "here", "x", blank_ok=True))


class Expressions(unittest.TestCase):
    def test_reads_linear_sums(self):
        self.assertEqual(parse_linear_expression("9*fat_g - 0.35*energy_kcal", "here"),
                         [(9.0, "fat_g"), (-0.35, "energy_kcal")])
        self.assertEqual(parse_linear_expression("fat_g + protein_g", "here"),
                         [(1.0, "fat_g"), (1.0, "protein_g")])

    def test_refuses_anything_else(self):
        for bad in ["__import__('os').system('ls')", "fat_g ** 2", "fat_g * protein_g",
                    "fat_g; protein_g", "fat_g protein_g", "eval(fat_g)", "", "9*"]:
            with self.assertRaises(InputError, msg=bad):
                parse_linear_expression(bad, "here")


class Spreadsheets(unittest.TestCase):
    def test_formula_like_text_is_defused(self):
        self.assertEqual(safe_cell("=HYPERLINK(\"x\")"), "'=HYPERLINK(\"x\")")
        self.assertEqual(safe_cell("+1"), "'+1")
        self.assertEqual(safe_cell("@x"), "'@x")
        self.assertEqual(safe_cell("Beans"), "Beans")


class Files(unittest.TestCase):
    """Copy the real data to a temporary folder, break one thing, expect a refusal."""

    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        shutil.copytree(ROOT / "data", self.tmp / "data")
        shutil.copytree(ROOT / "scenarios", self.tmp / "scenarios")
        self.scenario = self.tmp / "scenarios" / "raw_ingredients.json"

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def build(self):
        scenario = load_scenario(self.scenario)
        table = build_food_table(scenario)
        return build_limits(scenario, table)

    def edit(self, relative, old, new):
        path = self.tmp / relative
        text = path.read_text(encoding="utf-8")
        self.assertIn(old, text)
        path.write_text(text.replace(old, new, 1), encoding="utf-8")

    def assertRefused(self, fragment):
        with self.assertRaises(InputError) as caught:
            self.build()
        self.assertIn(fragment, str(caught.exception))

    def test_untouched_copy_works(self):
        limits, infos, profile = self.build()
        self.assertEqual(len(limits), 42)

    def test_negative_price(self):
        self.edit("data/foods_raw_ingredients.csv", "100 g,0.525,", "100 g,-0.525,")
        self.assertRefused("price_usd")

    def test_edible_fraction_above_one(self):
        self.edit("data/foods_raw_ingredients.csv", ",g,0.88,", ",g,1.88,")
        self.assertRefused("edible_fraction")

    def test_duplicate_food(self):
        self.edit("data/foods_raw_ingredients.csv", "flour_whole_wheat,", "flour_white,")
        self.assertRefused("listed twice")

    def test_bad_food_id(self):
        self.edit("data/foods_raw_ingredients.csv", "flour_whole_wheat,", "Flour Whole!,")
        self.assertRefused("food_id")

    def test_unknown_nutrient_source(self):
        self.edit("data/foods_raw_ingredients.csv", "usda_sr28:20081", "http://example.com")
        self.assertRefused("nutrients_from")

    def test_min_above_max(self):
        self.edit("data/limit_rules.csv", "calcium_mg,mg,1000,,2500,", "calcium_mg,mg,3000,,2500,")
        self.assertRefused("min is above max")

    def test_unit_mismatch(self):
        self.edit("data/limit_rules.csv", "calcium_mg,mg,", "calcium_mg,g,")
        self.assertRefused("unit")

    def test_unknown_scale(self):
        self.edit("data/limit_rules.csv", "14,body_weight_kg", "14,height_cm")
        self.assertRefused("scales_with")

    def test_unknown_scenario_key(self):
        data = json.loads(self.scenario.read_text(encoding="utf-8"))
        data["run_this"] = "rm -rf /"
        self.scenario.write_text(json.dumps(data), encoding="utf-8")
        self.assertRefused("unknown key")

    def test_duplicate_json_key(self):
        self.scenario.write_text('{"name": "a", "name": "b"}', encoding="utf-8")
        self.assertRefused("appears twice")

    def test_missing_file(self):
        data = json.loads(self.scenario.read_text(encoding="utf-8"))
        data["foods"] = "../data/nothing.csv"
        self.scenario.write_text(json.dumps(data), encoding="utf-8")
        self.assertRefused("not found")

    def use_two_food_files(self):
        data = json.loads(self.scenario.read_text(encoding="utf-8"))
        data["foods"] = ["../data/foods_raw_ingredients.csv", "../data/foods_ready_to_eat.csv"]
        self.scenario.write_text(json.dumps(data), encoding="utf-8")

    def test_two_food_files_count_a_shared_food_once(self):
        self.use_two_food_files()
        scenario = load_scenario(self.scenario)
        table = build_food_table(scenario)
        ids = [f.id for f in table.foods]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(len(ids), 44)               # 27 + 28, with 11 foods in both lists
        # Oats are boiled in the first list and soaked in the second: the cheaper way is kept.
        self.assertEqual(table.info["oats_rolled"].cost_fuel + table.info["oats_rolled"].cost_time, 0)

    def test_shared_food_must_have_the_same_price(self):
        self.use_two_food_files()
        self.edit("data/foods_ready_to_eat.csv", 'usda_sr28:16098,100 g,3.98,', 'usda_sr28:16098,100 g,2.98,')
        self.assertRefused("also in foods_raw_ingredients.csv")

    def test_foods_list_checked(self):
        for bad in [[], 5, ["../data/foods_raw_ingredients.csv"] * 11, ["../data/foods_raw_ingredients.csv", 3]]:
            data = json.loads(self.scenario.read_text(encoding="utf-8"))
            data["foods"] = bad
            self.scenario.write_text(json.dumps(data), encoding="utf-8")
            with self.assertRaises(InputError, msg=repr(bad)):
                self.build()

    def test_same_file_twice_is_refused(self):
        data = json.loads(self.scenario.read_text(encoding="utf-8"))
        data["foods"] = ["../data/foods_raw_ingredients.csv", "../data/foods_raw_ingredients.csv"]
        self.scenario.write_text(json.dumps(data), encoding="utf-8")
        self.assertRefused("listed twice")

    def test_profile_out_of_range(self):
        self.edit("data/profiles/reference_adult.json", '"body_weight_kg": 70', '"body_weight_kg": 7000')
        self.assertRefused("body_weight_kg")

    def test_derived_expression_with_code(self):
        self.edit("data/derived_components.csv", "9*fat_g - 0.35*energy_kcal", "__import__('os')")
        self.assertRefused("expression")

    def test_oversized_file(self):
        path = self.tmp / "data/label_nutrients.csv"
        path.write_text(path.read_text(encoding="utf-8") + "#" * 5_000_001, encoding="utf-8")
        self.assertRefused("limit")


if __name__ == "__main__":
    unittest.main()
