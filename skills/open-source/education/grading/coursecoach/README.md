# coursecoach

**状态**：`high_quality_candidate`（抓取/筛选候选；不是质量评分、不是 Bench、不是 verified/recommended）<br>
**领域**：教育 / 批改与反馈<br>
**收录类别**：第三类：开源溯源 · **按原许可证使用**<br>
**受众**：teacher<br>
**输出格式**：other · **可编辑性**：unknown<br>
**许可**：Apache-2.0（已保留独立 LICENSE/COPYING 文件）<br>
**规范**：standard · **安全**：pass_with_caveat · **静态质量**：pass<br>
**候选排序信号**：`0.663`（不是质量分）

## 使用场景

批改与反馈：自适应学习助教，从零生成并持续运营一门可交互课程。适用于任意主题（编程、语言、乐器、会计、烘焙、考证等），不限于 AI/技术。当用户说「我想学 XX」「帮我做一个 XX 的课程 / 学习计划 / 学习路线」「/coursecoach」，或希望对已有课程出作业、批改作业、查看进度、调整大纲、补充某部分内容时使用。流程为：澄清方向与目标 → 给出方案让用户确认 → 联网搜索生成 Skill Graph 大纲、可交互课程主页与资料库 → 按需

自适应学习助教，从零生成并持续运营一门可交互课程。适用于任意主题（编程、语言、乐器、会计、烘焙、考证等），不限于 AI/技术。当用户说「我想学 XX」「帮我做一个 XX 的课程 / 学习计划 / 学习路线」「/coursecoach」，或希望对已有课程出作业、批改作业、查看进度、调整大纲、补充某部分内容时使用。流程为：澄清方向与目标 → 给出方案让用户确认 → 联网搜索生成 Skill Graph 大纲、可交互课程主页与资料库 → 按需出作业 → 按 rubric 批改并回写分数 → 据薄弱点与用户追问动态演化大纲 → 维护复习队列与导出教材。

## 来源与许可

- 原仓库：`Alamoooooooo/alamo-skills`
- 仓库内路径：`packages/coursecoach/coursecoach`
- 固定 commit：`2fc61aa93e90b63afdec9b72713cba9ee6b1eff3`
- 来源链接：<https://github.com/Alamoooooooo/alamo-skills/tree/2fc61aa93e90b63afdec9b72713cba9ee6b1eff3/packages/coursecoach/coursecoach>
- 作者/组织：Alamoooooooo
- 许可：Apache-2.0（`verified_file`）
- 许可依据：Per-skill LICENSE/COPYING file(s) copied from package or upstream repository.
- 许可说明：Standalone license file found and preserved under licenses/; NOTICE files are kept alongside it.
- 许可证文件：`licenses/upstream/LICENSE`、`licenses/README.md`
- 源码目录：[`source/`](source/)

## 抓取信号与门禁

| 项目 | 值 |
|---|---|
| 来源层级 | T4_long_tail |
| authority | community |
| repo stars（仓库级） | 12 |
| 更新天数 / 窗口 | 52 / None |
| 平台下载/安装 | [] |
| spec / license / security / static | {"spec_valid": "pass", "license_clear": "pass", "security_pass": "pass", "static_quality_pass": "pass"} |

| 候选信号分量 | 归一化值 | 权重 |
|---|---:|---:|
| gate_strength | 0.900 | 0.22 |
| source_authority | 0.500 | 0.22 |
| freshness | 0.711 | 0.11 |
| repo_signal | 0.223 | 0.17 |
| education_deliverable | 0.850 | 0.28 |

> 该候选排序只用于教育候选目录展示（来源权威、更新、门禁、平台热度、仓库信号、教育交付物匹配）；本阶段未做 LLM rubric、Bench 或最终质量评分。它不参与全平台总榜。

## 其它文件

- [`provenance.json`](provenance.json) · [`source/`](source/) · [`licenses/`](licenses/)

> 目录生成时间：`2026-12-22T05:33:44.280359+00:00`。第三方内容版权归原作者，按原许可证使用。
