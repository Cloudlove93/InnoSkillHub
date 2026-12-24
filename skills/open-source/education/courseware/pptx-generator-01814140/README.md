# pptx-generator

**状态**：`high_quality_candidate`（抓取/筛选候选；不是质量评分、不是 Bench、不是 verified/recommended）<br>
**领域**：教育 / 课件 / PPT<br>
**收录类别**：第三类：开源溯源 · **按原许可证使用**<br>
**受众**：both<br>
**输出格式**：other · **可编辑性**：unknown<br>
**许可**：MIT（frontmatter-only，无独立 LICENSE 文件）<br>
**规范**：standard · **安全**：pass_with_caveat · **静态质量**：pass<br>
**候选排序信号**：`0.770`（不是质量分）

## 使用场景

课件 / PPT：面向教师的课件生成器，重点不在排版而在内容。输入课题或教案，先按「课标定位—教材编排—前置断点—学生迷思—高频考点—生活情境—数据事实—跨学科应用」八类把素材挖出来，再排成课件。输出标准 PowerPoint（16 种版式、5 套配色），讲稿写入演讲者备注页，另出《授课讲稿.md》《学生讲义》（A4 留白笔记版）《课件大纲.md》《教研自检报告.md》。硬校验：各页用时合计必须等于课时（偏差超 20% 拒绝出文件）、单条要点 ≤28 字

面向教师的课件生成器，重点不在排版而在内容。输入课题或教案，先按「课标定位—教材编排—前置断点—学生迷思—高频考点—生活情境—数据事实—跨学科应用」八类把素材挖出来，再排成课件。输出标准 PowerPoint（16 种版式、5 套配色），讲稿写入演讲者备注页，另出《授课讲稿.md》《学生讲义》（A4 留白笔记版）《课件大纲.md》《教研自检报告.md》。硬校验：各页用时合计必须等于课时（偏差超 20% 拒绝出文件）、单条要点 ≤28 字、页内正文 ≤120 字、每页要点 ≤5 条、学习目标禁用「了解/知道/掌握」、标「援引/改编」必须写出处。附大模型协作通道：生成结构化提示词给任意模型写内容，模型返回的松散 JSON 由规整脚本修成可渲染格式并逐条报告改动，把「AI 生成但没法用」变成「生成即可用」。

## 来源与许可

- 来源链接：<https://skillhub.cn/skills/pptx-generator>
- 作者/组织：org-ln4nqpas
- 许可：MIT（`frontmatter_declared`）
- 许可依据：Declared in SKILL.md frontmatter (MIT); no standalone LICENSE file was provided upstream.
- 许可说明：MIT/frontmatter declaration is permissive but frontmatter-only; no LICENSE text was fabricated. Keep author attribution and source link.
- 许可证文件：`licenses/README.md`
- 源码目录：[`source/`](source/)

## 抓取信号与门禁

| 项目 | 值 |
|---|---|
| 来源层级 | T4_long_tail |
| authority | community |
| repo stars（仓库级） | 未知 |
| 更新天数 / 窗口 | 0 / None |
| 平台下载/安装 | [{"platform": "skillhub", "platform_id": "pptx-generator", "downloads": 22169, "installs": 0, "installs_yesterday": null, "install_change": null, "weekly_installs": null, "stars": 1, "raw_rank": null, "raw_rank_metric": null, "listing_at": "2026-12-21T17:39:08.917299+00:00"}, {"platform": "skillhub", "platform_id": "pptx-generator", "downloads": 22169, "installs": 0, "installs_yesterday": null, "install_change": null, "weekly_installs": null, "stars": 1, "raw_rank": null, "raw_rank_metric": null, "listing_at": "2026-12-21T17:39:08.917299+00:00"}, {"platform": "skillhub", "platform_id": "pptx-generator", "downloads": 22169, "installs": 0, "installs_yesterday": null, "install_change": null, "weekly_installs": null, "stars": 1, "raw_rank": null, "raw_rank_metric": null, "listing_at": "2026-12-21T17:39:08.917299+00:00"}, {"platform": "skillhub", "platform_id": "pptx-generator", "downloads": 22169, "installs": 0, "installs_yesterday": null, "install_change": null, "weekly_installs": null, "stars": 1, "raw_rank": null, "raw_rank_metric": null, "listing_at": "2026-12-21T17:39:08.917299+00:00"}, {"platform": "skillhub", "platform_id": "pptx-generator", "downloads": 22169, "installs": 0, "i… |
| spec / license / security / static | {"spec_valid": "pass", "license_clear": "pass", "security_pass": "pass", "static_quality_pass": "pass"} |

| 候选信号分量 | 归一化值 | 权重 |
|---|---:|---:|
| gate_strength | 0.900 | 0.24 |
| source_authority | 0.500 | 0.24 |
| freshness | 1.000 | 0.12 |
| skill_popularity | 0.621 | 0.12 |
| education_deliverable | 0.850 | 0.29 |

> 该候选排序只用于教育候选目录展示（来源权威、更新、门禁、平台热度、仓库信号、教育交付物匹配）；本阶段未做 LLM rubric、Bench 或最终质量评分。它不参与全平台总榜。

## 其它文件

- [`provenance.json`](provenance.json) · [`source/`](source/) · [`licenses/`](licenses/)

> 目录生成时间：`2026-12-24T03:03:22.202358+00:00`。第三方内容版权归原作者，按原许可证使用。
