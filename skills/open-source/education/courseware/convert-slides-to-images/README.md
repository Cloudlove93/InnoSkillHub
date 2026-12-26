# convert-slides-to-images

**状态**：`high_quality_candidate`（抓取/筛选候选；不是质量评分、不是 Bench、不是 verified/recommended）<br>
**领域**：教育 / 课件 / PPT<br>
**收录类别**：第三类：开源溯源 · **按原许可证使用**<br>
**受众**：both<br>
**输出格式**：image · **可编辑性**：image_only<br>
**许可**：MIT（已保留独立 LICENSE/COPYING 文件）<br>
**规范**：standard · **安全**：pass · **静态质量**：pass<br>
**候选排序信号**：`0.599`（不是质量分）

## 使用场景

课件 / PPT：Convert a PDF file into individual PNG images, one per page/slide. Uses poppler's pdftoppm command. Output files are named slide_1.png, slide_2.png, etc. USE FOR: convert PDF to images, split slides into PNGs, extract sl

Convert a PDF file into individual PNG images, one per page/slide. Uses poppler's pdftoppm command. Output files are named slide_1.png, slide_2.png, etc. USE FOR: convert PDF to images, split slides into PNGs, extract slide images from PDF.

## 来源与许可

- 原仓库：`pamelafox/presentation-skills`
- 仓库内路径：`skills/convert-slides-to-images`
- 固定 commit：`bf3c70946541814a62a240f12293de39f1858875`
- 来源链接：<https://github.com/pamelafox/presentation-skills/tree/bf3c70946541814a62a240f12293de39f1858875/skills/convert-slides-to-images>
- 作者/组织：pamelafox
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
| repo stars（仓库级） | 132 |
| 更新天数 / 窗口 | 45 / 365 |
| 平台下载/安装 | [] |
| spec / license / security / static | {"spec_valid": "pass", "license_clear": "pass", "security_pass": "pass", "static_quality_pass": "pass"} |

| 候选信号分量 | 归一化值 | 权重 |
|---|---:|---:|
| gate_strength | 1.000 | 0.22 |
| source_authority | 0.500 | 0.22 |
| freshness | 0.877 | 0.11 |
| repo_signal | 0.425 | 0.17 |
| education_deliverable | 0.350 | 0.28 |

> 该候选排序只用于教育候选目录展示（来源权威、更新、门禁、平台热度、仓库信号、教育交付物匹配）；本阶段未做 LLM rubric、Bench 或最终质量评分。它不参与全平台总榜。

## 其它文件

- [`provenance.json`](provenance.json) · [`source/`](source/) · [`licenses/`](licenses/)

> 目录生成时间：`2026-12-26T02:52:16.870190+00:00`。第三方内容版权归原作者，按原许可证使用。
