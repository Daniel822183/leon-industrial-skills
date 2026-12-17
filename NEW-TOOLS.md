# S03、S04、S09、S10 本地复算

普通聊天可直接用 [S03](portable/S03.txt)、[S04](portable/S04.txt)、[S09](portable/S09.txt)、[S10](portable/S10.txt) 文字版。需要复核同类计算时，在仓库根目录用 Python 3.9 或更高版本运行下列命令。仅用标准库，读本地 UTF-8 JSON，结果输出到终端。单项包内可从技能目录运行，去掉命令中 `skills/技能名/` 前缀，把 `examples/` 改成 `references/`。

数据均为虚构。使用真实资料时复制示例另填，只用有权处理的字段，保留来源定位。脚本不联网、不识图、不验证厂家原件、不自动修改输入。聊天客户端可能在线处理输入，敏感材料请留在获准环境。

## S03 · 两个允许区间能同时满足吗

```sh
python3 skills/drawing-review/scripts/review_drawing.py examples/drawing.json
```

[输入文件](examples/drawing.json) · [题目和预期结果](skills/drawing-review/references/example.md)

- `unit` 为统一单位。每条 `chains` 用 `name` 记录图页和位置。确认同轴同向、连续无重叠、与总长起止点相同、各段可独立取极限后，才写 `aligned: true`。从共同原点标出的坐标不能直接当分段。
- `total` 为总长，`segments` 为分段数组。每个 `size` 是正长度，`tol` 是非负对称公差半宽，例如 30±0.1 填 30 和 0.1。未查到公差留空值 null，不按零计算。单边公差、参考尺寸和复杂尺寸链请按原图另核。
- `holes` 为孔组数组，`name` 写位置，`count` 是正整数孔数，`diameter` 是正孔径。仅提示录入缺项，须再查剖面、孔表和通用说明。可只提供尺寸链或只提供孔组。
- 示例总长区间 [99.8, 100.2] mm，分段和区间 [100.7, 101.3] mm，最小间隔 `gap` 为 0.5 mm，4 个孔缺孔径。若区间仅相接，仍不能保证极限组合满足。计算结果不能指定修改哪一段。

## S04 · 固定输入和三线直流传感器初筛

```sh
python3 skills/electrical-selector/scripts/select_electrical.py examples/electrical.json
```

[输入文件](examples/electrical.json) · [题目和预期结果](skills/electrical-selector/references/example.md)

- 仅适用于常规三线直流开关量、固定输入、无转换直配的初筛。其他元件按[技能说明](skills/electrical-selector/SKILL.md)逐项分析。需求和各候选的 `source` 记录证据位置。电压用 V，电流用 mA，时间用 ms。
- `dc_v` 为供电核算点，`common_v` 为输入组公共端电位，`active` 为有效信号。0 V 与 `positive` 组合筛 PNP，正电源电位与 `low` 组合筛 NPN。其他组合待核。候选 `output` 用 PNP 或 NPN，`wires` 填线数。可切换、推挽或隔离接口需另核。
- `dc_min_v`、`dc_max_v` 为候选适用直流电压范围。示例上下限同为 24，仅表示已知可在该点工作。真实供电有波动时应另外核对整个范围。按相同工况填输入所需电流 `load_ma` 和输出额定能力 `max_ma`、允许响应上限 `limit_ms` 和候选最坏响应时间 `response_ms`。
- 经人工核实残压、漏电与通断阈值相符填 `levels_verified: true`，冲突填 false，未知填 null。参数相等按闭区间初筛，实际余量另核。脚本不读取设备、不检查保护配合、不提供接线或送电依据。
- 示例中 A 输出方向冲突，B 只通过给定电压点、线数和方向，电流、响应时间、通断阈值仍待核。

## S09 · 同数量到货比价

```sh
python3 skills/purchase-compare/scripts/compare_purchase.py examples/purchase.json
python3 skills/purchase-compare/scripts/compare_purchase.py examples/purchase.json --days 8
```

[输入文件](examples/purchase.json) · [题目和预期结果](skills/purchase-compare/references/example.md)

- 在需求和每个 `offers` 项中分别填 `basis` 与 `quantity`。前者概括规格、币种、税费、目的地与日期口径，后者是正整数数量。脚本要求文字和数量各自一致，未验证内容真实性。先人工筛掉其他硬条件不符者。阶梯价、分批、整包超买和折扣另核。
- 每家用唯一的 `name`。按原报价算 `quoted_total` = 数量 × 单价 `price` + 整单运费 `freight` + 整单其他费用 `other`，合计四舍五入到小数点后两位。明确包邮填 0，运费未报填 null。仅适合以百分之一货币单位结算的报价。
- `deadline_days` 为到货期限，`arrival_days` 为从相同起点承诺的到货天数，两者均为非负整数。只有发货日期时到货天数留 null。命令行 `--days` 仅替换本次期限。缺期限、缺到货承诺、超期、数量或口径不一致、费用不全均不进 `order`。原口径小计仍可单独查看。
- `above_best` 为比同组最低金额多出的费用，同价并列。示例要求 5 天内到货，B 为 1,020 元，比 A 省 40 元。期限改成 8 天后，C 为 960 元，比 B 省 60 元。

## S10 · 独立输出两版

```sh
python3 skills/quote-builder/scripts/build_quote.py examples/quote.json
```

默认只显示客户金额草稿，数量 100 件，未税单价 100.00 元，未税合计 10,000.00 元。品名规格、税费、运费、交期、付款条件及有效期待确认。正式使用前须核对客户可见字段和授权。不要分享输入文件、内部终端历史或两版合并截图。

单独在内部环境运行下一行看核算过程。

```sh
python3 skills/quote-builder/scripts/build_quote.py examples/quote.json --internal
```

[内部示例输入](examples/quote.json) · [内部试题与两版预期结果](skills/quote-builder/references/example.md)

- 单项人民币未税口径 `basis` 固定为 `CNY-ex-tax`。正整数件数 `quantity`，正单位成本 `unit_cost`，全部分摊进本单的一次费用 `fixed_cost`。确认无一次费用才填 0。多币种、单列一次收费、多行、含税价和特殊舍入要求需另算。
- 目标毛利率 `target_margin_pct` 取 0 至小于 100 的数，20 代表 20%。总成本 = 单位成本 × 件数 + 一次费用。总成本 ÷ 件数 ÷ (1 − 目标毛利率) 得到目标单价，向上取到分，再乘件数。示例总成本 8,000 元，按目标报价毛利率为 20%。
- 可选非负 `markup_pct` 仅供内部对照。按分摊后成本加价，单价四舍五入到分，再反算毛利率。示例加价 20% 得 96 元，毛利率约 16.67%。默认客户稿不展示对照，不透传备注或其他自由文本。报价口径必填，缺少其他关键计算字段时不生成金额。

## 输入和验证

金钱和尺寸用 JSON 数字，布尔值、数字字符串不当作数字。最多 18 位有效数字，十进制指数为 −12 到 12。未知值用 null 或省略对应可缺字段。不要添加未定义字段。需要结构化结果时在命令末尾加 `--json`，十进制结果用字符串保存。格式错误返回 2，有缺项、冲突或没有可比项仍可返回 0，应查看实际内容。

```sh
python3 -B -m unittest discover -s tests -v
```

[新增测试](tests/test_new_tools.py) 将各命令复制到独立临时目录执行，覆盖示例、极限值、未知项、异常输入、期限与客户草稿字段隔离。其他工具见 [S01 和 S02](TOOLS.md)。
