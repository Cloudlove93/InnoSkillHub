# chuti-strategy-case-gen

**状态**：`high_quality_candidate`（抓取/筛选候选；不是质量评分、不是 Bench、不是 verified/recommended）<br>
**领域**：教育 / 文档与讲义<br>
**收录类别**：第三类：开源溯源 · **按原许可证使用**<br>
**受众**：student<br>
**输出格式**：other · **可编辑性**：unknown<br>
**许可**：MIT-0（frontmatter-only，无独立 LICENSE 文件）<br>
**规范**：standard · **安全**：pass · **静态质量**：pass<br>
**候选排序信号**：`0.714`（不是质量分）

## 使用场景

文档与讲义：出题策略专题化案例生成 skill。基于葛军《出题人思维》GO-ON 策略体系 （FAOp四则运算 / Ox对象变化 / N元素个数 / G图形 + 反过来 + 1即4 + 估算法 + 回归教材）， 为任意数学专题生成"策略应用案例"：从教材例题、课后练习、中高考真题出发， 完整展示原题如何经特定策略"动手改"成新题（找锚点→选手法→Before/After→新题→完整解析）， 题目按真实试卷格式编排并配 SVG 函数图象，最终交付 p

出题策略专题化案例生成 skill。基于葛军《出题人思维》GO-ON 策略体系 （FAOp四则运算 / Ox对象变化 / N元素个数 / G图形 + 反过来 + 1即4 + 估算法 + 回归教材）， 为任意数学专题生成"策略应用案例"：从教材例题、课后练习、中高考真题出发， 完整展示原题如何经特定策略"动手改"成新题（找锚点→选手法→Before/After→新题→完整解析）， 题目按真实试卷格式编排并配 SVG 函数图象，最终交付 print-ready HTML + PDF， 全部关键计算用 sympy 验证。已用三角函数专题（6案例）与一次函数/二次函数专题（5案例）验证， 可扩展到初中三角形、反比例函数等任意专题。 与 gejun-math-coach 的分工：gejun-math-coach 面向学生辅导（苏格拉底引导解题）， 本 skill 面向教研内容生产（批量生成案例文档/讲义），互相引用不重复。

## 来源与许可

- 来源链接：<https://clawhub.ai/abill6688/skills/chuti-strategy-case-gen>
- 作者/组织：abill6688
- 许可：MIT-0（`frontmatter_declared`）
- 许可依据：Declared in SKILL.md frontmatter (MIT-0); no standalone LICENSE file was provided upstream.
- 许可说明：MIT/frontmatter declaration is permissive but frontmatter-only; no LICENSE text was fabricated. Keep author attribution and source link.
- 许可证文件：`licenses/README.md`
- 源码目录：[`source/`](source/)

## 抓取信号与门禁

| 项目 | 值 |
|---|---|
| 来源层级 | T4_long_tail |
| authority | community |
| repo stars（仓库级） | 未知 |
| 更新天数 / 窗口 | 3 / None |
| 平台下载/安装 | [{"platform": "clawhub", "platform_id": "chuti-strategy-case-gen", "downloads": 94, "installs": 0, "installs_yesterday": null, "install_change": null, "weekly_installs": null, "stars": 0, "raw_rank": null, "raw_rank_metric": null, "listing_at": "2026-12-19T10:05:04.281909+00:00"}, {"platform": "clawhub", "platform_id": "chuti-strategy-case-gen", "downloads": 94, "installs": 0, "installs_yesterday": null, "install_change": null, "weekly_installs": null, "stars": 0, "raw_rank": null, "raw_rank_metric": null, "listing_at": "2026-12-19T10:05:04.281909+00:00"}, {"platform": "clawhub", "platform_id": "chuti-strategy-case-gen", "downloads": 94, "installs": 0, "installs_yesterday": null, "install_change": null, "weekly_installs": null, "stars": 0, "raw_rank": null, "raw_rank_metric": null, "listing_at": "2026-12-19T10:05:04.281909+00:00"}, {"platform": "clawhub", "platform_id": "chuti-strategy-case-gen", "downloads": 94, "installs": 0, "installs_yesterday": null, "install_change": null, "weekly_installs": null, "stars": 0, "raw_rank": null, "raw_rank_metric": null, "listing_at": "2026-12-19T10:05:04.281909+00:00"}, {"platform": "clawhub", "platform_id": "chuti-strategy-case-gen", "download… |
| spec / license / security / static | {"spec_valid": "pass", "license_clear": "pass", "security_pass": "pass", "static_quality_pass": "pass"} |

| 候选信号分量 | 归一化值 | 权重 |
|---|---:|---:|
| gate_strength | 1.000 | 0.24 |
| source_authority | 0.500 | 0.24 |
| freshness | 0.983 | 0.12 |
| skill_popularity | 0.282 | 0.12 |
| education_deliverable | 0.720 | 0.29 |

> 该候选排序只用于教育候选目录展示（来源权威、更新、门禁、平台热度、仓库信号、教育交付物匹配）；本阶段未做 LLM rubric、Bench 或最终质量评分。它不参与全平台总榜。

## 其它文件

- [`provenance.json`](provenance.json) · [`source/`](source/) · [`licenses/`](licenses/)

> 目录生成时间：`2026-12-26T02:52:16.870190+00:00`。第三方内容版权归原作者，按原许可证使用。
