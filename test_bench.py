import re
import tempfile
import unittest
from html import unescape
from pathlib import Path

import site_data
from bench import (
    Column,
    EXAMPLES,
    LANGUAGES,
    Progress,
    SIZE,
    TIME,
    fingerprint,
    stripped,
)
from highlight import highlighted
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


class Resuming(unittest.TestCase):
    def test_samples_outlive_the_run(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "full.progress"
            Progress(path).add("key", "run", {"wall_ns": 1})
            self.assertEqual(Progress(path).of("key", "run"), [{"wall_ns": 1}])
            self.assertEqual(Progress(path).of("other", "run"), [])

    def test_fingerprint_tells_sizes_and_languages_apart(self):
        kinds = [("c", "full"), ("c", "quick"), ("faun", "full")]
        prints = {fingerprint("n-body", *kind, cpu=2) for kind in kinds}
        self.assertEqual(len(prints), 3)


class Highlighting(unittest.TestCase):
    def test_only_colours_are_added(self):
        for language, spec in LANGUAGES.items():
            for path in EXAMPLES.glob(f"*/{spec['source']}"):
                with self.subTest(path=path):
                    source = path.read_text()
                    html = highlighted(source, language)
                    self.assertIn('<span class="', html)
                    self.assertEqual(
                        unescape(re.sub(r"</?span[^>]*>", "", html)), source
                    )


class Site(unittest.TestCase):
    def test_an_example_is_shown_before_it_is_measured(self):
        results = {
            "date": "2026-01-01",
            "machine": {"cpu": "A CPU", "threads": 1, "kernel": "6"},
            "versions": {language: "1" for language in LANGUAGES},
            "sizes": "full",
            "guarded": True,
            "programs": [],
        }
        shown = site_data.data(results)["examples"]
        self.assertEqual(len(shown["shapes"]["sources"]), len(LANGUAGES))


class Units(unittest.TestCase):
    def written(self, units, values):
        column = Column(units, values)
        return column.unit, [column.write(value) for value in values]

    def test_a_column_has_one_unit(self):
        self.assertEqual(
            self.written(SIZE, [24_600, 2_090_000]), ("kB", ["25", "2,090"])
        )
        self.assertEqual(
            self.written(SIZE, [225, 1_600_000]), ("kB", ["0.2", "1,600.0"])
        )
        self.assertEqual(
            self.written(TIME, [13.5e6, 89.5e6, None]), ("ms", ["13.5", "89.5", "-"])
        )
        self.assertEqual(self.written(TIME, [403e6, 904e6]), ("s", ["0.40", "0.90"]))
        self.assertEqual(self.written(SIZE, [60, 115]), ("B", ["60", "115"]))


if __name__ == "__main__":
    unittest.main()
