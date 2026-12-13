import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "framelilt/scripts"))
from studio import pose


class MotionTest(unittest.TestCase):
    keys = [[0, 0, 2, 0.4, -20, 0], [.2, 80, 4, 1, 5, .8], [1, 100, 1, 1, 0, 1]]

    def test_bounds(self):
        for curve in ("smooth", "soft", "flow"):
            self.assertIsNone(pose(self.keys, -.1, curve))
            self.assertEqual(pose(self.keys, 3, curve), self.keys[-1][1:])
            for a, b in zip(self.keys, self.keys[1:]):
                for step in range(101):
                    values = pose(self.keys, a[0] + (b[0]-a[0])*step/100, curve)
                    for x, y, value in zip(a[1:], b[1:], values):
                        self.assertTrue(min(x, y)-1e-8 <= value <= max(x, y)+1e-8)

    def test_velocity(self):
        def x(t, curve):
            return pose(self.keys, t, curve)[0]

        h = 1e-7
        left = (80 - x(.2-h, "flow")) / h
        right = (x(.2+h, "flow") - 80) / h
        self.assertGreater(left, 1)
        self.assertAlmostEqual(left, right, delta=.01)
        self.assertAlmostEqual((80-x(.2-h, "smooth"))/h, 0, delta=.01)
        self.assertLess(x(.025, "soft"), x(.025, "smooth"))
        self.assertEqual(pose(self.keys, .05), pose(self.keys, .05, "smooth"))


if __name__ == "__main__":
    unittest.main()
