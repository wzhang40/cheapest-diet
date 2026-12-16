"""Write a solution as plain files people can read and check.

Output folders are written in full or not at all: everything goes into a
temporary folder next to the target, which is renamed into place at the end.
"""
from __future__ import annotations

import math

import csv
import io
import os
import shutil
import tempfile
from dataclasses import dataclass
from pathlib import Path

from .data import FoodTable, LimitInfo, Scenario
from .model import DietSolution, Food, Limit


class OutputExists(Exception):
    pass


def num(value: float | None, digits: int = 6) -> str:
    """A number with a fixed number of significant digits, so files compare exactly."""
    if value is None:
        return ""
    if abs(value) < 1e-12:            # rounding noise, far below the solver's precision
        return "0"
    return f"{value:.{digits}g}"


def safe_cell(text: str) -> str:
    """Spreadsheet programs treat a cell starting with = + - @ as a formula.
    Text cells get a leading apostrophe in that case, so they stay text."""
    if text and text[0] in "=+-@\t\r":
        return "'" + text
    return text


def csv_text(header: list[str], rows: list[list]) -> str:
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(header)
    for row in rows:
        writer.writerow([safe_cell(c) if isinstance(c, str) else c for c in row])
    return out.getvalue()


def write_folder(target: Path, files: dict[str, str], overwrite: bool) -> None:
    """Write all files into `target`, or change nothing if anything fails."""
    target = target.resolve()
    if target.exists() and not overwrite:
        raise OutputExists(f"{target} already exists; add --overwrite to replace it")
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix=".tmp-", dir=target.parent))
    try:
        for name, text in files.items():
            (tmp / name).write_text(text, encoding="utf-8", newline="\n")
        if target.exists():
            old = Path(tempfile.mkdtemp(prefix=".old-", dir=target.parent))
            os.replace(target, old / "x")
            os.replace(tmp, target)
            shutil.rmtree(old)
        else:
            os.replace(tmp, target)
    except BaseException:
        shutil.rmtree(tmp, ignore_errors=True)
        raise


def short(value: float | None) -> str:
    """A number for people to read: about 4 significant digits, never in e-notation."""
    if value is None:
        return ""
    if abs(value) < 1e-12:
        return "0"
    if abs(value) >= 1e-4:
        text = f"{value:.4g}"
        if "e" not in text and abs(float(text)) < 1000:
            return text
        return f"{value:,.0f}"          # 999.99996 becomes 1,000, like the other big numbers
    digits = 3 - math.floor(math.log10(abs(value)))
    return f"{value:.{digits}f}".rstrip("0")


# ------------------------------------------------------------------ the matrix
@dataclass
class MatrixRow:
    """One row of the solution written as A x: a value per food, then the total and the range."""
    name: str
    unit: str
    values: list
    total: float | None = None
    min: float | None = None
    max: float | None = None
    at_limit: str = ""


def matrix_foods(foods: list[Food], sol: DietSolution) -> list[Food]:
    """Columns in reading order: the foods used, most expensive first, then the rest as listed."""
    used = sorted((f for f in foods if sol.amounts[f.id] > 1e-9), key=lambda f: -f.cost * sol.amounts[f.id])
    return used + [f for f in foods if sol.amounts[f.id] <= 1e-9]


def solution_matrix(foods: list[Food], limits: list[Limit], sol: DietSolution,
                    units: dict[str, str] | None = None) -> list[MatrixRow]:
    """The whole linear program and its answer in one table.

    Row "amount" is the vector x (units of each food per day), with each food's own
    lower and upper limit below it. Row "cost_usd" holds the price c of one unit of each
    food, and every other row the amount of one nutrient in one unit of each food (the
    matrix A). Total is each row times x, added up: the cost c.x and the nutrients A x.
    """
    units = units or {}
    tight = tight_rules(sol)
    rows = [MatrixRow("amount", "units per day", [sol.amounts[f.id] for f in foods])]
    if any(f.min_units is not None for f in foods):
        rows.append(MatrixRow("amount_min", "units per day", [f.min_units for f in foods]))
    if any(f.max_units is not None for f in foods):
        rows.append(MatrixRow("amount_max", "units per day", [f.max_units for f in foods]))
    rows.append(MatrixRow("cost_usd", "USD per unit", [f.cost for f in foods], total=sol.cost))
    for lim in limits:
        rows.append(MatrixRow(lim.component, units.get(lim.component, ""),
                              [f.amounts[lim.component] for f in foods], sol.totals[lim.component],
                              lim.min, lim.max, tight.get(lim.component, "")))
    return rows


def matrix_csv(foods: list[Food], rows: list[MatrixRow], food_units: dict[str, str] | None = None) -> str:
    header = ["row", "unit"] + [f.id for f in foods] + ["total", "min", "max", "at_limit"]
    out = []
    if food_units:
        out.append(["unit_of_food", ""] + [food_units[f.id] for f in foods] + ["", "", "", ""])
    for r in rows:
        out.append([r.name, r.unit] + [num(v) for v in r.values]
                   + [num(r.total), num(r.min), num(r.max), r.at_limit])
    return csv_text(header, out)


def matrix_markdown(foods: list[Food], rows: list[MatrixRow], table: FoodTable) -> list[str]:
    head = ["Row", "Unit"] + [table.info[f.id].name for f in foods] + ["Total", "Min", "Max", "At a limit"]
    lines = ["| " + " | ".join(h.replace("|", "/") for h in head) + " |",
             "| " + " | ".join(["---", "---"] + ["--:"] * (len(foods) + 3) + ["---"]) + " |",
             "| unit_of_food | | " + " | ".join(table.info[f.id].unit for f in foods) + " | | | | |"]
    for r in rows:
        cells = [r.name, r.unit] + [short(v) for v in r.values] + [short(r.total), short(r.min), short(r.max), r.at_limit]
        lines.append("| " + " | ".join(cells) + " |")
    return lines


def matrix_text(foods: list[Food], rows: list[MatrixRow]) -> str:
    """The matrix as plain text with aligned columns, for printing."""
    grid = [["", "unit"] + [f.id for f in foods] + ["total", "min", "max", "at_limit"]]
    grid += [[r.name, r.unit] + [short(v) for v in r.values]
             + [short(r.total), short(r.min), short(r.max), r.at_limit] for r in rows]
    widths = [max(len(row[i]) for row in grid) for i in range(len(grid[0]))]
    return "\n".join("  ".join(c.ljust(w) if i < 2 else c.rjust(w) for i, (c, w) in enumerate(zip(row, widths))).rstrip()
                     for row in grid)


# ------------------------------------------------------------------ tables
def core_tables(table: FoodTable, limits: list[Limit]) -> dict[str, str]:
    """The two tables the core solver reads (run.py core can solve them again)."""
    comps = [lim.component for lim in limits]
    food_rows = [[f.id, num(f.cost, 10), num(f.min_units), num(f.max_units)]
                 + [num(f.amounts[c], 10) for c in comps] for f in table.foods]
    limit_rows = [[lim.component, num(lim.min, 10), num(lim.max, 10)] for lim in limits]
    return {"food_table.csv": csv_text(["food_id", "cost", "min_units", "max_units"] + comps, food_rows),
            "limits.csv": csv_text(["component", "min", "max"], limit_rows)}


def scenario_files(scenario: Scenario, table: FoodTable, limits: list[Limit],
                   infos: list[LimitInfo], profile: dict, sol: DietSolution) -> dict[str, str]:
    files = core_tables(table, limits)
    chosen = [f for f in table.foods if sol.amounts[f.id] > 1e-9]
    chosen.sort(key=lambda f: -f.cost * sol.amounts[f.id])

    diet_rows = []
    for f in chosen:
        i, x = table.info[f.id], sol.amounts[f.id]
        grams = i.unit == "100 g"
        diet_rows.append([f.id, i.name, i.unit, num(x), num(100 * x) if grams else "",
                          num(100 * x / i.edible_fraction) if grams else "",
                          num(f.cost * x), num(i.cost_purchase * x), num(i.cost_fuel * x),
                          num(i.cost_time * x), i.price_source, i.price_date])
    files["diet.csv"] = csv_text(
        ["food_id", "name", "unit", "units_per_day", "eat_g_per_day", "buy_g_per_day",
         "cost_per_day", "of_which_purchase", "of_which_fuel", "of_which_time",
         "price_source", "price_date"], diet_rows)

    tight = tight_rules(sol)
    files["nutrients.csv"] = csv_text(
        ["component", "unit", "total", "min", "max", "tight"],
        [[li.component, li.unit, num(sol.totals[li.component]), num(li.min), num(li.max),
          tight.get(li.component, "")] for li in infos])

    def rule_unit(r):
        return table.units[r.name] if r.kind in ("min", "max") else table.info[r.name].unit
    files["shadow_prices.csv"] = csv_text(
        ["rule", "name", "bound", "unit", "extra_cost_per_unit_stricter"],
        [[r.kind, r.name, num(r.bound), rule_unit(r), num(y)] for r, y in priced_rules(sol)])

    files["all_foods.csv"] = csv_text(
        ["food_id", "name", "cost_per_unit", "units_per_day", "reduced_cost"],
        [[f.id, table.info[f.id].name, num(f.cost), num(sol.amounts[f.id]),
          num(max(0.0, sol.reduced_costs[f.id]))] for f in table.foods])

    files["missing_values.csv"] = csv_text(["food_id", "component"], [list(m) for m in table.missing])
    columns = matrix_foods(table.foods, sol)
    files["matrix.csv"] = matrix_csv(columns, solution_matrix(columns, limits, sol, table.units),
                                     {f.id: table.info[f.id].unit for f in table.foods})
    files["summary.md"] = summary_markdown(scenario, table, limits, infos, profile, sol)
    return files


def tight_rules(sol: DietSolution) -> dict[str, str]:
    """Components whose total sits exactly on a limit."""
    out = {}
    for r in sol.rules:
        if r.kind not in ("min", "max"):
            continue
        total = sol.totals[r.name]
        if abs(total - r.bound) <= 1e-6 * max(1.0, abs(r.bound)):
            out[r.name] = r.kind
    return out


def priced_rules(sol: DietSolution) -> list:
    pairs = [(r, y) for r, y in zip(sol.rules, sol.shadow_prices) if y > 1e-12]
    return sorted(pairs, key=lambda p: -p[1] * max(1.0, abs(p[0].bound)))


# ------------------------------------------------------------------ summary
def money(v: float) -> str:
    return f"${v:,.2f}"


def summary_markdown(scenario: Scenario, table: FoodTable, limits: list[Limit],
                     infos: list[LimitInfo], profile: dict, sol: DietSolution) -> str:
    chosen = [f for f in table.foods if sol.amounts[f.id] > 1e-9]
    chosen.sort(key=lambda f: -f.cost * sol.amounts[f.id])
    purchase = math.fsum(table.info[f.id].cost_purchase * sol.amounts[f.id] for f in chosen)
    fuel = math.fsum(table.info[f.id].cost_fuel * sol.amounts[f.id] for f in chosen)
    time = math.fsum(table.info[f.id].cost_time * sol.amounts[f.id] for f in chosen)
    lines = [f"# {scenario.name}", "",
             f"**Cost: {money(sol.cost)} per day** ({money(sol.cost * 7)} per week, "
             f"{money(sol.cost * 365)} per year).", ""]
    if scenario.description:
        lines += [scenario.description, ""]
    lines += [f"- Person: {profile['name']}, {num(profile['body_weight_kg'])} kg, "
              f"{num(profile['energy_kcal'])} kcal a day.",
              f"- Foods available: {len(table.foods)}. Foods chosen: {len(chosen)}.",
              f"- Electricity {money(scenario.electricity_usd_per_kwh)}/kWh; cooking time valued at "
              f"{money(scenario.time_value_usd_per_hour)}/hour."]
    lines += [f"- {n}" for n in scenario.notes]
    lines += ["- This is the output of a math model, not medical or dietary advice.", ""]
    lines += ["## What to eat each day", "",
              "| Food | Eat per day | Buy per day | Cost per day |", "| --- | --- | --- | --- |"]
    for f in chosen:
        i, x = table.info[f.id], sol.amounts[f.id]
        if i.unit == "100 g":
            eat, buy = f"{100 * x:.0f} g", f"{100 * x / i.edible_fraction:.0f} g"
        else:
            eat, buy = f"{x:.2f} {i.unit}", "-"
        lines.append(f"| {i.name} | {eat} | {buy} | {money(f.cost * x)} |")
    lines += ["", f"Buying the food: {money(purchase)}. Cooking fuel: {money(fuel)}. "
              f"Cooking time: {money(time)}.", ""]
    lines += ["## Rules that set the price", "",
              "How much more a day the diet would cost if the rule were one unit stricter.", "",
              "| Rule | Bound | Extra cost per unit |", "| --- | --- | --- |"]
    for r, y in priced_rules(sol):
        if r.kind in ("min", "max"):
            label, unit = f"{r.name} ({r.kind})", table.units[r.name]
        else:
            label, unit = f"{table.info[r.name].name} ({r.kind})", table.info[r.name].unit
        lines.append(f"| {label} | {num(r.bound, 4)} {unit} | ${num(y, 3)} |")
    tight = tight_rules(sol)
    lines += ["", "## Every limited component", "",
              "| Component | Total | Min | Max | At a limit |", "| --- | --- | --- | --- | --- |"]
    for li in infos:
        lines.append(f"| {li.component} | {num(sol.totals[li.component], 4)} {li.unit} | "
                     f"{num(li.min, 4)} | {num(li.max, 4)} | {tight.get(li.component, '')} |")
    if table.missing:
        lines += ["", f"{len(table.missing)} USDA values were missing and count as zero; "
                  "see missing_values.csv."]
    lines += ["", "## The solution as a matrix", "",
              "Each food column holds its price and nutrients per unit (the prices c on top of the "
              "matrix A). Multiply each column by the amount in the first row and add across: that "
              "gives the Total column (c.x and A x), which must lie between Min and Max. "
              f"Only the {len(chosen)} foods used are shown; matrix.csv has all {len(table.foods)}.", ""]
    lines += matrix_markdown(chosen, solution_matrix(chosen, limits, sol, table.units), table)
    return "\n".join(lines) + "\n"
