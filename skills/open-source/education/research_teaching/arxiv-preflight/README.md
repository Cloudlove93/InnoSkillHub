# arxiv-preflight

**状态**：`high_quality_candidate`（抓取/筛选候选；不是质量评分、不是 Bench、不是 verified/recommended）<br>
**领域**：教育 / 教研与教育科研<br>
**收录类别**：第三类：开源溯源 · **按原许可证使用**<br>
**受众**：teacher<br>
**输出格式**：other · **可编辑性**：unknown<br>
**许可**：MIT（已保留独立 LICENSE/COPYING 文件）<br>
**规范**：standard · **安全**：pass_with_caveat · **静态质量**：pass<br>
**候选排序信号**：`0.652`（不是质量分）

## 使用场景

教研与教育科研：Run a submission-readiness preflight on a manuscript before arXiv upload. Use when the user is preparing an arXiv submission, asks to check a paper before uploading, mentions hallucinated or fake references, leftover LLM

Run a submission-readiness preflight on a manuscript before arXiv upload. Use when the user is preparing an arXiv submission, asks to check a paper before uploading, mentions hallucinated or fake references, leftover LLM meta-comments / prompts in text, placeholder data (TODO, TBD, XX%), AI-use disclosure, scholarly integrity, research integrity, or arXiv moderation risk — even if they don't say "preflight". Also trigger on phrases like "check my paper before arXiv", "verify my references", "scan for AI artifacts", "scan for LLM residue", "is my submission ready", or "review .tex/.bib before submit".

## 来源与许可

- 原仓库：`aipoch/medical-research-skills`
- 仓库内路径：`awesome-med-research-skills/Academic Writing/arxiv-preflight`
- 固定 commit：`e12621d6a3bdc8ef2def65d467bcf0590cbf761a`
- 来源链接：<https://github.com/aipoch/medical-research-skills/tree/e12621d6a3bdc8ef2def65d467bcf0590cbf761a/awesome-med-research-skills/Academic Writing/arxiv-preflight>
- 作者/组织：aipoch
- 许可：MIT（`verified_file`）
- 许可依据：Per-skill LICENSE/COPYING file(s) copied from package or upstream repository.
- 许可说明：Standalone license file found and preserved under licenses/; NOTICE files are kept alongside it.
- 许可证文件：`licenses/upstream/LICENSE`、`licenses/README.md`
- 源码目录：[`source/`](source/)

## 抓取信号与门禁

| 项目 | 值 |
|---|---|
| 来源层级 | T3_high_star_repo |
| authority | known_maintainer |
| repo stars（仓库级） | 2165 |
| 更新天数 / 窗口 | 31 / 120 |
| 平台下载/安装 | [{"platform": "modelscope", "platform_id": "OpenScientificSkills/arxiv-preflight", "downloads": 949, "installs": null, "installs_yesterday": null, "install_change": null, "weekly_installs": null, "stars": null, "raw_rank": 375, "raw_rank_metric": "computed downloads descending from ModelScope public catalog", "listing_at": "2026-12-21T17:38:58.528950+00:00"}, {"platform": "modelscope", "platform_id": "OpenScientificSkills/arxiv-preflight", "downloads": 949, "installs": null, "installs_yesterday": null, "install_change": null, "weekly_installs": null, "stars": null, "raw_rank": 375, "raw_rank_metric": "computed downloads descending from ModelScope public catalog", "listing_at": "2026-12-21T17:38:58.528950+00:00"}, {"platform": "modelscope", "platform_id": "OpenScientificSkills/arxiv-preflight", "downloads": 949, "installs": null, "installs_yesterday": null, "install_change": null, "weekly_installs": null, "stars": null, "raw_rank": 375, "raw_rank_metric": "computed downloads descending from ModelScope public catalog", "listing_at": "2026-12-21T17:38:58.528950+00:00"}, {"platform": "modelscope", "platform_id": "OpenScientificSkills/arxiv-preflight", "downloads": 949, "installs": null… |
| spec / license / security / static | {"spec_valid": "pass", "license_clear": "pass", "security_pass": "pass", "static_quality_pass": "pass"} |

| 候选信号分量 | 归一化值 | 权重 |
|---|---:|---:|
| gate_strength | 0.900 | 0.20 |
| source_authority | 0.750 | 0.20 |
| freshness | 0.742 | 0.10 |
| skill_popularity | 0.425 | 0.10 |
| repo_signal | 0.667 | 0.15 |
| education_deliverable | 0.420 | 0.25 |

> 该候选排序只用于教育候选目录展示（来源权威、更新、门禁、平台热度、仓库信号、教育交付物匹配）；本阶段未做 LLM rubric、Bench 或最终质量评分。它不参与全平台总榜。

## 其它文件

- [`provenance.json`](provenance.json) · [`source/`](source/) · [`licenses/`](licenses/)

> 目录生成时间：`2026-12-23T03:03:34.729084+00:00`。第三方内容版权归原作者，按原许可证使用。
