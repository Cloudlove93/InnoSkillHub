---
name: chuti-zujuan
slug: chuti-zujuan
displayName: 出题组卷助手｜细目表·难度分层·组卷
display_name: 出题组卷助手｜细目表·难度分层·组卷
display_name_en: Exam Blueprint & Test Generator
version: 1.2.0
summary: 按知识点与难度分布出题组卷，脚本校验细目表、组卷后逐题核对试卷与细目表一致，一键导出试卷、参考答案与评分标准、双向细目表
description: Generate exams with script-verified blueprint and paper. 用于出题、组卷、题库建设、双向细目表、试卷生成、参考答案与评分标准编写、企业内训考核出题；不承诺命中真实考试题、不生成冒充官方考试的试题
description_zh: 按知识点与难度分布出题组卷。先用确定性脚本校验双向细目表（分值合计、难度配比、知识点覆盖、题量时长），命题后再用脚本逐题核对试卷与细目表（题数、分值、答案、评分标准、选项分布），核对通过后一键导出试卷、参考答案与评分标准、双向细目表（docx/xlsx，缺库自动降级为 md/csv）。适用于学校教学与企业内训；不预测、不命中任何真实考试原题
description_en: Build exams from a two-way blueprint checked by a script, then verify the finished paper against the blueprint item by item (counts, scores, answers, rubrics, option balance) and export the paper, answer key with rubrics and blueprint table as docx/xlsx or md/csv. For school teaching and corporate training; no claim of predicting real exam questions
tags: [出题, 组卷, 题库, 双向细目表, 试卷生成, 评分标准, 教师工具, 内训考核]
license: MIT
---

# 出题组卷助手｜细目表·脚本校验·组卷

好试卷从来不是题目的堆砌，而是「考什么 × 怎么考 × 考多难」的结构化设计。本技能用三道确定性脚本把关：

1. `blueprint_check.py`：命题前校验细目表——分值合计、难度配比、知识点覆盖、题量时长。
2. `paper_check.py`：命题后逐题核对试卷与细目表——每格题数、单题分值、答案是否齐全有效、主观题给分点是否凑满、选择题答案分布与禁用选项。
3. `export_paper.py`：核对通过才导出三件交付物，避免把错卷交到用户手上。

## 一键试跑

```bash
python scripts/blueprint_check.py examples/blueprint-sample.json
python scripts/paper_check.py examples/paper-sample.json --blueprint examples/blueprint-sample.json
python scripts/export_paper.py examples/paper-sample.json --blueprint examples/blueprint-sample.json --out ./out
```

样例为八年级数学「二次根式」诊断测验（30 分钟、50 分、13 题），三条命令均应 0 ERROR，并在 `./out` 生成试卷、参考答案与评分标准、双向细目表。脚本仅依赖 Python 3 标准库；装有 `python-docx` / `openpyxl` 时输出 docx / xlsx。

## 适用场景

- 按教材章节或知识点清单出卷：用户给出范围与时长，产出完整试卷、答案与评分标准
- 单元测验、期中期末等常规组卷：覆盖诊断、阶段验收与终结性评价三类场景
- 企业内训考核出题：入职培训、岗位认证、安全合规、制度宣贯等考核题
- 题库建设：按细目表系统性补题，为每题标注知识点与建议难度，便于入库管理
- 已有题库的抽题组卷：按细目表从存量题库中筛选匹配题、组卷并识别缺口补题

**触发词**：出题、组卷、出试卷、题库、细目表、单元测试、期中试卷、内训考核、随机抽题

## 不适用场景

- 命中或预测真实考试：一律拒绝，不做押题，不生成「必考题」或「押题卷」类内容
- 代替教师专业判断的最终定稿：本技能产出的是待审稿件，题目的教学适切性取舍以教师审核为准
- 心理测量量表编制：涉及信度、效度、常模、项目反应理论等专业心理测量学工作
- 竞赛级原创难题的深度研发：竞赛命题需要专家团队多轮打磨与外部试测

## 先确认考核目标

命题前必须先向用户确认以下四项，缺一不可：

1. 学科与年级（或受训对象岗位）
2. 考试用途：诊断性 / 终结性 / 选拔性
3. 考查范围：章节清单或知识点列表
4. 时长与分值结构：卷面总分、题型搭配、各大题分值

## 工作流程

按以下顺序执行，脚本校验是必经环节，不可跳过：

- [ ] 1. 确认目标与范围：落实上述四项，形成命题约束清单
- [ ] 2. 建双向细目表：行为知识点、列为题型，单元格写题数、难度层级与分值，结构与难度三层配比详见 [细目表指南](references/blueprint-guide.md)
- [ ] 3. **跑脚本校验细目表**：`python scripts/blueprint_check.py <blueprint.json>`，脚本输出分值合计、难度分布、知识点覆盖、题量时长匹配四项检查结果，并标注 ERROR/WARN/INFO
- [ ] 4. **根据校验结果修正**：有 ERROR 必须先修，有 WARN 逐条判断是否需要调整，修正后重新跑脚本直到 0 ERROR 方可继续
- [ ] 5. 细目表交用户确认：说明覆盖逻辑与难度配比，回答用户对结构与分值的调整意见
- [ ] 6. 逐题命题：严格按题型命题规范执行，详见 [命题规范](references/item-writing-rules.md)；从题库抽题时同样按规范逐题审核
- [ ] 7. 编写参考答案与评分标准：客观题给唯一答案；主观题给可分解的给分点（rubric）与分值
- [ ] 8. **写 paper.json**：整卷按 [试卷格式](references/paper-format.md) 写成 JSON，每题标注 kp、difficulty、score、answer，主观题附 rubric
- [ ] 9. **跑脚本核对试卷**：`python scripts/paper_check.py paper.json --blueprint blueprint.json`，有 ERROR 必须修改题目后重跑，直到 0 ERROR；WARN（答案分布、相似题干、禁用选项）逐条处理或向用户说明
- [ ] 10. **导出交付物**：`python scripts/export_paper.py paper.json --blueprint blueprint.json --out <目录>`，把生成的文件路径告知用户

## 细目表校验脚本

```bash
python scripts/blueprint_check.py <blueprint.json>
python scripts/blueprint_check.py <blueprint.json> --json              # 供流水线调用
python scripts/blueprint_check.py <blueprint.json> --purpose selection   # 覆盖用途
```

退出码 0 表示无 ERROR、可继续命题；1 表示有 ERROR、必须修复；2 表示输入文件不存在或 JSON 无法解析。字段缺失、类型错误、未知用途、自定义配比合计不为 1 都会给出指明位置的 ERROR。脚本校验以下问题：

| 级别 | 检查项 | 校验逻辑 |
|---|---|---|
| ERROR | 分值合计 | 所有单元格分值之和必须等于卷面总分 |
| ERROR | 知识点覆盖 | 声明的每个知识点至少有一道题覆盖 |
| ERROR | 难度配比 | 各层级偏离预期超过 15%（按用途默认配比） |
| WARN | 难度配比 | 各层级偏离预期超过 10% 但未到 15% |
| WARN | 较难题上限 | 较难题占比超过 25%，可能出偏怪题 |
| WARN | 题型分值 | 同题型内单题分值不统一（通常应一致） |
| WARN | 题量时长 | 题量与时长不在经验区间 |
| WARN | 难度集中 | 单一知识点占分超过 40% |
| INFO | 分布概览 | 分值/题数的难度分布、题均时长 |

脚本支持三种考试用途的默认难度配比：诊断性 70/25/5、终结性 60/30/10、选拔性 40/40/20。输入格式见 [examples/blueprint-sample.json](examples/blueprint-sample.json)（`total_score`、`purpose`、`duration_min`、`knowledge_points[].cells[]` 含 `type`/`count`/`difficulty`/`score_each`），字段详解见 [细目表指南](references/blueprint-guide.md)。

## 试卷核对脚本

```bash
python scripts/paper_check.py <paper.json> --blueprint <blueprint.json>
python scripts/paper_check.py <paper.json> --blueprint <blueprint.json> --json   # 供流水线调用
```

退出码 0 可导出；1 有 ERROR；2 输入文件不存在或 JSON 无法解析。

- **ERROR**（E1–E8）：分值合计与总分不符、每格题数或单题分值与细目表不符、缺答案或答案字母不在选项中、主观题给分点缺失或合计不符、题号重复或不连续、知识点不在细目表中、必填字段缺失
- **WARN**（W1–W5）：某答案字母占比超 40%、连续 4 题同一答案、题干高度相似、选项重复、「以上都对」等禁用选项

每条提示带代码与题号，完整规则见 [试卷格式](references/paper-format.md)。

## 交付物

`export_paper.py` 导出前自动核对，有 ERROR 拒绝导出（`--force` 可强制，但会提示）。

| 产物 | office 格式 | text 格式 | 内容 |
|---|---|---|---|
| 试卷 | `试卷.docx` | `试卷.md` | 卷头（学科、时间、满分、姓名栏），各大题题数与分值、答题说明、题干与选项；不含答案 |
| 参考答案与评分标准 | `参考答案与评分标准.docx` | `参考答案与评分标准.md` | 每题答案；主观题逐条给分点与分值；解析 |
| 双向细目表 | `双向细目表.xlsx` | `双向细目表.csv` | 逐题登记（题号、大题、题型、知识点、难度、分值）+ 难度与知识点分值占比汇总 |

格式选择：`--format auto`（默认）有 `python-docx` 出 docx、有 `openpyxl` 出 xlsx，缺哪个就把对应产物降级为 md / csv 并提示安装命令；`--format office` 缺库直接报错（退出码 3）；`--format text` 始终输出 md / csv（csv 带 BOM，Excel 可直接打开）。

## 使用示例

**示例 1：初中数学单元测验**
用户给出「八年级下册二次根式一章、45 分钟、100 分」。流程：拆出 5 个知识点建细目表 → 跑脚本发现分值差 8 分、难度配比偏差 → 修正后脚本 0 ERROR → 用户确认 → 按 20 题结构命题写 paper.json → `paper_check` 发现第 18 题给分点合计 9 分、本题 10 分，补一个给分点 → 0 ERROR → `export_paper` 导出三件交付物。

**示例 2：企业入职培训考核**
用户提供 100 题存量题库与考核要求。流程：先建 40 题细目表 → 脚本校验通过 → 从题库抽取匹配题、缺口部分补写 → 组卷 → 评分标准。

**示例 3：脚本发现难度偏差**
脚本输出「较难题占比 30%，超过 25% 上限」。回改方案：把 2 道较难题调为中档，或增加 1-2 道基础题拉低占比，修正后重新跑脚本确认。

## 审核口径

组卷完成后按以下口径逐项自查：

- 每题均标注考查知识点与难度层级，与细目表逐题对应、无遗漏无错位
- 答案唯一性检查：选择题干扰项对应真实常见错误且只有一个最佳答案
- 分值合计、题数、单题分值、答案与给分点完整性（`paper_check.py` 已核对）
- 题干无歧义、无争议，不出现题干暗示或题目间互相泄露答案
- 无超纲题：逐题对照圈定的考查范围
- 时长匹配：按答题时间估算核对总题量

## 限制与注意事项

- 三个脚本只核对结构与一致性（分值、题数、答案格式、给分点合计、选项分布），不判断题目的正确性与教学质量，答案是否正确、题目是否适切仍需人工审核
- 难度标签由命题者标注，脚本只核对标签与细目表一致，不评估题目实际难度
- docx / xlsx 为基础排版（标题、段落、表格），复杂公式与图形需在 Word 中补充调整
- 难度层级基于经验判断，需经实测（班级通过率、考核得分率）校准后修订细目表
- 本技能产出是待审稿件，正式使用前须经使用者审核签发
