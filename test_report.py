import tempfile
import unittest
from pathlib import Path

from make_table import AREAS, OUTPUT, render
from report import read, summarize


class ReportTests(unittest.TestCase):
    def test_published_tables_match_source(self):
        document = OUTPUT.read_text(encoding="utf-8")
        self.assertEqual(document, render())
        rows = {}
        region = None
        for line in document.splitlines():
            if line.startswith("## "):
                region = line[3:]
            elif line.startswith("| ") and not line.startswith("| Оператор |"):
                self.assertIn(region, AREAS)
                op, a, b, c = line.strip("| ").split(" | ")
                self.assertNotIn((region, op), rows)
                rows[region, op] = ["NA" if v == "Нет замера" else v for v in (a, b, c)]
        self.assertEqual(rows, read())

    def test_examples_in_readme(self):
        pairs = read()
        self.assertEqual(sum("5" in v and "0" in v for v in pairs.values()), 15)
        readme = OUTPUT.with_name("README.md").read_text(encoding="utf-8")
        for area in AREAS:
            self.assertIn(f"(operators.md#{area.lower()})", readme)
        for region, operator in (("ЦФО", "МТС"), ("ЦФО", "Yota"), ("ЮФО", "Yota"), ("ЮФО", "Т2")):
            values = " | ".join(pairs[region, operator])
            self.assertIn(f"| {operator}, {region} | {values} |", readme)

    def test_published_results(self):
        self.assertEqual(summarize(read()), {
            "pairs": 41, "operators": 15, "measured": 122, "missing": 1,
            "successful": 36, "unsuccessful": 5, "inconclusive": 0,
            "by_entry": {"A": {"full": 33, "measured": 41},
                         "B": {"full": 24, "measured": 40},
                         "C": {"full": 24, "measured": 41}}})

    def test_missing_is_unknown_unless_an_entry_passed(self):
        stats = summarize({("x", "a"): ["0", "NA", "4"], ("x", "b"): ["5", "5", "NA"]})
        self.assertEqual([stats[k] for k in ("successful", "inconclusive", "unsuccessful")], [1, 1, 0])

    def test_reject_bad_inputs(self):
        with tempfile.TemporaryDirectory() as d:
            src = Path(d) / "sample.csv"
            for body in ["", "x,y,5,0,0\nx,y,0,5,5", "x,y,6,0,0", "x,y,5,,0", "x,y,5,0"]:
                src.write_text("region,operator,A,B,C\n" + body, encoding="utf-8")
                with self.assertRaises(ValueError):
                    read(src)
