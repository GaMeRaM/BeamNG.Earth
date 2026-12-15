"""Disconnected carriageways use the same deterministic solver as joined ones."""
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import carriageways as cw


class ComponentsTest(unittest.TestCase):
    def road(self, n):
        t = np.array([float(n), float(n) + 1, float(n)])
        return dict(t=t, w=np.ones(3), grade=10., K=10., lam=1., step=1., length=1.)

    def test_matches_whole_separable_problem(self):
        roads = [self.road(i) for i in range(4)]
        whole = cw.solve(roads, [(0, 1, 2, 1, 'eq', 0.)])
        a, c = cw.solve([roads[0], roads[2]], [(0, 1, 1, 1, 'eq', 0.)])
        b, = cw.solve([roads[1]])
        d, = cw.solve([roads[3]])
        np.testing.assert_allclose(whole, [a, b, c, d], atol=1e-6)

    def test_disconnected_levels_do_not_depend_on_wall_clock(self):
        roads = [self.road(i) for i in range(4)]
        cp = [(0, 1, 2, 1, 'ge', 6.)]
        out = cw.solve(roads, cp, deadline=0.)
        np.testing.assert_array_equal(out, cw.solve(roads, cp))
        self.assertGreaterEqual(out[0][1] - out[2][1], 6. - 1e-5)


if __name__ == '__main__':
    unittest.main()
