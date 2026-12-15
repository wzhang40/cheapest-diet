"""Draw the rice-and-beans example from TUTORIAL.md as an SVG picture.

  python3 tools/draw_tiny_example.py --out img/tiny_example.svg [--overwrite]

Standard library only. The numbers come from examples/tiny/, and the corner
points are computed here with exact fractions, so the picture cannot drift
from the example.
"""
from __future__ import annotations

import argparse
import csv
import math
import sys
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INK, INK2, GRID, AXIS = "#191919", "#5c5c5c", "#e7e7e7", "#b3b3b3"
BLUE, ORANGE, FILL = "#257de0", "#f47230", "#e6f0fc"
W, H = 720, 540                       # picture size
L, R, T, B = 70, 20, 50, 60           # margins around the plot
XMAX, YMAX = 11.5, 7.5                # axis ranges, in units of 100 g


def load():
    with open(ROOT / "examples/tiny/food_table.csv", encoding="utf-8") as fh:
        foods = {r["food_id"]: r for r in csv.DictReader(fh)}
    with open(ROOT / "examples/tiny/limits.csv", encoding="utf-8") as fh:
        limits = {r["component"]: Fraction(r["min"]) for r in csv.DictReader(fh)}
    get = lambda f, k: Fraction(foods[f][k])
    return ({k: get("rice", k) for k in ("cost", "energy_kcal", "protein_g")},
            {k: get("beans", k) for k in ("cost", "energy_kcal", "protein_g")}, limits)


def corners(rice, beans, limits):
    e, p = limits["energy_kcal"], limits["protein_g"]
    a = (Fraction(0), max(e / beans["energy_kcal"], p / beans["protein_g"]))    # beans only
    b = (max(e / rice["energy_kcal"], p / rice["protein_g"]), Fraction(0))      # rice only
    det = rice["energy_kcal"] * beans["protein_g"] - beans["energy_kcal"] * rice["protein_g"]
    c = ((e * beans["protein_g"] - beans["energy_kcal"] * p) / det,             # Cramer's rule
         (rice["energy_kcal"] * p - rice["protein_g"] * e) / det)
    return a, b, c


def sx(x): return L + float(x) / XMAX * (W - L - R)
def sy(y): return H - B - float(y) / YMAX * (H - T - B)
def esc(t): return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def text(x, y, s, color=INK, size=13, anchor="start", angle=0.0, weight="normal"):
    rot = f' transform="rotate({angle:.2f} {x:.1f} {y:.1f})"' if angle else ""
    return (f'<text x="{x:.1f}" y="{y:.1f}" fill="{color}" font-size="{size}" '
            f'text-anchor="{anchor}" font-weight="{weight}"{rot}>{esc(s)}</text>')


def angle_of(slope):
    """Screen angle of a line with this slope in data units."""
    dx = (W - L - R) / XMAX
    dy = (H - T - B) / YMAX
    return -math.degrees(math.atan2(float(slope) * dy, dx))


def draw() -> str:
    rice, beans, limits = load()
    a, b, c = corners(rice, beans, limits)
    price = lambda pt: rice["cost"] * pt[0] + beans["cost"] * pt[1]
    best = min((a, b, c), key=price)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" '
           f'font-family="system-ui, -apple-system, Segoe UI, sans-serif">',
           f'<rect width="{W}" height="{H}" fill="#ffffff"/>']
    # feasible region: above both lines, inside the plot
    region = [(0, YMAX), (0, a[1]), c, b, (XMAX, 0), (XMAX, YMAX)]
    out.append('<polygon fill="%s" points="%s"/>' % (FILL, " ".join(f"{sx(x):.1f},{sy(y):.1f}" for x, y in region)))
    for v in range(0, 12):
        out.append(f'<line x1="{sx(v):.1f}" y1="{sy(0):.1f}" x2="{sx(v):.1f}" y2="{sy(YMAX):.1f}" stroke="{GRID}"/>')
        out.append(text(sx(v), sy(0) + 20, str(v), INK2, 12, "middle"))
    for v in range(0, 8):
        out.append(f'<line x1="{sx(0):.1f}" y1="{sy(v):.1f}" x2="{sx(XMAX):.1f}" y2="{sy(v):.1f}" stroke="{GRID}"/>')
        out.append(text(sx(0) - 10, sy(v) + 4, str(v), INK2, 12, "end"))
    out.append(f'<line x1="{sx(0):.1f}" y1="{sy(0):.1f}" x2="{sx(XMAX):.1f}" y2="{sy(0):.1f}" stroke="{AXIS}"/>')
    out.append(f'<line x1="{sx(0):.1f}" y1="{sy(0):.1f}" x2="{sx(0):.1f}" y2="{sy(YMAX):.1f}" stroke="{AXIS}"/>')

    def line_through(coef_r, coef_b, rhs, color, dash=""):
        y0 = rhs / coef_b
        x1 = XMAX
        y1 = (rhs - coef_r * Fraction(x1)) / coef_b
        return (f'<line x1="{sx(0):.1f}" y1="{sy(y0):.1f}" x2="{sx(x1):.1f}" y2="{sy(y1):.1f}" '
                f'stroke="{color}" stroke-width="2"{dash} clip-path="url(#plot)"/>')
    out.append(f'<clipPath id="plot"><rect x="{sx(0)}" y="{sy(YMAX)}" width="{sx(XMAX) - sx(0)}" '
               f'height="{sy(0) - sy(YMAX)}"/></clipPath>')
    out.append(line_through(rice["energy_kcal"], beans["energy_kcal"], limits["energy_kcal"], BLUE))
    out.append(line_through(rice["protein_g"], beans["protein_g"], limits["protein_g"], ORANGE,
                            ' stroke-dasharray="8 4"'))
    out.append(line_through(rice["cost"], beans["cost"], price(best), INK2, ' stroke-dasharray="2 4"'))

    def label_on(coef_r, coef_b, rhs, x, lift, s):
        y = (rhs - coef_r * Fraction(x)) / coef_b
        ang = angle_of(-coef_r / coef_b)
        # Move the label off the line, at right angles to it (lift < 0: below).
        rad = math.radians(ang)
        px, py = sx(x) + lift * math.sin(rad), sy(y) - lift * math.cos(rad)
        return text(px, py, s, INK, 13, "start", ang)
    out.append(label_on(rice["energy_kcal"], beans["energy_kcal"], limits["energy_kcal"], 2.4, 13,
                        f"energy = {float(limits['energy_kcal']):,g} kcal"))
    out.append(label_on(rice["protein_g"], beans["protein_g"], limits["protein_g"], 5.6, 12,
                        f"protein = {limits['protein_g']} g"))
    out.append(label_on(rice["cost"], beans["cost"], price(best), 0.25, -16,
                        f"cost = ${float(price(best)):.2f} on this line"))
    out.append(text(sx(8.4), sy(6.0), "Every point in the shaded area", INK2, 13, "middle"))
    out.append(text(sx(8.4), sy(6.0) + 17, "meets both minimums", INK2, 13, "middle"))

    for name, pt, dx, dy in (("A", a, 12, -6), ("B", b, 10, -10), ("C", c, 12, -8)):
        is_best = pt == best
        out.append(f'<circle cx="{sx(pt[0]):.1f}" cy="{sy(pt[1]):.1f}" r="{6 if is_best else 5}" '
                   f'fill="{INK if is_best else "#ffffff"}" stroke="{INK}" stroke-width="1.5"/>')
        s = (f"{name}: {float(pt[0]) * 100:.0f} g rice + {float(pt[1]) * 100:.0f} g beans = "
             f"${float(price(pt)):.2f}" + ("  (cheapest)" if is_best else ""))
        out.append(text(sx(pt[0]) + dx, sy(pt[1]) + dy, s, INK, 13, "start", 0, "bold" if is_best else "normal"))

    out.append(text(L, 28, "Cheapest way to get 2,000 kcal and 56 g of protein from rice and beans", INK, 15))
    out.append(text((sx(0) + sx(XMAX)) / 2, H - 18, "Rice per day (units of 100 g)", INK2, 13, "middle"))
    out.append(text(18, (sy(0) + sy(YMAX)) / 2, "Beans per day (units of 100 g)", INK2, 13, "middle", -90))
    out.append("</svg>")
    return "\n".join(out) + "\n"


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--out", required=True)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args(argv)
    out = Path(args.out)
    if out.exists() and not args.overwrite:
        print(f"{out} exists; add --overwrite to replace it", file=sys.stderr)
        return 3
    out.write_text(draw(), encoding="utf-8", newline="\n")
    print(f"Wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
