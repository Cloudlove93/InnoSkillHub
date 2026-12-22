# pdf

**状态**：`high_quality_candidate`（抓取/筛选候选；不是质量评分、不是 Bench、不是 verified/recommended）<br>
**领域**：教育 / 文档与讲义<br>
**收录类别**：第三类：开源溯源 · **按原许可证使用**<br>
**受众**：both<br>
**输出格式**：pdf · **可编辑性**：unknown<br>
**许可**：Apache-2.0（已保留独立 LICENSE/COPYING 文件）<br>
**规范**：standard · **安全**：pass_with_caveat · **静态质量**：pass<br>
**候选排序信号**：`0.811`（不是质量分）

## 使用场景

文档与讲义：Use this skill whenever the user wants to do anything with PDF files. This includes reading or extracting text/tables from PDFs, combining or merging multiple PDFs into one, splitting PDFs apart, rotating pages, adding w

Use this skill whenever the user wants to do anything with PDF files. This includes reading or extracting text/tables from PDFs, combining or merging multiple PDFs into one, splitting PDFs apart, rotating pages, adding watermarks, creating new PDFs, filling PDF forms, encrypting/decrypting PDFs, extracting images, and OCR on scanned PDFs to make them searchable. If the user mentions a .pdf file or asks to produce one, use this skill.

## 来源与许可

- 原仓库：`anthropics/skills`
- 仓库内路径：`skills/pdf`
- 固定 commit：`c82f95bc9d46711013adb11f692bcd915f559ce0`
- 来源链接：<https://github.com/anthropics/skills/tree/c82f95bc9d46711013adb11f692bcd915f559ce0/skills/pdf>
- 作者/组织：anthropics
- 许可：Apache-2.0（`verified_file`）
- 许可依据：Per-skill LICENSE/COPYING file(s) copied from package or upstream repository.
- 许可说明：Standalone license file found and preserved under licenses/; NOTICE files are kept alongside it.
- 许可证文件：`licenses/package/LICENSE.txt`、`licenses/upstream/skills/pdf/LICENSE.txt`、`licenses/README.md`
- 源码目录：[`source/`](source/)

## 抓取信号与门禁

| 项目 | 值 |
|---|---|
| 来源层级 | T1_official_benchmark |
| authority | official_org |
| repo stars（仓库级） | 210508 |
| 更新天数 / 窗口 | 3 / 365 |
| 平台下载/安装 | [{"platform": "skills_sh", "platform_id": "anthropics/skills/pdf", "downloads": null, "installs": 255285.0, "installs_yesterday": null, "install_change": null, "weekly_installs": null, "stars": null, "raw_rank": null, "raw_rank_metric": null, "listing_at": "2026-12-21T17:39:12.442503+00:00"}] |
| spec / license / security / static | {"spec_valid": "pass", "license_clear": "pass", "security_pass": "pass", "static_quality_pass": "pass"} |

| 候选信号分量 | 归一化值 | 权重 |
|---|---:|---:|
| gate_strength | 0.900 | 0.20 |
| source_authority | 1.000 | 0.20 |
| freshness | 0.992 | 0.10 |
| skill_popularity | 0.772 | 0.10 |
| repo_signal | 1.000 | 0.15 |
| education_deliverable | 0.420 | 0.25 |

> 该候选排序只用于教育候选目录展示（来源权威、更新、门禁、平台热度、仓库信号、教育交付物匹配）；本阶段未做 LLM rubric、Bench 或最终质量评分。它不参与全平台总榜。

## 其它文件

- [`provenance.json`](provenance.json) · [`source/`](source/) · [`licenses/`](licenses/)

> 目录生成时间：`2026-12-22T03:39:55.343459+00:00`。第三方内容版权归原作者，按原许可证使用。
