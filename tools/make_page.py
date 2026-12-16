"""Build index.html, the project's static web page, from the three scenarios.

  python3 tools/make_page.py --out index.html [--overwrite]

The page has no script. Its Content Security Policy allows only its own
style block, matched by SHA-256 fingerprint. All text is escaped. The file is
plain ASCII. tests/test_docs.py checks that index.html equals this output.
"""
from __future__ import annotations

import argparse
import base64
import hashlib
import html
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from diet.data import build_food_table, build_limits, load_scenario  # noqa: E402
from diet.model import solve_diet, verify_certificate  # noqa: E402
from diet.report import matrix_foods, short, solution_matrix  # noqa: E402

REPO = "https://github.com/wzhang40/cheapest-diet"
SCENARIOS = ["scenarios/raw_ingredients.json", "scenarios/ready_to_eat.json", "scenarios/any_food.json"]
STYLE = """
  :root { color-scheme: light dark; }
  body { font-family: system-ui, sans-serif; line-height: 1.5; max-width: 46rem; margin: 2rem auto; padding: 0 1rem; }
  table { border-collapse: collapse; width: 100%; margin: 0.5rem 0 1rem; }
  th, td { text-align: left; padding: 0.3rem 0.5rem; border-bottom: 1px solid rgba(128, 128, 128, 0.35); }
  td.n, th.n { text-align: right; font-variant-numeric: tabular-nums; }
  .cost { font-size: 1.25rem; font-weight: 600; margin: 0.25rem 0; }
  .note, footer { font-size: 0.9rem; opacity: 0.85; }
  section { margin: 2rem 0; }
  details { margin: 0.5rem 0; }
  summary { cursor: pointer; font-weight: 600; padding: 0.4rem 0; }
  .wide { overflow-x: auto; width: calc(100vw - 3rem); margin-left: calc(50% - 50vw + 1.5rem); }
  table.m { width: auto; font-size: 0.75rem; margin: 0.5rem 0; }
  table.m th, table.m td { padding: 0.15rem 0.4rem; white-space: nowrap; }
  table.m td { text-align: right; font-variant-numeric: tabular-nums; }
  table.m th[scope="row"] { position: sticky; left: 0; background: Canvas; }
  table.m th.food { vertical-align: bottom; }
  table.m th.food span { writing-mode: vertical-rl; transform: rotate(180deg); }
  table.m tr.x td, table.m td.t { font-weight: 700; }
  table.m td.z { opacity: 0.4; }
  table.m td.u { text-align: left; }
"""


MATRIX_NOTE = ("<p class=\"note\">Each example below can also show its answer as a matrix. "
               "Each food is a column: its price and nutrients in one unit (100 g, or one tablet). "
               "The amount row says how many units to eat a day. Multiply each column by its amount and "
               "add along a row to get the Total, which must lie between Min and Max. The matrices are "
               "wide: on a phone, scroll sideways; a large screen shows more at once.</p>")


def esc(text: str) -> str:
    """HTML-escape, then write any non-ASCII character as an entity."""
    return html.escape(text, quote=True).encode("ascii", "xmlcharrefreplace").decode("ascii")


def fingerprint(text: str) -> str:
    return "sha256-" + base64.b64encode(hashlib.sha256(text.encode("utf-8")).digest()).decode("ascii")


def solve(path: str):
    scenario = load_scenario(ROOT / path)
    table = build_food_table(scenario)
    limits, _, _ = build_limits(scenario, table)
    sol = solve_diet(table.foods, limits)
    if sol.status != "optimal" or verify_certificate(table.foods, sol):
        raise SystemExit(f"{path}: no checked answer, page not built")
    return scenario, table, limits, sol


def matrix_details(title: str, foods, table, limits, sol) -> str:
    """The solution as A x, in a block that stays closed until tapped (no script needed)."""
    rows = solution_matrix(foods, limits, sol, table.units)
    head = ("<tr><th scope=\"col\">Row</th>"
            + "".join(f"<th scope=\"col\" class=\"food\" title=\"{esc(table.info[f.id].name)}\"><span>{esc(f.id)}</span></th>"
                      for f in foods)
            + "<th scope=\"col\">Total</th><th scope=\"col\">Min</th><th scope=\"col\">Max</th>"
              "<th scope=\"col\">At a limit</th></tr>")
    body = ["<tr><th scope=\"row\">unit_of_food</th>"
            + "".join(f"<td>{esc(table.info[f.id].unit)}</td>" for f in foods) + "<td></td>" * 4 + "</tr>"]
    for r in rows:
        cells = "".join(f"<td class=\"z\">0</td>" if v == 0 else f"<td>{esc(short(v))}</td>" for v in r.values)
        total_class = " class=\"t\"" if r.at_limit else ""
        row_class = " class=\"x\"" if r.name == "amount" else ""
        # Most row names end with their unit (protein_g); the others get it in brackets.
        # Leaving out a separate unit column keeps the table narrow on a phone.
        label = r.name if not r.unit or r.name.endswith("_" + r.unit) else f"{r.name} ({r.unit})"
        body.append(f"<tr{row_class}><th scope=\"row\">{esc(label)}</th>"
                    f"{cells}<td{total_class}>{esc(short(r.total))}</td>"
                    f"<td>{esc(short(r.min))}</td><td>{esc(short(r.max))}</td><td class=\"u\">{esc(r.at_limit)}</td></tr>")
    return "\n".join([
        f"<details><summary>{esc(title)}</summary>",
        "<div class=\"wide\"><table class=\"m\">",
        f"<thead>{head}</thead>", "<tbody>", *body, "</tbody></table></div>",
        "</details>"])


def scenario_section(path: str) -> str:
    scenario, table, limits, sol = solve(path)
    chosen = sorted((f for f in table.foods if sol.amounts[f.id] > 1e-9),
                    key=lambda f: -f.cost * sol.amounts[f.id])
    rows = []
    for f in chosen:
        info, x = table.info[f.id], sol.amounts[f.id]
        amount = f"{100 * x:.0f} g" if info.unit == "100 g" else f"{x:.2f} {info.unit}"
        rows.append(f"<tr><td>{esc(info.name)}</td><td class=\"n\">{esc(amount)}</td>"
                    f"<td class=\"n\">${f.cost * x:.2f}</td></tr>")
    slug = Path(path).stem
    return "\n".join([
        f"<section aria-labelledby=\"{slug}\">",
        f"<h2 id=\"{slug}\">{esc(scenario.name)}</h2>",
        f"<p class=\"cost\">${sol.cost:.2f} a day (${sol.cost * 365:,.0f} a year)</p>",
        f"<p>{esc(scenario.description)}</p>",
        "<table>",
        "<tr><th>Food</th><th class=\"n\">Eat per day</th><th class=\"n\">Cost per day</th></tr>",
        *rows,
        "</table>",
        f"<p class=\"note\">{len(chosen)} of {len(table.foods)} foods chosen. "
        f"Every nutrient total, the rules that set the price, and the sources: "
        f"<a href=\"{REPO}/blob/main/results/{slug}/summary.md\">full results</a>.</p>",
        matrix_details(f"Show the solution as a matrix: the {len(chosen)} foods used",
                       chosen, table, limits, sol),
        matrix_details(f"Show the full matrix: all {len(table.foods)} foods",
                       matrix_foods(table.foods, sol), table, limits, sol),
        "</section>"])


def glance() -> str:
    rows = []
    for path in SCENARIOS:
        scenario, table, _, sol = solve(path)
        used = sum(1 for f in table.foods if sol.amounts[f.id] > 1e-9)
        rows.append(f"<tr><td><a href=\"#{Path(path).stem}\">{esc(scenario.name)}</a></td>"
                    f"<td class=\"n\">${sol.cost:.2f}</td><td class=\"n\">${sol.cost * 365:,.0f}</td>"
                    f"<td class=\"n\">{used} of {len(table.foods)}</td></tr>")
    return "\n".join(["<table>", "<tr><th>Example</th><th class=\"n\">A day</th><th class=\"n\">A year</th>"
                      "<th class=\"n\">Foods used</th></tr>", *rows, "</table>"])


def build() -> str:
    style_hash = fingerprint(STYLE)
    csp = (f"default-src 'none'; style-src '{style_hash}'; base-uri 'none'; "
           "form-action 'none'; require-trusted-types-for 'script'")
    body = "\n".join([glance(), MATRIX_NOTE] + [scenario_section(p) for p in SCENARIOS])
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="{csp}">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Cheapest diet</title>
<style>{STYLE}</style>
</head>
<body>
<header>
<h1>The cheapest diet that meets U.S. nutrient targets</h1>
<p>A small open tool that uses linear programming to find the lowest-cost amounts of foods that keep about 40 nutrients between the U.S. recommended minimums and safe maximums for a reference adult (70 kg, 2,000 kcal a day). It finds a diet you could live on, not one you would enjoy, and it is a math model, not medical or dietary advice.</p>
</header>
<main>
{body}
<section aria-labelledby="how">
<h2 id="how">How it works</h2>
<p>Each food is a column of nutrient amounts and a price. The tool chooses how much of each food to eat so that every nutrient total stays inside its range and the total cost is as small as possible, then proves with shadow prices that no cheaper diet exists. The <a href="{REPO}/blob/main/TUTORIAL.md">tutorial</a> explains every step with high-school algebra, starting from a rice-and-beans example you can solve by hand. The <a href="{REPO}/blob/main/README.md">README</a> lists the limits and how to change foods, prices and targets.</p>
</section>
</main>
<footer>
<p>Data: USDA National Nutrient Database (SR28), BLS average prices, NIH Office of Dietary Supplements, National Academies Dietary Reference Intakes, and Walmart.com listing prices. Product names are trademarks of their owners. This page has no script and loads nothing from other sites.</p>
<p>Source: <a href="{REPO}">wzhang40/cheapest-diet</a> (MIT licence)</p>
</footer>
</body>
</html>
"""


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", required=True)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args(argv)
    out = Path(args.out)
    if out.exists() and not args.overwrite:
        print(f"{out} exists; add --overwrite to replace it", file=sys.stderr)
        return 3
    out.write_text(build(), encoding="ascii", newline="\n")
    print(f"Wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
