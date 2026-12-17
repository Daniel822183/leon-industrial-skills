#!/usr/bin/env python3
"""机械图纸审核助手 · 离线复算虚构示例或同结构数据。"""
import argparse
from decimal import Decimal, getcontext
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

def interval(obj):
    if obj is None:
        return None
    fields(obj, "size tol")
    size, tol = amount(obj, "size", positive=True), amount(obj, "tol")
    if size is None or tol is None:
        return None
    if tol > size:
        raise ValueError("公差不能大于长度")
    return size - tol, size + tol


def check(chain, unit):
    aligned = chain.get("aligned")
    if aligned is not None and not isinstance(aligned, bool):
        raise ValueError("aligned 应为布尔值")
    segments = chain.get("segments", [])
    if not isinstance(segments, list):
        raise ValueError("segments 应为数组")
    parts = [interval(x) for x in segments]
    total = interval(chain.get("total"))
    result = {"name": chain["name"], "status": "待核单位、同向连续分段、基准或尺寸与公差"}
    if not (aligned and unit and total and parts and all(parts)):
        return result
    low, high = (sum(pair[i] for pair in parts) for i in (0, 1))
    gap = max(low - total[1], total[0] - high, Decimal(0))
    if gap:
        status = "冲突"
    elif low >= total[0] and high <= total[1]:
        status = "分段范围落在总长范围内"
    else:
        status = "有交集但不能保证满足"
    result.update(status=status, total=total, segment_sum=(low, high), gap=gap)
    return result


def calculate(data):
    fields(data, "unit chains holes")
    unit = label(data, "unit")
    chains = [check(c, unit) for c in rows(data, "chains", "name aligned total segments")]
    holes = []
    for h in rows(data, "holes", "name count diameter"):
        count = amount(h, "count", positive=True, integer=True)
        diameter = amount(h, "diameter", positive=True)
        holes.append({"name": h["name"], "count": count, "diameter": diameter,
                      "missing": [k for k, v in (("数量", count), ("孔径", diameter),
                                                  ("单位", unit)) if v is None]})
    if not chains and not holes:
        raise ValueError("请提供至少一条尺寸链或一组孔")
    return {"unit": unit, "chains": chains, "holes": holes}


def render(result):
    lines = [f"标注复算，单位 {result['unit'] or '待核'}。未核原图。"]
    for c in result["chains"]:
        lines.append(f"{c['name']}  {c['status']}")
        if "gap" in c:
            a, b = c["total"]
            x, y = c["segment_sum"]
            lines.append(f"总长 [{a}, {b}]，分段和 [{x}, {y}]，区间最小间隔 {c['gap']}")
    for h in result["holes"]:
        note = "待核 " + "、".join(h["missing"]) if h["missing"] else "已录入"
        lines.append(f"{h['name']}  {h['count'] or '?'} 个孔，直径 {h['diameter'] or '?'}，{note}")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="UTF-8 JSON 输入文件")
    parser.add_argument("--json", action="store_true", help="输出结构化 JSON")
    args = parser.parse_args()
    try:
        data = json.loads(args.input.read_text(encoding="utf-8-sig"), object_pairs_hook=unique,
                          parse_int=number, parse_float=number, parse_constant=number)
        result = calculate(data)
        if args.json:
            print(json.dumps(result, ensure_ascii=False, indent=2, default=str))
        else:
            print(render(result))
    except (ValueError, ArithmeticError, RecursionError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
