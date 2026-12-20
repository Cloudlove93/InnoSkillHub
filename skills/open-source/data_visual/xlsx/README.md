# xlsx

**类别**：数据 / 表格 / 图表  
**收录类别**：第三类：开源溯源 · **按原许可证使用**  
**受众**：both  
**输出格式**：xlsx · **可编辑性**：unknown  
**许可**：Apache-2.0 · **规范**：standard  
**抓取信号分**：`0.813`（不是质量分）

## 使用场景

数据 / 表格 / 图表：Use this skill any time a spreadsheet file is the primary input or output. This means any task where the user wants to: open, read, edit, or fix an existing .xlsx, .xlsm, .xltx, .csv, or .tsv file (e.g., adding columns,

Use this skill any time a spreadsheet file is the primary input or output. This means any task where the user wants to: open, read, edit, or fix an existing .xlsx, .xlsm, .xltx, .csv, or .tsv file (e.g., adding columns, computing formulas, formatting, charting, cleaning messy data); create a new spreadsheet from scratch or from other data sources; or convert between tabular file formats. Trigger especially when the user references a spreadsheet file by name or path — even casually (like "the xlsx in my downloads") — and wants something done to it or produced from it. Also trigger for cleaning or restructuring messy tabular data files (malformed rows, misplaced headers, junk data) into proper spreadsheets. The deliverable must be a spreadsheet file. Do NOT trigger when the primary deliverable is a Word document, HTML report, standalone Python script, database pipeline, or Google Sheets API integration, even if tabular data is involved.

## 来源与许可

- 原仓库：`anthropics/skills`
- 仓库内路径：`skills/xlsx`
- 固定 commit：`c82f95bc9d46711013adb11f692bcd915f559ce0`
- 来源链接：<https://github.com/anthropics/skills/tree/c82f95bc9d46711013adb11f692bcd915f559ce0/skills/xlsx>
- 作者/组织：anthropics
- 许可：Apache-2.0
- 许可证文件：`licenses/package/LICENSE.txt`、`licenses/upstream/skills/xlsx/LICENSE.txt`、`licenses/README.md`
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
| education_fit | 0.650 | 0.45 |
| source_authority | 1.000 | 0.15 |
| freshness | 0.995 | 0.15 |
| gate_strength | 0.900 | 0.10 |
| repo_signal | 1.000 | 0.05 |

> 信号分只用于目录排序（来源权威、教育匹配、更新、门禁、仓库信号、平台热度可见）。本阶段未做 LLM rubric、Bench 或最终质量评分；它不是“质量认证”。

## 其它文件

- [`provenance.json`](provenance.json) · [`source/`](source/) · [`licenses/`](licenses/)

> 目录生成时间：`2026-12-20T05:48:57.066225+00:00`。第三方内容版权归原作者，按原许可证使用。
