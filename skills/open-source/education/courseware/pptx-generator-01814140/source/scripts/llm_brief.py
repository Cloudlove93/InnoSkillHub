#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""llm_brief.py — 生成可直接投喂给任意大模型的提示词

为什么需要它
------------
课件质量的差别不在排版，在内容：目标写得虚、例子是编的、时间是拍的。
本脚本把「一节好课该挖什么、该怎么约束」写成结构化提示词，交给任意大模型
（DeepSeek / 豆包 / 文心 / Kimi / 通义 / GPT）去填，拿回来的 JSON 直接能被
build_pptx.py 渲染，不需要另外的 API Key，也不绑定某一家模型。

六个任务
--------
    outline   生成完整 deck.json（含讲稿、提问、时间）
    detail    已有大纲 → 补齐逐页讲稿与提问
    quiz      生成随堂检测（含答案与解析）
    research  挖掘课标、考频、迷思概念、生活情境（研究卡，含来源）
    handout   生成学生讲义文本（填空、笔记栏）
    audit     让模型自查一份课件，按教研口径挑毛病

用法
----
    python llm_brief.py --task outline --grade 八年级 --subject 物理 \\
        --topic 欧姆定律 --type 新授课 --minutes 45 --out brief.md
"""

import argparse
import os
import sys

LAYOUT_DOC = """| 版式 | 放什么 | 必填字段 |
|---|---|---|
| `cover` | 封面：课题、副标题、教材位置 | title, tag, subtitle |
| `section` | 章节过渡，只放序号与章名 | no, title, subtitle |
| `bullets` | 3～5 条要点 | title, points |
| `twocol` | 左要点 + 右图（或占位框） | title, points, figure_hint 或 image |
| `table` | 对比表、数据表、记录表 | title, rows（二维数组，第一行为表头） |
| `formula` | 关键公式 + 变量表 | title, formula{expr,name,condition,legend} |
| `steps` | 3～5 步流程（实验步骤、解题步骤） | title, steps[{t,d}] |
| `compare` | 左右两栏对比（能说/不能说、甲/乙） | title, left{title,points}, right{title,points} |
| `quiz` | 随堂检测（题干 + 选项） | title, quiz{stem,options,answer,analysis,tip} |
| `chart` | 柱状或折线数据图 | title, chart{type,labels,series,unit} |
| `mindmap` | 知识结构（中心 + 3～5 分支） | title, hub, branches[{t,d}] |
| `quote` | 一句话引文，做情境或过渡 | title, quote{text,source} |
| `errors` | 易错辨析三列表 | title, errors[{wrong,why,fix}] |
| `summary` | 小结回顾 + 关键词 | title, points, keywords |
| `image` | 整页图（实验装置、地图、实物） | title, image, caption |
| `end` | 结束页：作业与预习 | title, subtitle |"""

SLIDE_EXTRA = """每页可选字段（强烈建议都写，教研检查就看这些）：
- `minutes`：本页用时（0.5 的倍数）
- `script`：讲稿，2～4 句教师口语，用「」或直接叙述，不要写「教师讲解……」
- `question`：{text, level, expected, follow} —— 提问、认知层级、预设学生回答、追问
- `board`：本页板书要点（一行，≤20 字）
- `intent`：设计意图（说课时用，一句话）
- `note`：给授课人看的小字提示
- `source` / `ref`：素材来源。原创留空；改编写「改编」+ 来源；援引写「援引」+ 出处"""

FULL_EXAMPLE = """```json
{
  "meta": {
    "title": "欧姆定律", "subject": "物理", "grade": "八年级",
    "lesson_type": "新授课", "period": "1 课时",
    "textbook": "人教版物理八年级上册　第十七章 第 2 节",
    "duration_minutes": 45, "theme": "edu-blue", "ratio": "16:9",
    "objectives": ["说出欧姆定律的内容，写出公式及各量单位",
                   "用 I-U 图像分析电流与电压、电阻的关系",
                   "计算简单电路的电流、电压与电阻"],
    "key_points": ["欧姆定律的内容与表达式"], "difficult_points": ["区分决定式与测量式"],
    "preparation": ["分组器材：电源、开关、定值电阻、滑动变阻器、电流表、电压表"],
    "homework": "课本 P78 第 1、2、4 题", "file_stem": "八年级物理·欧姆定律课件"
  },
  "slides": [
    {"layout": "cover", "tag": "人教版八年级上册　第十七章 第 2 节",
     "title": "欧姆定律", "subtitle": "电流、电压、电阻的定量关系", "minutes": 1},
    {"layout": "bullets", "title": "学习目标",
     "points": ["说出欧姆定律的内容，写出公式及各量单位",
                "用 I-U 图像分析电流与电压、电阻的关系",
                "计算简单电路的电流、电压与电阻"],
     "minutes": 2, "script": "第一条所有人要达成，第三条是底线。"},
    {"layout": "section", "no": "01", "title": "情境导入", "subtitle": "从教室的护眼灯说起", "minutes": 0.5},
    {"layout": "formula", "title": "欧姆定律的内容与表达式",
     "formula": {"expr": "I = U / R", "name": "电流与电压成正比，与电阻成反比",
                 "condition": "同一段电路、同一时刻",
                 "legend": [["I", "电流", "安（A）"], ["U", "电压", "伏（V）"], ["R", "电阻", "欧（Ω）"]]},
     "minutes": 3.5, "board": "I = U/R　主式", "intent": "先立主式再谈变形"},
    {"layout": "quiz", "title": "随堂检测",
     "quiz": {"stem": "某灯带接 12 V，电流 0.4 A，电阻是（　）",
              "options": ["4.8 Ω", "30 Ω", "0.033 Ω", "12 Ω"],
              "answer": "B", "analysis": "R = U/I = 12 ÷ 0.4 = 30 Ω"},
     "minutes": 3},
    {"layout": "end", "title": "谢谢", "subtitle": "作业：课本 P78 第 1、2、4 题", "minutes": 1}
  ]
}
```"""

RULES = """1. 页数按课型定：新授 12～18、复习 15～25、实验 10～15、习题 10～18、说课 15～25。
2. 每页 `points` 3～5 条，单条不超过 28 个字符（含标点与空格）；页内正文合计不超过 120 字。
3. 每 3～4 页插一个 `section`；最后一页必须是 `end`。
4. 结论必须单独成页，不要夹在探究页末尾。
5. 所有页的 `minutes` 合计**必须正好等于**课时（允许 ±0.5），这是硬约束。
6. 学习目标 3～4 条，动词必须可观测。**禁止**使用：了解、知道、掌握、熟悉、体会、感受、培养、认识、懂得、领会。
   至少一条到「分析 / 评价 / 设计 / 论证」层级。
7. 知识点的第一次出现要有情境或证据（实验、数据、生活现象、例题），不能直接给结论。
8. 每 8～10 分钟要有一处互动：提问、随堂练、小组活动、板演。
9. `quiz` 必须给 `answer` 与 `analysis`；选项要包含典型错答（把常见错误做成干扰项）。
10. 讲稿 `script` 写教师真实会说的话，不是教学流程描述。反例：「教师讲解欧姆定律」。正例：「这个式子有三个量，少一个都算不出来。」
11. **不许编造数据**。实验数据、考频、课标条目、教材页码，没有把握的就留空或写「待核」。
12. 引用教材原文、真题、他人课件，必须在该页写 `source: "援引"` 与 `ref: "出处"`；改写他人题目写 `source: "改编"`。"""

SELF_CHECK = """输出前逐条打勾，任何一条不满足就改，不要输出带病的 JSON：
- [ ] `meta.title` / `subject` / `grade` / `duration_minutes` 都有值
- [ ] 所有 `minutes` 相加 = 课时（自己加一遍）
- [ ] 没有一页 `points` 超过 5 条，没有一条超过 28 字
- [ ] 学习目标里没有「了解 / 知道 / 掌握 / 体会」这类词
- [ ] 至少一页 `quiz`，且 `answer` 与 `analysis` 都填了
- [ ] 至少一页是「应用」性质（例题、随堂练或实验操作），不是纯概念
- [ ] 最后一页是 `end`
- [ ] 每页都有 `script` 或 `note`
- [ ] 引用了别人的东西就标了 `source`"""


def task_outline(a):
    return """# 任务：为「{grade}{subject}·{topic}」生成课件源数据 JSON

你是中学{subject}教师兼教研组长，擅长把一节课设计成可直接投影的课件。现在要为下面这节课产出一份 **课件源数据 JSON**，它会被脚本直接渲染成 16:9 的 .pptx，所以必须严格符合规定结构。

## 一、这节课的已知条件

| 项目 | 值 |
|---|---|
| 学科 / 年级 | {subject} / {grade} |
| 课题 | {topic} |
| 课型 | {ltype} |
| 课时 | {minutes} 分钟 |
| 教材 | {textbook} |
| 学生情况 | {students} |
| 重点难点 | 由你判断，写进 meta.key_points / difficult_points |

## 二、动手前必须先做完三件事

1. **定目标**：3～4 条，动词可观测，至少一条到「分析 / 评价 / 设计」层级。
2. **定时间**：给每一页分 `minutes`，合计必须正好 {minutes} 分钟（精确到 0.5）。
3. **定证据**：每个结论页要回答「学生凭什么相信这句话」——实验数据、图像、例题、生活现象，四选一，不能只给结论。

## 三、内容挖掘清单（逐项填；查不到就写「待核」，**不要编**）

| 项目 | 要求 |
|---|---|
| 课标条目 | 这节课对应的课标内容要求，写编号或原文摘要 |
| 教材位置 | 第几章第几节，页码 |
| 前置知识 | 学这节课必须先会的 2～3 个点，写成「如果不会 X，就会卡在 Y」 |
| 学生迷思 | 3～5 个真实存在的错误想法，写成「学生以为……其实是……」 |
| 生活情境 | 2 个学生身边能观察到的现象，必须具体到「教室里的什么」「家里的什么」 |
| 数据与事实 | 可用于讲解的数据、常数、对比量，标注来源 |
| 常见错误 | 3～5 个高频失分点，写成「错误说法 / 为什么错 / 正确理解」 |
| 迁移问题 | 1～2 个能考出「真懂还是假懂」的新情境问题 |

## 四、可用版式（`layout` 只能取这些值）

{layouts}

## 五、每页可以写什么

{extra}

## 六、硬约束（违反任何一条即不合格）

{rules}

## 七、输出格式

只输出 JSON，不要任何解释文字、不要 Markdown 代码块围栏。结构示例：

{example}

## 八、自检

{check}
""".format(grade=a.grade, subject=a.subject, topic=a.topic, ltype=a.ltype,
           minutes=a.minutes, textbook=a.textbook, students=a.students,
           layouts=LAYOUT_DOC, extra=SLIDE_EXTRA, rules=RULES,
           example=FULL_EXAMPLE, check=SELF_CHECK)


def task_research(a):
    return """# 任务：为「{grade}{subject}·{topic}」做一份备课研究卡

你是教研员。不要写教案，只做**资料核实与素材挖掘**，供另一位老师写课件时直接引用。

## 要求

按下面八个栏目输出 Markdown 表格，**每一条都要给出处**；查不到就写「待核」，不许编。

| 栏目 | 具体要求 |
|---|---|
| 1 课标定位 | 义务教育/普通高中课程标准中对应的内容要求与学业要求，写原文摘要 + 编号 |
| 2 教材位置 | 版本、册次、章节、页码；本节在单元中的位置（承上启下） |
| 3 前置知识 | 学本节必须先掌握的知识点，及各知识点断链时的典型表现 |
| 4 学生迷思 | 5 条，格式「学生以为……，其实是……，证据/原因是……」 |
| 5 高频考点 | 近三年本地/全国中考（或高考）出现形式与频次；没有数据就写「待核」 |
| 6 生活情境 | 4 个具体、可观察、与本节直接相关的情境（写清在哪儿能看到） |
| 7 实验与数据 | 本节涉及的实验、可用的真实数据、常数，标注来源 |
| 8 易错与辨析 | 5 条「错误说法 / 为什么错 / 正确理解」 |

## 最后加两节

**A. 一页纸知识骨架**：用缩进列表画出本节的知识结构（3 层以内）。

**B. 三个能问出真伪的问题**：不要「什么是……」，要能暴露误解的问题，并写出预期的错误回答。

## 约束

- 不写教学流程，不写活动设计，那不是我这一环的事。
- 所有事实性内容必须有出处；推测必须写明「推测」。
- 输出中文，表格优先。
""".format(grade=a.grade, subject=a.subject, topic=a.topic)


def task_detail(a):
    return """# 任务：把课件大纲补成逐页讲稿

下面是某位老师做的课件大纲。你的工作**不是改结构**，而是给每一页补上四样东西：讲稿、提问、板书、设计意图。结构一页都不许增删，页序不动。

## 原始大纲

```json
{outline}
```

## 每页要补什么

| 字段 | 写法要求 |
|---|---|
| `script` | 2～4 句教师口语，像真的在讲。禁止「教师讲解……」「引导学生……」这类流程描述。允许口语词（好、注意、看这里） |
| `question` | `{{"text","level","expected","follow"}}`。`level` 取 记忆/理解/应用/分析/评价 之一；`expected` 写学生**真实会答错**的那种回答，不是标准答案 |
| `board` | 本页板书，一行，≤20 字 |
| `intent` | 一句话说明「为什么这样设计」，说课时要用 |

## 三条硬要求

1. 讲稿要和页面上的要点**不完全重复**：页面上是提纲，讲稿是展开与举例。
2. 每 3 页里至少 1 页有提问；提问的 `expected` 不能是正确答案。
3. 涉及结论的页，讲稿必须说清「这个结论从哪来」——实验、数据、推理，三者之一。

## 输出

在原 JSON 基础上补字段，输出**完整 JSON**（不要只输出新增部分），不要解释。

{rules}
""".format(outline=a.outline, rules=RULES)


def task_quiz(a):
    return """# 任务：为「{grade}{subject}·{topic}」出一组随堂检测题

你是命题老师。出 {count} 道题，用于课堂即时检测，不是考试卷。

## 要求

| 项目 | 要求 |
|---|---|
| 题型 | 选择题为主（4 个选项），可含 1 道填空或简答 |
| 认知分布 | 记忆/理解 ≤ 40%，应用 30%～40%，分析及以上 ≥ 20% |
| 干扰项 | 每个错误选项都要对应一种**真实存在的错误思路**，并在 `analysis` 里点明 |
| 情境 | 至少一半题目用生活情境（{topic} 在实际中长什么样），不要全是符号运算 |
| 难度 | 中档为主，最后一题可以稍难，用于分层 |
| 输出 | 每题给 `stem` / `options` / `answer` / `analysis` / `level` / `pitfall`（这道题设的陷阱） |

## 输出格式

```json
{{"quiz": [
  {{"stem": "...", "options": ["...", "...", "...", "..."],
    "answer": "B", "analysis": "...", "level": "应用",
    "pitfall": "把 R = U/I 记成 R = UI"}}
]}}
```

## 约束

- 不出偏题怪题，不出需要额外知识才能做的题。
- 答案必须唯一且可判定；如果一道题有两个合理答案，删掉它重出。
- 引用了某地真题，在 `stem` 末尾加「（改编自 XXXX 年 XX 地中考）」。

{rules}
""".format(grade=a.grade, subject=a.subject, topic=a.topic, count=a.count, rules=RULES)


def task_handout(a):
    return """# 任务：为「{grade}{subject}·{topic}」写学生讲义

讲义不是课件的复印件。讲义要**留白、留问题、留动手的位置**，让学生在上课时必须写点什么。

## 结构

按课时顺序给 4～6 个板块，每块包含：

| 部分 | 内容 |
|---|---|
| 标题 | 一句话，与课件页对应 |
| 要点区 | 2～4 条关键结论，**留出关键词的空**（用「____」），让学生填 |
| 笔记区 | 提示「这里记什么」，不要直接给内容 |
| 练一练 | 1 道小题，紧贴刚讲的内容 |

## 三条要求

1. 填空只挖**关键术语与数值**，不挖整句。
2. 每个板块最多 1 道练一练，题量按课时 {minutes} 分钟配。
3. 最后一页给「我的疑问」三行空白 + 一句自我评价（会了 / 半懂 / 没懂）。

## 输出

用 Markdown 输出，标题层级清晰，可以直接排版成 A4。不要写答案。
""".format(grade=a.grade, subject=a.subject, topic=a.topic, minutes=a.minutes)


def task_audit(a):
    return """# 任务：按教研口径审查一份课件

你是教研组的评课人。下面这份课件要用于{usage}。请**只挑毛病，不给客套话**。

## 课件数据

```json
{deck}
```

## 审查清单（逐项给结论：过 / 不过 + 依据 + 改法）

| 维度 | 审什么 |
|---|---|
| 目标可测 | 每条目标能不能在下课前用一道题检验？有没有「了解/掌握」这类无法验收的词？有没有高阶目标？ |
| 结构完整 | 有没有导入、探究/新授、应用、小结？结论是否单独成页？章节过渡是否够？ |
| 时间合理 | 各页 `minutes` 合计是否等于课时？「讲」占多少、「练」占多少？有没有一整段超过 10 分钟没有互动？ |
| 内容实证 | 每个结论有没有证据（实验/数据/例题/现象）？有没有直接下结论的页？ |
| 认知分布 | 记忆/理解/应用/分析各占多少？是否全程停在「知道」层面？ |
| 语言可读 | 单条要点是否 ≤28 字？页内是否 ≤120 字？有没有整段话直接搬上课件？ |
| 易错覆盖 | 有没有针对本课高频错误的辨析？错误说法是否具体到学生真会说的那种话？ |
| 素材规范 | 引用的教材原文、真题有没有标注出处？有没有无法核实的数据？ |
| 差异化 | 有没有给学困生的支架、给学优生的挑战？（没有不算错，但要在结论里指出） |

## 输出

1. 一张总表：维度 / 结论 / 一句话依据 / 改法
2. 三个「最该先改」的问题，按影响排序，每个问题给出具体到页的修改建议
3. 一句话总评（不超过 40 字，直说能不能上）

不要重写课件，只诊断。
""".format(usage=a.usage, deck=a.deck)


TASKS = {"outline": task_outline, "research": task_research, "detail": task_detail,
         "quiz": task_quiz, "handout": task_handout, "audit": task_audit}


def main():
    ap = argparse.ArgumentParser(description="生成给大模型用的课件提示词")
    ap.add_argument("--task", default="outline",
                    choices=sorted(TASKS), help="任务类型")
    ap.add_argument("--grade", default="八年级", help="年级")
    ap.add_argument("--subject", default="物理", help="学科")
    ap.add_argument("--topic", default="欧姆定律", help="课题")
    ap.add_argument("--type", dest="ltype", default="新授课", help="课型")
    ap.add_argument("--minutes", default="45", help="课时长度（分钟）")
    ap.add_argument("--textbook", default="人教版", help="教材版本与位置")
    ap.add_argument("--students", default="班级基础中等，动手能力一般，两极分化明显",
                    help="学情一句话")
    ap.add_argument("--count", default="6", help="quiz 任务的题量")
    ap.add_argument("--usage", default="公开课", help="audit 任务的用途")
    ap.add_argument("--outline", default="", help="detail 任务的原始大纲 JSON 文本")
    ap.add_argument("--deck", default="", help="audit 任务的课件 JSON 文本")
    ap.add_argument("--out", default="", help="输出文件，缺省打印到屏幕")
    a = ap.parse_args()

    if a.task == "detail" and not a.outline:
        sys.stderr.write("[提示] detail 任务需要 --outline，可用 --outline \"$(cat deck.json)\"\n")
        return 2
    if a.task == "audit" and not a.deck:
        sys.stderr.write("[提示] audit 任务需要 --deck\n")
        return 2

    for k in ("outline", "deck"):
        v = getattr(a, k)
        if v and len(v) < 400 and os.path.exists(v):
            with open(v, encoding="utf-8") as f:
                setattr(a, k, f.read())

    text = TASKS[a.task](a)
    foot = ("\n\n---\n\n> 生成后把模型返回的内容存成 `deck.json`，"
            "先跑 `python scripts/enrich.py deck.json -o out.json` 规整，"
            "再跑 `python scripts/build_pptx.py out.json --format pptx,md,script,handout`。\n"
            "> 渲染不动就是 JSON 有问题，别去改脚本。\n")
    text += foot
    if a.out:
        os.makedirs(os.path.dirname(os.path.abspath(a.out)) or ".", exist_ok=True)
        with open(a.out, "w", encoding="utf-8") as f:
            f.write(text)
        print("[已生成提示词] %s（%d 字）" % (a.out, len(text)))
        print("下一步：把整份内容复制给大模型，把返回的 JSON 存成 deck.json")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
