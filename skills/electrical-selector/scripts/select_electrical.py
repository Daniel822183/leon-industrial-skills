#!/usr/bin/env python3
"""电气元器件选型助手 · 离线复算虚构示例或同结构数据。"""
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

def calculate(data):
    fields(data, "source dc_v common_v active load_ma limit_ms candidates")
    supply = amount(data, "dc_v", positive=True)
    common = amount(data, "common_v")
    active = label(data, "active")
    if active not in (None, "positive", "low"):
        raise ValueError("active 应为 positive 或 low")
    load = amount(data, "load_ma", positive=True)
    limit = amount(data, "limit_ms", positive=True)
    required = None
    if common == 0 and active == "positive":
        required = "PNP"
    elif supply and common == supply and active == "low":
        required = "NPN"
    source = label(data, "source")
    results = []
    columns = "name source dc_min_v dc_max_v wires output max_ma response_ms levels_verified"
    for c in rows(data, "candidates", columns):
        fail, unknown, passed = [], [], []

        def compare(title, known, match):
            target = unknown if not known else passed if match else fail
            target.append(title)

        lo, hi = amount(c, "dc_min_v"), amount(c, "dc_max_v")
        if lo is not None and hi is not None and lo > hi:
            raise ValueError("候选直流电压上下限颠倒")
        # A known limit can rule a voltage out, but a partial range cannot establish fit.
        outside = supply is not None and (
            (lo is not None and supply < lo) or (hi is not None and supply > hi)
        )
        complete = None not in (lo, hi, supply)
        compare("直流电压", outside or complete, not outside)
        wires = amount(c, "wires", positive=True, integer=True)
        compare("三线制", wires is not None, wires == 3)
        output = label(c, "output")
        compare("输出方向", required and output in ("PNP", "NPN"), output == required)
        capacity = amount(c, "max_ma", positive=True)
        pair = None not in (capacity, load)
        compare("输出电流", pair, pair and capacity >= load)
        delay = amount(c, "response_ms", positive=True)
        pair = None not in (delay, limit)
        compare("响应时间", pair, pair and delay <= limit)
        levels = c.get("levels_verified")
        if levels is not None and not isinstance(levels, bool):
            raise ValueError("levels_verified 应为布尔值")
        compare("通断阈值", levels is not None, levels)
        evidence = label(c, "source")
        if not (source and evidence):
            unknown.append("资料位置")
        status = "冲突" if fail else "初筛待核" if unknown else "已列条件初筛相符"
        results.append({"name": c["name"], "source": evidence, "output": output,
                        "status": status, "pass": passed, "fail": fail, "unknown": unknown})
    if not results:
        raise ValueError("至少提供一个候选")
    return {"source": source, "required_output": required, "results": results}


def render(result):
    lines = [f"三线直流开关量初筛，所需输出方向 {result['required_output'] or '待核'}",
             f"需求依据 {result['source'] or '待核'}"]
    for r in result["results"]:
        lines.append(f"{r['name']}（{r['output'] or '?'}）{r['status']}，依据 {r['source'] or '待核'}")
        for k, title in (("fail", "冲突"), ("pass", "符合"), ("unknown", "待核")):
            if r[k]:
                lines.append(f"  {title}  " + "、".join(r[k]))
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
