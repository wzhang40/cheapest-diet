# The cheapest diet you can live on: a tutorial

This tutorial explains how the tool works using only high-school algebra. When
you finish it, you should be able to check every number the tool prints,
re-run it yourself, and change it for your own needs.

> This is a math exercise, not medical or dietary advice. The plan it finds is
> built to *meet* nutrient targets at the lowest cost. It is not built to taste
> good, and it ignores many things real nutrition depends on (section 12).

Contents: 0 run it · 1 the question · 2 rice and beans · 3 many foods, and
the matrix · 4 minimums and maximums · 5 how the computer finds the answer ·
6 where the numbers come from · 7 example 1: raw ingredients · 8 example 2:
ready-to-eat foods and water only · 9 example 3: any food, cooking free ·
10 check it yourself · 11 change it · 12 what it ignores · glossary

---

## 0. Run it

You need Python 3.10 or newer and nothing else: the tool uses only Python's
standard library and never connects to the internet.

```bash
python3 run.py solve scenarios/raw_ingredients.json --out my_results
python3 run.py solve scenarios/ready_to_eat.json    --out my_results_2
python3 run.py solve scenarios/any_food.json        --out my_results_3
python3 -m unittest                                  # run every check
```

Each `solve` prints a summary and writes nine files into the folder you name
(it refuses to replace an existing folder unless you add `--overwrite`). The
same files, made by the same commands, are in [results/](results/).

---

## 1. The question

You can buy a list of foods. Each food has a price, and each contains known
amounts of nutrients: energy, protein, vitamins, minerals and so on. Your body
needs at least a certain amount of each nutrient per day, and for some nutrients
too much is harmful.

**How much of each food should you buy per day so that every nutrient lands in
its safe range, and the total cost is as small as possible?**

This is called the *diet problem*. The economist George Stigler posed it in
1945. It became one of the first problems solved with *linear programming*, the
method this tool uses.

---

## 2. Start tiny: rice and beans

Imagine only two foods and two rules. One "unit" is 100 g of dry food.

| Food | Cost per unit | Energy per unit | Protein per unit |
| --- | --- | --- | --- |
| Rice | $0.25 | 365 kcal | 7.1 g |
| Beans | $0.36 | 347 kcal | 21.4 g |

The rules are: at least 2,000 kcal and at least 56 g of protein per day.

Let **r** be the units of rice per day and **b** the units of beans per day.

- Cost: `0.25 r + 0.36 b` (we want this as small as possible)
- Energy rule: `365 r + 347 b ≥ 2000`
- Protein rule: `7.1 r + 21.4 b ≥ 56`
- You can't eat a negative amount: `r ≥ 0`, `b ≥ 0`

### Try some guesses

- **Only beans.** Energy needs `b ≥ 2000/347 = 5.76`. That gives 123 g of
  protein, which is plenty. Cost: `0.36 × 5.76 = $2.07`.
- **Only rice.** Energy needs `r ≥ 5.48`, but protein needs `r ≥ 56/7.1 = 7.89`.
  Protein is the harder rule here, so `r = 7.89`. Cost: `0.25 × 7.89 = $1.97`.
- **A mix.** Rice is cheap energy and beans are cheap protein, so maybe a mix is
  cheaper than either alone.

### Draw it

Each rule is a straight line on a graph. Every point on the line meets the rule
exactly; points on one side meet it with room to spare.

![Rice and beans: the two rule lines, the shaded region of allowed diets, its corners A, B and C, and the cost line through C](img/tiny_example.svg)

The shaded area holds every diet that meets both rules. It has three **corners**:
A (beans only), B (rice only) and C, where the two lines cross.

To find C, solve both equations at once:

```
365 r + 347 b = 2000
7.1 r + 21.4 b = 56
```

Multiply the second equation by 365/7.1 and subtract it from the first, or use
Cramer's rule: with `D = 365 × 21.4 − 347 × 7.1 = 5347.3`,
`r = (2000 × 21.4 − 347 × 56) / D = 4.370` and
`b = (365 × 56 − 7.1 × 2000) / D = 1.167`. That is 437 g of rice and 117 g of
beans, costing `0.25 × 4.370 + 0.36 × 1.167 = $1.51`.

### Why the answer is at a corner

Pick a cost, say $1.80. All diets costing exactly $1.80 lie on one straight line,
`0.25 r + 0.36 b = 1.80`. Lowering the cost slides that line toward the bottom
left without turning it. The cheapest diet is the last point of the shaded area
the line touches as it slides, and for a straight-edged region that is always a
corner (or a whole edge, if the cost line is parallel to it). The dashed line in
the picture is the cost line at $1.51. It touches the region only at C.

**Check it yourself:**

```bash
python3 run.py core examples/tiny/food_table.csv examples/tiny/limits.csv --out tiny_result
```

It prints `Lowest cost: 1.51261`, rice 4.37006 units and beans 1.16694 units,
the same as the hand calculation. The two input files are tiny; open them.
`tests/test_model.py` checks this against Cramer's rule.

---

## 3. From 2 foods to many: the same idea, more letters, and a matrix

The raw-ingredient example has 27 foods and 42 nutrient rules. You can't draw
27 dimensions, but the algebra is the same.

- **Choose** an amount for every food: x₁, x₂, …, x₂₇ (units per day).
- **Minimize** the cost: c₁x₁ + c₂x₂ + … + c₂₇x₂₇.
- **Respect** every limit: for each nutrient k,

  min_k ≤ a_k1·x₁ + a_k2·x₂ + … + a_k27·x₂₇ ≤ max_k

  where a_kj is the amount of nutrient k in one unit of food j.
- **No negative amounts:** every x_j ≥ 0.

In short form, with the food amounts as a list x, the costs as a list c and the
nutrient amounts as a table A (one row per nutrient, one column per food):

$$\min_x \; c^\top x \quad \text{subject to} \quad \text{min} \le A x \le \text{max}, \quad x \ge 0$$

This is a **linear program**, because every expression is a sum of
(number × amount). There are no squares, products of two amounts or other curves.

The solver needs exactly two tables, and nothing about where they came from:

- `food_table.csv`: one row per food, with its cost per unit, optional
  smallest and largest amount, and one column per nutrient.
- `limits.csv`: one row per nutrient, with its minimum and maximum.

`run.py solve` builds these two tables from the data files and writes them to
the results folder, so you can feed them back to `run.py core` and get the same
answer. Everything else in the project (prices, labels, profiles, cooking cost)
only exists to fill in those two tables.

### The same thing as a matrix

Put the rice-and-beans numbers in one table, one column per food:

| Row | Rice | Beans | Total | Min | Max |
| --- | --: | --: | --: | --: | --: |
| amount x (units a day) | 4.370 | 1.167 | | | |
| cost c (per unit) | $0.25 | $0.36 | $1.51 | | |
| energy (kcal per unit) | 365 | 347 | 2,000 | 2,000 | |
| protein (g per unit) | 7.1 | 21.4 | 56 | 56 | |

Each Total is its row times the amounts, added up: for energy,
`365 × 4.370 + 347 × 1.167 = 2,000`. The nutrient rows are the matrix A, the
cost row is c and the amounts are x, so the Total column holds A x and c·x.
Every Total must lie between its Min and Max. The whole problem and its answer
fit in this one table, however many foods there are.

`run.py core` prints this table for the foods used, and both commands write it
for every food to `matrix.csv`. Each example's `summary.md` shows the foods
used, and the web page has two tables for each example that open with a tap:
the foods used, and every food. They are wide: on a phone, scroll sideways; a
large screen shows more of them at once.

### Why "linear" is a reasonable model

- Double the beans and you double their cost and every nutrient in them.
- Eating rice and beans gives you the rice nutrients plus the bean nutrients.

### What "linear" ignores

- **Interactions.** Vitamin C helps you absorb iron from plants; tea and calcium
  reduce it. In a linear model, nutrients just add up.
- **Taste, variety and fullness.** Nothing stops the model from choosing a very
  dull diet, and it will.
- **Package sizes and bulk discounts.** The price per gram is fixed.

---

## 4. Minimums and maximums are the same kind of rule

A maximum such as "at most 2,300 mg of sodium" is just one more straight line,
with the allowed side on the other side.

The solver (`diet/simplex.py`) wants every rule written as
`something ≥ number`. A maximum `total ≤ M` is turned around by multiplying both
sides by −1: `−total ≥ −M`. That is all the function `build_rules` in
`diet/model.py` does. Read it; it is short.

Rules for single foods work the same way. The multivitamin has `max_units = 1`
because its label says one tablet a day.

---

## 5. How the computer finds the corner

With 27 foods the shaded region becomes a shape in 27 dimensions with a huge
number of corners. Checking every corner would take far too long.

The **simplex method** (George Dantzig, 1947) starts at one corner and keeps
moving along an edge to a neighboring corner that is cheaper. When no
neighboring corner is cheaper, it stops, and that corner is the cheapest
overall. That is guaranteed because the shaded region has no dents.

`diet/simplex.py` is under 200 lines of plain Python, written for this project
so you can read every step:

1. **Slack amounts.** Each rule `a·x ≥ b` gets an extra amount s ≥ 0 that says
   by how much it is beaten: `a·x − s = b`. Now every rule is an equation.
2. **A starting corner (phase 1).** Setting every food to zero is usually not
   allowed (zero food has zero energy). So the method first solves a helper
   problem: add a "pretend" amount to each rule that zero food can't meet, and
   minimize the total pretend amount. If it reaches zero, we are at a real
   corner; if it can't, no diet meets the rules, and the tool says so.
3. **Moving to a cheaper corner (phase 2).** At a corner some amounts are zero
   and the rest are fixed by the equations. For each zero amount, the method
   works out how the cost would change if it grew a little (this is the
   *reduced cost*). If none would lower the cost, this corner is the cheapest.
   Otherwise it lets one grow until some other amount hits zero: that is the
   next corner. This step is one *pivot*, and it is ordinary elimination, as
   in solving equations by hand.
4. **No going in circles.** When several amounts could grow, it always picks
   the first in the list (*Bland's rule*). This is proven never to loop
   forever. `tests/test_simplex.py` includes a famous example (Beale, 1955)
   that makes the simpler rule loop.

The raw-ingredient example takes 288 pivots and well under a second.

**How do we know the solver is right?** Three independent ways:

- `tests/test_simplex.py` makes 400 small random problems and solves each one a
  completely different way: it lists every corner using exact fractions (no
  rounding at all) and picks the cheapest. The two answers must agree.
- Every answer comes with a proof that nothing cheaper exists (section 10.2),
  and `run.py` checks that proof before writing any result.
- While building it, the same solver was compared with SciPy's HiGHS, a
  professional solver, on 3,000 random problems: they agreed on all 3,000.
  That comparison isn't part of the tests, because SciPy isn't in the
  standard library.

A consequence you can see in the results: at a corner, at most as many foods are
used as there are rules pressing on the answer. That is why each plan uses only
a handful of foods.

---

## 6. Where the numbers come from

[DATA_SOURCES.md](DATA_SOURCES.md) lists the source of every number;
[DECISIONS.md](DECISIONS.md) explains every judgment call.

### 6.1 One unit of food

For ordinary foods, one unit is **100 g of the part you actually eat**. For the
multivitamin, one unit is one tablet.

### 6.2 Nutrients in one unit

- Most values come from the USDA National Nutrient Database for Standard
  Reference (SR28). It lists nutrients per 100 g; `data/usda_sr28_extract.csv`
  holds the rows for our foods.
- The multivitamin values come from its Supplement Facts label.
- USDA's database has no iodine, so iodine for salt, milk, milk powder and eggs
  comes from the NIH Office of Dietary Supplements (`data/label_nutrients.csv`).

`data/nutrient_map.csv` says which USDA nutrient numbers make each column. For
example, `methionine_cysteine_mg` = USDA #506 + #507, times 1000 to turn grams
into milligrams.

### 6.3 Cost of one unit

The cost has three parts: buying the food, cooking fuel, and your time.

```
purchase = shelf price / package grams × 100 / edible fraction
fuel     = kWh per kg × 0.1 kg × electricity price
time     = hands-on minutes per kg × 0.1 kg ÷ 60 × value of an hour
```

The edible fraction is there because you pay for the shell, peel or bone too.

**Worked example: eggs.** A dozen large eggs costs $2.301 and weighs about 682 g
in the shell. USDA says 12% of that is shell, so 88% is edible. Electricity is
$0.194 per kWh and time is valued at $7.25 an hour.

```
purchase = 2.301 / 682 × 100 / 0.88      = $0.3834
fuel     = 0.55 kWh/kg × 0.1 × 0.194      = $0.0107
time     = 8 min/kg × 0.1 ÷ 60 × 7.25     = $0.0967
total per 100 g of egg                    = $0.4907
```

Find the eggs row in `results/raw_ingredients/all_foods.csv`: its cost per unit
is 0.490734.

### 6.4 The limits

`data/limit_rules.csv` holds one rule per nutrient. A rule can be a plain daily
amount, or an amount to multiply by a setting in the person's profile
(`data/profiles/reference_adult.json`: 70 kg, 2,000 kcal).

| Rule | Calculation | Daily limit |
| --- | --- | --- |
| Protein at least 0.8 g per kg | 0.8 × 70 | ≥ 56 g |
| Protein at most 35% of energy | 0.35 ÷ 4 kcal/g × 2000 = 0.0875 × 2000 | ≤ 175 g |
| Fiber 14 g per 1,000 kcal | 0.014 × 2000 | ≥ 28 g |
| Lysine 38 mg per kg | 38 × 70 | ≥ 2,660 mg |
| Energy between 100% and 105% of need | 1.00 × 2000 and 1.05 × 2000 | 2,000–2,100 kcal |

Most minimums are the U.S. Recommended Dietary Allowances (RDA) or Adequate
Intakes (AI). Most maximums are Tolerable Upper Intake Levels (UL), the highest
daily amount unlikely to cause harm.

### 6.5 A scenario ties it together

A scenario file (`scenarios/*.json`) names the foods file (or several), the
profile, the rules and the other data files, plus the electricity price and the
value of an hour. The three examples below share every file except the foods
files and those two prices.

---

## 7. Example 1: raw ingredients, cooked at home

`scenarios/raw_ingredients.json`: 27 foods that are raw or simply processed
(flour, dried beans, eggs, milk powder, vegetables, oil, salt, one
multivitamin), cooked on an electric stove, with hands-on cooking time valued
at the federal minimum wage.

The answer is **$2.52 per day** (about $920 a year), using
only 9 of the 27 foods:

| Food | Eat per day |
| --- | --- |
| Peanut butter | 165 g |
| Dried lentils | 79 g |
| Dried pinto beans | 64 g |
| Nonfat milk powder | 45 g |
| Eggs | 84 g (about 1.7 large eggs) |
| Green cabbage | 54 g |
| Soybean oil | 25 g |
| Multivitamin | 1 tablet |
| Iodized salt | 1 g |

Of the $2.52, $2.09 is for buying the food, $0.05 for electricity and $0.38 for
cooking time. The full results are in
[results/raw_ingredients/summary.md](results/raw_ingredients/summary.md).

### Shadow prices: which rules cost money

For each rule, the solver also reports a **shadow price**: how much more per day
the diet would cost if that rule were one unit stricter.

| Rule pressing on the answer | Extra cost per day per unit |
| --- | --- |
| Fiber at least 28 g | $0.0068 per g |
| Vitamin C at least 90 mg | $0.0033 per mg |
| Choline at least 550 mg | $0.0014 per mg |
| Vitamin K at least 120 µg | $0.0009 per µg |
| Calcium at least 1,000 mg | $0.0003 per mg |
| Potassium at least 3,400 mg | $0.0002 per mg |
| Energy at least 2,000 kcal | $0.0001 per kcal |

So asking for 10 more grams of fiber a day would add about 7 cents. A rule with
a shadow price of zero isn't costing anything right now; the diet meets it with
room to spare. For example, protein is 97 g against a minimum of 56 g.

The multivitamin is held at its limit of one tablet. Allowing a second tablet
would save about $0.26 a day, which shows how much of the work the tablet is
doing.

---

## 8. Example 2: ready-to-eat foods, water only

`scenarios/ready_to_eat.json` asks a different question: **what if you have only
filtered water at room temperature?** No stove, no hot water and no
refrigerator. Anything bought must be safe to eat as it comes, and keep at
room temperature until eaten. Fuel and labor cost nothing, because there is no
cooking.

Nothing in the code changed. Only the foods file is different
(`data/foods_ready_to_eat.csv`, 28 foods), and the electricity price and the
value of time are set to 0. The list includes foods made of several
ingredients, such as bread, tortillas, crackers, breakfast cereal, peanut
butter and canned fish, beans and vegetables. Dry beans, flour, rice, pasta and
raw eggs are left out: they aren't safe or edible without cooking. Rolled oats
stay in, because they are steamed when made and can be eaten soaked in water.

The answer is **$4.42 per day** (about $1,613 a year), using 8 of the 28 foods:

| Food | Eat per day |
| --- | --- |
| Nonfat milk powder, mixed with water | 149 g |
| Canned pink salmon, with its soft bones | 162 g (about 2/5 of a 14.75 oz can) |
| Rolled oats, soaked in water | 125 g |
| Green cabbage, raw | 160 g |
| Peanut butter | 96 g |
| Canned pinto beans | 144 g (about 1/3 of a 15.5 oz can) |
| Soybean oil | 17 g |
| Multivitamin | 0.37 tablet (one tablet every 2 to 3 days) |

All of it is purchase cost. Full results:
[results/ready_to_eat/summary.md](results/ready_to_eat/summary.md).

### Why it costs $1.90 more a day

Look at the shadow prices in the summary. The most important rule is now
**choline at least 550 mg**, at $0.0126 per mg, nine times its price in
example 1. In example 1, eggs supplied most of the choline cheaply. Without a
stove, eggs are out, and the next cheapest choline sources are milk powder and
canned salmon. That is why those two take up two thirds of the cost.

Two maximums also press on this answer: **calcium at most 2,500 mg** (milk
powder and salmon bones are rich in calcium) and **sodium at most 2,300 mg**
(canned food is salted). This is why canned food can't simply replace dry
beans one for one.

Breakfast cereal, bread and canned tuna are not in the plan even though they
are cheap. `results/ready_to_eat/all_foods.csv` gives each one's *reduced
cost*: how much cheaper per 100 g it would need to be before the plan used it
(for canned chicken, about 27 cents).

### A fraction of a tablet

The model may choose 0.37 tablet a day. In practice that is one tablet every
2 or 3 days: the vitamins and minerals in it are stored by the body, so an
average over a few days is what matters. If you'd rather take one tablet every
day, set its `min_units` to 1 in a copy of the foods file (section 11). The
plan then shifts a little (more salmon, less cabbage) and costs $4.43 per day.

### Food safety

Opened cans must be eaten within about 2 hours, because there is no
refrigerator. The amounts above are per day, so a can of salmon or beans would
be shared between meals on the same day or bought in smaller cans. Milk powder
mixed with water should also be drunk within 2 hours. Don't use cans that are
bulging, leaking or badly dented.

---

## 9. Example 3: any food, cooking free

`scenarios/any_food.json` asks: what is the cheapest diet if every food from
both lists can be bought, and cooking costs nothing? It imagines a kitchen with
a stove and a refrigerator, and counts neither fuel nor time, so only the shelf
price matters.

The model is the same. The scenario simply names both foods files instead of
one. A food that is in both lists (peanut butter, milk powder, oats, cabbage
and seven others) is the same thing bought at the same price, so it counts
once: 27 + 28 − 11 = 44 foods. The tool refuses two rows for one food with
different prices. If the two rows prepare it differently (oats boiled or
soaked), the cheaper way counts, which is what the solver would pick anyway.

The answer is **$1.96 per day** (about $716 a year), using 9 of the 44 foods:

| Food | Eat per day |
| --- | --- |
| White flour (as flatbread) | 248 g |
| Dried pinto beans | 151 g |
| Eggs | 119 g (about 2.4 large eggs) |
| Nonfat milk powder | 41 g |
| Green cabbage | 46 g |
| Soybean oil | 27 g |
| Iodized salt | 3 g |
| Oranges | 2 g |
| Multivitamin | 1 tablet |

Full results: [results/any_food/summary.md](results/any_food/summary.md).

### Where the 56 cents went

Example 3 is 56 cents a day cheaper than example 1. Is that thanks to the
extra foods or to free cooking? Run example 1 again with the electricity price
and the value of time set to 0: it also costs $1.96, only 0.03 cents more. So
almost all of the saving is free cooking. Once an hour of rolling flatbread and
a long simmer of beans cost nothing, white flour and dried beans become the
cheapest energy and protein, and peanut butter drops out.

The ready-to-eat foods add just one item: 2 g of orange, which supplies the
last 1.2 mg of vitamin C. Linear programs often do this, because the cheapest
corner can use a sliver of a food to meet one rule exactly. You could skip the
orange and be about 1 mg short of 90 mg of vitamin C, or eat a whole orange
now and then. Ready-to-eat foods are convenient, not cheap: in example 2 you
pay for not cooking.

## 10. Check it yourself

### 10.1 Add up one nutrient by hand

Protein in example 1, using the amounts from `results/raw_ingredients/diet.csv`
(units of 100 g) and the protein per unit from
`results/raw_ingredients/food_table.csv`:

| Food | Units | Protein per unit | Protein |
| --- | --- | --- | --- |
| Peanut butter | 1.653 | 22.21 g | 36.7 g |
| Milk powder | 0.447 | 35.10 g | 15.7 g |
| Eggs | 0.840 | 12.56 g | 10.5 g |
| Pinto beans | 0.643 | 21.42 g | 13.8 g |
| Lentils | 0.786 | 24.63 g | 19.4 g |
| Cabbage | 0.544 | 1.28 g | 0.7 g |
| **Total** | | | **96.8 g** |

That is between 56 g and 175 g, as required. Try vitamin C: 2.50 (milk powder) +
4.05 (beans) + 3.54 (lentils) + 19.91 (cabbage) + 60 (tablet) = 90.00 mg, which
is exactly the minimum. That rule is pressing on the answer, which is why it has a
shadow price.

Choline in example 2: 250.12 (milk powder) + 142.04 (salmon) + 60.42 (peanut
butter) + 50.42 (oats) + 29.87 (beans) + 17.09 (cabbage) + 0.03 (oil) =
550.00 mg, exactly the minimum (the rounded numbers add up to 549.99). The
tablet has no choline, so it can't help here.

### 10.2 Run the tests

`python3 -m unittest` runs about 60 checks. The main ones:

1. The rice-and-beans answer equals the hand solution (section 2).
2. The solver agrees with exact brute force on 400 random problems, survives
   Beale's looping example, and reports impossible and unlimited problems
   correctly.
3. Impossible rules are caught and explained: `run.py` prints which limits would
   have to give, and by how much.
4. Every nutrient total, recomputed straight from the raw data files without
   the tool's own code, stays inside its limits; the cost is recomputed from
   the shelf prices the same way.
5. **A proof that nothing cheaper exists.** Treat each shadow price as "what one
   unit of that nutrient is worth". The check makes sure that no food costs
   less than the worth of the nutrients in it. If that holds, every diet that
   meets the rules costs at least the worth of the required nutrients. Then it
   checks that our diet costs exactly that, so no other diet can be cheaper.
   This idea is called *LP duality*. The test also changes the answer on
   purpose and makes sure the check notices.
6. Bad input files (negative prices, missing columns, text where a number should
   be, code where a formula should be) are refused with a clear message.
7. Each `matrix.csv`, read on its own, adds up: every row times the amounts
   gives its Total, and every Total is inside its range.
8. The results in this repository, the web page, the picture in section 2 and
   the costs quoted in this tutorial all match a fresh run.

### 10.3 Look for surprises

`missing_values.csv` in each results folder lists every value the data didn't
have; these count as zero. For example, iodine is unknown for most foods, so
the plans get their iodine from milk powder, eggs, salt and the tablet.

---

## 11. Change it

None of these changes touches the code. Make a copy of a scenario in the
`scenarios` folder (so its `../data/...` paths still work), change the copy,
and run it:

```bash
cp scenarios/raw_ingredients.json scenarios/my_test.json
# edit scenarios/my_test.json, then:
python3 run.py solve scenarios/my_test.json --out my_test_results
```

**Ignore cooking time.** Set `"time_value_usd_per_hour": 0`. The cost drops to
$2.07 per day, and white flour (made into flatbread) comes in, because its main
cost was an hour of rolling and cooking per kilogram.

**Forbid foods** (allergy, dislike, nothing in stock): copy the foods file,
delete their rows, and point `"foods"` at your copy. Without peanut butter and
eggs, example 1 costs $3.20 per day.

**Require a food, or limit it.** Fill in `min_units` or `max_units` in a copy of
the foods file (in units: 100 g, or tablets).

**Change a price.** Edit `price_usd` in a copy of the foods file.

**Combine food lists.** `"foods"` can name several files, as in example 3:
`"foods": ["../data/foods_raw_ingredients.csv", "../data/my_foods.csv"]`.

**Add a food.** Add a row to a copy of the foods file:

- `nutrients_from = usda_sr28:NNNNN` with the food's USDA number. Then run
  `python3 tools/extract_usda_sr28.py PATH_TO_SR28 --out data/usda_sr28_extract.csv --overwrite`
  to copy its nutrients (see [tools/README.md](tools/README.md)).
- or `nutrients_from = label:my_food_name`, and put its numbers (per unit) in
  `data/label_nutrients.csv`.

A prepared food is added exactly the same way; example 2 is made of them.

**A different person.** Copy `data/profiles/reference_adult.json`, change the
body weight and energy, and point `"profile"` at your copy. For a different set
of targets (for example, 8 mg of iron for men instead of 18 mg), copy
`data/limit_rules.csv`, edit it, and point `"limit_rules"` at your copy.

**A rule about a ratio.** "At most 35% of calories from fat" sounds non-linear,
but it isn't: `9 × fat ≤ 0.35 × energy` is the same as
`9 × fat − 0.35 × energy ≤ 0`. The file `data/derived_components.csv` already
defines that difference as a new column, `fat_energy_over_35pct`. Add this line
to a copy of the limit rules:

```
fat_energy_over_35pct,kcal,,,0,,Fat at most 35% of calories,NASEM DRI
```

Example 1 then costs $2.62 per day, and the plan swaps some peanut butter for
lentils and a little sugar. Any rule of the form "a × one thing + b × another
thing ≤ number" can be added this way. (The formula reader accepts only numbers,
names, `+`, `−` and `*`; it never runs the text as code.)

**Another supplement.** Add it as a food with `unit = tablet`, its label numbers
in `data/label_nutrients.csv`, and `max_units` from its label.

### Exercises

1. Remove the multivitamin from example 1. Which rules become expensive? Which
   foods enter? (Answer: $4.04 per day, with far more eggs and cabbage.)
2. Chicken legs are not in example 1. Find their reduced cost in
   `results/raw_ingredients/all_foods.csv`, then lower their price step by step.
   Do they enter the plan once the cost per unit has dropped by about that much?
3. Set the energy need to 2,600 kcal in a new profile. Which foods grow?
4. Find the rule with the highest shadow price and loosen it a little. How much
   is saved? Does that match the shadow price? (It does for a small change; for
   a big change, the answer jumps to a different corner.)
5. In example 2, forbid canned salmon. What replaces it, and what does that
   tell you about choline?

---

## 12. What this version ignores

- How well nutrients are absorbed, and how foods affect each other.
- Vitamin losses during cooking (example 1 uses values for raw food).
- Taste, variety and how full you feel. The answers are "survive on it" diets.
- Package sizes, bulk discounts, spoilage and storage.
- Price changes over time and between stores.
- Nutrients with no data for most foods: biotin, chromium, molybdenum, chloride
  and fluoride are not checked. Water isn't counted; drink water separately.
- Long-term health rules that aren't needed to survive: example 1 gets about
  54% of its energy from fat, example 2 about 36% and example 3 about 20%
  (section 11 shows how to add a fat limit).
- People's real needs differ, and the targets are averages built to cover most
  healthy adults. Pregnancy, illness, children and older adults need other
  numbers.

---

## Further reading

- George Stigler, "The Cost of Subsistence", *Journal of Farm Economics* 27
  (1945): the original diet problem.
- Robert Vanderbei, *Linear Programming: Foundations and Extensions*: the
  simplex method, Bland's rule and duality, with proofs.
- National Academies, Dietary Reference Intakes summary tables:
  https://www.ncbi.nlm.nih.gov/books/NBK545442/
- USDA FoodData Central (SR Legacy): https://fdc.nal.usda.gov/

## Glossary

- **Linear program (LP):** choose numbers to make a sum of (number × amount) as
  small as possible, while other such sums stay between limits.
- **Feasible region:** all choices that meet every rule (the shaded area).
- **Corner (vertex):** a point of the feasible region where rules meet; the best
  answer is always at one.
- **Pivot:** one step of the simplex method, from one corner to the next.
- **RDA:** Recommended Dietary Allowance, enough for about 97.5% of healthy people.
- **AI:** Adequate Intake, used when there isn't enough evidence for an RDA.
- **UL:** Tolerable Upper Intake Level, the most per day unlikely to cause harm.
- **Shadow price:** the extra cost of making one rule one unit stricter.
- **Reduced cost:** how much cheaper an unused food would need to be before the
  plan uses it.
