import unittest
from humanize_lite import naturalsize


class TestNaturalSize(unittest.TestCase):

    def test_bytes(self):                       # pass_to_pass
        self.assertEqual(naturalsize(500), "500.0 B")

    def test_kilobytes(self):                   # pass_to_pass
        self.assertEqual(naturalsize(1500), "1.5 kB")

    def test_negative_size(self):               # fail_to_pass
        # A negative byte count should keep its sign and correct suffix.
        # Before the fix this returns a wrong/garbage suffix.
        self.assertEqual(naturalsize(-1500), "-1.5 kB")


if __name__ == "__main__":
    unittest.main()
