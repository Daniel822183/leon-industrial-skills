"""Offline CLI checks using only synthetic data and the Python standard library."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
FIT = ROOT / "skills/part-fit-check/scripts/check_fit.py"
FIND = ROOT / "skills/manual-finder/scripts/find_pages.py"


def run(script, data, *args, suffix=".json", invalid=False):
    with TemporaryDirectory() as temp:
        path = Path(temp) / ("input" + suffix)
        path.write_text(data if isinstance(data, str) else json.dumps(data), encoding="utf-8")
        cmd = [sys.executable, "-X", "utf8", str(script), str(path), *args, "--json"]
        process = subprocess.run(cmd, capture_output=True, encoding="utf-8", timeout=15)
    if invalid:
        if process.returncode != 2 or "Traceback" in process.stderr:
            raise AssertionError(process)
        return
    if process.returncode:
        raise AssertionError(process.stderr)
    return json.loads(process.stdout)


class FitTests(unittest.TestCase):
    def setUp(self):
        self.data = json.loads((ROOT / "examples/fit.json").read_text(encoding="utf-8"))
        self.a, self.b, self.c = self.data["candidates"]

    def test_demo(self):
        report = run(FIT, self.data)
        self.assertEqual(report["results"][0]["status"], "不符")
        self.assertIsNone(report["results"][0]["comparable_total"])
        self.assertEqual(report["cost_order"], [
            {"name": "C", "total": "1350.00"}, {"name": "B", "total": "1580.00"}
        ])

    def test_crossover(self):
        expected = {"rate_approx": "146.666667", "below": "B", "above": "C"}
        self.assertEqual(run(FIT, self.data)["crossover"], expected)
        self.data["candidates"].reverse()
        self.data["downtime_rate"] = 100
        other = run(FIT, self.data)
        self.assertEqual(other["crossover"], expected)
        self.assertEqual(other["cost_order"][0], {"name": "B", "total": "1180.00"})
        self.c["cost"]["downtime_hours"] = 2
        self.assertIn("note", run(FIT, self.data)["crossover"])
        self.c["cost"]["downtime_hours"] = 3
        self.assertIn("note", run(FIT, self.data)["crossover"])
        self.c["cost"]["purchase"] = 980
        self.assertIsNone(run(FIT, self.data)["crossover"]["below"])
        del self.c["cost"]["purchase"]
        self.assertIsNone(run(FIT, self.data)["crossover"])

    def test_closed_interval_and_units(self):
        self.data["requirements"]["输出轴名义直径"]["max"] = 32
        self.c["values"]["输出轴名义直径"]["unit"] = "cm"
        report = run(FIT, self.data)
        self.assertEqual([r["status"] for r in report["results"]], ["初筛符合", "初筛符合", "未知"])
        self.assertEqual([r["name"] for r in report["cost_order"]], ["A", "B"])

    def test_missing_or_invalid_values_and_mixed_results(self):
        self.data["requirements"]["长度"] = {"unit": "mm", "min": 1, "max": 4}
        self.b["values"]["长度"] = {"unit": "mm", "value": True}
        report = run(FIT, self.data)
        self.assertEqual([r["status"] for r in report["results"]], ["不符", "未知", "未知"])
        self.assertEqual(report["cost_order"], [])

    def test_cost_basis_and_missing_field(self):
        self.b["cost"]["basis"] = "未税"
        del self.c["cost"]["other"]
        self.assertEqual(run(FIT, self.data)["cost_order"], [])

    def test_negative_extra_or_missing_rate(self):
        self.b["cost"]["downtime_hours"] = -1
        self.c["cost"]["freight"] = 50
        self.assertEqual(run(FIT, self.data)["cost_order"], [])
        self.a["values"] = self.b["values"]
        del self.data["downtime_rate"]
        self.assertEqual(run(FIT, self.data)["cost_order"], [])

    def test_modification_other_and_decimal_rounding(self):
        self.b["cost"].update(modification=35, other=0.005)
        self.assertEqual(run(FIT, self.data)["results"][1]["comparable_total"], "1615.01")

    def test_reversed_empty_and_duplicate(self):
        self.data["requirements"]["输出轴名义直径"]["min"] = 23
        run(FIT, self.data, invalid=True)
        self.data["requirements"] = {}
        run(FIT, self.data, invalid=True)
        run(FIT, '{"basis":"元","basis":"美元"}', invalid=True)


class ManualTests(unittest.TestCase):
    def test_near_models(self):
        pages = ["XLX-22", "LX-220", "LX-22A", "LX-22.1", "A.LX-22", "LX-22-1",
                 "LX-22/5", "LX-22_1", "LX-22＋", "LX-22Ｂ", "LX-22‑X", "lx-22", "型号LX-22。"]
        report = run(FIND, {"pages": pages}, "--model", "LX-22")
        self.assertEqual([r["page"] for r in report["results"]], [len(pages)])

    def test_example_neighbors(self):
        data = (ROOT / "examples/manual.json").read_text(encoding="utf-8")
        report = run(FIND, data, "--model", "LX-22", "--keyword", "输出轴")
        rows = report["results"]
        self.assertEqual([(r["page"], r["model_hit"]) for r in rows], [(1, False), (2, True), (3, False)])
        self.assertEqual(rows[2]["model_pages"], [2])
        self.assertIn("22 mm", rows[2]["snippets"][0])

    def test_include_unmatched_image_pages(self):
        text = "LX-22M1\fLX-22\f\fLX-22S\f"
        args = ("--model", "LX-22", "--keyword", "轴")
        report = run(FIND, text, *args, "--include-neighbors", suffix=".txt")
        self.assertEqual(report["no_text_pages"], [3])
        self.assertEqual(report["page_count"], 4)
        self.assertEqual([r["page"] for r in report["results"]], [1, 2, 3])
        for i in (0, 2):
            row = report["results"][i]
            self.assertFalse(row["model_hit"])
            self.assertEqual(row["snippets"], [])
        self.assertEqual(len(run(FIND, text, *args, suffix=".txt")["results"]), 1)

    def test_no_text(self):
        result = run(FIND, "\f\f", "--model", "LX-22", suffix=".txt")
        self.assertEqual(result["no_text_pages"], [1, 2])
        self.assertEqual(result["results"], [])

    def test_literal_model_and_keyword(self):
        data = {"pages": ["AA99", "A.99", "shaft (mm)"]}
        args = ("--model", "A.99", "--keyword", "(MM)", "--keyword", "other")
        rows = run(FIND, data, *args)["results"]
        self.assertEqual([r["page"] for r in rows], [2, 3])
        self.assertEqual(rows[1]["keywords"], ["(MM)"])
        self.assertEqual(rows[1]["snippets"], ["shaft (mm)"])
        self.assertEqual(len(run(FIND, data, *args, "--neighbors", "0")["results"]), 1)

    def test_invalid_input(self):
        run(FIND, {"pages": []}, "--model", "LX", invalid=True)
        run(FIND, {"pages": ["LX"]}, "--model", " ", invalid=True)
        run(FIND, {"pages": ["LX"]}, "--model", "LX", "--neighbors", "-1", invalid=True)


if __name__ == "__main__":
    unittest.main()
