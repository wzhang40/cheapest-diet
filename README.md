# Cheapest diet

What is the cheapest set of foods a healthy adult could live on, indefinitely,
while meeting every U.S. nutrient target and staying under every safe upper
limit? This tool answers that with linear programming, using U.S. government
nutrient data and U.S. store prices, and explains the math so that a
high-school student can check, re-run and change it.

Live summary: https://wzhang40.github.io/cheapest-diet/

> This is the output of a math model, not medical or dietary advice. The diets
> are built to meet nutrient targets at the lowest cost, not to taste good.

## Three examples, same method

| Example | What can be bought | Cost per day | Foods chosen |
| --- | --- | --- | --- |
| [Raw ingredients](results/raw_ingredients/summary.md) | 27 raw or simply processed foods, cooked at home on an electric stove; fuel and hands-on time (at the federal minimum wage) count as costs | **$2.52** | peanut butter, lentils, dried pinto beans, nonfat milk powder, eggs, cabbage, soybean oil, iodized salt, 1 multivitamin |
| [Ready to eat, water only](results/ready_to_eat/summary.md) | 28 foods sold ready to eat, many with several ingredients (bread, cereal, peanut butter, canned fish, beans and vegetables), for someone with only filtered room-temperature water: no stove, no hot water, no refrigerator | **$4.42** | nonfat milk powder, canned pink salmon, soaked rolled oats, cabbage, peanut butter, canned pinto beans, soybean oil, a multivitamin every 2 to 3 days |
| [Any food, cooking free](results/any_food/summary.md) | all 44 foods of both lists, in a kitchen with a stove and a refrigerator; fuel and time are not counted, so only the shelf price matters | **$1.96** | white flour, dried pinto beans, eggs, nonfat milk powder, cabbage, soybean oil, iodized salt, a little orange, 1 multivitamin |

Without eggs (which need cooking), choline becomes the expensive nutrient, and
milk powder and canned salmon take two thirds of the cost of example 2. In
example 3, almost all of the saving over example 1 comes from free cooking, not
from the extra foods: ready-to-eat foods are convenient, not cheap.
[TUTORIAL.md](TUTORIAL.md) sections 7 to 9 explain the answers.

Each answer can also be read as one matrix: a column per food with its price
and nutrients per unit, the amount of each food, the totals, and the allowed
range of each total (`matrix.csv` in each results folder; on the
[web page](https://wzhang40.github.io/cheapest-diet/), tap "Show the solution as
a matrix"). TUTORIAL.md section 3 explains how to read it.

## Run it

Python 3.10 or newer (tested on 3.10 to 3.13), standard library only, no network.

```bash
python3 run.py solve scenarios/ready_to_eat.json --out my_results
python3 run.py core FOOD_TABLE.csv LIMITS.csv --out my_results   # the bare solver
python3 -m unittest                                               # all checks
```

`run.py` writes only inside the folder named by `--out`, and refuses to replace
an existing folder unless you add `--overwrite`. It writes the results all at
once, so a failed run leaves nothing half-written. Exit codes: 0 a diet was
found, 1 no diet can meet the limits (the smallest misses are printed), 2 a
problem with the arguments or an input file, 3 the output folder exists, 4 the
answer failed its own check (nothing is written).

## How it works

1. The data files are read and checked, and turned into two tables: one row per
   food (cost per unit and nutrients per unit), and one row per nutrient
   (minimum and maximum per day).
2. A linear program picks the amount of each food: lowest total cost, with every
   nutrient total between its minimum and maximum.
3. The solver (`diet/simplex.py`, the simplex method with Bland's rule, under
   200 lines) also returns a price for each rule. Those prices prove that no
   cheaper diet exists (*LP duality*), and the tool checks that proof before it
   writes anything.

[TUTORIAL.md](TUTORIAL.md) explains each step from a two-food example you can
solve by hand. [DECISIONS.md](DECISIONS.md) records every judgment call (which
limits count, how prices were chosen, what "ready to eat" means).
[DATA_SOURCES.md](DATA_SOURCES.md) gives the source of every number.

## Files

```
run.py                command line
diet/simplex.py       the linear-program solver
diet/model.py         foods + limits -> rules -> solve; the optimality check
diet/data.py          reads and checks every input file
diet/report.py        writes the results
scenarios/*.json      one file per example: which data files (one or more foods files), electricity price, value of time
data/                 the inputs you can edit (see below)
results/              the output of the three examples, made by run.py (summary.md, matrix.csv, ...)
examples/tiny/        the two-food example from the tutorial
tools/                rebuild the USDA extract, the tutorial figure and the web page (tools/README.md)
tests/                python3 -m unittest
index.html            the web page (made by tools/make_page.py)
```

The data files, all plain CSV or JSON:

| File | One row per | Main columns |
| --- | --- | --- |
| `data/foods_*.csv` | food for sale | `food_id`, `nutrients_from` (`usda_sr28:NNNNN` or `label:name`), `unit` (`100 g`, `tablet` or `item`), `price_usd`, `package_size`, `edible_fraction`, `cook_kwh_per_kg`, `active_min_per_kg`, `min_units`, `max_units`, price source and date |
| `data/nutrient_map.csv` | nutrient | which USDA nutrient numbers make it, a unit factor, and whether a missing value is unknown or truly zero |
| `data/usda_sr28_extract.csv` | food and nutrient | USDA SR28 value per 100 g |
| `data/label_nutrients.csv` | food and nutrient | values from a label or another source, per unit; these add to or replace USDA values |
| `data/derived_components.csv` | new nutrient | a sum like `9*fat_g - 0.35*energy_kcal`, for ratio rules |
| `data/limit_rules.csv` | nutrient | `min` and `max`, each optionally multiplied by a profile setting (`body_weight_kg` or `energy_kcal`) |
| `data/profiles/*.json` | person | `body_weight_kg`, `energy_kcal` |

To change the person, the foods, the prices or the rules, copy the file, edit
the copy, and point a copy of the scenario at it. A scenario can name several
foods files; a food listed in more than one must have the same price, package
and nutrient source in each, and counts once. No code changes are needed;
TUTORIAL.md section 11 shows each case.

## Limits

Checked and enforced; anything outside them is refused with a message naming
the file, line and column:

- each input file at most 5,000,000 bytes, UTF-8 text;
- at most 500 foods and 200 nutrients, and at most 10 foods files per scenario;
- names and text fields at most 300 characters; IDs are lower-case letters,
  digits and `_`, at most 64 characters;
- prices above $0 and at most $10,000; edible fraction above 0 and at most 1;
  numbers must be finite (no `nan` or `inf`);
- profile: body weight 20 to 300 kg, energy 800 to 6,000 kcal a day;
- formulas in `derived_components.csv` may contain only numbers, names, `+`,
  `-` and `*`.

What the model leaves out (TUTORIAL.md section 12): nutrient absorption and
interactions, cooking losses, taste and variety, package sizes, price changes,
and nutrients with no data for most foods (biotin, chromium, molybdenum,
chloride, fluoride). Amounts are continuous, so the plan can ask for 0.37 of a
tablet. Prices are a snapshot from November and December 2026.

## What has been checked, and how

| Claim | How it is known |
| --- | --- |
| The solver finds the cheapest diet | Tested automatically: 400 random problems compared with exact brute force; Beale's cycling example; a duality proof checked for every answer |
| The same solver agreed with SciPy's HiGHS on 3,000 random problems | Tested by hand once while building (2026-12-15); not repeated in CI because SciPy isn't in the standard library |
| Nutrient totals and costs are right | Tested automatically: recomputed from the raw data files without the tool's code |
| Each `matrix.csv` adds up: every row times the amounts gives its total, inside its range | Tested automatically, reading only the committed `matrix.csv` files |
| A longer food list never costs more | Tested automatically: example 3 costs no more than example 2, or example 1 with free cooking |
| The matrices open and close on a phone without any script, and scroll sideways | Tested by hand in headless Chrome at 390 and 2,560 pixels wide (2026-12-16) |
| Bad input is refused, never run | Tested automatically: broken copies of every kind of file |
| `results/`, `index.html`, the tutorial figure and the costs quoted in README.md and TUTORIAL.md match the code | Tested automatically: regenerated and compared |
| Works on Linux, macOS and Windows, Python 3.10 to 3.13 | Tested automatically in CI (3.10 and 3.13 on each system); 3.11 and 3.12 by hand on Linux (2026-12-15) |
| The web page has a strict security policy and no script | Tested automatically: `node tests/page-check.mjs index.html` |
| The live page is the committed `index.html` | Tested automatically: after every push to `main`, CI downloads https://wzhang40.github.io/cheapest-diet/ and compares it byte for byte |
| The nutrient data and prices are right | Only as good as the sources (DATA_SOURCES.md); store prices vary |

## Licence and credits

MIT licence (LICENSE), © 2026 wzhang40. Nutrient data: USDA Agricultural
Research Service, National Nutrient Database for Standard Reference, Release 28
(public domain). Prices: U.S. Bureau of Labor Statistics (public domain) and
Walmart.com listings. Iodine values: NIH Office of Dietary Supplements. Nutrient
targets: National Academies of Sciences, Engineering, and Medicine. Product
names belong to their owners and are used only to identify the items priced.
`tests/page-check.mjs` is copied from
[wzhang40/workbench](https://github.com/wzhang40/workbench/tree/main/tools/page-check)
(commit 1eb48d9).

Security: see [SECURITY.md](SECURITY.md).
