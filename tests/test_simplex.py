"""The simplex solver against exact answers worked out a different way."""
import itertools
import random
import sys
import unittest
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from diet.simplex import solve_lp  # noqa: E402


def solve_exact(A, b):
    """Solve the square system A x = b exactly (Gauss-Jordan with fractions)."""
    n = len(A)
    M = [list(map(Fraction, row)) + [Fraction(v)] for row, v in zip(A, b)]
    for col in range(n):
        pivot = next((r for r in range(col, n) if M[r][col] != 0), None)
        if pivot is None:
            return None
        M[col], M[pivot] = M[pivot], M[col]
        for r in range(n):
            if r != col and M[r][col] != 0:
                f = M[r][col] / M[col][col]
                M[r] = [x - f * y for x, y in zip(M[r], M[col])]
    return [M[i][n] / M[i][i] for i in range(n)]


def brute_force(c, rows, rhs):
    """Cheapest corner by trying every corner: a second, independent method.

    A corner is where n of the rules (including x_j >= 0) hold exactly.
    Works only for small problems whose feasible region is bounded.
    """
    n = len(c)
    all_rows = [list(r) for r in rows] + [[1 if k == j else 0 for k in range(n)] for j in range(n)]
    all_rhs = list(rhs) + [0] * n
    best = None
    for subset in itertools.combinations(range(len(all_rows)), n):
        x = solve_exact([all_rows[i] for i in subset], [all_rhs[i] for i in subset])
        if x is None:
            continue
        if all(sum(Fraction(a) * v for a, v in zip(r, x)) >= v_rhs for r, v_rhs in zip(all_rows, all_rhs)):
            cost = sum(Fraction(ci) * v for ci, v in zip(c, x))
            best = cost if best is None else min(best, cost)
    return best


class SimplexTests(unittest.TestCase):
    def test_rice_and_beans(self):
        r = solve_lp([0.25, 0.36], [[365, 347], [7.1, 21.4]], [2000, 56])
        self.assertEqual(r.status, "optimal")
        self.assertAlmostEqual(r.objective, 1.5126138425, places=9)

    def test_random_small_problems_match_brute_force(self):
        """400 random problems with whole-number data, checked exactly."""
        rng = random.Random(2026)
        checked = 0
        for _ in range(400):
            n, m = rng.randint(1, 3), rng.randint(1, 4)
            c = [rng.randint(0, 9) for _ in range(n)]
            rows = [[rng.randint(-6, 6) for _ in range(n)] for _ in range(m)]
            rhs = [rng.randint(-10, 10) for _ in range(m)]
            for j in range(n):                       # a box keeps the region bounded
                rows.append([-1 if k == j else 0 for k in range(n)])
                rhs.append(-rng.randint(1, 12))
            exact = brute_force(c, rows, rhs)
            ours = solve_lp(c, rows, rhs)
            if exact is None:
                self.assertEqual(ours.status, "infeasible")
            else:
                self.assertEqual(ours.status, "optimal")
                self.assertAlmostEqual(ours.objective, float(exact), places=7)
                checked += 1
        self.assertGreater(checked, 150)             # enough feasible cases were compared

    def test_duals_prove_optimality(self):
        """Duals y >= 0 with c - y.A >= 0 and y.b = c.x prove nothing is cheaper."""
        rng = random.Random(7)
        for _ in range(200):
            n, m = rng.randint(2, 6), rng.randint(2, 8)
            c = [rng.uniform(0.1, 3) for _ in range(n)]
            rows = [[rng.uniform(0, 5) for _ in range(n)] for _ in range(m)]
            rhs = [rng.uniform(0, 10) for _ in range(m)]
            r = solve_lp(c, rows, rhs)
            self.assertEqual(r.status, "optimal")
            self.assertTrue(all(y >= 0 for y in r.duals))
            for j in range(n):
                self.assertGreaterEqual(c[j] - sum(y * row[j] for y, row in zip(r.duals, rows)), -1e-9)
            self.assertAlmostEqual(sum(y * v for y, v in zip(r.duals, rhs)), r.objective, places=9)

    def test_beale_cycling_example_terminates(self):
        """Beale (1955): a problem where the textbook rule cycles forever. Bland's rule stops."""
        c = [-0.75, 20, -0.5, 6]
        rows = [[-0.25, 8, 1, -9], [-0.5, 12, 0.5, -3], [0, 0, -1, 0]]
        rhs = [0, 0, -1]
        r = solve_lp(c, rows, rhs)
        self.assertEqual(r.status, "optimal")
        self.assertAlmostEqual(r.objective, -1.25, places=9)

    def test_infeasible_and_unbounded(self):
        self.assertEqual(solve_lp([1], [[1], [-1]], [5, -3]).status, "infeasible")   # x>=5, x<=3
        self.assertEqual(solve_lp([-1], [[1]], [1]).status, "unbounded")             # min -x, x>=1
        self.assertEqual(solve_lp([1], [[0]], [1]).status, "infeasible")             # 0 >= 1

    def test_wrong_shapes_are_refused(self):
        with self.assertRaises(ValueError):
            solve_lp([1, 2], [[1]], [1])


if __name__ == "__main__":
    unittest.main()
