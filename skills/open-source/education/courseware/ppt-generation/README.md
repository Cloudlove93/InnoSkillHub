# ppt-generation

**状态**：`high_quality_candidate`（抓取/筛选候选；不是质量评分、不是 Bench、不是 verified/recommended）<br>
**领域**：教育 / 课件 / PPT<br>
**收录类别**：第三类：开源溯源 · **按原许可证使用**<br>
**受众**：both<br>
**输出格式**：pptx, image · **可编辑性**：unknown<br>
**许可**：MIT（已保留独立 LICENSE/COPYING 文件）<br>
**规范**：standard · **安全**：pass · **静态质量**：pass<br>
**候选排序信号**：`0.833`（不是质量分）

## 使用场景

课件 / PPT：Use this skill when the user requests to generate, create, or make presentations (PPT/PPTX). Creates visually rich slides by generating images for each slide and composing them into a PowerPoint file.

Use this skill when the user requests to generate, create, or make presentations (PPT/PPTX). Creates visually rich slides by generating images for each slide and composing them into a PowerPoint file.

## 来源与许可

- 原仓库：`bytedance/deer-flow`
- 仓库内路径：`skills/public/ppt-generation`
- 固定 commit：`9e1a85a840da5a69efbdfef12a2a6254fcfb6e5e`
- 来源链接：<https://github.com/bytedance/deer-flow/tree/9e1a85a840da5a69efbdfef12a2a6254fcfb6e5e/skills/public/ppt-generation>
- 作者/组织：bytedance
- 许可：MIT（`verified_file`）
- 许可依据：Per-skill LICENSE/COPYING file(s) copied from package or upstream repository.
- 许可说明：Standalone license file found and preserved under licenses/; NOTICE files are kept alongside it.
- 许可证文件：`licenses/upstream/LICENSE`、`licenses/README.md`
- 源码目录：[`source/`](source/)

## 抓取信号与门禁

| 项目 | 值 |
|---|---|
| 来源层级 | T1_official_benchmark |
| authority | official_org |
| repo stars（仓库级） | 86674 |
| 更新天数 / 窗口 | 0 / 365 |
| 平台下载/安装 | [{"platform": "modelscope", "platform_id": "OpenScientificSkills/ppt-generation", "downloads": 1327, "installs": null, "installs_yesterday": null, "install_change": null, "weekly_installs": null, "stars": null, "raw_rank": 250, "raw_rank_metric": "computed downloads descending from ModelScope public catalog", "listing_at": "2026-12-21T17:38:58.528950+00:00"}, {"platform": "modelscope", "platform_id": "@bytedance/ppt-generation", "downloads": 2166, "installs": null, "installs_yesterday": null, "install_change": null, "weekly_installs": null, "stars": null, "raw_rank": 69, "raw_rank_metric": "catalog_default_order", "listing_at": "2026-12-19T09:30:31.951530+00:00"}, {"platform": "modelscope", "platform_id": "@bytedance/ppt-generation", "downloads": 2166, "installs": null, "installs_yesterday": null, "install_change": null, "weekly_installs": null, "stars": null, "raw_rank": 69, "raw_rank_metric": "catalog_default_order", "listing_at": "2026-12-19T10:45:28.250861+00:00"}, {"platform": "modelscope", "platform_id": "@bytedance/ppt-generation", "downloads": 2166, "installs": null, "installs_yesterday": null, "install_change": null, "weekly_installs": null, "stars": null, "raw_rank": 69, … |
| spec / license / security / static | {"spec_valid": "pass", "license_clear": "pass", "security_pass": "pass", "static_quality_pass": "pass"} |

| 候选信号分量 | 归一化值 | 权重 |
|---|---:|---:|
| gate_strength | 1.000 | 0.20 |
| source_authority | 1.000 | 0.20 |
| freshness | 1.000 | 0.10 |
| skill_popularity | 0.477 | 0.10 |
| repo_signal | 0.988 | 0.15 |
| education_deliverable | 0.550 | 0.25 |

> 该候选排序只用于教育候选目录展示（来源权威、更新、门禁、平台热度、仓库信号、教育交付物匹配）；本阶段未做 LLM rubric、Bench 或最终质量评分。它不参与全平台总榜。

## 其它文件

- [`provenance.json`](provenance.json) · [`source/`](source/) · [`licenses/`](licenses/)

> 目录生成时间：`2026-12-26T02:52:16.870190+00:00`。第三方内容版权归原作者，按原许可证使用。
