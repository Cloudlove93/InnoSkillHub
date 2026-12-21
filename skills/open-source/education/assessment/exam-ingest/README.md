# exam-ingest

**状态**：`high_quality_candidate`（抓取/筛选候选；不是质量评分、不是 Bench、不是 verified/recommended）  
**领域**：教育 / 出题 / 作业 / 测评  
**收录类别**：第三类：开源溯源 · **按原许可证使用**  
**受众**：student  
**输出格式**：pptx, docx, pdf, xlsx, image · **可编辑性**：unknown  
**许可**：MIT（已保留独立 LICENSE/COPYING 文件）  
**规范**：standard · **安全**：pass · **静态质量**：pass  
**候选排序信号**：`0.797`（不是质量分）

## 使用场景

出题 / 作业 / 测评：从学生上传的课件/大纲/老师勾的重点/真题，一键初始化并验证备考工作区：解析 PDF、DOCX、PPTX、 XLSX、常见独立图片与 txt/md，建立分章节 LLM Wiki、标准题库、结构化接管队列与进度状态；仅在 Python 确实无法运行时 明确降级为手动写盘。当工作区尚未建立、资料发生变化、或建库 readiness 被阻断时使用。

从学生上传的课件/大纲/老师勾的重点/真题，一键初始化并验证备考工作区：解析 PDF、DOCX、PPTX、 XLSX、常见独立图片与 txt/md，建立分章节 LLM Wiki、标准题库、结构化接管队列与进度状态；仅在 Python 确实无法运行时 明确降级为手动写盘。当工作区尚未建立、资料发生变化、或建库 readiness 被阻断时使用。

## 来源与许可

- 原仓库：`ZeKaiNie/universal-examprep-skill`
- 仓库内路径：`full/skills/exam-ingest`
- 固定 commit：`5a9e16c03e220d5d1a1e8117509a75950f86dccb`
- 来源链接：<https://github.com/ZeKaiNie/universal-examprep-skill/tree/5a9e16c03e220d5d1a1e8117509a75950f86dccb/full/skills/exam-ingest>
- 作者/组织：ZeKaiNie
- 许可：MIT（`verified_file`）
- 许可依据：Per-skill LICENSE/COPYING file(s) copied from package or upstream repository.
- 许可说明：Standalone license file found and preserved under licenses/; NOTICE files are kept alongside it.
- 许可证文件：`licenses/upstream/LICENSE`、`licenses/upstream/full/LICENSE`、`licenses/README.md`
- 源码目录：[`source/`](source/)

## 抓取信号与门禁

| 项目 | 值 |
|---|---|
| 来源层级 | T3_high_star_repo |
| authority | community |
| repo stars（仓库级） | 706 |
| 更新天数 / 窗口 | 17 / 365 |
| 平台下载/安装 | [] |
| spec / license / security / static | {"spec_valid": "pass", "license_clear": "pass", "security_pass": "pass", "static_quality_pass": "pass"} |

| 候选信号分量 | 归一化值 | 权重 |
|---|---:|---:|
| gate_strength | 1.000 | 0.29 |
| source_authority | 0.500 | 0.24 |
| freshness | 0.953 | 0.24 |
| repo_signal | 0.570 | 0.12 |
| education_deliverable | 0.800 | 0.12 |

> 该候选排序只用于教育候选目录展示（来源权威、更新、门禁、平台热度、仓库信号、教育交付物匹配）；本阶段未做 LLM rubric、Bench 或最终质量评分。它不参与全平台总榜。

## 其它文件

- [`provenance.json`](provenance.json) · [`source/`](source/) · [`licenses/`](licenses/)

> 目录生成时间：`2026-12-21T16:50:36.316075+00:00`。第三方内容版权归原作者，按原许可证使用。
