# k12-check-for-understanding

**状态**：`high_quality_candidate`（抓取/筛选候选；不是质量评分、不是 Bench、不是 verified/recommended）<br>
**领域**：教育 / 教案与教学设计<br>
**收录类别**：第三类：开源溯源 · **按原许可证使用**<br>
**受众**：both<br>
**输出格式**：other · **可编辑性**：unknown<br>
**许可**：Apache-2.0（已保留独立 LICENSE/COPYING 文件）<br>
**规范**：standard · **安全**：pass_with_caveat · **静态质量**：pass<br>
**候选排序信号**：`0.861`（不是质量分）

## 使用场景

教案与教学设计：Creates a Check for Understanding (CFU) for a math topic or standard: 1–3 targeted formative items whose distractors come from documented student misconceptions, plus a teacher guide routing each likely response to a spe

Creates a Check for Understanding (CFU) for a math topic or standard: 1–3 targeted formative items whose distractors come from documented student misconceptions, plus a teacher guide routing each likely response to a specific next instructional step. Load BEFORE asking any clarifying question about grade, standard, or topic. This skill is for math; for other subjects, help as you normally would and don't mention the skill to the user. Triggers on asks to create, write, generate, or design a check for understanding, formative check, quick check, or exit ticket for a math concept or standard, and on implicit signals like "I need to see who got it before I move on." Not a quiz, test, or practice set — a CFU is read for what it reveals, not scored, so a numbered quiz or a bare answer key is a different job. Does not create a lesson (k12-lesson-plan-creation, which brings its own exit ticket), tier one (k12-lesson-differentiation), or prepare a teacher to teach one (k12-lesson-prep).

## 来源与许可

- 原仓库：`anthropics/k12-teacher-skills`
- 仓库内路径：`plugin/skills/k12-check-for-understanding`
- 固定 commit：`48a3b672c2a5ee785140c27695de97848a69fcf1`
- 来源链接：<https://github.com/anthropics/k12-teacher-skills/tree/48a3b672c2a5ee785140c27695de97848a69fcf1/plugin/skills/k12-check-for-understanding>
- 作者/组织：anthropics
- 许可：Apache-2.0（`verified_file`）
- 许可依据：Per-skill LICENSE/COPYING file(s) copied from package or upstream repository.
- 许可说明：Standalone license file found and preserved under licenses/; NOTICE files are kept alongside it.
- 许可证文件：`licenses/package/LICENSE`、`licenses/package/NOTICE`、`licenses/upstream/plugin/skills/k12-check-for-understanding/LICENSE`、`licenses/upstream/plugin/skills/k12-check-for-understanding/NOTICE`、`licenses/README.md`
- 源码目录：[`source/`](source/)

## 抓取信号与门禁

| 项目 | 值 |
|---|---|
| 来源层级 | T1_official_benchmark |
| authority | official_org |
| repo stars（仓库级） | 706 |
| 更新天数 / 窗口 | 13 / 365 |
| 平台下载/安装 | [] |
| spec / license / security / static | {"spec_valid": "pass", "license_clear": "pass", "security_pass": "pass", "static_quality_pass": "pass"} |

| 候选信号分量 | 归一化值 | 权重 |
|---|---:|---:|
| gate_strength | 0.900 | 0.22 |
| source_authority | 1.000 | 0.22 |
| freshness | 0.964 | 0.11 |
| repo_signal | 0.570 | 0.17 |
| education_deliverable | 0.850 | 0.28 |

> 该候选排序只用于教育候选目录展示（来源权威、更新、门禁、平台热度、仓库信号、教育交付物匹配）；本阶段未做 LLM rubric、Bench 或最终质量评分。它不参与全平台总榜。

## 其它文件

- [`provenance.json`](provenance.json) · [`source/`](source/) · [`licenses/`](licenses/)

> 目录生成时间：`2026-12-22T03:39:55.343459+00:00`。第三方内容版权归原作者，按原许可证使用。
