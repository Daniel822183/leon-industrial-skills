# Leon Industrial Skills · 工业配件工具箱

**第一次用？先看 [豆包、DeepSeek、腾讯 WorkBuddy 操作步骤与试题](QUICKSTART.md)。** WorkBuddy 桌面端可按官方流程上传单项 ZIP。普通聊天复制文字版并附问题即可试用。

把采购和工程师经常追问的两件事交给 AI 先核一遍。

| 你想解决的问题 | 技能 | 看结果时先看什么 |
| --- | --- | --- |
| 这件能直接换吗？哪款更划算？ | [S01 工业配件替代专家](skills/part-fit-check/SKILL.md) | 哪一项不符合、改动代价、什么情况下选择会反转 |
| 手册在哪？我只想知道轴有多粗。 | [S02 产品说明书搜索助手](skills/manual-finder/SKILL.md) | 数值、适用型号、原图行列、PDF 页与印刷页 |

[下载两个独立安装包](https://github.com/Daniel822183/leon-industrial-skills/releases/latest) · [S01 复制版](portable/S01.txt) · [S02 复制版](portable/S02.txt) · [本地工具与测试](TOOLS.md)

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
```

也可以从 Releases 下载相应 ZIP，解压后保留整个技能文件夹。按客户端文档安装，确保文件夹下直接有 SKILL.md。

- [Codex](https://developers.openai.com/codex/skills/) 用户目录为 `~/.agents/skills/`，使用 `$part-fit-check` 或 `$manual-finder`。
- [Claude Code](https://code.claude.com/docs/en/skills) 用户目录为 `~/.claude/skills/`，使用 `/part-fit-check` 或 `/manual-finder`。
- 其他聊天工具可复制上方 TXT 全文，再粘贴问题或附文件。复制版不执行脚本，联网查手册、读取图纸和下载文件取决于应用实际能力。不能联网时直接提供文档。
- 两项可独立工作。一起用时先让 S02 出带依据的参数表，再把表和现场限制交给 S01。没有专属模型或 API 密钥要求。工具本身不联网，不代表 AI 客户端也离线。处理内部资料前请核对授权与应用的数据设置。

省下的是反复查找、对表和重算的步骤。这里没有跨模型速度排名，也没有准确率保证。输出用于技术初筛，采购、改造和现场使用前须由专业人员复核。
