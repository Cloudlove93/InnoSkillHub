# docx

**类别**：文档处理  
**收录类别**：第三类：开源溯源 · **按原许可证使用**  
**受众**：both  
**输出格式**：docx · **可编辑性**：unknown  
**许可**：Apache-2.0 · **规范**：standard  
**抓取信号分**：`0.846`（不是质量分）

## 使用场景

文档处理：Use this skill whenever the user wants to create, read, edit, or manipulate Word documents (.docx files) or Word templates (.dotx files). Triggers include: any mention of 'Word doc', 'word document', '.docx', '.dotx', or

Use this skill whenever the user wants to create, read, edit, or manipulate Word documents (.docx files) or Word templates (.dotx files). Triggers include: any mention of 'Word doc', 'word document', '.docx', '.dotx', or requests to produce professional documents with formatting like tables of contents, headings, page numbers, or letterheads. Also use when extracting or reorganizing content from .docx or .dotx files, inserting or replacing images in documents, performing find-and-replace in Word files, working with tracked changes or comments, or converting content into a polished Word document. If the user asks for a 'report', 'memo', 'letter', 'template', or similar deliverable as a Word or .docx file, use this skill. Do NOT use for PDFs, spreadsheets, Google Docs, or general coding tasks unrelated to document generation.

## 来源与许可

- 原仓库：`anthropics/skills`
- 仓库内路径：`skills/docx`
- 固定 commit：`c82f95bc9d46711013adb11f692bcd915f559ce0`
- 来源链接：<https://github.com/anthropics/skills/tree/c82f95bc9d46711013adb11f692bcd915f559ce0/skills/docx>
- 作者/组织：anthropics
- 许可：Apache-2.0
- 许可证文件：`licenses/package/LICENSE.txt`、`licenses/upstream/skills/docx/LICENSE.txt`、`licenses/README.md`
- 源码目录：[`source/`](source/)

## 抓取信号与门禁

| 项目 | 值 |
|---|---|
| 来源层级 | T1_official_benchmark |
| authority | official_org |
| repo stars（仓库级） | 209958 |
| 更新天数 / 窗口 | 2 / 365 |
| 平台下载/安装 | [] |
| spec / license / security / static | {"spec_valid": "pass", "license_clear": "pass", "security_pass": "pass", "static_quality_pass": "pass"} |

| 信号分量 | 归一化值 | 权重 |
|---|---:|---:|
| education_fit | 0.650 | 0.35 |
| source_authority | 1.000 | 0.20 |
| freshness | 0.995 | 0.15 |
| gate_strength | 0.900 | 0.15 |
| repo_signal | 1.000 | 0.05 |

> 信号分只用于目录排序（来源权威、教育匹配、更新、门禁、仓库信号、平台热度可见）。本阶段未做 LLM rubric、Bench 或最终质量评分；它不是“质量认证”。

## 其它文件

- [`provenance.json`](provenance.json) · [`source/`](source/) · [`licenses/`](licenses/)

> 目录生成时间：`2026-12-20T05:48:57.066225+00:00`。第三方内容版权归原作者，按原许可证使用。
