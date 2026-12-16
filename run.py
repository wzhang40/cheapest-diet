"""Find the cheapest diet that meets every nutrient limit.

Usage:
  python3 run.py solve SCENARIO.json --out FOLDER [--overwrite]
      Build the food table and limits from a scenario's files, solve, check
      the answer, and write the results to FOLDER.

  python3 run.py core FOOD_TABLE.csv LIMITS.csv --out FOLDER [--overwrite]
      Solve the core problem directly from the solver's own two tables
      (the food_table.csv and limits.csv that "solve" writes).

Exit codes:
  0  a diet was found and written
  1  no diet can meet every limit (the closest misses are printed)
  2  a problem with the arguments or an input file
  3  the output folder exists (add --overwrite to replace it)
  4  the solver's answer failed its own check (nothing is written)

Standard library only. No network. Reads only the files named, writes only
inside FOLDER.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from diet.data import InputError, build_food_table, build_limits, load_core_tables, load_scenario
from diet.model import explain_infeasible, solve_diet, verify_certificate
from diet.report import (OutputExists, core_tables, csv_text, matrix_csv, matrix_foods, matrix_text,
                         num, scenario_files, solution_matrix, write_folder)


def report_no_diet(status: str, foods, limits) -> int:
    if status == "infeasible":
        print("No diet can meet every limit with these foods. The smallest set of misses:")
        for comp, side, by in explain_infeasible(foods, limits):
            print(f"  {comp} ({side}) missed by {num(by, 4)}")
        return 1
    print(f"The solver stopped without an answer: {status}.")
    return 4


def run_solve(args) -> int:
    scenario = load_scenario(Path(args.scenario))
    table = build_food_table(scenario)
    limits, infos, profile = build_limits(scenario, table)
    sol = solve_diet(table.foods, limits)
    if sol.status != "optimal":
        return report_no_diet(sol.status, table.foods, limits)
    problems = verify_certificate(table.foods, sol)
    if problems:
        print("The answer failed its own check, so nothing was written:")
        print("\n".join("  " + p for p in problems))
        return 4
    files = scenario_files(scenario, table, limits, infos, profile, sol)
    write_folder(Path(args.out), files, args.overwrite)
    print(files["summary.md"])
    print(f"Results written to {Path(args.out)}")
    return 0


def run_core(args) -> int:
    foods, limits = load_core_tables(Path(args.food_table), Path(args.limits))
    sol = solve_diet(foods, limits)
    if sol.status != "optimal":
        return report_no_diet(sol.status, foods, limits)
    problems = verify_certificate(foods, sol)
    if problems:
        print("The answer failed its own check, so nothing was written:")
        print("\n".join("  " + p for p in problems))
        return 4
    rows = [[f.id, num(sol.amounts[f.id]), num(f.cost * sol.amounts[f.id])] for f in foods]
    totals = [[lim.component, num(sol.totals[lim.component]), num(lim.min), num(lim.max)] for lim in limits]
    columns = matrix_foods(foods, sol)
    write_folder(Path(args.out), {
        "amounts.csv": csv_text(["food_id", "units_per_day", "cost_per_day"], rows),
        "totals.csv": csv_text(["component", "total", "min", "max"], totals),
        "matrix.csv": matrix_csv(columns, solution_matrix(columns, limits, sol))}, args.overwrite)
    print(f"Lowest cost: {num(sol.cost)}")
    for f in foods:
        if sol.amounts[f.id] > 0:
            print(f"  {f.id}: {num(sol.amounts[f.id])} units")
    used = [f for f in columns if sol.amounts[f.id] > 1e-9]
    print("\nThe solution as a matrix (foods used; matrix.csv has every food):")
    print(matrix_text(used, solution_matrix(used, limits, sol)))
    print(f"\nResults written to {Path(args.out)}")
    return 0


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):   # never crash on a character the console can't show
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(errors="replace")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("solve", help="solve a scenario")
    p.add_argument("scenario")
    p.add_argument("--out", required=True)
    p.add_argument("--overwrite", action="store_true")
    p = sub.add_parser("core", help="solve from the two core tables")
    p.add_argument("food_table")
    p.add_argument("limits")
    p.add_argument("--out", required=True)
    p.add_argument("--overwrite", action="store_true")
    try:
        args = parser.parse_args(argv)
    except SystemExit as stop:         # argparse already printed the message
        return 0 if stop.code == 0 else 2
    try:
        return run_solve(args) if args.command == "solve" else run_core(args)
    except InputError as err:
        print(f"Input problem: {err}", file=sys.stderr)
        return 2
    except OutputExists as err:
        print(f"Not written: {err}", file=sys.stderr)
        return 3


if __name__ == "__main__":
    sys.exit(main())
