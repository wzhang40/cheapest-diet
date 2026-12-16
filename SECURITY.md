# Security

The tool reads data files and writes result files. It has no network access,
no server, no accounts and no secrets. The web page is static and has no
script.

## What it protects against

- **A malicious or broken input file.** Every input (scenario, foods, rules,
  profile, nutrient tables) is treated as untrusted data:
  - It is read as CSV or JSON text, never imported or run. The only formulas
    allowed (`derived_components.csv`) go through a small parser that accepts
    numbers, names, `+`, `-` and `*`, and nothing else; there is no `eval`
    (`diet/data.py`, `parse_linear_expression`).
  - Every field is checked where it enters: numbers must be finite and in
    range, IDs must match `^[a-z0-9_]{1,64}$`, nutrient sources must match a
    fixed pattern, required columns must be present and appear once, unknown
    scenario keys are refused, and a JSON key may not appear twice.
  - Sizes are capped: 5,000,000 bytes per file, 500 foods, 200 nutrients,
    10 foods files per scenario, 300 characters per text field. The solver stops after a fixed number of
    pivots, so it can't run forever.
  - A scenario's file paths are resolved relative to the scenario file. They
    are only ever read, and only as CSV or JSON.
- **Damaging files on disk.** `run.py` writes only inside the folder named by
  `--out`, refuses to replace an existing folder unless `--overwrite` is given,
  and writes everything to a temporary folder first, so a failed run leaves
  nothing half-written.
- **Spreadsheet formula injection.** Text cells in the CSV results that begin
  with `=`, `+`, `-`, `@`, tab or return are prefixed with `'`
  (`diet/report.py`, `safe_cell`).
- **A wrong answer presented as right.** Every answer is checked with an LP
  duality certificate before it is written; if the check fails, nothing is
  written and the exit code is 4.
- **The web page.** `index.html` has no script; its tables open and close
  with the HTML `<details>` element. Its Content Security Policy is
  `default-src 'none'`, with only its own style block allowed by SHA-256
  fingerprint, plus `base-uri 'none'`, `form-action 'none'` and
  `require-trusted-types-for 'script'`. All text in it is escaped, and it links
  only to this project on GitHub. `tests/page-check.mjs` checks this.
- **The build pipeline.** GitHub Actions are pinned to commit SHAs, run with
  read-only permissions, don't keep credentials in the checkout, and have time
  limits.

## What it can't protect against

- **Wrong data.** The nutrient values, prices and limits are only as good as
  their sources. Someone who can edit the data files can make the tool
  recommend anything that fits the rules they write. Review changes to `data/`
  like code.
- **Health.** The output is a math model, not medical advice. It can't know a
  person's allergies, illnesses, medicines or needs beyond the profile.
- **A compromised computer or Python installation.**
- **Spreadsheets that ignore the `'` prefix** or are set to run external
  content.

## Reporting a problem

Please report security problems privately. On GitHub, open this repository's
**Security** tab and choose **Report a vulnerability**. If that option isn't
there, open an issue asking for a private contact, and leave out the details of
the problem.
