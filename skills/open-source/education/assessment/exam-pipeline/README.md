# exam-pipeline

**状态**：`high_quality_candidate`（抓取/筛选候选；不是质量评分、不是 Bench、不是 verified/recommended）<br>
**领域**：教育 / 出题 / 作业 / 测评<br>
**收录类别**：第三类：开源溯源 · **按原许可证使用**<br>
**受众**：teacher<br>
**输出格式**：other · **可编辑性**：unknown<br>
**许可**：MIT（已保留独立 LICENSE/COPYING 文件）<br>
**规范**：standard · **安全**：pass · **静态质量**：pass<br>
**候选排序信号**：`0.692`（不是质量分）

## 使用场景

出题 / 作业 / 测评：高校期末试卷后半程全流程辅助：试卷审核（A/B 卷等价性、知识点覆盖、难度分值匹配、歧义与答案唯一性、题目间相互提示）、参考答案与评分细则（rubric）、考后成绩分析（得分率/区分度/分数段分布，逐题改进建议）、归档材料（试卷审批表、试卷分析报告、平时分依据表）。当教师说「审核这套试卷」「帮我审一下 AB 卷是不是等值」「出评分细则」「这题怎么给分才公平」「考后成绩分析」「帮我算一下每道题的区分度」「这题是不是太简单了」「写试卷分析报

高校期末试卷后半程全流程辅助：试卷审核（A/B 卷等价性、知识点覆盖、难度分值匹配、歧义与答案唯一性、题目间相互提示）、参考答案与评分细则（rubric）、考后成绩分析（得分率/区分度/分数段分布，逐题改进建议）、归档材料（试卷审批表、试卷分析报告、平时分依据表）。当教师说「审核这套试卷」「帮我审一下 AB 卷是不是等值」「出评分细则」「这题怎么给分才公平」「考后成绩分析」「帮我算一下每道题的区分度」「这题是不是太简单了」「写试卷分析报告」「期末归档材料帮我整理一下」时使用。Triggers: 审核这套试卷、出评分细则、考后成绩分析、试卷归档材料、AB卷等值、区分度、得分率、试卷分析报告、参考答案、给分标准、平时分依据表、期末归档。

## 来源与许可

- 原仓库：`EtherealMingo/university-teacher-skills`
- 仓库内路径：`skills/exam-pipeline`
- 固定 commit：`7770729dae8226637355e78e2d0f5a10c2e52c49`
- 来源链接：<https://github.com/EtherealMingo/university-teacher-skills/tree/7770729dae8226637355e78e2d0f5a10c2e52c49/skills/exam-pipeline>
- 作者/组织：EtherealMingo
- 许可：MIT（`verified_file`）
- 许可依据：Per-skill LICENSE/COPYING file(s) copied from package or upstream repository.
- 许可说明：Standalone license file found and preserved under licenses/; NOTICE files are kept alongside it.
- 许可证文件：`licenses/upstream/LICENSE`、`licenses/README.md`
- 源码目录：[`source/`](source/)

## 抓取信号与门禁

| 项目 | 值 |
|---|---|
| 来源层级 | T4_long_tail |
| authority | community |
| repo stars（仓库级） | 26 |
| 更新天数 / 窗口 | 59 / None |
| 平台下载/安装 | [] |
| spec / license / security / static | {"spec_valid": "pass", "license_clear": "pass", "security_pass": "pass", "static_quality_pass": "pass"} |

| 候选信号分量 | 归一化值 | 权重 |
|---|---:|---:|
| gate_strength | 1.000 | 0.22 |
| source_authority | 0.500 | 0.22 |
| freshness | 0.672 | 0.11 |
| repo_signal | 0.286 | 0.17 |
| education_deliverable | 0.850 | 0.28 |

> 该候选排序只用于教育候选目录展示（来源权威、更新、门禁、平台热度、仓库信号、教育交付物匹配）；本阶段未做 LLM rubric、Bench 或最终质量评分。它不参与全平台总榜。

## 其它文件

- [`provenance.json`](provenance.json) · [`source/`](source/) · [`licenses/`](licenses/)

> 目录生成时间：`2026-12-24T03:03:22.202358+00:00`。第三方内容版权归原作者，按原许可证使用。
