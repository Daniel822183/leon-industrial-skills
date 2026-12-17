#!/usr/bin/env python3
"""智能采购比价 · 离线复算虚构示例或同结构数据。"""
import argparse
from decimal import Decimal, getcontext, ROUND_HALF_UP
import json
from pathlib import Path

getcontext().prec = 90


def unique(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("JSON 字段重复")
    return result


def number(raw):
    x = Decimal(raw)
    if not x.is_finite() or len(x.as_tuple().digits) > 18 or abs(x.as_tuple().exponent) > 12:
        raise ValueError("请使用有限数字，最多 18 位有效数字，十进制指数限 -12 至 12")
    return x


def fields(obj, allowed):
    if not isinstance(obj, dict) or set(obj) - set(allowed.split()):
        raise ValueError(f"应为对象，仅接受这些字段 {allowed}")
    return obj


def amount(obj, key, *, positive=False, integer=False):
    x = obj.get(key)
    if x is None:
        return None
    if (not isinstance(x, Decimal) or x < 0 or (positive and not x)
            or (integer and x != x.to_integral_value())):
        raise ValueError(f"请检查 {key} 的数值、正负或整数要求")
    return x


def label(obj, key):
    x = obj.get(key)
    if x is not None and (not isinstance(x, str) or not x.strip() or not x.isprintable()):
        raise ValueError(f"{key} 应为单行非空文字")
    return x


def rows(obj, key, allowed):
    values = obj.get(key, [])
    if not isinstance(values, list):
        raise ValueError(f"{key} 应为数组")
    names = set()
    for row in values:
        fields(row, allowed)
        name = label(row, "name")
        if not name or name.strip() in names:
            raise ValueError(f"{key} 中每项须有唯一名称 name")
        names.add(name.strip())
        yield row

def calculate(data, days):
    fields(data, "quantity basis deadline_days offers")
    need = amount(data, "quantity", positive=True, integer=True)
    basis = label(data, "basis")
    deadline = amount(data, "deadline_days", integer=True)
    if days is not None:
        if days < 0:
            raise ValueError("期限不能为负")
        deadline = Decimal(days)
    results, ranked = [], []
    columns = "name basis quantity price freight other arrival_days"
    for r in rows(data, "offers", columns):
        qty = amount(r, "quantity", positive=True, integer=True)
        arrival = amount(r, "arrival_days", integer=True)
        price, shipping, other = [amount(r, k) for k in ("price", "freight", "other")]
        issues = []
        if not basis or label(r, "basis") != basis:
            issues.append("口径未对齐")
        if not need or qty != need:
            issues.append("数量未对齐")
        if None in (arrival, deadline):
            issues.append("承诺到货天数或期限待核")
        elif arrival > deadline:
            issues.append("超期")
        total = None
        if None in (qty, price, shipping, other):
            issues.append("数量或费用缺项")
        else:
            total = (qty * price + shipping + other).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        if not issues:
            ranked.append((total, r["name"]))
        results.append({"name": r["name"], "arrival_days": arrival, "quoted_total": total, "issues": issues})
    if not results:
        raise ValueError("至少提供一项报价")
    ranked.sort(key=lambda item: item[0])
    order = [{"name": name, "total": cost, "above_best": cost - ranked[0][0]} for cost, name in ranked]
    return {"basis": basis, "deadline_days": deadline, "results": results, "order": order}


def render(result):
    days = result["deadline_days"]
    lines = [f"口径 {result['basis'] or '待核'}，到货期限 {days if days is not None else '?'} 天"]
    for r in result["results"]:
        issues = "、".join(r["issues"]) or "可比"
        total = r["quoted_total"]
        days = r["arrival_days"]
        lines.append(f"{r['name']} 原口径合计 {total if total is not None else '?'}，"
                     f"{days if days is not None else '?'} 天，{issues}")
    lines.append("按期且同口径" if result["order"] else "暂无可比项")
    for row in result["order"]:
        lines.append(f"{row['name']}  {row['total']}  比最低多 {row['above_best']}")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="UTF-8 JSON 输入文件")
    parser.add_argument("--json", action="store_true", help="输出结构化 JSON")
    parser.add_argument("--days", type=int, help="另算到货期限，单位为天")
    args = parser.parse_args()
    try:
        data = json.loads(args.input.read_text(encoding="utf-8-sig"), object_pairs_hook=unique,
                          parse_int=number, parse_float=number, parse_constant=number)
        result = calculate(data, args.days)
        if args.json:
            print(json.dumps(result, ensure_ascii=False, indent=2, default=str))
        else:
            print(render(result))
    except (ValueError, ArithmeticError, RecursionError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
