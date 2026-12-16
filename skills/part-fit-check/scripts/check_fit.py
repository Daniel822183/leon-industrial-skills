#!/usr/bin/env python3
"""Screen scalar specifications against inclusive limits and compare one-off costs."""
import argparse
from decimal import Decimal, ROUND_HALF_UP, localcontext
import json
from pathlib import Path

PASS = "初筛符合"
COST_FIELDS = {"basis", "purchase", "modification", "downtime_hours", "other"}


def unique_object(items):
    obj = {}
    for key, value in items:
        if key in obj:
            raise ValueError(f"重复的 JSON 字段 {key}")
        obj[key] = value
    return obj


def label(value):
    return isinstance(value, str) and bool(value.strip())


def numeric(value):
    return (isinstance(value, Decimal) and value.is_finite()
            and len(value.as_tuple().digits) <= 18 and -12 <= value.as_tuple().exponent <= 12)


def limits(requirements):
    if not isinstance(requirements, dict) or not requirements:
        raise ValueError("至少需要一个硬约束。")
    for name, spec in requirements.items():
        if (not label(name) or not isinstance(spec, dict)
                or set(spec) != {"min", "max", "unit"}
                or not label(spec["unit"]) or not numeric(spec["min"])
                or not numeric(spec["max"]) or spec["min"] > spec["max"]):
            raise ValueError(f"请检查硬约束 {name} 的上下限和单位。")
    return requirements


def check(name, spec, actual):
    lo, hi, unit = spec["min"], spec["max"], spec["unit"]
    target = str(lo) if lo == hi else f"[{lo}, {hi}]"
    title = f"{name} 要求 {target} {unit}"
    if not isinstance(actual, dict) or set(actual) != {"value", "unit"} or not numeric(actual["value"]):
        return "未知", f"{title}，缺少有效数值或单位"
    if actual["unit"] != unit:
        return "未知", f"{title}，单位不一致"
    value = actual["value"]
    status = PASS if lo <= value <= hi else "不符"
    return status, f"{title}，候选 {value} {unit}"


def cost_total(cost, basis, rate, status):
    if status != PASS:
        reason = "硬约束未通过初筛"
        if isinstance(cost, dict) and label(basis) and cost.get("basis") == basis:
            purchase = cost.get("purchase")
            if numeric(purchase) and purchase >= 0:
                reason += f"（购置价 {purchase}）"
        return None, reason
    if not isinstance(cost, dict) or set(cost) != COST_FIELDS:
        return None, "费用字段缺失或多出"
    if not label(basis) or cost["basis"] != basis:
        return None, "费用口径未知或不一致"
    purchase, mod, hours, other = (cost[k] for k in ("purchase", "modification", "downtime_hours", "other"))
    if any(not numeric(v) or v < 0 for v in (rate, purchase, mod, hours, other)):
        return None, "费用、停机时间或费率缺失或无效"
    with localcontext() as context:
        context.prec = 90
        total = purchase + mod + hours * rate + other
        amount = total.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return amount, f"{purchase} + {mod} + {hours} × {rate} + {other} = {amount}"


def crossover(pair):
    """Compare two qualifying quotes before cent rounding at one nonnegative rate."""
    (a, ca), (b, cb) = pair
    with localcontext() as context:
        context.prec = 90
        dh = ca["downtime_hours"] - cb["downtime_hours"]
        fixed = ("purchase", "modification", "other")
        delta = sum(cb[k] - ca[k] for k in fixed)
        if dh == 0:
            return {"note": "停机时长相同，费率不改变相对费用。"}
        rate = delta / dh
        if rate < 0:
            return {"note": "非负停机费率范围内无交叉点。"}
        return {"rate_approx": str(abs(rate).quantize(Decimal("0.000001"), rounding=ROUND_HALF_UP)),
                "below": (a if dh > 0 else b) if rate else None,
                "above": b if dh > 0 else a}


def screen(data):
    if not isinstance(data, dict):
        raise ValueError("输入须为 JSON 对象。")
    requirements = limits(data.get("requirements"))
    candidates = data.get("candidates")
    if not isinstance(candidates, list) or not candidates:
        raise ValueError("至少需要一个候选。")
    rows, ranked, names, quotes = [], [], set(), []
    for item in candidates:
        name = item.get("name") if isinstance(item, dict) else None
        if not label(name) or name.strip() in names:
            raise ValueError("候选名称不能为空或重复。")
        names.add(name.strip())
        values = item.get("values")
        if not isinstance(values, dict):
            values = {}
        checks = [check(key, spec, values.get(key)) for key, spec in requirements.items()]
        states = {state for state, detail in checks}
        status = "不符" if "不符" in states else ("未知" if "未知" in states else PASS)
        total, reason = cost_total(item.get("cost"), data.get("basis"), data.get("downtime_rate"), status)
        if total is not None:
            ranked.append((total, name))
            quotes.append((name, item["cost"]))
        rows.append({
            "name": name, "status": status,
            "checks": [f"{detail}（{state}）" for state, detail in checks],
            "cost_detail": reason, "comparable_total": str(total) if total is not None else None,
        })
    ranked.sort(key=lambda pair: pair[0])
    return {
        "title": data.get("title", ""), "basis": data.get("basis", ""),
        "results": rows,
        "crossover": crossover(quotes) if len(quotes) == 2 else None,
        "cost_order": [{"name": name, "total": str(amount)} for amount, name in ranked],
        "notice": "仅按已列硬约束初筛、按列明费用排序。采购与安装仍需人工复核和批准。",
    }


def show(report):
    if report["title"]:
        print(report["title"])
    print(report["basis"] or "费用口径未知")
    print("一次费用 = 购置 + 改造 + 停机小时 × 每小时损失 + 其他")
    for row in report["results"]:
        print(f"{row['name']}  {row['status']}  {'、'.join(row['checks'])}")
        prefix = "不参与比价，" if row["comparable_total"] is None else ""
        print("  " + prefix + row["cost_detail"])
    order = [f"{item['name']} {item['total']}" for item in report["cost_order"]]
    print("可比费用从低到高  " + ("，".join(order) or "无"))
    change = report["crossover"]
    if change and "note" in change:
        print(change["note"])
    elif change:
        print("停机费率临界值约", change["rate_approx"], "每小时（按舍入前费用）")
        if change["below"]:
            print("低于临界值时费用较低", change["below"])
        print("高于临界值时费用较低", change["above"])
    print(report["notice"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()
    try:
        data = json.loads(args.file.read_text(encoding="utf-8-sig"), object_pairs_hook=unique_object,
                          parse_float=Decimal, parse_int=Decimal)
        report = screen(data)
    except (OSError, ValueError, ArithmeticError) as exc:
        parser.error(str(exc))
    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2, default=str))
    else:
        show(report)


if __name__ == "__main__":
    main()
