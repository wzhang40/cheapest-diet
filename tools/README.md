# Tools

Small helpers that rebuild files in this repository. Each uses only Python's
standard library, reads only the files named, never connects to the internet,
and refuses to replace an existing output file unless `--overwrite` is given.

| Tool | What it makes | Checked by |
| --- | --- | --- |
| `extract_usda_sr28.py SR28_FOLDER --out data/usda_sr28_extract.csv` | Copies the rows for every food named in `data/foods_*.csv` out of the full USDA SR28 database (`FOOD_DES.txt`, `NUT_DATA.txt`, `NUTR_DEF.txt`). | Rebuilt from the full database on 2026-12-15: byte-for-byte identical (4,647 rows, 43 foods). |
| `draw_tiny_example.py --out img/tiny_example.svg` | The rice-and-beans picture in TUTORIAL.md section 2, computed with exact fractions from `examples/tiny/`. | `tests/test_docs.py` |
| `make_page.py --out index.html` | The project's web page, solved from both scenarios. The page has no script; its style block's SHA-256 fingerprint is written into its security policy. | `tests/test_docs.py` and `tests/page-check.mjs` |

## Getting the USDA files

Download "SR Legacy" from USDA FoodData Central
(https://fdc.nal.usda.gov/download-datasets) or the SR28 ASCII release, and
unzip it so the three `.txt` files sit in one folder. The files are plain text
with `^` between fields and `~` around text; the tool reads them as Latin-1, as
USDA's documentation says.

## Limits

- `extract_usda_sr28.py` expects the SR28 file layout exactly; any other layout
  is refused. It keeps only foods with a `usda_sr28:NNNNN` source, and it
  reports any food number not found in the database.
- `make_page.py` and `draw_tiny_example.py` write fixed layouts; to change the
  look, change the code and re-run the tests.
