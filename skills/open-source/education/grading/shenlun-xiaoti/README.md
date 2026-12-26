# shenlun-xiaoti

**状态**：`high_quality_candidate`（抓取/筛选候选；不是质量评分、不是 Bench、不是 verified/recommended）<br>
**领域**：教育 / 批改与反馈<br>
**收录类别**：第三类：开源溯源 · **按原许可证使用**<br>
**受众**：teacher<br>
**输出格式**：other · **可编辑性**：unknown<br>
**许可**：MIT（已保留独立 LICENSE/COPYING 文件）<br>
**规范**：standard · **安全**：pass · **静态质量**：pass<br>
**候选排序信号**：`0.739`（不是质量分）

## 使用场景

批改与反馈：申论小题批改与训练：归纳概括、综合分析、对策启示、公文写作，双视角参考作答 （小马哥版 + 白鹭版）并以阅卷人视角逐条评分。 **重要：用户只要涉及申论小题——概括题、分析题、对策题、公文题，或提交小题作答 要求批改、要参考答案、问某道小题怎么答——都必须使用本 skill。** 覆盖关键词：申论、小题、归纳概括、综合分析、对策题、启示题、公文写作、 倡议书、通知、报告、提纲、讲话稿、批改、评分、参考答案、采分点、 小马哥、白鹭、总括句

申论小题批改与训练：归纳概括、综合分析、对策启示、公文写作，双视角参考作答 （小马哥版 + 白鹭版）并以阅卷人视角逐条评分。 **重要：用户只要涉及申论小题——概括题、分析题、对策题、公文题，或提交小题作答 要求批改、要参考答案、问某道小题怎么答——都必须使用本 skill。** 覆盖关键词：申论、小题、归纳概括、综合分析、对策题、启示题、公文写作、 倡议书、通知、报告、提纲、讲话稿、批改、评分、参考答案、采分点、 小马哥、白鹭、总括句、概括词、分类归并。 图片输入（试卷照片、手写作答）由 shenlun-router 处理。

## 来源与许可

- 原仓库：`coffe-d/Shenlun.skill`
- 仓库内路径：`skills/shenlun-xiaoti`
- 固定 commit：`354341cdce1f357bb78c24f05a929a339cd7f4cf`
- 来源链接：<https://github.com/coffe-d/Shenlun.skill/tree/354341cdce1f357bb78c24f05a929a339cd7f4cf/skills/shenlun-xiaoti>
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
| gate_strength | 1.000 | 0.22 |
| source_authority | 0.500 | 0.22 |
| freshness | 0.753 | 0.11 |
| repo_signal | 0.513 | 0.17 |
| education_deliverable | 0.850 | 0.28 |

> 该候选排序只用于教育候选目录展示（来源权威、更新、门禁、平台热度、仓库信号、教育交付物匹配）；本阶段未做 LLM rubric、Bench 或最终质量评分。它不参与全平台总榜。

## 其它文件

- [`provenance.json`](provenance.json) · [`source/`](source/) · [`licenses/`](licenses/)

> 目录生成时间：`2026-12-26T02:52:16.870190+00:00`。第三方内容版权归原作者，按原许可证使用。
