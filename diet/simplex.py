"""A small linear-program solver: the two-phase simplex method with Bland's rule.

It solves

    minimize    c . x
    subject to  row_i . x >= rhs_i   for every row i
                x >= 0

Every kind of rule fits this one form: a maximum "total <= M" is written as
"-total >= -M". The caller (diet/model.py) does that conversion.

How it works, in short (TUTORIAL.md section 5 explains it with pictures):

1. Each ">=" row becomes an equation by adding a "surplus" or "slack" variable.
2. Phase 1 finds any corner of the feasible region, using temporary
   "artificial" variables, or proves that no corner exists (infeasible).
3. Phase 2 walks from corner to neighbouring corner, each time lowering the
   cost, until no neighbour is cheaper. That corner is the answer.
4. Bland's rule (always pick the lowest-numbered candidate) guarantees the walk
   never goes round in a circle, so it always stops.

The answer comes with a "dual" number for each row (a shadow price). The duals
let anyone check the answer without trusting this code: see verify_certificate
in diet/model.py.

Standard library only; plain floating-point arithmetic with fixed tolerances.
"""
from __future__ import annotations

import math

from dataclasses import dataclass, field

EPS = 1e-9            # numbers smaller than this (in scaled rows) count as zero
FEASIBILITY_TOL = 1e-7


@dataclass
class LPResult:
    status: str                    # "optimal", "infeasible", "unbounded" or "iteration_limit"
    x: list[float] = field(default_factory=list)
    objective: float = float("nan")
    duals: list[float] = field(default_factory=list)   # one per row, each >= 0
    pivots: int = 0


def _pivot(tableau: list[list[float]], objective: list[float], row: int, col: int) -> None:
    """Make column `col` a unit column with its 1 in row `row` (Gauss-Jordan step)."""
    pivot_row = tableau[row]
    p = pivot_row[col]
    for j in range(len(pivot_row)):
        pivot_row[j] /= p
    for r, other in enumerate(tableau):
        if r != row:
            f = other[col]
            if f != 0.0:
                for j in range(len(other)):
                    other[j] -= f * pivot_row[j]
    f = objective[col]
    if f != 0.0:
        for j in range(len(objective)):
            objective[j] -= f * pivot_row[j]


def _run_phase(tableau, objective, basis, allowed, max_pivots) -> tuple[str, int]:
    """Pivot until no allowed column lowers the objective. Bland's rule throughout."""
    pivots = 0
    while True:
        entering = next((j for j in allowed if objective[j] < -EPS), None)
        if entering is None:
            return "optimal", pivots
        best_row, best_ratio = None, None
        for i, row in enumerate(tableau):
            a = row[entering]
            if a > EPS:
                ratio = row[-1] / a
                if (best_ratio is None or ratio < best_ratio - EPS or
                        (abs(ratio - best_ratio) <= EPS and basis[i] < basis[best_row])):
                    best_row, best_ratio = i, ratio
        if best_row is None:
            return "unbounded", pivots
        _pivot(tableau, objective, best_row, entering)
        basis[best_row] = entering
        pivots += 1
        if pivots >= max_pivots:
            return "iteration_limit", pivots


def solve_lp(c: list[float], rows: list[list[float]], rhs: list[float]) -> LPResult:
    """Minimize c.x subject to rows[i].x >= rhs[i] and x >= 0."""
    n, m = len(c), len(rows)
    if any(len(r) != n for r in rows) or len(rhs) != m:
        raise ValueError("rows and rhs do not match the number of variables")

    # Scale every row so its largest coefficient is 1. This keeps the numbers
    # in a similar range; the answer does not change, and the duals are scaled
    # back at the end.
    scale = []
    for i, r in enumerate(rows):
        biggest = max((abs(v) for v in r), default=0.0)
        if biggest == 0.0:
            if rhs[i] > FEASIBILITY_TOL:
                return LPResult("infeasible")   # 0 >= positive number
            scale.append(None)                  # 0 >= 0 or less: always true
        else:
            scale.append(biggest)

    # Build the tableau. Columns: x (n), one slack/surplus per row (m),
    # then one artificial per row that needs it.
    active = [i for i in range(m) if scale[i] is not None]
    needs_artificial = [i for i in active if rhs[i] / scale[i] > 0]
    width = n + m + len(needs_artificial)
    tableau, basis = [], []
    artificial_col = {i: n + m + k for k, i in enumerate(needs_artificial)}
    for i in active:
        g = [v / scale[i] for v in rows[i]]
        r = rhs[i] / scale[i]
        line = [0.0] * (width + 1)
        if i in artificial_col:          # g.x - s + a = r  (r > 0)
            line[:n] = g
            line[n + i] = -1.0
            line[artificial_col[i]] = 1.0
            line[-1] = r
            basis.append(artificial_col[i])
        else:                            # -g.x + s = -r  (-r >= 0)
            line[:n] = [-v for v in g]
            line[n + i] = 1.0
            line[-1] = -r
            basis.append(n + i)
        tableau.append(line)

    max_pivots = 50 * (n + m + 10)
    total_pivots = 0

    # Phase 1: minimize the sum of the artificial variables.
    if needs_artificial:
        objective = [0.0] * (width + 1)
        for col in artificial_col.values():
            objective[col] = 1.0
        for r, b in enumerate(basis):            # express in terms of non-basic columns
            if objective[b] != 0.0:
                f = objective[b]
                objective = [o - f * t for o, t in zip(objective, tableau[r])]
        status, p = _run_phase(tableau, objective, basis, range(width), max_pivots)
        total_pivots += p
        if status == "iteration_limit":
            return LPResult(status, pivots=total_pivots)
        if -objective[-1] > FEASIBILITY_TOL:
            return LPResult("infeasible", pivots=total_pivots)
        # Move any artificial variable still in the basis (at zero) out of it.
        art_cols = set(artificial_col.values())
        r = 0
        while r < len(tableau):
            if basis[r] in art_cols:
                col = next((j for j in range(n + m) if abs(tableau[r][j]) > EPS), None)
                if col is None:                  # the row repeats other rows: drop it
                    del tableau[r]
                    del basis[r]
                    continue
                _pivot(tableau, objective, r, col)
                basis[r] = col
            r += 1

    # Phase 2: the real cost. Artificial columns may not enter again.
    objective = [0.0] * (width + 1)
    objective[:n] = list(c)
    for r, b in enumerate(basis):
        if objective[b] != 0.0:
            f = objective[b]
            objective = [o - f * t for o, t in zip(objective, tableau[r])]
    status, p = _run_phase(tableau, objective, basis, range(n + m), max_pivots - total_pivots)
    total_pivots += p
    if status != "optimal":
        return LPResult(status, pivots=total_pivots)

    x = [0.0] * n
    for r, b in enumerate(basis):
        if b < n:
            x[b] = tableau[r][-1]
    # The dual of row i is the reduced cost of its slack/surplus column,
    # divided by the row's scale factor (see the module notes).
    duals = [0.0] * m
    for i in active:
        duals[i] = max(0.0, objective[n + i]) / scale[i]
    value = math.fsum(ci * xi for ci, xi in zip(c, x))
    return LPResult("optimal", x, value, duals, total_pivots)
