# powerpoint-slides

**状态**：`high_quality_candidate`（抓取/筛选候选；不是质量评分、不是 Bench、不是 verified/recommended）<br>
**领域**：教育 / 课件 / PPT<br>
**收录类别**：第三类：开源溯源 · **按原许可证使用**<br>
**受众**：both<br>
**输出格式**：pptx · **可编辑性**：unknown<br>
**许可**：MIT（已保留独立 LICENSE/COPYING 文件）<br>
**规范**：standard · **安全**：pass · **静态质量**：pass<br>
**候选排序信号**：`0.584`（不是质量分）

## 使用场景

课件 / PPT：Create visually rich PowerPoint (.pptx) presentations from academic papers, research notes, or any content the user wants in slide format. Uses PptxGenJS + LaTeX formula rendering. Always use this skill when the user wan

Create visually rich PowerPoint (.pptx) presentations from academic papers, research notes, or any content the user wants in slide format. Uses PptxGenJS + LaTeX formula rendering. Always use this skill when the user wants PPT/PPTX output instead of Beamer/LaTeX slides. Trigger on: powerpoint, pptx, PPT, make a ppt, 做PPT, 做幻灯片, make slides (non-LaTeX), prepare a presentation (when context implies PPT), 做个报告, presentation slides, help me prepare a talk (when not Beamer), convert paper to slides (when PPT implied). Even if the user just says "make slides" or "做个演示" without specifying format, trigger this skill and ask whether they want PPT or Beamer — don't silently default to Beamer. Do NOT trigger on: beamer, latex slides, .tex files, tikz — those belong to the beamer skill.

## 来源与许可

- 原仓库：`Noi1r/powerpoint-skill`
- 仓库内路径：`powerpoint-slides`
- 固定 commit：`a39cd8cfba332741a96d52bebd2bb378b638364e`
- 来源链接：<https://github.com/Noi1r/powerpoint-skill/tree/a39cd8cfba332741a96d52bebd2bb378b638364e/powerpoint-slides>
- 作者/组织：Noi1r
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
| repo stars（仓库级） | 138 |
| 更新天数 / 窗口 | 279 / 365 |
| 平台下载/安装 | [] |
| spec / license / security / static | {"spec_valid": "pass", "license_clear": "pass", "security_pass": "pass", "static_quality_pass": "pass"} |

| 候选信号分量 | 归一化值 | 权重 |
|---|---:|---:|
| gate_strength | 1.000 | 0.22 |
| source_authority | 0.500 | 0.22 |
| freshness | 0.236 | 0.11 |
| repo_signal | 0.429 | 0.17 |
| education_deliverable | 0.550 | 0.28 |

> 该候选排序只用于教育候选目录展示（来源权威、更新、门禁、平台热度、仓库信号、教育交付物匹配）；本阶段未做 LLM rubric、Bench 或最终质量评分。它不参与全平台总榜。

## 其它文件

- [`provenance.json`](provenance.json) · [`source/`](source/) · [`licenses/`](licenses/)

> 目录生成时间：`2026-12-24T03:03:22.202358+00:00`。第三方内容版权归原作者，按原许可证使用。
