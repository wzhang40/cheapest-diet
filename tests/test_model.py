"""The diet model on the real data, checked a second way."""
import csv
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from diet.data import build_food_table, build_limits, load_core_tables, load_scenario  # noqa: E402
from diet.model import Food, Limit, explain_infeasible, solve_diet, verify_certificate  # noqa: E402

SCENARIOS = ["raw_ingredients", "ready_to_eat", "any_food"]


def solve(name, **changes):
    scenario = load_scenario(ROOT / "scenarios" / f"{name}.json")
    for key, value in changes.items():
        setattr(scenario, key, value)
    table = build_food_table(scenario)
    limits, infos, profile = build_limits(scenario, table)
    return scenario, table, limits, solve_diet(table.foods, limits)


def independent_totals(scenario, amounts):
    """Add up every component straight from the raw files, without diet/data.py."""
    def rows(key):
        files = scenario.files[key] if key == "foods" else [scenario.files[key]]
        out = []
        for file in files:
            with open(file, encoding="utf-8-sig", newline="") as fh:
                out += list(csv.DictReader(fh))
        return out
    foods = {r["food_id"]: r for r in rows("foods")}
    usda = {(r["ndb_no"], r["nutrient_number"]): float(r["value_per_100g"]) for r in rows("usda_extract")}
    labels = {(r["nutrients_from"], r["component"]): float(r["amount_per_unit"]) for r in rows("label_nutrients")}
    totals = {}
    for m in rows("nutrient_map"):
        comp, total = m["component"], 0.0
        for fid, units in amounts.items():
            src = foods[fid]["nutrients_from"]
            if (src, comp) in labels:
                per_unit = labels[(src, comp)]
            elif src.startswith("usda_sr28:") and m["usda_sr28_numbers"]:
                ndb = src.split(":")[1]
                per_unit = sum(usda.get((ndb, n), 0.0) for n in m["usda_sr28_numbers"].split("+"))
                per_unit *= float(m["usda_factor"])
            else:
                per_unit = 0.0
            total += units * per_unit
        totals[comp] = total
    return totals


class TinyExample(unittest.TestCase):
    def test_matches_hand_solution(self):
        foods, limits = load_core_tables(ROOT / "examples/tiny/food_table.csv", ROOT / "examples/tiny/limits.csv")
        sol = solve_diet(foods, limits)
        det = 365 * 21.4 - 347 * 7.1                      # Cramer's rule, TUTORIAL.md section 2
        rice = (2000 * 21.4 - 347 * 56) / det
        beans = (365 * 56 - 7.1 * 2000) / det
        self.assertAlmostEqual(sol.amounts["rice"], rice, places=9)
        self.assertAlmostEqual(sol.amounts["beans"], beans, places=9)
        self.assertAlmostEqual(sol.cost, 0.25 * rice + 0.36 * beans, places=12)

    def test_impossible_limits_are_explained(self):
        foods = [Food("rice", 0.25, {"energy_kcal": 365, "protein_g": 7.1}),
                 Food("beans", 0.36, {"energy_kcal": 347, "protein_g": 21.4})]
        limits = [Limit("energy_kcal", 2000, None), Limit("protein_g", 56, 40)]
        self.assertEqual(solve_diet(foods, limits).status, "infeasible")
        self.assertEqual({m[0] for m in explain_infeasible(foods, limits)}, {"protein_g"})


class Scenarios(unittest.TestCase):
    def test_certificate_holds(self):
        for name in SCENARIOS:
            _, table, _, sol = solve(name)
            self.assertEqual(sol.status, "optimal", name)
            self.assertEqual(verify_certificate(table.foods, sol), [], name)

    def test_certificate_catches_a_wrong_answer(self):
        """Break the answer on purpose: the check must notice."""
        _, table, _, sol = solve("raw_ingredients")
        cheapest = min(table.foods, key=lambda f: f.cost)
        sol.amounts[cheapest.id] += 0.5                     # a different diet...
        self.assertNotEqual(verify_certificate(table.foods, sol), [])
        _, table, _, sol = solve("raw_ingredients")
        sol.cost *= 1.01                                    # ...or a wrong cost
        self.assertNotEqual(verify_certificate(table.foods, sol), [])

    def test_totals_recomputed_from_raw_files(self):
        for name in SCENARIOS:
            scenario, table, limits, sol = solve(name)
            again = independent_totals(scenario, sol.amounts)
            for lim in limits:
                if lim.component not in again:              # derived components
                    continue
                total = again[lim.component]
                self.assertAlmostEqual(total, sol.totals[lim.component], delta=1e-6 * max(1, abs(total)))
                if lim.min is not None:
                    self.assertGreaterEqual(total, lim.min * (1 - 1e-7), (name, lim.component))
                if lim.max is not None:
                    self.assertLessEqual(total, lim.max * (1 + 1e-7), (name, lim.component))

    def test_cost_recomputed_from_shelf_prices(self):
        for name in SCENARIOS:
            scenario, table, _, sol = solve(name)
            options = {}        # every row for each food: a food in two lists has two
            for file in scenario.files["foods"]:
                with open(file, encoding="utf-8", newline="") as fh:
                    for r in csv.DictReader(fh):
                        options.setdefault(r["food_id"], []).append(r)
            cost = 0.0
            for fid, units in sol.amounts.items():
                # the cheaper way to prepare it counts (DECISIONS.md D18)
                f = min(options[fid], key=lambda r: float(r["cook_kwh_per_kg"] or 0) * scenario.electricity_usd_per_kwh
                        + float(r["active_min_per_kg"] or 0) / 60 * scenario.time_value_usd_per_hour)
                if f["unit"] == "100 g":
                    per = float(f["price_usd"]) / float(f["package_size"]) * 100 / float(f["edible_fraction"])
                    per += float(f["cook_kwh_per_kg"]) * 0.1 * scenario.electricity_usd_per_kwh
                    per += float(f["active_min_per_kg"]) * 0.1 / 60 * scenario.time_value_usd_per_hour
                else:
                    per = float(f["price_usd"]) / float(f["package_size"])
                cost += units * per
            self.assertAlmostEqual(cost, sol.cost, places=9)

    def test_ready_to_eat_has_no_fuel_or_time_cost(self):
        _, table, _, _ = solve("ready_to_eat")
        self.assertTrue(all(i.cost_fuel == 0 and i.cost_time == 0 for i in table.info.values()))

    def test_more_foods_never_cost_more(self):
        """Example 3 may use every food of example 2, at the same cost (no cooking costs in either)."""
        *_, rte = solve("ready_to_eat")
        *_, everything = solve("any_food")
        *_, raw_free = solve("raw_ingredients", electricity_usd_per_kwh=0.0, time_value_usd_per_hour=0.0)
        self.assertLessEqual(everything.cost, rte.cost + 1e-12)
        self.assertLessEqual(everything.cost, raw_free.cost + 1e-12)

    def test_free_cooking_time_example_in_tutorial(self):
        """TUTORIAL.md section 11 quotes this result."""
        _, table, _, sol = solve("raw_ingredients", time_value_usd_per_hour=0.0)
        self.assertEqual(f"{sol.cost:.2f}", "2.07")
        self.assertGreater(sol.amounts["flour_white"], 0)


if __name__ == "__main__":
    unittest.main()
