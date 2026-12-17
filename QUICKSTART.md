# 豆包、DeepSeek、WorkBuddy 怎么用

第一次建议先试下方的虚构案例，有结果后再换成自己的产品。无需把客户名称、地址或完整报价单交给 AI。在线工具可能会把附件传到服务端，请先确认资料允许上传。

| 想用哪个 | WorkBuddy 桌面端下载 | 豆包 / DeepSeek 点击后复制全文 |
| --- | --- | --- |
| S01 工业配件替代专家 | [part-fit-check.zip](https://github.com/Daniel822183/leon-industrial-skills/releases/latest/download/part-fit-check.zip) | [打开 S01 文字版](portable/S01.txt) |
| S02 产品说明书搜索助手 | [manual-finder.zip](https://github.com/Daniel822183/leon-industrial-skills/releases/latest/download/manual-finder.zip) | [打开 S02 文字版](portable/S02.txt) |
| S03 机械图纸审核助手 | [drawing-review.zip](https://github.com/Daniel822183/leon-industrial-skills/releases/latest/download/drawing-review.zip) | [打开 S03 文字版](portable/S03.txt) |
| S04 电气元器件选型助手 | [electrical-selector.zip](https://github.com/Daniel822183/leon-industrial-skills/releases/latest/download/electrical-selector.zip) | [打开 S04 文字版](portable/S04.txt) |
| S09 智能采购比价 | [purchase-compare.zip](https://github.com/Daniel822183/leon-industrial-skills/releases/latest/download/purchase-compare.zip) | [打开 S09 文字版](portable/S09.txt) |
| S10 自动报价助手 | [quote-builder.zip](https://github.com/Daniel822183/leon-industrial-skills/releases/latest/download/quote-builder.zip) | [打开 S10 文字版](portable/S10.txt) |

如在发行页只看到早期版本，先复制对应 TXT，或下载仓库后仅将所选的技能文件夹打成 ZIP。解压后应为一个以英文技能标识命名的文件夹，内含 SKILL.md、脚本和样例。整套源码不作为单个技能导入。

## WorkBuddy 桌面端

1. 下载上表中对应的 ZIP，保留压缩包。不要选整个仓库的 Source code。
2. 在左侧打开「专家·技能·连接器」→「技能」→「添加技能」→「上传技能」，选刚才下载的一个 ZIP。安装前检查来源与权限。
3. 到「已安装」中确认相应技能已开启，新开任务，粘贴下方对应问题。若只有「创建技能」或无法导入，可按文字版使用。
4. 第一次先让它展示核对表和计算过程，确认脚本是否实际运行。没有 Python 或 PDF 解析工具时，仍可让模型按步骤读资料和手算。禁止把手算伪称为已运行脚本。

[腾讯官方技能操作说明](https://www.codebuddy.cn/docs/workbuddy/From-Beginner-to-Expert-Guide/Function-Description/Skills-Market) · [官方技能包结构](https://open.workbuddy.cn/docs/skill)

## 豆包普通聊天

1. 打开上表中对应的文字版，复制文件正文。手机复制困难时点 Raw 查看纯文本，也可打开下载后的 TXT 全选。
2. 新建对话，把全文和下方对应问题一起发出。S01 直接贴型号、不能改的条件和脱敏报价。S02 需要查网页时使用当前版本可用的搜索能力，或直接附上允许分享的 PDF。
3. 如果只能读出几个数字，请再附含表头、单位、尺寸图和脚注的清晰局部图。看不到原图时只让它列出尚缺什么。新对话需重新提供文字。

[豆包开放平台的技能接入指南](https://open.doubao.com/document/doubao-developer-guide/skill-integration-guide) 面向开发者。这里演示普通聊天流程，未在豆包技能市场发布。

## DeepSeek 网页或 App

1. 复制所选编号的文字版全文，和下面的问题一起粘贴到新对话里。
2. 需要查厂家时使用当前客户端的联网搜索。已有公开手册时可直接添加 PDF 或图页，明确写出「只以附件为依据」。若没有文件入口，可贴带表头的文字并注明页码。
3. 要求它区分已核实、计算推导和待确认。若 PDF 只提取到脚注，再提供相邻图页。换对话后重新粘贴。

[DeepSeek 官方功能说明](https://api-docs.deepseek.com/zh-cn/guides/build_a_chatbot/) 提到网页和 App 的联网与文件能力，具体以你的界面为准。普通聊天不要求申请 API Key，也不保证自动执行本套 Python 工具。

## S01 试一次

> 用 S01 工业配件替代专家分析。名义轴径必须为 22 mm，不能改。A 为 32 mm，760 元。B 和 C 都是 22 mm，分别为 980 元、1200 元，停机 2 小时、0.5 小时。人民币单台含税，其他费用为零。停机每小时损失 300 元时怎么选？若只有 100 元呢？请给排除理由、分界点和还没核实的项目。

验算时看三处。A 不能直换。每小时 300 元时 C 的一次费用少 230 元，每小时 100 元时 B 少 70 元。分界点约为 146.67 元/小时，仅通过名义轴径不足以批准替换。

换成你的问题时可以这样说。

> 原件完整型号为【 】，设备用途【 】，不能改【 】，允许改【 】，载荷与工况【 】。查原厂后继和其他可核的候选，列出差异与来源。采购、改造、停机分别算，报价缺项先标未知。

## S02 试一次

> 用 S02 产品说明书搜索助手查 APEX AB090-010-S1-P1。我要光轴直径、止口、法兰和总长，直接给数值与单位，标出原厂 PDF 页码、印刷页码、图中代号和适用条件。列出还需要我补什么。

[打开同一份原厂样本](https://www.apexdyna.com/uploadimages/catalog/16/Gearbox-AB-ABR-Series-tw-20260729-TV1.pdf#page=6)。按 PDF 第 3 页订货码与第 6 页单级图核对。D3 为 Ø22 j6，D4 为 Ø80 g6，L1 为 90 mm。C9 的 143.5 mm 受配套电机影响，不可直接当作所有配置的总长。

换成你的问题时可以这样说。

> 厂牌【 】，完整料号【 】，选项或版本【 】。我只想知道【 】。先给结论，后给原厂链接和可查到的页码。不同型号不要串列，缺项请指明需补的那张图。

## S03 · 机械图纸审核助手

> 虚构支架图第 1 页，单位 mm。主视图 A 区同基准同向连续分段为 30±0.1、40±0.1、31±0.1，总长 100±0.2，均为控制尺寸。俯视图 B 区画了 4 个孔，整图未标孔径。能按图加工吗？

两组尺寸最少相隔 0.5 mm，4 个孔的直径未提供。不能直接把 31 改成 30。

[用自己的资料怎么提问](S03/README.md) · [完整练习](skills/drawing-review/references/example.md)

## S04 · 电气元器件选型助手

> 虚构项目采用 24 V DC 三线光电传感器，PLC 固定输入组公共端 0 V，接收正电压。候选 A 和 B 均可在 24 V DC 工作，A 为 NPN，B 为 PNP，要求直接匹配。先核哪款？

按这组固定输入，A 方向不符。B 方向符合，仍须核通断阈值、电流能力和响应时间。

[用自己的资料怎么提问](S04/README.md) · [完整练习](skills/electrical-selector/references/example.md)

## S09 · 智能采购比价

> 虚构采购 100 个同规格纸盒，均为人民币含税同址到货，除所列运费外无其他费用。A 单价 9.8 元，运费 80 元，5 天到。B 单价 10.2 元包邮，3 天到。C 单价 9.6 元包邮，8 天到。均为从同一天起承诺的到货天数。要求 5 天内到货，若宽限至 8 天呢？

5 天内 B 的 1,020 元比 A 省 40 元。放宽至 8 天，C 的 960 元再省 60 元。

[用自己的资料怎么提问](S09/README.md) · [完整练习](skills/purchase-compare/references/example.md)

## S10 · 自动报价助手

> 虚构产品共 100 件，每件全部成本 80 元，一次费用为零，均为人民币未税口径。目标毛利率 20%。加价 20% 够吗？请给内部核算及独立的客户草稿。

按成本加价 20% 得 96 元，毛利率约 16.67%。目标毛利率 20% 时，未税单价 100 元，100 件合计 10,000 元。客户稿不能包含内部核算。

[用自己的资料怎么提问](S10/README.md) · [完整练习](skills/quote-builder/references/example.md)

## 能否得到和视频一样的效果

同一套输入可以用上面的数字复核。安装包提供完整流程和可选本地脚本。文字版能传递核对方法，不能给聊天软件新增联网、读图和执行代码的权限。不同模型可能漏看脚注或算错，不能保证输出一致。已在本地验证脚本和原始图页，未在这三款客户端逐一登录实测。
