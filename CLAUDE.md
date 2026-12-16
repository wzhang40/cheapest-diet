# Notes for Claude

This project follows https://github.com/wzhang40/workbench/blob/main/PRINCIPLES.md (the `safe-dev-principles` skill). In order of priority: safety, the core function, simplicity, portability. MIT licence. Discuss proposed directions briefly before building, and record decisions in DECISIONS.md and lessons in LESSONS.md.

## This project

- **What it is:** a linear-programming tool that finds the cheapest diet meeting every U.S. nutrient minimum and upper limit, from U.S. data, written as a tutorial a high-school student can verify. Three examples: raw ingredients cooked at home, ready-to-eat foods with water only, and any food with cooking free.
- **Files:** `diet/simplex.py` (solver), `diet/model.py` (rules, duality check), `diet/data.py` (reads and checks inputs), `diet/report.py` (outputs), `run.py` (command line), `scenarios/` and `data/` (inputs), `results/` (committed outputs), `tools/` (USDA extract, figure, web page), `index.html` (made by `tools/make_page.py`).
- **After changing data or code:** re-run all three scenarios into `results/` with `--overwrite`, then `python3 tools/make_page.py --out index.html --overwrite`, and update any number quoted in README.md, TUTORIAL.md or DECISIONS.md.
- **Before every commit:** `python3 -m unittest` and `node tests/page-check.mjs index.html` pass.
- **Must stay true:**
  - standard library only; no network; nothing in an input file is ever run as code;
  - `run.py` writes only inside `--out`, never replaces without `--overwrite`, and checks the duality certificate before writing;
  - the limits in README.md match `diet/data.py` (tested);
  - `index.html` has no script; its policy keeps `default-src 'none'` and allows only the style fingerprint; it links only to https://github.com/wzhang40/cheapest-diet;
  - every price and nutrient value has a source in its row or in DATA_SOURCES.md; nothing is claimed that isn't tested or sourced.
- **Copied tool:** `tests/page-check.mjs` from wzhang40/workbench commit 1eb48d9 (2026-12-15).
