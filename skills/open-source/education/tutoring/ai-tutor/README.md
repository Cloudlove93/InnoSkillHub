# ai-tutor

**状态**：`high_quality_candidate`（抓取/筛选候选；不是质量评分、不是 Bench、不是 verified/recommended）<br>
**领域**：教育 / 辅导与答疑<br>
**收录类别**：第三类：开源溯源 · **按原许可证使用**<br>
**受众**：student<br>
**输出格式**：pdf · **可编辑性**：unknown<br>
**许可**：MIT（已保留独立 LICENSE/COPYING 文件）<br>
**规范**：standard · **安全**：pass · **静态质量**：pass<br>
**候选排序信号**：`0.756`（不是质量分）

## 使用场景

辅导与答疑：A study agent for the user's own materials (notes, PDFs, slides, transcripts in a folder) that works toward their exam date. It prepares a chapter path where every point quotes the file, teaches it, asks before it tells,

A study agent for the user's own materials (notes, PDFs, slides, transcripts in a folder) that works toward their exam date. It prepares a chapter path where every point quotes the file, teaches it, asks before it tells, tracks what is Mastered by rule, plans each day, and acts on what the user says (add or move an exam, change what it covers, make a quiz or flashcards) through a registry of functions with four permission levels, showing a confirm card before any change. Use when the user runs /ai-tutor, asks to study or be quizzed on their files, asks what to study today, how far they are from an exam, or asks the tutor to set something up.

## 来源与许可

- 原仓库：`lynote-ai/ai-study-agent`
- 仓库内路径：`skills/ai-tutor`
- 固定 commit：`b3eb53e690e30ce166ef1077a28ebbafeefaebf6`
- 来源链接：<https://github.com/lynote-ai/ai-study-agent/tree/b3eb53e690e30ce166ef1077a28ebbafeefaebf6/skills/ai-tutor>
- 作者/组织：lynote-ai
- 许可：MIT（`verified_file`）
- 许可依据：Per-skill LICENSE/COPYING file(s) copied from package or upstream repository.
- 许可说明：Standalone license file found and preserved under licenses/; NOTICE files are kept alongside it.
- 许可证文件：`licenses/upstream/LICENSE`、`licenses/README.md`
- 源码目录：[`source/`](source/)

## 抓取信号与门禁

| 项目 | 值 |
|---|---|
| 来源层级 | T3_high_star_repo |
| authority | community |
| repo stars（仓库级） | 514 |
| 更新天数 / 窗口 | 3 / 365 |
| 平台下载/安装 | [] |
| spec / license / security / static | {"spec_valid": "pass", "license_clear": "pass", "security_pass": "pass", "static_quality_pass": "pass"} |

| 候选信号分量 | 归一化值 | 权重 |
|---|---:|---:|
| gate_strength | 1.000 | 0.22 |
| source_authority | 0.500 | 0.22 |
| freshness | 0.992 | 0.11 |
| repo_signal | 0.542 | 0.17 |
| education_deliverable | 0.800 | 0.28 |

> 该候选排序只用于教育候选目录展示（来源权威、更新、门禁、平台热度、仓库信号、教育交付物匹配）；本阶段未做 LLM rubric、Bench 或最终质量评分。它不参与全平台总榜。

## 其它文件

- [`provenance.json`](provenance.json) · [`source/`](source/) · [`licenses/`](licenses/)

> 目录生成时间：`2026-12-25T03:15:59.188822+00:00`。第三方内容版权归原作者，按原许可证使用。
