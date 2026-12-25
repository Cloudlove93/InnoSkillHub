# shenlun-dawenti

**状态**：`high_quality_candidate`（抓取/筛选候选；不是质量评分、不是 Bench、不是 verified/recommended）<br>
**领域**：教育 / 批改与反馈<br>
**收录类别**：第三类：开源溯源 · **按原许可证使用**<br>
**受众**：teacher<br>
**输出格式**：other · **可编辑性**：unknown<br>
**许可**：MIT（已保留独立 LICENSE/COPYING 文件）<br>
**规范**：standard · **安全**：pass_with_caveat · **静态质量**：pass<br>
**候选排序信号**：`0.716`（不是质量分）

## 使用场景

批改与反馈：申论大作文批改与训练：袁东体系（累进四类文评分、双主题 AB/ABC 型模板、 标题等式、开头 6 种写法、分论点 5 步走、结尾 3 步走），并含无题干时的通用文章评改模式。 **重要：用户只要涉及申论大作文——议论文、文章写作、自选角度作文，或提交作文要求 批改、评分、看有没有偏题、要范文——都必须使用本 skill。** 覆盖关键词：申论、大作文、议论文、文章写作、自选角度、范文、批改、评分、 立意、偏题、跑题、分论点、总论点、袁

申论大作文批改与训练：袁东体系（累进四类文评分、双主题 AB/ABC 型模板、 标题等式、开头 6 种写法、分论点 5 步走、结尾 3 步走），并含无题干时的通用文章评改模式。 **重要：用户只要涉及申论大作文——议论文、文章写作、自选角度作文，或提交作文要求 批改、评分、看有没有偏题、要范文——都必须使用本 skill。** 覆盖关键词：申论、大作文、议论文、文章写作、自选角度、范文、批改、评分、 立意、偏题、跑题、分论点、总论点、袁东、标题、开头、结尾、卷面分。 图片输入（作文照片）由 shenlun-router 处理。

## 来源与许可

- 原仓库：`coffe-d/Shenlun.skill`
- 仓库内路径：`skills/shenlun-dawenti`
- 固定 commit：`354341cdce1f357bb78c24f05a929a339cd7f4cf`
- 来源链接：<https://github.com/coffe-d/Shenlun.skill/tree/354341cdce1f357bb78c24f05a929a339cd7f4cf/skills/shenlun-dawenti>
- 作者/组织：coffe-d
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
| repo stars（仓库级） | 366 |
| 更新天数 / 窗口 | 90 / 365 |
| 平台下载/安装 | [] |
| spec / license / security / static | {"spec_valid": "pass", "license_clear": "pass", "security_pass": "pass", "static_quality_pass": "pass"} |

| 候选信号分量 | 归一化值 | 权重 |
|---|---:|---:|
| gate_strength | 0.900 | 0.22 |
| source_authority | 0.500 | 0.22 |
| freshness | 0.753 | 0.11 |
| repo_signal | 0.513 | 0.17 |
| education_deliverable | 0.850 | 0.28 |

> 该候选排序只用于教育候选目录展示（来源权威、更新、门禁、平台热度、仓库信号、教育交付物匹配）；本阶段未做 LLM rubric、Bench 或最终质量评分。它不参与全平台总榜。

## 其它文件

- [`provenance.json`](provenance.json) · [`source/`](source/) · [`licenses/`](licenses/)

> 目录生成时间：`2026-12-25T03:15:59.188822+00:00`。第三方内容版权归原作者，按原许可证使用。
