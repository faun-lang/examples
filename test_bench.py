import unittest

from bench import stripped
from quiet import busy_seconds, disturbed


class Stripped(unittest.TestCase):
    def test_c_like(self):
        source = 'a = "// kept"; // gone\n/* gone\n too */ b = \'"\'; // gone'
        self.assertEqual(stripped(source, "//"), 'a = "// kept"; b = \'"\';')

    def test_rust_lifetime_is_not_a_character(self):
        source = "fn f<'a>(x: &'a str) {} // gone"
        self.assertEqual(stripped(source, "//"), "fn f<'a>(x: &'a str) {}")

    def test_faun(self):
        source = 'a = "# kept ${f({x: "}#"})} #" # gone\nb = \'#\' # gone'
        self.assertEqual(
            stripped(source, "#"), 'a = "# kept ${f({x: "}#"})} #" b = \'#\''
        )


class Quiet(unittest.TestCase):
    def test_busy_leaves_out_idle_and_waiting(self):
        stat = "cpu 300 0 0 900 50 0 0 0 0 0\ncpu1 100 0 0 1 1 0 0 0 0 0\n"
        stat += "cpu11 200 0 0 1 1 0 0 0 0 0\nintr 5\n"
        self.assertEqual(busy_seconds(stat), 3)
        self.assertEqual(busy_seconds(stat, {1}), 1)

    def test_disturbed(self):
        self.assertFalse(disturbed(10, machine=10, core=0.1))
        self.assertTrue(disturbed(10, machine=20, core=0.1))
        self.assertTrue(disturbed(10, machine=10, core=1))
        # A tick or two in a short sample is not a disturbance.
        self.assertFalse(disturbed(0.01, machine=0.02, core=0.02))


if __name__ == "__main__":
    unittest.main()
