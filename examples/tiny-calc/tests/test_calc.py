import unittest
from tiny_calc import add, divide


class TestCalc(unittest.TestCase):

    def test_add(self):                       # pass_to_pass
        self.assertEqual(add(2, 3), 5)

    def test_divide_basic(self):              # pass_to_pass
        self.assertEqual(divide(10, 2), 5)

    def test_divide_by_zero_returns_none(self):   # fail_to_pass
        # Fails before the fix (ZeroDivisionError), passes after.
        self.assertIsNone(divide(1, 0))


if __name__ == "__main__":
    unittest.main()
