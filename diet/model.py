"""The diet problem: turn a food table and limits into a linear program and back.

Inputs (already checked by diet/data.py):

  foods   list of Food: id, cost per unit, optional min/max units per day,
          and the amount of every component in one unit
  limits  list of Limit: component, min (or None), max (or None)

The program:

  choose x_j >= 0 (units of food j per day)
  minimize   sum_j cost_j * x_j
  subject to min_k <= sum_j a_kj * x_j <= max_k   for every limited component k
             min_units_j <= x_j <= max_units_j    for every food j with bounds

Nothing here knows about vitamins or prices, so any table of the same shape
works.
"""
from __future__ import annotations

import math

from dataclasses import dataclass, field

from .simplex import solve_lp


@dataclass
class Food:
    id: str
    cost: float
    amounts: dict[str, float]
    min_units: float | None = None
    max_units: float | None = None


@dataclass
class Limit:
    component: str
    min: float | None = None
    max: float | None = None


@dataclass
class Rule:
    """One row of the program in '>=' form: sum(coef[j] * x_j) >= rhs."""
    kind: str          # "min", "max", "food_min" or "food_max"
    name: str          # component name, or food id for food bounds
    bound: float       # the number as the user wrote it
    coefs: list[float]
    rhs: float


@dataclass
class DietSolution:
    status: str
    cost: float = float("nan")
    amounts: dict[str, float] = field(default_factory=dict)
    totals: dict[str, float] = field(default_factory=dict)
    rules: list[Rule] = field(default_factory=list)
    shadow_prices: list[float] = field(default_factory=list)   # one per rule
    reduced_costs: dict[str, float] = field(default_factory=dict)
    pivots: int = 0


def build_rules(foods: list[Food], limits: list[Limit]) -> list[Rule]:
    """Write every limit and food bound as a '>=' row."""
    rules = []
    for lim in limits:
        coefs = [f.amounts.get(lim.component, 0.0) for f in foods]
        if lim.min is not None:
            rules.append(Rule("min", lim.component, lim.min, coefs, lim.min))
        if lim.max is not None:     # total <= max  is  -total >= -max
            rules.append(Rule("max", lim.component, lim.max, [-a for a in coefs], -lim.max))
    for j, f in enumerate(foods):
        unit = [1.0 if k == j else 0.0 for k in range(len(foods))]
        if f.min_units is not None and f.min_units > 0:
            rules.append(Rule("food_min", f.id, f.min_units, unit, f.min_units))
        if f.max_units is not None:
            rules.append(Rule("food_max", f.id, f.max_units, [-u for u in unit], -f.max_units))
    return rules


def solve_diet(foods: list[Food], limits: list[Limit]) -> DietSolution:
    """Cheapest daily amounts that respect every limit."""
    rules = build_rules(foods, limits)
    cost = [f.cost for f in foods]
    result = solve_lp(cost, [r.coefs for r in rules], [r.rhs for r in rules])
    if result.status != "optimal":
        return DietSolution(result.status, rules=rules, pivots=result.pivots)
    amounts = {f.id: (x if x > 1e-12 else 0.0) for f, x in zip(foods, result.x)}
    totals = {lim.component: math.fsum(f.amounts.get(lim.component, 0.0) * amounts[f.id] for f in foods)
              for lim in limits}
    # Reduced cost = cost minus the worth of the food at the shadow prices.
    reduced = {}
    for j, f in enumerate(foods):
        worth = math.fsum(y * r.coefs[j] for y, r in zip(result.duals, rules))
        reduced[f.id] = f.cost - worth
    total = math.fsum(f.cost * amounts[f.id] for f in foods)
    return DietSolution("optimal", total, amounts, totals, rules, result.duals, reduced, result.pivots)


def verify_certificate(foods: list[Food], solution: DietSolution, tol: float = 1e-6) -> list[str]:
    """Check the answer without trusting the solver. Returns a list of problems.

    1. Feasible: every rule holds for the amounts found.
    2. Prices make sense: every shadow price is >= 0, and no food costs less
       than the worth of what it contains (its reduced cost is >= 0).
    3. Equal: the diet's cost equals the worth of all the rules' bounds.
    If 1-3 hold, no cheaper diet can exist (LP duality).
    """
    problems = []
    x = [solution.amounts[f.id] for f in foods]
    if any(v < -tol for v in x):
        problems.append("a food amount is negative")
    for r in solution.rules:
        lhs = math.fsum(a * v for a, v in zip(r.coefs, x))
        if lhs < r.rhs - tol * max(1.0, abs(r.rhs)):
            problems.append(f"{r.kind} rule for {r.name} is not met")
    if any(y < -tol for y in solution.shadow_prices):
        problems.append("a shadow price is negative")
    for f in foods:
        if solution.reduced_costs[f.id] < -tol * max(1.0, f.cost):
            problems.append(f"food {f.id} is under-priced at the shadow prices")
    worth_of_bounds = math.fsum(y * r.rhs for y, r in zip(solution.shadow_prices, solution.rules))
    if abs(worth_of_bounds - solution.cost) > tol * max(1.0, abs(solution.cost)):
        problems.append(f"cost {solution.cost:.9f} differs from the bound {worth_of_bounds:.9f}")
    return problems


def explain_infeasible(foods: list[Food], limits: list[Limit]) -> list[tuple[str, str, float]]:
    """When no diet meets every limit, find a smallest set of misses.

    Each limit row may be missed by a 'slack' amount s >= 0. We minimize the
    total slack, each measured as a fraction of its bound, so that a 10 mg miss
    on a 15 mg limit counts more than a 10 mg miss on a 3,400 mg limit.
    Food bounds stay strict. Returns (component, "min" or "max", missed by).
    """
    rules = build_rules(foods, limits)
    soft = [i for i, r in enumerate(rules) if r.kind in ("min", "max")]
    n = len(foods)
    cost = [0.0] * n + [1.0 / max(abs(rules[i].bound), 1.0) for i in soft]
    rows, rhs = [], []
    for i, r in enumerate(rules):
        extra = [1.0 if i == s else 0.0 for s in soft]   # row + s_i >= rhs
        rows.append(list(r.coefs) + extra)
        rhs.append(r.rhs)
    result = solve_lp(cost, rows, rhs)
    if result.status != "optimal":
        return []
    misses = []
    for k, i in enumerate(soft):
        s = result.x[n + k]
        if s > 1e-7:
            misses.append((rules[i].name, rules[i].kind, s))
    return misses
