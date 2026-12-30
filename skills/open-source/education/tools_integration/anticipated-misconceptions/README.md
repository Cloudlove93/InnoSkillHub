# anticipated-misconceptions

**状态**：`high_quality_candidate`（抓取/筛选候选；不是质量评分、不是 Bench、不是 verified/recommended）<br>
**领域**：教育 / 教学工具与平台集成<br>
**收录类别**：第三类：开源溯源 · **按原许可证使用**<br>
**受众**：both<br>
**输出格式**：other · **可编辑性**：unknown<br>
**许可**：MIT（已保留独立 LICENSE/COPYING 文件）<br>
**规范**：standard · **安全**：pass · **静态质量**：pass<br>
**候选排序信号**：`0.662`（不是质量分）

## 使用场景

教学工具与平台集成：学生迷思预判助手。当语文教师需要预判学生在学习某篇课文、某个文言知识点、某类作文题、某类阅读理解题时可能产生的常见错误理解，并需要诊断性问题来让迷思浮出水面时触发。借鉴 Claude for Teachers 的 misconception anticipation 功能，聚焦语文教学特有的迷思（文言文/古诗文/作文/阅读理解），这是通用 AI 教学工具未覆盖的领域。This skill helps Chinese-language t

学生迷思预判助手。当语文教师需要预判学生在学习某篇课文、某个文言知识点、某类作文题、某类阅读理解题时可能产生的常见错误理解，并需要诊断性问题来让迷思浮出水面时触发。借鉴 Claude for Teachers 的 misconception anticipation 功能，聚焦语文教学特有的迷思（文言文/古诗文/作文/阅读理解），这是通用 AI 教学工具未覆盖的领域。This skill helps Chinese-language teachers anticipate common student misconceptions in classical Chinese, poetry appreciation, essay writing, and reading comprehension, with diagnostic questions to surface each one. Trigger on "学生常犯什么错""常见错误""迷思""misconception""易错点""学生容易怎么理解错""这篇课文学生会有什么问题""诊断性问题""暴露学生思维"。

## 来源与许可

- 原仓库：`ichangting/taotao-skills`
- 仓库内路径：`skills/anticipated-misconceptions`
- 固定 commit：`4d6f67f4d88bcabc1f4f1fd857e0d92e7fb67575`
- 来源链接：<https://github.com/ichangting/taotao-skills/tree/4d6f67f4d88bcabc1f4f1fd857e0d92e7fb67575/skills/anticipated-misconceptions>
- 作者/组织：ichangting
- 许可：MIT（`verified_file`）
- 许可依据：Per-skill LICENSE/COPYING file(s) copied from package or upstream repository.
- 许可说明：Standalone license file found and preserved under licenses/; NOTICE files are kept alongside it.
- 许可证文件：`licenses/upstream/LICENSE`、`licenses/upstream/NOTICE`、`licenses/README.md`
- 源码目录：[`source/`](source/)

## 抓取信号与门禁

| 项目 | 值 |
|---|---|
| 来源层级 | T4_long_tail |
| authority | community |
| repo stars（仓库级） | 33 |
| 更新天数 / 窗口 | 154 / 365 |
| 平台下载/安装 | [] |
| spec / license / security / static | {"spec_valid": "pass", "license_clear": "pass", "security_pass": "pass", "static_quality_pass": "pass"} |

| 候选信号分量 | 归一化值 | 权重 |
|---|---:|---:|
| gate_strength | 1.000 | 0.22 |
| source_authority | 0.500 | 0.22 |
| freshness | 0.578 | 0.11 |
| repo_signal | 0.306 | 0.17 |
| education_deliverable | 0.770 | 0.28 |

> 该候选排序只用于教育候选目录展示（来源权威、更新、门禁、平台热度、仓库信号、教育交付物匹配）；本阶段未做 LLM rubric、Bench 或最终质量评分。它不参与全平台总榜。

## 其它文件

- [`provenance.json`](provenance.json) · [`source/`](source/) · [`licenses/`](licenses/)

> 目录生成时间：`2026-12-30T04:09:52.208025+00:00`。第三方内容版权归原作者，按原许可证使用。
