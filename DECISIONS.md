# Decisions

Major decisions in this project, newest last. Small, obvious choices don't need
an entry. Principles: https://github.com/wzhang40/workbench/blob/main/PRINCIPLES.md

## Open questions

These were decided by judgment so the work could go on. Each is worth a second
look, and each can be changed without touching the code.

| # | Question | What was decided | Where to change it |
| --- | --- | --- | --- |
| Q1 | Should cooking time count as a cost, and at what rate? | Yes, at the federal minimum wage (D9). Free time gives $2.07 instead of $2.52. | `time_value_usd_per_hour` in the scenario |
| Q2 | Is fiber "vital"? | Kept at the official AI (D4). It is one of the most expensive rules in both examples. | Delete the `fiber_g` row in a copy of `limit_rules.csv` |
| Q3 | One plan for any adult, or men and women apart? | One plan (D2). | A copy of `limit_rules.csv` |
| Q4 | What counts as "available on the market, water only"? | Shelf-stable foods sold ready to eat, plus rolled oats soaked in water (D14). | `data/foods_ready_to_eat.csv` |
| Q5 | Is a fraction of a tablet acceptable? | Yes: 0.37 tablet a day means one every 2 to 3 days (D15). | `min_units` of the multivitamin |

## D1. A linear model with one range per nutrient (2026-12-14)

- **Context:** The request was a simple model, "something between V0 and V1" of
  the plan: a table of foods and components, a minimum and maximum for each
  component, and cost to minimize. Ratio rules only if they matter in the short
  term.
- **Options:** (a) ranges only; (b) ranges plus ratio rules; (c) the full
  roadmap (variety, interactions, packages).
- **Decision:** (a). The one ratio that matters in the short term, protein at
  most 35% of energy (much more than this, with little fat or carbohydrate,
  can make people ill within weeks: "rabbit starvation"), becomes a plain gram
  limit because energy is held in a narrow band: 0.0875 g/kcal × 2,000 = 175 g.
  Any other ratio can still be added as data (`derived_components.csv`).
- **Trade-offs:** The diets are monotonous and ignore absorption and
  interactions. Later versions can add them.

## D2. The reference adult (2026-12-14)

- **Context:** Needs differ by age, sex and size.
- **Options:** separate plans for men and women; one plan that fits both.
- **Decision:** One plan for ages 19–50: 70 kg (the U.S. reference man, the
  higher reference weight) and 2,000 kcal (the U.S. food-label reference).
  Each minimum is the higher of the men's and women's RDA or AI (for example
  iron 18 mg, vitamin A 900 µg). Maximums are the adult ULs.
- **Trade-offs:** Slightly over-provides for some people. A profile file and a
  copy of the rules change it.

## D3. Energy between 100% and 105% of need (2026-12-14)

- **Context:** A cost-minimizing model always goes to the cheap edge of a range.
- **Options:** ±5%; 100–105%; exactly 100%.
- **Decision:** 100–105%, so the answer never sits below the person's need.
- **Trade-offs:** None worth noting; exactly 100% makes no practical difference.

## D4. Which limits count as "vital" (2026-12-14)

- **Context:** Keep a range per nutrient; drop rules that aren't vital.
- **Options:** every DRI value; only those for survival; DRIs plus dietary
  guidelines.
- **Decision:** Keep every nutrient with a U.S. RDA, AI, UL or sodium
  chronic-disease limit and usable food data (42 rules), plus protein ≤ 35% of
  energy (D1). Essential fats: linoleic acid ≥ 17 g and alpha-linolenic acid
  ≥ 1.6 g (men's AIs; USDA's 18:2 and 18:3 totals stand in for them). Amino
  acids: the adult RDAs per kg × 70 kg, with no digestibility correction.
  Niacin uses preformed niacin only, which is stricter than the RDA. Dropped:
  fat and carbohydrate percentage ranges, saturated fat, added sugar,
  cholesterol, omega-6/omega-3 balance, calcium/phosphorus balance and
  food-group rules. They guard against long-term disease, not short-term harm.
- **Trade-offs:** Example 1 gets about 54% of its energy from fat. A fat limit
  can be added as data (TUTORIAL.md section 11: $2.62 instead of $2.52).

## D5. Which form of a nutrient each upper limit applies to (2026-12-14)

- **Context:** Some ULs cover only one form of a nutrient.
- **Decision:** Vitamin A's UL applies to preformed retinol only
  (`retinol_ug`); folate's to synthetic folic acid only (`folic_acid_ug`);
  magnesium's to supplements only (`magnesium_supplement_mg`). Vitamin E's UL
  officially covers supplements only but is applied to all vitamin E, to be
  safe; food alone never comes near it. Niacin's UL covers supplements and
  fortified foods only, and the data can't separate them, so it isn't used;
  the tablet's 20 mg is under the 35 mg UL.
- **Trade-offs:** Needs a few extra columns. Getting this wrong would wrongly
  forbid liver, leafy greens or nuts.

## D6. Missing values count as zero (2026-12-14, updated 2026-12-15)

- **Context:** USDA doesn't list every nutrient for every food. SR28 has no
  iodine at all.
- **Options:** count as zero; drop the food; estimate.
- **Decision:** Count as zero, and list every case in `missing_values.csv`.
  This is the safe side for minimums: the real diet can only have more. Iodine
  for iodized salt, milk, milk powder and eggs comes from the NIH Office of
  Dietary Supplements; whole milk is assumed to have the same iodine per cup as
  nonfat milk, and the milk-powder value is estimated from how much powder
  makes a cup. On 2026-12-15 a column `if_missing` was added to
  `nutrient_map.csv`: supplement-only magnesium is truly zero in food, so it no
  longer fills the missing list.
- **Trade-offs:** For maximums, an unknown counted as zero could hide an excess.
  The foods chosen have complete USDA values for every limited nutrient except
  iodine (unknown for most foods; the totals are far below the UL) and
  selenium in canned pinto beans.

## D7. Nutrients that aren't checked (2026-12-14)

- **Context:** Biotin, chromium, molybdenum, chloride and fluoride have no data
  for most foods.
- **Decision:** Leave them out. Counting them as zero would force the tablet to
  supply them (it contains biotin, chromium, molybdenum and chloride anyway).
  Water is not modeled; drink water separately.
- **Trade-offs:** The plans are not checked for these five.

## D8. Prices: government first, then a large chain (2026-12-14)

- **Context:** The request was government data where it makes sense, otherwise
  a common store like Walmart.
- **Decision:** BLS Average Price Data, U.S. city average, November 2026, where
  BLS has a recent value; otherwise Walmart.com listings (usually Great Value),
  read from web search results because Walmart's pages refuse automated
  fetching. The cheapest common package size is used, and the model uses price
  per gram. Each price's source and date is in its row.
- **Trade-offs:** Walmart prices vary by store and week. The model ignores
  whole packages and bulk discounts.

## D9. Cooking cost: electricity and time (2026-12-14)

- **Context:** The request was to consider cooking time or fuel.
- **Decision:** Both, for the raw-ingredient example: an electric stove at the
  BLS average electricity price ($0.194/kWh), with energy per kg estimated in
  DATA_SOURCES.md; and hands-on minutes (not simmering time) valued at the
  federal minimum wage, $7.25/h, assuming batch cooking.
- **Trade-offs:** Rough estimates; fuel is only 5 cents a day, so the error is
  small. Time is 38 cents a day and changes which foods are chosen (Q1).

## D10. One multivitamin, at most one tablet a day (2026-12-14)

- **Context:** Supplements were allowed.
- **Decision:** One common product, Equate Complete Adults (Walmart's own
  brand), with its label values and `max_units = 1` from its label.
- **Trade-offs:** Other supplements could lower the cost further; add them as
  rows.

## D11. USDA data from a public copy (2026-12-14)

- **Context:** USDA's and BLS's download servers could not be reached from the
  computer this was built on.
- **Decision:** Use the SR28 files from https://github.com/alyssaq/usda-sqlite,
  after checking them against USDA's documentation (8,789 foods, 150 nutrients,
  679,045 nutrient rows). `tools/extract_usda_sr28.py` rebuilds the extract
  from the official download too. BLS, NIH and National Academies pages were
  read directly on the web.
- **Trade-offs:** One more step of trust; the counts make a mismatch unlikely.

## D12. A standard-library simplex solver instead of SciPy (2026-12-15)

- **Context:** Version 0.5 used SciPy's HiGHS through `linprog`. The
  principles ask for no dependencies where reasonable, and the request asked
  for a tutorial a high-school student can verify.
- **Options:** (a) keep SciPy (fast, professional, but a large compiled
  dependency and a black box); (b) write a small simplex solver in plain
  Python; (c) both, with SciPy optional.
- **Decision:** (b). `diet/simplex.py` is a two-phase simplex method with
  Bland's rule and exact duals, under 200 lines. It is checked against exact
  brute force on 400 random problems in the tests, it matched HiGHS on 3,000
  random problems during development, and every answer carries a duality
  certificate that is checked before anything is written.
- **Trade-offs:** Much slower than HiGHS on large problems (a few hundred
  pivots here, under a second). Fine up to the stated limit of 500 foods and
  200 nutrients; a much larger problem would need a professional solver.

## D13. Scenario files instead of command-line options (2026-12-15)

- **Context:** Version 0.5 had options such as `--time-value` and `--exclude`.
  A second example needed a different food list and costs.
- **Decision:** A small JSON scenario names every input file and the two
  prices. Every change is made by copying and editing data files, never code.
  The bare solver can also be run on its two tables (`run.py core`).
- **Trade-offs:** Forbidding a food means editing a copy of the foods file
  rather than typing an option.

## D14. What "ready to eat, water only" means (2026-12-15)

- **Context:** The second example: food available in stores, possibly with
  several ingredients, with only filtered room-temperature water, and no labor
  or fuel cost.
- **Options:** for what is allowed: anything sold as food; only foods safe
  without cooking; only foods safe without cooking or a refrigerator.
- **Decision:** Only foods that are safe to eat without cooking and keep at
  room temperature until opened: bread, tortillas, crackers, breakfast cereal,
  canned fish, chicken, beans and vegetables, peanut butter, peanuts, raisins,
  whole fruit and vegetables, milk powder (mixed with water), oil, sugar, salt
  and the multivitamin. Rolled oats are allowed, soaked in water: they are
  steamed during milling. Left out: dried beans, lentils, flour, rice, pasta,
  raw eggs, raw meat, and anything that needs a refrigerator. An opened can or
  mixed milk is eaten within 2 hours.
  The first food list (without canned salmon and chicken) gave $5.98 a day
  with 1.37 kg of raw cabbage, forced by choline. That pointed to a missing
  category of common foods rather than a real answer, so canned salmon and
  canned chicken were added before the final run.
- **Trade-offs:** The food list is a judgment of what is common and cheap;
  adding foods can only lower the cost. Product prices are Walmart's own
  brand.

## D15. Keep a fraction of a tablet (2026-12-15)

- **Context:** Example 2 chooses 0.37 multivitamin tablet a day.
- **Options:** keep it (one tablet every 2 to 3 days); require a whole tablet
  every day; make amounts whole numbers (a much harder kind of problem).
- **Decision:** Keep the model's answer, and explain it as one tablet every 2
  to 3 days: the vitamins and minerals in it are stored by the body, so the
  average over a few days is what matters. The whole-tablet version is shown
  as a what-if: $4.43 a day.
- **Trade-offs:** A daily upper limit is checked as a daily average, not on the
  day a tablet is taken; the tablet's amounts are far below every UL.

## D16. A static page and committed results (2026-12-15)

- **Context:** The project is published on GitHub Pages.
- **Options:** an interactive page that solves in the browser (needs a script
  and a solver in JavaScript); a static summary.
- **Decision:** A static page with no script, made by `tools/make_page.py`
  from the same code, with a Content Security Policy that allows only its own
  style. The results folders are committed, and the tests check that they,
  the page and the quoted numbers match a fresh run.
- **Trade-offs:** Changing the data means re-running the tool; the page can't
  be adjusted by a visitor.

## D17. Writing results safely (2026-12-15)

- **Context:** Results are CSV files people open in spreadsheets.
- **Decision:** Write into a temporary folder and rename it into place only
  when everything is written; refuse to replace an existing folder without
  `--overwrite`. Any text cell that starts with `=`, `+`, `-`, `@`, tab or
  return gets a leading `'`, so a spreadsheet can't treat it as a formula.
  Numbers are written as numbers.
- **Trade-offs:** None for normal use.

## D18. A scenario may name several foods files (2026-12-16)

- **Context:** Example 3 uses every food of examples 1 and 2. A scenario could
  name only one foods file, and 11 foods are in both lists.
- **Options:** (a) a third foods file that copies both lists (no code change,
  but two copies of every price to keep in step); (b) let `"foods"` be a list
  of files, with a rule for a food that appears in more than one; (c) one
  catalogue of all foods, with each scenario choosing from it (a larger
  rearrangement of the data).
- **Decision:** (b). The solver and the model are unchanged; only the loader
  reads a list (at most 10 files). A food in two files must be the same
  purchase: the same nutrient source, unit, price, package, edible share and
  min/max, or the files are refused. Its preparation may differ (oats boiled
  in one list, soaked in the other); the cheaper preparation is kept, which is
  what the solver would choose anyway, since the nutrients are the same. On a
  tie the first file listed wins. Fresh tomatoes had two IDs (`tomatoes` and
  `tomatoes_fresh`) and now have one.
- **Trade-offs:** About 30 lines of loader code and five tests, instead of
  none. In return every price lives in exactly one row per list, and a
  mismatch between lists is caught instead of silently doubled.

## D19. Show each answer as a matrix (2026-12-16)

- **Context:** The request was to show each solution in matrix form: the
  nutrients (and price) of every food, the amount of each food, the combined
  totals and their allowed ranges, hidden on a phone and readable on a large
  screen.
- **Options:** for the page, a script that shows and hides the table, or the
  HTML `<details>` element; for the content, only the foods used, or every food.
- **Decision:** `<details>`, which opens and closes with a tap and needs no
  script, so the page keeps its strict policy and works in Lockdown Mode. Two
  per example, both closed at first: the foods used, and every food. Tables
  scroll sideways on a phone, keep the row names in view, and use the full
  width of a large screen. Food columns are labeled with their IDs, turned on
  their side to keep columns narrow; the full name shows on hover. Numbers have
  about 4 significant digits on the page and 6 in `matrix.csv` (every food,
  for spreadsheets). `run.py core` prints the matrix for the foods used.
- **Trade-offs:** The page grows from about 6 KB to about 140 KB, still
  small. A food's own limit (the one-tablet rule) appears as an extra row
  rather than as part of A.
