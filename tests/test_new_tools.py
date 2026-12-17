"""Run each portable command in its own directory using fictional data only."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

ROOT = Path(__file__).resolve().parents[1]
TOOLS = {
    "drawing": ("drawing-review", "review_drawing"),
    "electrical": ("electrical-selector", "select_electrical"),
    "purchase": ("purchase-compare", "compare_purchase"),
    "quote": ("quote-builder", "build_quote"),
}


def example(name):
    return json.loads((ROOT / f"examples/{name}.json").read_text(encoding="utf-8"))


def call(key, data, *args, bad=False, plain=False):
    package, script = TOOLS[key]
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        local = folder / f"{script}.py"
        local.write_bytes((ROOT / "skills" / package / "scripts" / local.name).read_bytes())
        raw = data if isinstance(data, str) else json.dumps(data)
        (folder / "数据.json").write_text(raw, encoding="utf-8")
        cmd = [sys.executable, "-I", "-B", "-X", "utf8", local.name, "数据.json", *args]
        if not plain:
            cmd.append("--json")
        output = subprocess.run(cmd, cwd=folder, capture_output=True, encoding="utf-8", timeout=10)
    if output.returncode != (2 if bad else 0) or "Traceback" in output.stderr:
        raise AssertionError(output)
    if bad:
        if output.stdout:
            raise AssertionError(output)
        return output.stderr
    return output.stdout if plain else json.loads(output.stdout)


class NewTools(unittest.TestCase):
    def test_supply_with_partial_bounds(self):
        for lo, hi, supply, expected in [(None, 12, 24, "fail"), (30, None, 24, "fail"),
                                          (None, 24, 24, "unknown"), (20, None, 24, "unknown"),
                                          (20, 24, 24, "pass"), (20, 24, None, "unknown")]:
            with self.subTest(lo=lo, hi=hi, supply=supply):
                candidate = {"name": "Z", "dc_min_v": lo, "dc_max_v": hi}
                result = call("electrical", {"dc_v": supply, "candidates": [candidate]})["results"][0]
                self.assertIn("直流电压", result[expected])
                if expected == "fail":
                    self.assertEqual(result["status"], "冲突")

    def test_standalone_examples(self):
        for name, (pkg, _) in TOOLS.items():
            with self.subTest(tool=name):
                self.assertEqual((ROOT / f"examples/{name}.json").read_bytes(),
                                 (ROOT / "skills" / pkg / f"references/{name}.json").read_bytes())
                self.assertTrue(call(name, example(name), plain=True).strip())

    def test_invalid_numbers_and_duplicate_keys(self):
        for name in TOOLS:
            call(name, '{"x":0,"x":1}', bad=True)
            call(name, '{"x":NaN}', bad=True)
            call(name, '{"x":1e700}', bad=True)

    def test_conflict_and_holes(self):
        result = call("drawing", example("drawing"))
        c = result["chains"][0]
        self.assertEqual(c["total"], ["99.8", "100.2"])
        self.assertEqual(c["segment_sum"], ["100.7", "101.3"])
        self.assertEqual((c["status"], c["gap"]), ("冲突", "0.5"))
        self.assertEqual(result["holes"][0]["missing"], ["孔径"])

    def test_ranges(self):
        d = example("drawing")
        c = d["chains"][0]
        c["segments"][-1]["size"] = 30.5
        self.assertEqual(call("drawing", d)["chains"][0]["status"], "有交集但不能保证满足")
        c["total"]["tol"] = 0.8
        self.assertEqual(call("drawing", d)["chains"][0]["status"], "分段范围落在总长范围内")
        c["segments"][-1]["size"] = 27
        self.assertEqual(call("drawing", d)["chains"][0]["gap"], "1.9")

    def test_missing_datum_tolerance_and_bad_values(self):
        d = example("drawing")
        c = d["chains"][0]
        c["aligned"] = False
        self.assertNotIn("gap", call("drawing", d)["chains"][0])
        c["aligned"] = True
        del c["total"]["tol"]
        self.assertNotIn("gap", call("drawing", d)["chains"][0])
        c["total"]["tol"] = -1
        call("drawing", d, bad=True)
        c["total"]["tol"] = 0
        d["holes"][0]["count"] = 1.5
        call("drawing", d, bad=True)

    def test_signal(self):
        d = example("electrical")
        a, b = call("electrical", d)["results"]
        self.assertEqual(a["fail"], ["输出方向"])
        self.assertEqual(b["unknown"], ["输出电流", "响应时间", "通断阈值"])
        self.assertEqual(b["status"], "初筛待核")
        del d["common_v"]
        self.assertIsNone(call("electrical", d)["required_output"])
        d.update(common_v=24, active="low")
        self.assertEqual(call("electrical", d)["required_output"], "NPN")

    def test_electrical_boundaries(self):
        d = example("electrical")
        d.update(load_ma=20, limit_ms=2)
        b = d["candidates"][1]
        b.update(max_ma=20, response_ms=2, levels_verified=True)
        row = call("electrical", d)["results"][1]
        self.assertEqual(row["unknown"] + row["fail"], [])
        b.update(max_ma=19, response_ms=3, levels_verified=False, dc_max_v=48, dc_min_v=25)
        row = call("electrical", d)["results"][1]
        self.assertEqual(row["fail"], ["直流电压", "输出电流", "响应时间", "通断阈值"])
        b.update(dc_max_v=20)
        call("electrical", d, bad=True)

    def test_purchase(self):
        d = example("purchase")
        report = call("purchase", d)
        self.assertEqual([x["quoted_total"] for x in report["results"]], ["1060.00", "1020.00", "960.00"])
        self.assertEqual(report["results"][2]["issues"], ["超期"])
        self.assertEqual([r["name"] for r in report["order"]], ["B", "A"])
        self.assertEqual(report["order"][1]["above_best"], "40.00")
        relaxed = call("purchase", d, "--days", "8")["order"]
        self.assertEqual([r["name"] for r in relaxed], ["C", "B", "A"])
        self.assertEqual(relaxed[1]["above_best"], "60.00")

    def test_no_false_winner(self):
        d = example("purchase")
        a, b, c = d["offers"]
        b["basis"] = "未税"
        del a["freight"]
        c["quantity"] = 99
        self.assertFalse(call("purchase", d, "--days", "8")["order"])
        a["freight"] = 0
        del a["arrival_days"]
        self.assertFalse(call("purchase", d)["order"])
        a["dispatch_days"] = 3
        call("purchase", d, bad=True)

    def test_ties_and_rounding(self):
        d = example("purchase")
        a, b, _ = d["offers"]
        a.update(freight=40.005)
        b.update(other=0.01)
        order = call("purchase", d)["order"]
        self.assertEqual([(r["total"], r["above_best"]) for r in order], [("1020.01", "0.00")] * 2)
        b.update(name="A")
        call("purchase", d, bad=True)

    def test_quote_internal(self):
        r = call("quote", example("quote"), "--internal")
        self.assertEqual((r["建议单价"], r["合计"], r["实际毛利率"]), ("100.00", "10000.00", "20.00%"))
        self.assertEqual((r["加价单价"], r["加价后毛利率"]), ("96.00", "16.67%"))

    def test_quote_public(self):
        d = example("quote")
        r = call("quote", d)
        self.assertEqual(set(r), {"报价草稿", "数量（件）", "未税单价（元）", "未税合计（元）", "待确认"})
        self.assertEqual(r["未税合计（元）"], "10000.00")
        self.assertIn("税费", r["待确认"])
        self.assertIn("交期", r["待确认"])
        self.assertNotRegex(call("quote", d, plain=True), "毛利|利润|底线|成本|80|20%|96")
        call("quote", d, "--i", bad=True)
        d["note"] = "底线隐藏文字"
        self.assertNotIn(d["note"], call("quote", d, bad=True))

    def test_quote_allocation_ceiling(self):
        d = example("quote")
        d.update(quantity=3.0, unit_cost=1, fixed_cost=1)
        r = call("quote", d)
        self.assertEqual((r["未税单价（元）"], r["未税合计（元）"]), ("1.67", "5.01"))
        d["fixed_cost"] = None
        self.assertNotIn("未税单价（元）", call("quote", d))
        self.assertEqual(call("quote", d, "--internal")["待核"], ["fixed_cost"])

    def test_invalid_quote(self):
        for k, v in (("quantity", True), ("quantity", 0), ("unit_cost", -2),
                     ("target_margin_pct", 100), ("basis", "USD")):
            call("quote", dict(example("quote"), **{k: v}), bad=True)


if __name__ == "__main__":
    unittest.main()
