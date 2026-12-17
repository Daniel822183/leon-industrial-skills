#!/usr/bin/env python3
"""自动报价助手 · 离线复算虚构示例或同结构数据。"""
import argparse
from decimal import Decimal, getcontext, ROUND_CEILING, ROUND_HALF_UP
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


def calculate(data, internal):
    fields(data, "basis quantity unit_cost fixed_cost target_margin_pct markup_pct")
    if data.get("basis") != "CNY-ex-tax":
        raise ValueError("仅接受明确的人民币未税口径 CNY-ex-tax")
    qty = amount(data, "quantity", positive=True, integer=True)
    unit = amount(data, "unit_cost", positive=True)
    fixed = amount(data, "fixed_cost")
    target = amount(data, "target_margin_pct")
    markup = amount(data, "markup_pct")
    if target is not None and target >= 100:
        raise ValueError("目标毛利率须低于 100%")
    missing = [key for key, value in (("quantity", qty), ("unit_cost", unit),
                                      ("fixed_cost", fixed), ("target_margin_pct", target))
               if value is None]
    if missing:
        if internal:
            return {"内部核算": "资料不完整", "待核": missing}
        return {"报价草稿": "尚不能确定金额，请待确认"}
    total_cost = unit * qty + fixed
    cent = Decimal("0.01")
    price = (total_cost * 100 / (qty * (100 - target))).quantize(cent, rounding=ROUND_CEILING)
    revenue = (price * qty).quantize(cent)
    if not internal:
        return {"报价草稿": "人民币，未税，未确认", "数量（件）": int(qty),
                "未税单价（元）": str(price), "未税合计（元）": str(revenue),
                "待确认": ["品名规格", "税费", "运费", "交期", "付款条件", "有效期"]}

    def margin(sales):
        return str(((sales - total_cost) * 100 / sales).quantize(cent, rounding=ROUND_HALF_UP)) + "%"

    result = {"内部核算": "人民币，未税，禁止外发", "数量": int(qty),
              "单位成本": unit, "一次费用": fixed, "总成本": total_cost,
              "目标毛利率": f"{target}%", "建议单价": price, "合计": revenue,
              "毛利额": revenue - total_cost, "实际毛利率": margin(revenue)}
    if markup is not None:
        alternative = (total_cost * (100 + markup) / (qty * 100)).quantize(cent, rounding=ROUND_HALF_UP)
        result.update({"另按加价率": f"{markup}%", "加价单价": alternative,
                       "加价后毛利率": margin(alternative * qty) if alternative else "售价为零，无法计算"})
    return result


def render(result):
    lines = []
    for key, value in result.items():
        if isinstance(value, list):
            value = "、".join(value)
        lines.append(f"{key}  {value}")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("input", type=Path, help="UTF-8 JSON 输入文件")
    parser.add_argument("--json", action="store_true", help="输出结构化 JSON")
    parser.add_argument("--internal", action="store_true", help="仅内部核算，不得外发")
    args = parser.parse_args()
    try:
        data = json.loads(args.input.read_text(encoding="utf-8-sig"), object_pairs_hook=unique,
                          parse_int=number, parse_float=number, parse_constant=number)
        result = calculate(data, args.internal)
        if args.json:
            print(json.dumps(result, ensure_ascii=False, indent=2, default=str))
        else:
            print(render(result))
    except (ValueError, ArithmeticError, RecursionError, OSError) as exc:
        parser.error(str(exc) if args.internal else "输入无效，请在内部核对字段和数值。")


if __name__ == "__main__":
    main()
