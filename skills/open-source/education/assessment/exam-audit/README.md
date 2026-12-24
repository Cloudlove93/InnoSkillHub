# exam-audit

**状态**：`high_quality_candidate`（抓取/筛选候选；不是质量评分、不是 Bench、不是 verified/recommended）<br>
**领域**：教育 / 出题 / 作业 / 测评<br>
**收录类别**：第三类：开源溯源 · **按原许可证使用**<br>
**受众**：teacher<br>
**输出格式**：other · **可编辑性**：unknown<br>
**许可**：MIT（已保留独立 LICENSE/COPYING 文件）<br>
**规范**：standard · **安全**：pass · **静态质量**：pass<br>
**候选排序信号**：`0.770`（不是质量分）

## 使用场景

出题 / 作业 / 测评：只读检查一个已生成的备考工作区是否健康并报告问题，默认不做任何修改。核对 .ingest 原材料版本、 内容单元、接管队列与派生产物完整性，以及 wiki、题库、视觉证据、计划和进度的一致性。当用户怀疑 工作区有问题、建库 readiness 被阻断、或想在开始复习前体检时使用。

只读检查一个已生成的备考工作区是否健康并报告问题，默认不做任何修改。核对 .ingest 原材料版本、 内容单元、接管队列与派生产物完整性，以及 wiki、题库、视觉证据、计划和进度的一致性。当用户怀疑 工作区有问题、建库 readiness 被阻断、或想在开始复习前体检时使用。

## 来源与许可

- 原仓库：`ZeKaiNie/universal-examprep-skill`
- 仓库内路径：`full/skills/exam-audit`
- 固定 commit：`5a9e16c03e220d5d1a1e8117509a75950f86dccb`
- 来源链接：<https://github.com/ZeKaiNie/universal-examprep-skill/tree/5a9e16c03e220d5d1a1e8117509a75950f86dccb/full/skills/exam-audit>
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
| gate_strength | 1.000 | 0.22 |
| source_authority | 0.500 | 0.22 |
| freshness | 0.953 | 0.11 |
| repo_signal | 0.570 | 0.17 |
| education_deliverable | 0.850 | 0.28 |

> 该候选排序只用于教育候选目录展示（来源权威、更新、门禁、平台热度、仓库信号、教育交付物匹配）；本阶段未做 LLM rubric、Bench 或最终质量评分。它不参与全平台总榜。

## 其它文件

- [`provenance.json`](provenance.json) · [`source/`](source/) · [`licenses/`](licenses/)

> 目录生成时间：`2026-12-24T03:03:22.202358+00:00`。第三方内容版权归原作者，按原许可证使用。
