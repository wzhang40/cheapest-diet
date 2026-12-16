"""Read and check the input files, then build the solver's food table and limits.

Every file is untrusted input. It is read as plain text (CSV or JSON), checked
field by field, and refused with a clear message if anything is wrong. Nothing
in a file is ever run as code: the only formulas allowed (derived components)
go through a small parser that accepts "number * name + number * name ...".

Files (see README.md for their columns):
  scenario JSON      which files to use, plus electricity price and value of time
  foods CSV          what the store sells: price, package, nutrient source, cooking effort
  nutrient map CSV   which USDA nutrient numbers make each component
  USDA extract CSV   USDA nutrient values per 100 g
  label CSV          values from labels and other sources (add to or replace USDA values)
  derived CSV        new components made from others, e.g. 9*fat_g - 0.35*energy_kcal
  limit rules CSV    min and max for each component, possibly per kg or per kcal
  profile JSON       the person: body weight and energy need
"""
from __future__ import annotations

import csv
import io
import json
import math
import re
from dataclasses import dataclass, field
from pathlib import Path

from .model import Food, Limit

# Limits that protect against huge or malformed inputs (stated in README.md).
MAX_FILE_BYTES = 5_000_000
MAX_FOODS = 500
MAX_COMPONENTS = 200
MAX_TEXT = 300
MAX_FOOD_FILES = 10

ID_RE = re.compile(r"^[a-z0-9_]{1,64}$")
SOURCE_RE = re.compile(r"^(usda_sr28:\d{5}|label:[a-z0-9_]{1,64})$")
UNITS_PER_PACKAGE = {"100 g": "g", "tablet": "tablet", "item": "item"}
PROFILE_SETTINGS = {"body_weight_kg": (20, 300), "energy_kcal": (800, 6000)}


class InputError(Exception):
    """A problem with an input file; the message says where and what."""


# ------------------------------------------------------------------ reading
def _read_text(path: Path) -> str:
    if not path.is_file():
        raise InputError(f"{path}: file not found")
    size = path.stat().st_size
    if size > MAX_FILE_BYTES:
        raise InputError(f"{path}: {size} bytes is larger than the {MAX_FILE_BYTES}-byte limit")
    try:
        return path.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError as err:
        raise InputError(f"{path}: not UTF-8 text ({err.reason})") from None


def read_csv(path: Path, required: list[str], max_rows: int = 100_000) -> list[dict[str, str]]:
    """Rows as dictionaries of text. Checks the header and row count."""
    text = _read_text(path)
    reader = csv.DictReader(io.StringIO(text, newline=""))
    header = reader.fieldnames or []
    if len(set(header)) != len(header):
        raise InputError(f"{path}: a column name appears twice")
    missing = [c for c in required if c not in header]
    if missing:
        raise InputError(f"{path}: missing column(s) {missing}")
    rows = []
    for row in reader:
        line_no = reader.line_num          # the file line where this row ends
        if None in row or any(v is None for v in row.values()):
            raise InputError(f"{path}, line {line_no}: wrong number of fields")
        row["_where"] = f"{path.name}, line {line_no}"
        rows.append(row)
        if len(rows) > max_rows:
            raise InputError(f"{path}: more than {max_rows} rows")
    return rows


def read_json(path: Path) -> dict:
    def no_duplicates(pairs):
        keys = [k for k, _ in pairs]
        if len(keys) != len(set(keys)):
            raise InputError(f"{path}: a key appears twice")
        return dict(pairs)
    try:
        data = json.loads(_read_text(path), object_pairs_hook=no_duplicates)
    except json.JSONDecodeError as err:
        raise InputError(f"{path}: not valid JSON ({err.msg}, line {err.lineno})") from None
    if not isinstance(data, dict):
        raise InputError(f"{path}: expected a JSON object")
    return data


# ------------------------------------------------------------------ checking
def number(text: str, where: str, field_name: str, *, blank_ok: bool = False,
           low: float | None = None, high: float | None = None,
           low_open: bool = False) -> float | None:
    """A finite number within [low, high] (or (low, high] if low_open)."""
    text = (text or "").strip()
    if text == "":
        if blank_ok:
            return None
        raise InputError(f"{where}: {field_name} is empty")
    try:
        value = float(text)
    except ValueError:
        raise InputError(f"{where}: {field_name} '{text[:40]}' is not a number") from None
    if not math.isfinite(value):
        raise InputError(f"{where}: {field_name} must be a finite number")
    if low is not None and (value < low or (low_open and value == low)):
        raise InputError(f"{where}: {field_name} {value} is too small")
    if high is not None and value > high:
        raise InputError(f"{where}: {field_name} {value} is too large")
    return value


def plain_text(text: str, where: str, field_name: str) -> str:
    text = (text or "").strip()
    if len(text) > MAX_TEXT:
        raise InputError(f"{where}: {field_name} is longer than {MAX_TEXT} characters")
    if any(ord(ch) < 32 for ch in text):
        raise InputError(f"{where}: {field_name} contains control characters")
    return text


def identifier(text: str, where: str, field_name: str) -> str:
    text = (text or "").strip()
    if not ID_RE.match(text):
        raise InputError(f"{where}: {field_name} '{text[:40]}' must be 1-64 of a-z, 0-9 and _")
    return text


# ------------------------------------------------------------------ scenario
SCENARIO_KEYS = {
    "name": str, "description": str, "notes": list,
    "foods": (str, list), "profile": str, "limit_rules": str,
    "nutrient_map": str, "usda_extract": str, "label_nutrients": str, "derived_components": str,
    "electricity_usd_per_kwh": (int, float), "time_value_usd_per_hour": (int, float),
}
REQUIRED_SCENARIO_KEYS = ["name", "foods", "profile", "limit_rules", "nutrient_map",
                          "usda_extract", "label_nutrients", "electricity_usd_per_kwh",
                          "time_value_usd_per_hour"]


@dataclass
class Scenario:
    path: Path
    name: str
    description: str
    notes: list[str]
    files: dict              # input files by key; "foods" is a list of files
    electricity_usd_per_kwh: float
    time_value_usd_per_hour: float


def load_scenario(path: Path) -> Scenario:
    data = read_json(path)
    unknown = set(data) - set(SCENARIO_KEYS)
    if unknown:
        raise InputError(f"{path}: unknown key(s) {sorted(unknown)}")
    for key in REQUIRED_SCENARIO_KEYS:
        if key not in data:
            raise InputError(f"{path}: missing key '{key}'")
    for key, kind in SCENARIO_KEYS.items():
        if key in data and (not isinstance(data[key], kind) or isinstance(data[key], bool)):
            raise InputError(f"{path}: '{key}' has the wrong type")
    notes = data.get("notes", [])
    if not all(isinstance(n, str) for n in notes):
        raise InputError(f"{path}: 'notes' must be a list of text")
    # "foods" is one file or a list of files (a food listed in two of them counts once).
    food_files = data["foods"] if isinstance(data["foods"], list) else [data["foods"]]
    if not 1 <= len(food_files) <= MAX_FOOD_FILES or not all(isinstance(n, str) for n in food_files):
        raise InputError(f"{path}: 'foods' must be a file name or a list of 1 to {MAX_FOOD_FILES} file names")

    def existing(key: str, name: str) -> Path:
        file = (path.parent / name).resolve()
        if not file.is_file():
            raise InputError(f"{path}: '{key}' file {name} not found")
        return file

    files = {"foods": [existing("foods", name) for name in food_files]}
    for key in ["profile", "limit_rules", "nutrient_map", "usda_extract",
                "label_nutrients", "derived_components"]:
        if key in data:
            files[key] = existing(key, data[key])
    where = str(path)
    return Scenario(
        path=path,
        name=plain_text(data["name"], where, "name"),
        description=plain_text(data.get("description", ""), where, "description"),
        notes=[plain_text(n, where, "note") for n in notes],
        files=files,
        electricity_usd_per_kwh=number(str(data["electricity_usd_per_kwh"]), where,
                                       "electricity_usd_per_kwh", low=0, high=10),
        time_value_usd_per_hour=number(str(data["time_value_usd_per_hour"]), where,
                                       "time_value_usd_per_hour", low=0, high=1000),
    )


# ------------------------------------------------------------------ food table
@dataclass
class FoodInfo:
    """Everything about a food that the report needs besides the solver's numbers."""
    id: str
    name: str
    category: str
    unit: str
    edible_fraction: float
    cost_purchase: float
    cost_fuel: float
    cost_time: float
    price_source: str
    price_date: str


@dataclass
class FoodTable:
    foods: list[Food]
    info: dict[str, FoodInfo]
    components: list[str]
    units: dict[str, str]
    missing: list[tuple[str, str]] = field(default_factory=list)   # (food_id, component)


def parse_linear_expression(text: str, where: str) -> list[tuple[float, str]]:
    """'9*fat_g - 0.35*energy_kcal' -> [(9.0, 'fat_g'), (-0.35, 'energy_kcal')].

    Only sums of (number * name) are accepted, so the program stays linear and
    nothing in the text can run as code.
    """
    term = re.compile(r"\s*([+-])?\s*(?:(\d+(?:\.\d+)?)\s*\*\s*)?([a-z][a-z0-9_]{0,63})\s*")
    terms, pos, first = [], 0, True
    text = text.strip()
    if not text or len(text) > MAX_TEXT:
        raise InputError(f"{where}: expression is empty or too long")
    while pos < len(text):
        m = term.match(text, pos)
        if not m or m.end() == pos or (not first and m.group(1) is None):
            raise InputError(f"{where}: cannot read expression near '{text[pos:pos + 20]}'")
        sign = -1.0 if m.group(1) == "-" else 1.0
        coef = float(m.group(2)) if m.group(2) else 1.0
        terms.append((sign * coef, m.group(3)))
        pos, first = m.end(), False
    return terms


def unit_cost(price: float, package_size: float, unit: str, edible_fraction: float,
              kwh_per_kg: float, minutes_per_kg: float, scenario: Scenario) -> tuple[float, float, float]:
    """Dollars for ONE unit of food, split into (purchase, fuel, time).

    For a 100 g unit you eat 100 g, but you must buy 100 / edible_fraction grams
    because peel, bone or shell is thrown away. Fuel and time are given per kg
    of edible food, and one unit is 0.1 kg. Counted units (tablets) cost
    price / package_size and need no cooking.
    """
    if unit == "100 g":
        purchase = price / package_size * 100.0 / edible_fraction
        kg = 0.1
    else:
        purchase = price / package_size
        kg = 0.0
    fuel = kwh_per_kg * kg * scenario.electricity_usd_per_kwh
    time = minutes_per_kg * kg / 60.0 * scenario.time_value_usd_per_hour
    return purchase, fuel, time


def food_info(fid, row, w, unit, edible, purchase, fuel, time) -> FoodInfo:
    return FoodInfo(fid, plain_text(row["name"], w, "name"),
                    identifier(row["category"], w, "category"), unit, edible,
                    purchase, fuel, time,
                    plain_text(row["price_source"], w, "price_source"),
                    plain_text(row["price_date"], w, "price_date"))


def build_food_table(scenario: Scenario) -> FoodTable:
    f = scenario.files
    nmap = read_csv(f["nutrient_map"], ["component", "unit", "usda_sr28_numbers", "usda_factor", "if_missing"])
    components, units, usda_numbers, zero_if_missing = [], {}, {}, set()
    for row in nmap:
        comp = identifier(row["component"], row["_where"], "component")
        if comp in units:
            raise InputError(f"{row['_where']}: component {comp} listed twice")
        components.append(comp)
        units[comp] = plain_text(row["unit"], row["_where"], "unit")
        if row["if_missing"].strip() not in ("unknown", "zero"):
            raise InputError(f"{row['_where']}: if_missing must be 'unknown' or 'zero'")
        if row["if_missing"].strip() == "zero":
            zero_if_missing.add(comp)     # e.g. supplement-only magnesium: foods have none
        nums = row["usda_sr28_numbers"].strip()
        if nums:
            if not re.fullmatch(r"\d{3}(\+\d{3})*", nums):
                raise InputError(f"{row['_where']}: usda_sr28_numbers must look like 203 or 506+507")
            factor = number(row["usda_factor"], row["_where"], "usda_factor", low=0, low_open=True)
            usda_numbers[comp] = (nums.split("+"), factor)
    if len(components) > MAX_COMPONENTS:
        raise InputError(f"{f['nutrient_map']}: more than {MAX_COMPONENTS} components")

    usda = {}
    for row in read_csv(f["usda_extract"], ["ndb_no", "nutrient_number", "value_per_100g"]):
        key = (row["ndb_no"].strip(), row["nutrient_number"].strip())
        usda[key] = number(row["value_per_100g"], row["_where"], "value_per_100g", low=0)

    labels: dict[str, dict[str, float]] = {}
    for row in read_csv(f["label_nutrients"], ["nutrients_from", "component", "amount_per_unit"]):
        src = row["nutrients_from"].strip()
        if not SOURCE_RE.match(src):
            raise InputError(f"{row['_where']}: bad nutrients_from '{src[:40]}'")
        comp = row["component"].strip()
        if comp not in units:
            raise InputError(f"{row['_where']}: unknown component '{comp[:40]}'")
        labels.setdefault(src, {})[comp] = number(row["amount_per_unit"], row["_where"],
                                                  "amount_per_unit", low=0)

    required = ["food_id", "name", "category", "nutrients_from", "unit", "price_usd",
                "package_size", "package_unit", "edible_fraction", "cook_kwh_per_kg",
                "active_min_per_kg", "min_units", "max_units", "price_source", "price_date"]
    foods, info, missing = [], {}, []
    first_seen: dict[str, tuple] = {}      # food_id -> (file, what is bought)
    rows = [(file, row) for file in f["foods"] for row in read_csv(file, required, max_rows=MAX_FOODS)]
    for file, row in rows:
        w = row["_where"]
        fid = identifier(row["food_id"], w, "food_id")
        src = row["nutrients_from"].strip()
        if not SOURCE_RE.match(src):
            raise InputError(f"{w}: nutrients_from must be usda_sr28:NNNNN or label:name")
        unit = row["unit"].strip()
        if unit not in UNITS_PER_PACKAGE:
            raise InputError(f"{w}: unit must be one of {sorted(UNITS_PER_PACKAGE)}")
        if row["package_unit"].strip() != UNITS_PER_PACKAGE[unit]:
            raise InputError(f"{w}: package_unit must be '{UNITS_PER_PACKAGE[unit]}' when unit is '{unit}'")
        price = number(row["price_usd"], w, "price_usd", low=0, low_open=True, high=10_000)
        size = number(row["package_size"], w, "package_size", low=0, low_open=True, high=1e7)
        edible = number(row["edible_fraction"], w, "edible_fraction", low=0, low_open=True, high=1)
        kwh = number(row["cook_kwh_per_kg"], w, "cook_kwh_per_kg", blank_ok=True, low=0, high=100) or 0.0
        minutes = number(row["active_min_per_kg"], w, "active_min_per_kg", blank_ok=True, low=0, high=10_000) or 0.0
        lo = number(row["min_units"], w, "min_units", blank_ok=True, low=0, high=1e6)
        hi = number(row["max_units"], w, "max_units", blank_ok=True, low=0, high=1e6)
        if lo is not None and hi is not None and lo > hi:
            raise InputError(f"{w}: min_units is above max_units")
        purchase, fuel, time = unit_cost(price, size, unit, edible, kwh, minutes, scenario)

        # The same food in two files must be the same thing, bought at the same price.
        # It may be prepared differently (soaked or boiled, say). The cheaper way is kept,
        # which is what the solver would choose anyway, since the nutrients are the same.
        bought = (src, unit, price, size, edible, lo, hi)
        if fid in first_seen:
            first_file, first_bought = first_seen[fid]
            if first_file == file:
                raise InputError(f"{w}: food_id {fid} listed twice")
            if bought != first_bought:
                raise InputError(f"{w}: food_id {fid} is also in {first_file.name} with a different "
                                 "price, package, edible share, min/max or nutrient source")
            if fuel + time < info[fid].cost_fuel + info[fid].cost_time:
                next(food for food in foods if food.id == fid).cost = purchase + fuel + time
                info[fid] = food_info(fid, row, w, unit, edible, purchase, fuel, time)
            continue
        first_seen[fid] = (file, bought)

        if src.startswith("usda_sr28:"):
            ndb = src.split(":", 1)[1]
            if not any(k[0] == ndb for k in usda):
                raise InputError(f"{w}: USDA food {ndb} is not in the USDA extract; run tools/extract_usda_sr28.py")
            values: dict[str, float | None] = {}
            for comp in components:
                if comp not in usda_numbers:
                    values[comp] = None
                    continue
                nums, factor = usda_numbers[comp]
                parts = [usda.get((ndb, n)) for n in nums]
                values[comp] = None if any(p is None for p in parts) else math.fsum(parts) * factor
            if unit != "100 g":
                raise InputError(f"{w}: USDA values are per 100 g, so unit must be '100 g'")
        else:
            values = {comp: None for comp in components}
        values.update(labels.get(src, {}))
        amounts = {}
        for comp in components:
            v = values[comp]
            if v is None:
                if src.startswith("usda_sr28:") and comp not in zero_if_missing:
                    missing.append((fid, comp))   # unknown: counted as zero (DECISIONS.md)
                v = 0.0                           # a label lists what is in the product
            amounts[comp] = v

        foods.append(Food(fid, purchase + fuel + time, amounts, lo, hi))
        info[fid] = food_info(fid, row, w, unit, edible, purchase, fuel, time)
    if not foods:
        raise InputError(f"{f['foods'][0]}: no foods")
    if len(foods) > MAX_FOODS:
        raise InputError(f"{scenario.path}: more than {MAX_FOODS} foods in all")

    if "derived_components" in f:
        for row in read_csv(f["derived_components"], ["component", "unit", "expression"]):
            comp = identifier(row["component"], row["_where"], "component")
            if comp in units:
                raise InputError(f"{row['_where']}: component {comp} already exists")
            terms = parse_linear_expression(row["expression"], row["_where"])
            for _, name in terms:
                if name not in units:
                    raise InputError(f"{row['_where']}: unknown component '{name}'")
            for food in foods:
                food.amounts[comp] = math.fsum(c * food.amounts[name] for c, name in terms)
            components.append(comp)
            units[comp] = plain_text(row["unit"], row["_where"], "unit")
    return FoodTable(foods, info, components, units, missing)


# ------------------------------------------------------------------ limits
@dataclass
class LimitInfo:
    component: str
    unit: str
    min: float | None
    max: float | None
    why: str


def load_profile(path: Path) -> dict:
    data = read_json(path)
    unknown = set(data) - set(PROFILE_SETTINGS) - {"name", "description"}
    if unknown:
        raise InputError(f"{path}: unknown key(s) {sorted(unknown)}")
    profile = {"name": plain_text(str(data.get("name", "")), str(path), "name"),
               "description": plain_text(str(data.get("description", "")), str(path), "description")}
    for key, (low, high) in PROFILE_SETTINGS.items():
        if key not in data or isinstance(data[key], bool) or not isinstance(data[key], (int, float)):
            raise InputError(f"{path}: '{key}' must be a number")
        profile[key] = number(str(data[key]), str(path), key, low=low, high=high)
    return profile


def build_limits(scenario: Scenario, table: FoodTable) -> tuple[list[Limit], list[LimitInfo], dict]:
    profile = load_profile(scenario.files["profile"])
    rows = read_csv(scenario.files["limit_rules"],
                    ["component", "unit", "min", "min_scales_with", "max", "max_scales_with", "why"])

    def scaled(text, scales_with, where, name):
        value = number(text, where, name, blank_ok=True, low=-1e9, high=1e9)
        if value is None:
            return None
        scales_with = scales_with.strip()
        if scales_with == "":
            return value
        if scales_with not in PROFILE_SETTINGS:
            raise InputError(f"{where}: {name}_scales_with must be empty or one of {sorted(PROFILE_SETTINGS)}")
        return value * profile[scales_with]

    limits, infos, seen = [], [], set()
    for row in rows:
        w = row["_where"]
        comp = identifier(row["component"], w, "component")
        if comp not in table.units:
            raise InputError(f"{w}: component '{comp}' is not in the food table")
        if comp in seen:
            raise InputError(f"{w}: component {comp} has two rules")
        seen.add(comp)
        lo = scaled(row["min"], row["min_scales_with"], w, "min")
        hi = scaled(row["max"], row["max_scales_with"], w, "max")
        if lo is None and hi is None:
            raise InputError(f"{w}: give a min, a max or both")
        if lo is not None and hi is not None and lo > hi:
            raise InputError(f"{w}: min is above max")
        unit = plain_text(row["unit"], w, "unit")
        if unit != table.units[comp]:
            raise InputError(f"{w}: unit '{unit}' differs from the food table's '{table.units[comp]}'")
        limits.append(Limit(comp, lo, hi))
        infos.append(LimitInfo(comp, unit, lo, hi, plain_text(row["why"], w, "why")))
    return limits, infos, profile


# ------------------------------------------------------------------ core tables
def load_core_tables(food_csv: Path, limits_csv: Path) -> tuple[list[Food], list[Limit]]:
    """The solver's own two tables (as written by run.py solve).

    food table: food_id, cost, min_units, max_units, then one column per component
    limits:     component, min, max
    """
    rows = read_csv(food_csv, ["food_id", "cost", "min_units", "max_units"], max_rows=MAX_FOODS)
    lim_rows = read_csv(limits_csv, ["component", "min", "max"], max_rows=MAX_COMPONENTS)
    limits, seen = [], set()
    for row in lim_rows:
        w = row["_where"]
        comp = identifier(row["component"], w, "component")
        if comp in seen:
            raise InputError(f"{w}: component {comp} listed twice")
        seen.add(comp)
        lo = number(row["min"], w, "min", blank_ok=True, low=-1e9, high=1e9)
        hi = number(row["max"], w, "max", blank_ok=True, low=-1e9, high=1e9)
        if lo is not None and hi is not None and lo > hi:
            raise InputError(f"{w}: min is above max")
        limits.append(Limit(comp, lo, hi))
    if rows:
        absent = [lim.component for lim in limits if lim.component not in rows[0]]
        if absent:
            raise InputError(f"{food_csv}: no column for {absent}")
    foods, ids = [], set()
    for row in rows:
        w = row["_where"]
        fid = identifier(row["food_id"], w, "food_id")
        if fid in ids:
            raise InputError(f"{w}: food_id {fid} listed twice")
        ids.add(fid)
        lo = number(row["min_units"], w, "min_units", blank_ok=True, low=0, high=1e6)
        hi = number(row["max_units"], w, "max_units", blank_ok=True, low=0, high=1e6)
        if lo is not None and hi is not None and lo > hi:
            raise InputError(f"{w}: min_units is above max_units")
        amounts = {lim.component: number(row[lim.component], w, lim.component, low=-1e9, high=1e9)
                   for lim in limits}
        foods.append(Food(fid, number(row["cost"], w, "cost", low=0, high=1e6), amounts, lo, hi))
    if not foods:
        raise InputError(f"{food_csv}: no foods")
    return foods, limits
