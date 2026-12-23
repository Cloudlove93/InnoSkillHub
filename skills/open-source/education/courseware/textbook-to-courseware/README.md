# textbook-to-courseware

**状态**：`high_quality_candidate`（抓取/筛选候选；不是质量评分、不是 Bench、不是 verified/recommended）<br>
**领域**：教育 / 课件 / PPT<br>
**收录类别**：第三类：开源溯源 · **按原许可证使用**<br>
**受众**：teacher<br>
**输出格式**：other · **可编辑性**：unknown<br>
**许可**：MIT（已保留独立 LICENSE/COPYING 文件）<br>
**规范**：standard · **安全**：pass · **静态质量**：pass<br>
**候选排序信号**：`0.670`（不是质量分）

## 使用场景

课件 / PPT：把教材（Markdown / OCR 稿 / 教案笔记）提取并结构化为问题牵引的教学课件大纲与幻灯片。适用于高校/职业教育备课、专业课课件制作、例题全量引入、知识点拆解与讲稿备注编写。触发场景：用户给一份教材 md/docx/扫描稿要求"做课件/PPT/教学幻灯片"、"例题全部纳入"、"按章节拆成讲义"、"把教案转成课件"。负责内容提取、问题树设计、页型映射、版式系统与成稿保真校验；底层幻灯片创建与 XML 写入配合 ppt 技能使用。

把教材（Markdown / OCR 稿 / 教案笔记）提取并结构化为问题牵引的教学课件大纲与幻灯片。适用于高校/职业教育备课、专业课课件制作、例题全量引入、知识点拆解与讲稿备注编写。触发场景：用户给一份教材 md/docx/扫描稿要求"做课件/PPT/教学幻灯片"、"例题全部纳入"、"按章节拆成讲义"、"把教案转成课件"。负责内容提取、问题树设计、页型映射、版式系统与成稿保真校验；底层幻灯片创建与 XML 写入配合 ppt 技能使用。

## 来源与许可

- 原仓库：`DongFFF/courseware-skills`
- 仓库内路径：`skills/textbook-to-courseware`
- 固定 commit：`b6c40eaff133a90854527698b141601f053e9cd0`
- 来源链接：<https://github.com/DongFFF/courseware-skills/tree/b6c40eaff133a90854527698b141601f053e9cd0/skills/textbook-to-courseware>
- 作者/组织：DongFFF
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
| repo stars（仓库级） | 0 |
| 更新天数 / 窗口 | 36 / 365 |
| 平台下载/安装 | [] |
| spec / license / security / static | {"spec_valid": "pass", "license_clear": "pass", "security_pass": "pass", "static_quality_pass": "pass"} |

| 候选信号分量 | 归一化值 | 权重 |
|---|---:|---:|
| gate_strength | 1.000 | 0.22 |
| source_authority | 0.500 | 0.22 |
| freshness | 0.901 | 0.11 |
| repo_signal | 0.000 | 0.17 |
| education_deliverable | 0.850 | 0.28 |

> 该候选排序只用于教育候选目录展示（来源权威、更新、门禁、平台热度、仓库信号、教育交付物匹配）；本阶段未做 LLM rubric、Bench 或最终质量评分。它不参与全平台总榜。

## 其它文件

- [`provenance.json`](provenance.json) · [`source/`](source/) · [`licenses/`](licenses/)

> 目录生成时间：`2026-12-23T03:03:34.729084+00:00`。第三方内容版权归原作者，按原许可证使用。
