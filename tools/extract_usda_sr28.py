"""Copy the rows this project needs out of the full USDA SR28 database.

The full database has about 680,000 nutrient rows, too many to keep here, so
this keeps only the foods named in data/foods_*.csv.

Get the official files: USDA FoodData Central, "SR Legacy" download
(https://fdc.nal.usda.gov/download-datasets), or the SR28 ASCII release.
Unzip so FOOD_DES.txt, NUT_DATA.txt and NUTR_DEF.txt sit in one folder.

Usage:
  python3 tools/extract_usda_sr28.py SR28_FOLDER --out data/usda_sr28_extract.csv [--overwrite]

Standard library only. Reads the three files as text; writes one CSV.
"""
from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


class LayoutError(Exception):
    """A file doesn't have the SR28 layout."""


def read_sr28(path: Path, min_fields: int):
    """SR28 text files: fields separated by ^, text fields wrapped in ~."""
    with open(path, encoding="latin-1", newline="") as fh:
        for line_no, line in enumerate(fh, start=1):
            if not line.strip():
                continue
            parts = [p.strip("~") for p in line.rstrip("\r\n").split("^")]
            if len(parts) < min_fields or not parts[0].isdigit():
                raise LayoutError(f"{path}, line {line_no}: not in the SR28 layout")
            yield parts


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("sr28_folder")
    parser.add_argument("--out", required=True)
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args(argv)
    folder, out = Path(args.sr28_folder), Path(args.out)
    for name in ("FOOD_DES.txt", "NUT_DATA.txt", "NUTR_DEF.txt"):
        if not (folder / name).is_file():
            print(f"{folder / name} not found", file=sys.stderr)
            return 2
    if out.exists() and not args.overwrite:
        print(f"{out} exists; add --overwrite to replace it", file=sys.stderr)
        return 3

    wanted = set()
    for foods_csv in sorted((ROOT / "data").glob("foods_*.csv")):
        with open(foods_csv, encoding="utf-8-sig", newline="") as fh:
            for row in csv.DictReader(fh):
                src = row["nutrients_from"]
                if src.startswith("usda_sr28:"):
                    wanted.add(src.split(":", 1)[1])

    try:
        foods = {p[0]: (p[2], p[8]) for p in read_sr28(folder / "FOOD_DES.txt", 9) if p[0] in wanted}
        missing = wanted - set(foods)
        if missing:
            print(f"Not in SR28: {sorted(missing)}", file=sys.stderr)
            return 2
        nutrients = {p[0]: (p[3], p[1]) for p in read_sr28(folder / "NUTR_DEF.txt", 4)}
        rows = []
        for p in read_sr28(folder / "NUT_DATA.txt", 3):
            if p[0] in wanted:
                if p[1] not in nutrients:
                    raise LayoutError(f"nutrient {p[1]} is not in NUTR_DEF.txt")
                desc, refuse = foods[p[0]]
                name, unit = nutrients[p[1]]
                rows.append([p[0], desc, refuse, p[1], name, unit, p[2]])
    except LayoutError as err:
        print(err, file=sys.stderr)
        return 2
    rows.sort(key=lambda r: (r[0], r[3]))
    tmp = out.with_suffix(".tmp")
    with open(tmp, "w", encoding="utf-8", newline="") as fh:
        writer = csv.writer(fh, lineterminator="\n")
        writer.writerow(["ndb_no", "usda_description", "refuse_percent", "nutrient_number",
                         "nutrient", "unit", "value_per_100g"])
        writer.writerows(rows)
    tmp.replace(out)
    print(f"Wrote {len(rows)} rows for {len(foods)} foods to {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
