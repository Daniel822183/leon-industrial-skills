# S09 · 智能采购比价

我需要【数量、规格、地点和最晚到货日】，各家报了【单价、运费、税费、到货时间】，请算哪家按期到货最省。

- 豆包或 DeepSeek 普通聊天可复制[文字版](../portable/S09.txt)全文，加上问题和脱敏资料。文字版可直接按步骤分析，不会自动执行程序。
- WorkBuddy 桌面端可[下载 purchase-compare.zip](https://github.com/Daniel822183/leon-industrial-skills/releases/latest/download/purchase-compare.zip)，在「技能 → 添加技能 → 上传技能」中选择该文件。
- 支持技能的客户端可选用完整的 `purchase-compare` 目录或同名单项包。查看[技能说明](../skills/purchase-compare/SKILL.md)和[本地复算说明](../NEW-TOOLS.md)。

## 试试虚构问题

> 虚构采购 100 个同规格纸盒，均为人民币含税同址到货，除所列运费外无其他费用。A 单价 9.8 元，运费 80 元，5 天到。B 单价 10.2 元包邮，3 天到。C 单价 9.6 元包邮，8 天到。均为从同一天起承诺的到货天数。要求 5 天内到货，若宽限至 8 天呢？

[核对预期结果](../skills/purchase-compare/references/example.md) · [查看示例输入](../examples/purchase.json)
