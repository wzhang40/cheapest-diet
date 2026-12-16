# Lessons

What this project taught, especially surprises and mistakes. Lessons marked **(general)** are copied to https://github.com/wzhang40/workbench/blob/main/LESSONS.md.

## Correctness

- **Check a hand-written optimizer three ways (general).** Exact brute force on small random problems (list every corner with fractions), a textbook trap (Beale's cycling example for the simplex method), and a certificate checked on every real answer (LP duality). During development the solver also matched SciPy's HiGHS on 3,000 of 3,000 random problems.
- **Break the code on purpose to test the tests.** Of five deliberate faults (certificate check skipped, formula defusing removed, wrong ratio test, edible share ignored, leaving tie-break of Bland's rule reversed), the tests caught four. The fifth survived the tests and a million random degenerate problems: that half of Bland's rule guards against rare cases, and is kept as the theorem states it.
- **A summarizing web reader can misreport a number (general).** One fetch of the BLS price table said dried beans had no November value; fetching the row again showed 1.615, consistent with the table's own percent changes. Check fetched numbers against something else on the same page.
- **Verify a data mirror against the publisher's own counts (general).** USDA's servers were unreachable; a GitHub copy of SR28 matched USDA's documented counts exactly (8,789 foods, 150 nutrients, 679,045 rows), which made it usable.

## Portability

- **Python 3.12 changed how `sum()` adds floats (general).** It now compensates for rounding, so the same program printed 7.2e-16 on 3.11 and 6.9e-16 on 3.12, and committed results stopped matching. `math.fsum` is exactly rounded on every version.
- **Test on the oldest version you claim (general).** Formatting a `Fraction` with `,` works only from Python 3.13. The Linux and macOS runners happened to have 3.13 or newer and passed; only the Windows runner (3.12) caught it. CI now runs 3.10 and 3.13 on three systems. A backslash inside an f-string's `{...}` is the same trap (3.12 and later only); compiling with the oldest Python before pushing caught it.

## The model

- **Ask where a saving comes from.** Example 3 (any food, cooking free) is 56 cents a day cheaper than example 1, but example 1 with free cooking is cheaper by the same amount: the 44-food list added only 0.03 cents. Ready-to-eat foods are convenient, not cheap.

- **A strange answer can mean a missing food, not a strange world.** The first ready-to-eat run chose 1.37 kg of raw cabbage a day for its choline. Adding two common canned foods (salmon, chicken) cut the cost from $5.98 to $4.42 and the cabbage to 160 g.
- **Without eggs, choline is the hardest nutrient to get cheaply.** Its shadow price rose ninefold in the water-only example.
- **"Missing" and "zero" are different.** Supplement-only magnesium is truly zero in food; counting it as unknown filled the missing-values list with noise and hid the real gaps.

## Tools

- **Headless Chrome contacts Google's component updater at start-up (general).** A request to `redirector.gvt1.com` appeared while checking a page that makes no requests; start Chrome with `--disable-component-update` when counting a page's requests.
- **Store pages often refuse automated reading.** Walmart.com's robots rules blocked fetching, so prices came from search-result listings, which change often. Record the source and date with every price.
