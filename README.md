# Leon Industrial Skills · 工程与采购工具箱

**第一次用？先看 [豆包、DeepSeek、腾讯 WorkBuddy 操作步骤与试题](QUICKSTART.md)。** WorkBuddy 桌面端可按官方流程上传单项 ZIP。普通聊天复制文字版并附问题即可试用。

六个可以单独用的 AI 工作方法。工程师可以核对参数和图纸，采购可以比到手价，接单的人可以算报价。每项都有可粘贴的文字版和能独立导入的技能目录。

| 你想解决的问题 | 技能 | 看结果时先看什么 |
| --- | --- | --- |
| 这件能直接换吗？哪款更划算？ | [S01 工业配件替代专家](S01/README.md) | 哪一项不符合、改动代价、什么情况下选择会反转 |
| 手册在哪？我只想知道轴有多粗。 | [S02 产品说明书搜索助手](S02/README.md) | 数值、适用型号、原图行列、PDF 页与印刷页 |
| 图纸交给工厂前，要问清哪几处？ | [S03 机械图纸审核助手](S03/README.md) | 公差区间、标注位置、漏项和待确认问题 |
| 两个传感器都是 24 V，能直接互换吗？ | [S04 电气元器件选型助手](S04/README.md) | 供电、输入条件、信号方向和缺少的规格页 |
| 买 100 个纸盒，5 天内要到，哪家省钱？ | [S09 智能采购比价](S09/README.md) | 统一规格、含税运费、承诺到货日和期限改变后的差价 |
| 成本 80 元，想留 20% 毛利，报价 96 元够吗？ | [S10 自动报价助手](S10/README.md) | 毛利率、加价率、内外两份报价和未定条款 |

[按编号选文字版和安装包](QUICKSTART.md) · [S01 / S02 本地复核](TOOLS.md) · [S03 / S04 / S09 / S10 本地复核](NEW-TOOLS.md)

**只想试试？** 打开 [S09 文字版](portable/S09.txt)，复制全文到普通 AI 聊天框，接在末尾问下面这道题。

> 同款纸盒 100 个，人民币含税、同一地址。A 每个 9.8 元，运费 80 元，第 5 天到。B 每个 10.2 元包邮，第 3 天到。C 每个 9.6 元包邮，第 8 天到。没有其他费用。要求第 5 天前或当天到货，算总价。放宽到第 8 天会选谁？

5 天内 B 合计 1,020 元，比 A 省 40 元。能等到第 8 天，C 合计 960 元，又省 60 元。把 A 的运费删掉再试，AI 应标明运费待核。此时 A 运费恰好 40 元时与 B 打平。

**把结果接着用。** 先用 S02 把型号和页码找准，再用 S01 核能否替代。手里是加工图就用 S03，选电气件用 S04。确认规格后用 S09 比购入费用，费用核定后用 S10 做报价草稿。最后在独立文件检查客户能看到的字段。请先去掉客户信息、未授权的图纸和真实底价。

## S01 · 便宜 220 元，换一次却多花 230 元

复制这个问题试一遍。以下为虚构示例，价格均为单台人民币含税价。只演示一个硬约束，不代表选型完成。

> 现场要求输出轴名义直径必须是 22 mm，不允许改。A 报 760 元，轴径 32 mm。B 和 C 都是 22 mm，分别报 980、1200 元，预计停机 2 小时、半小时。每小时停机损失 300 元，其他费用为零。哪款值得继续核？什么时候结论会反过来？

A 在轴径上就出局。假定其他条件都满足，B 一次花费 980 + 2 × 300 = **1580 元**，C 花费 1200 + 0.5 × 300 = **1350 元**。C 的购置费贵 220 元，少停机 1.5 小时，净省 **230 元**。

两者在 220 ÷ 1.5 ≈ **146.67 元/小时** 时打平。停机每小时只损失 100 元时，B 合计 1180 元，C 合计 1250 元，B 更省。实际还需核对输入电机、法兰、止口、孔位、配合公差、速比和负载等条件。

没有候选也能问。给原件完整型号、现场不能改的地方和工况，要求查厂家替代公告、按关键条件反查其他系列并列出有证据的候选。查不到时，输出可发给厂家的核实问题。不会捏造料号、交期或报价。

## S02 · 搜到第 7 页，答案却在第 6 页

> 查 APEX AB090-010-S1-P1 的输出轴、法兰和安装孔。总长能定吗？直接给尺寸、原厂 PDF 和对应页。

在 [APEX 原厂 AB / ABR 样本](https://www.apexdyna.com/uploadimages/catalog/16/Gearbox-AB-ABR-Series-tw-20260729-TV1.pdf#page=6) 中，PDF 第 3 页（印刷第 2 页）可核对 010 对应速比 10、S1 光轴。PDF 第 6 页（印刷第 5 页）为单级尺寸图，按 AB090 列读取，单位 mm。

| 查什么 | 结果 | 原图依据 |
| --- | --- | --- |
| 光轴直径 | **Ø22 j6** | S1 视图、D3 行。右侧 AB115 列为 32 |
| 输出法兰边长 | 90 | □L1 |
| 定位止口 | Ø80 g6 | D4 |
| 安装孔 | 4 × Ø6.6，分布圆 Ø100 | 正视图与 D2、D1。分布圆直径不能当成相邻孔距 |
| 总长 | 对应表列示例 143.5，实际值待核 | C9 带脚注 1。C1 至 C10 取决于配套电机，需完整电机型号或配置图 |

实测此 14 页 PDF 时，pdftotext 提取的文字中，完整 AB090 只命中第 7 页的双级脚注。使用下方邻页选项后，查看第 6 页原图才核实单级尺寸。换版本、阅读器或解析器，命中结果可能不同。完整订货号在图中可见，文字搜索可能完全无匹配。此时先分段查系列，再回到订货码图核对后缀。本仓库只链接厂商手册。

```sh
python3 skills/manual-finder/scripts/find_pages.py AB.pdf --model AB090 --keyword D3 --include-neighbors
python3 skills/manual-finder/scripts/render_pages.py AB.pdf 6 7 --out page-review
```

第二行需 Poppler 的 pdftoppm，输出到尚未存在的目录。脚本不做 OCR，图纸要由能看图的 AI 或人核对。查看 [脚本输入说明](TOOLS.md) 和 [虚构示例](examples/)。

## 怎么装

使用 [Agent Skills](https://agentskills.io/specification) 目录格式。按需选择其中一项，安装工具需 Node.js 和网络。安装前可先读上方对应的技能全文和脚本。

```sh
npx skills add Daniel822183/leon-industrial-skills --skill part-fit-check -g
npx skills add Daniel822183/leon-industrial-skills --skill manual-finder -g
npx skills add Daniel822183/leon-industrial-skills --skill drawing-review -g
npx skills add Daniel822183/leon-industrial-skills --skill electrical-selector -g
npx skills add Daniel822183/leon-industrial-skills --skill purchase-compare -g
npx skills add Daniel822183/leon-industrial-skills --skill quote-builder -g
```

也可以从 Releases 下载相应 ZIP，解压后保留整个技能文件夹。按客户端文档安装，确保文件夹下直接有 SKILL.md。

- [Codex](https://developers.openai.com/codex/skills/) 用户目录为 `~/.agents/skills/`，例如使用 `$part-fit-check` 或 `$quote-builder`。
- [Claude Code](https://code.claude.com/docs/en/skills) 用户目录为 `~/.claude/skills/`，例如使用 `/part-fit-check` 或 `/purchase-compare`。
- 其他聊天工具可复制上方 TXT 全文，再粘贴问题或附文件。复制版不执行脚本，联网查手册、读取图纸和下载文件取决于应用实际能力。不能联网时直接提供文档。
- 六项可独立工作。没有专属模型或 API 密钥要求。工具本身不联网，不代表 AI 客户端也离线。处理内部资料前请核对授权与应用的数据设置。

省下的是反复查找、对表和重算的步骤。这里没有跨模型速度排名，也没有准确率保证。输出用于技术初筛，采购、改造和现场使用前须由专业人员复核。
