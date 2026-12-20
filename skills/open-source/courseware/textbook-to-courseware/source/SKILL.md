---
name: textbook-to-courseware
description: 把教材（Markdown / OCR 稿 / 教案笔记）提取并结构化为问题牵引的教学课件大纲与幻灯片。适用于高校/职业教育备课、专业课课件制作、例题全量引入、知识点拆解与讲稿备注编写。触发场景：用户给一份教材 md/docx/扫描稿要求"做课件/PPT/教学幻灯片"、"例题全部纳入"、"按章节拆成讲义"、"把教案转成课件"。负责内容提取、问题树设计、页型映射、版式系统与成稿保真校验；底层幻灯片创建与 XML 写入配合 ppt 技能使用。
---

# 教材转教学课件（textbook-to-courseware）

## 概述
把一份教材稿先解析成可核对的结构化大纲（章节树 + 例题清单 + 金额索引 + 自检告警），再按问题树与固定页型生成教学幻灯片。核心原则：**先结构化、后排版；例题全量引入；数据保真；问题与答案分页；字号在放得下的前提下取最大、留白压到最小。**

## 工作流程

### 1. 提取教材，生成大纲
- 通读附件，先用 `scripts/md_to_outline.py` 解析出章节骨架、例题编号、金额候选与告警：
  ```bash
  python3 scripts/md_to_outline.py 教材.md --outline outline.json --pretty
  ```
- 按 `references/extract-rules.md` 核对标题层级、例题七字段、表格与公式；OCR 残句按规则重建并标注待核项。
- 金额候选需人工复核；脚本只做定位与覆盖自检，不替代专业判断。

### 2. 搭问题树
- 按 `references/question-tree.md` 建立课件级 → 节级 → 页级三层问题；每页标题写成问句或判断句。
- 例题固定"题目页 + 解析页"成对；多情形分小节列全，不合并。

### 3. 定版式系统
- 按 `references/layout-system.md` 锁定 960×540 网格、字号字体层级、配色语义与页眉页脚；一套课件只定一套设计系统。
- 必须执行其第 6 节"字号最大化与留白最小化"：逐页二分求解最大字号倍率，正文区利用率 ≥90%，块间距与表格内边距压到最小，稀疏页垂直居中。字体偏小、留白偏多视为不合格交付。

### 4. 逐页生成幻灯片
- 底层创建空壳、逐页写入、提交后确认成功响应，再写下一页；不攒批。
- 每页写 `<note>` 讲稿；表格用原生 `<table>`；公式用 `<formula>`；金额科目分录逐字取自大纲。
- 具体 XML 语法、CLI 命令与写入闭环遵循 ppt 技能；本技能只提供内容结构与质量标准。

### 5. 成稿保真校验
- 回读成稿 XML，跑覆盖率校验：
  ```bash
  python3 scripts/verify_deck.py coverage --deck current.xml --outline outline.json
  ```
- 例题编号必须全覆盖；金额候选逐条复核。改造前后比对文本零丢失：
  ```bash
  python3 scripts/verify_deck.py diff-text --before source.xml --after current.xml
  ```
- 出现词项缺失/新增的页必须逐页核对；纯排版重排（词项集合不变）可放行。

## 参考资源
- `references/extract-rules.md` — 教材清洗、标题/例题/表格/分录识别、OCR 残句重建、保真红线。
- `references/question-tree.md` — 三层问题树、标题改写、页型映射、例题双页范式、教学闭环。
- `references/layout-system.md` — 网格、字号字体、配色语义、页眉页脚、密度禁令，以及**字号最大化/留白最小化硬性规范**（含自适应算法与验收指纹）。
- `scripts/md_to_outline.py` — 教材 md → 大纲 JSON（章节/例题/金额/自检）。
- `scripts/verify_deck.py` — 成稿例题与金额覆盖校验、改造前后文本零丢失比对。

## 边界
- 本技能不直接操作幻灯片 XML 与接口；创建/编辑飞书幻灯片时配合 ppt 技能。
- 不做纯教案/教学设计文档（那是教案技能的范围）；本技能产出面向课堂放映的课件。
- 套用既有 pptx 模板、换品牌色与校徽，使用 `deck-template-retouch` 技能。
