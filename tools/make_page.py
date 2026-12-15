"""Build index.html, the project's static web page, from the two scenarios.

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

REPO = "https://github.com/wzhang40/cheapest-diet"
SCENARIOS = ["scenarios/raw_ingredients.json", "scenarios/ready_to_eat.json"]
STYLE = """
  :root { color-scheme: light dark; }
  body { font-family: system-ui, sans-serif; line-height: 1.5; max-width: 46rem; margin: 2rem auto; padding: 0 1rem; }
  table { border-collapse: collapse; width: 100%; margin: 0.5rem 0 1rem; }
  th, td { text-align: left; padding: 0.3rem 0.5rem; border-bottom: 1px solid rgba(128, 128, 128, 0.35); }
  td.n, th.n { text-align: right; font-variant-numeric: tabular-nums; }
  .cost { font-size: 1.25rem; font-weight: 600; margin: 0.25rem 0; }
  .note, footer { font-size: 0.9rem; opacity: 0.85; }
  section { margin: 2rem 0; }
"""


def esc(text: str) -> str:
    """HTML-escape, then write any non-ASCII character as an entity."""
    return html.escape(text, quote=True).encode("ascii", "xmlcharrefreplace").decode("ascii")


def fingerprint(text: str) -> str:
    return "sha256-" + base64.b64encode(hashlib.sha256(text.encode("utf-8")).digest()).decode("ascii")


def scenario_section(path: str) -> str:
    scenario = load_scenario(ROOT / path)
    table = build_food_table(scenario)
    limits, _, _ = build_limits(scenario, table)
    sol = solve_diet(table.foods, limits)
    if sol.status != "optimal" or verify_certificate(table.foods, sol):
        raise SystemExit(f"{path}: no checked answer, page not built")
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
        "</section>"])


def build() -> str:
    style_hash = fingerprint(STYLE)
    csp = (f"default-src 'none'; style-src '{style_hash}'; base-uri 'none'; "
           "form-action 'none'; require-trusted-types-for 'script'")
    body = "\n".join(scenario_section(p) for p in SCENARIOS)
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
