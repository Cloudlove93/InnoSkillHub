# 榜单、权重与跨平台身份口径

**两套榜单都不是质量分/Bench。** 本阶段未运行 LLM rubric、adapter、B/S、judge，未执行候选代码，没有外部模型 token。权重在 [`catalog/ranking-config.json`](../catalog/ranking-config.json)，修改后运行 `python3 scripts/build_display.py` 重建。

## 1. 全平台总榜（全领域，无教育/教师偏置）

范围：4 平台 Top-100（400 条原始行）→ **379** 个严格身份。不会因为 Skill 属于教育、科研或办公而加减分。

| 分量 | 权重 | 含义 |
|---|---:|---|
| platform_coverage | 30% | 在 4 个平台 Top-100 中出现的平台数 / 4；仅严格身份匹配，不按同名合并。 |
| platform_rank | 25% | 各平台名次归一化（1 - (rank-1)/99）后：0.6*best + 0.4*mean。 |
| platform_popularity | 20% | 各平台内下载/安装量按平台最大值取 log 归一化，再对有指标的平台取平均；不跨平台相加。 |
| freshness | 15% | 1 - 最近更新时间距今 / 180 天（以快照采集时间 as_of 计算）。 |
| authority | 10% | 平台官方标记 1.0；平台认证 0.85；其余 0.5；不跳过门禁但仅用于观察总榜。 |

当前样本跨平台分布：2 平台 **13**、3 平台 **4**、4 平台 **0**。不同作者的同名 Skill 不合并；同名数量仍保留在数据里供人工查看。

**为什么没有仓库 star 分量：** 平台 Top 条目大多没有可比的单 Skill star，monorepo 整仓 star 会把整个仓库的热度误算到单个 Skill；因此仓库 star 只单独展示，并在已发布教育候选榜中占 10%，不进入全平台总榜。
**为什么只有一个总榜权重：** 不按领域强行调权重；9 个领域页共用同一套跨平台信号，并各自计算领域分榜 `domain_rank`，只有已发布教育候选榜单独使用教育交付物分量，且不参与全平台总榜。

### 跨平台身份匹配规则（保守，但该合并的合并）

1. 同 GitHub `repo` + 同 `repo_path`/skill slug；
2. 同 GitHub `repo` + 同 Skill 名称（允许平台 slug 改名，例如 `remotion` 与 `remotion-best-practices`）；
3. 同发布者 + 同平台 skill slug（包括 SkillHub `clawhub_*` 镜像账号）；
4. 同平台原生 ID（仅合并同一平台 Top-100 与定向搜索的同一条目；同 slug 不同作者不合并）；
5. ModelScope 的 `source_developer` / `raw_identity` 和 Skills.sh 的 repo/upstream_source 用于回源匹配；
6. **绝不按名称单独合并**。没有 repo、发布者或原生映射的同名条目保留为不同身份，并在页面提示同名数量。

### 历史趋势与领域分榜

历史趋势来自 3 个真实每日快照（每个 UTC 日取最新完整 4 平台快照；当前日使用当前 run）。当前日较上一快照：新上榜 **3**、上升 **83**、下降 **57**、下榜 **3**。

- `history`：每个当前身份在每日快照中的 `rank` / `domain_rank` / `score` / `coverage` 序列，只含真实观测点。
- `rank_change` / `domain_rank_change`：上一快照名次 − 当前名次；正数=上升，负数=下降；`is_new` 表示上一快照不在榜。
- `domain_rank`：同领域内的独立分榜排名；不改变全平台总榜，也不改变分数。
- 每日快照选择、快照清单和注意事项见 [`docs/history-trends.md`](../docs/history-trends.md) 与 [`catalog/history.json`](../catalog/history.json)。
- 修改总榜权重后需要重新导出才能重算历史趋势；`build_display.py` 只重算当前分数，不会伪造历史。

## 2. 已发布教育候选榜（只用于教育候选页）

范围：只包含已过 spec / license / security / static 四门禁且允许再分发源码的 `high_quality_candidate`（当前 29 条教育候选）。该榜**不参与全平台总榜**，教师/教育匹配只在这里作为交付物排序信号。

| 分量 | 权重 | 含义 |
|---|---:|---|
| gate_strength | 25% | spec/license/security/static 四门禁；全过 1.0（SkillSpector partial 0.9）。 |
| source_authority | 20% | official_org / benchmark_author / known_maintainer / community 等来源权威。 |
| freshness | 20% | 1 - 更新天数 / 新鲜度窗口；T1 或窄领域可按 365 天；稳定窗口默认 180 天。 |
| skill_popularity | 15% | 平台 Skill 安装/下载量 log10(1+v)/7；缺失时跳过。 |
| repo_signal | 10% | 仓库级 star log10(1+stars)/5；只代表仓库，不等于单 Skill 热度。 |
| education_deliverable | 10% | 仅教育候选使用的交付物匹配：核心教育类、教师受众、课件可编辑性；also_general 略降权。 |

计算规则：缺失分量不参与，按剩余权重归一化；四舍五入到 4 位。`repo_stars` 是仓库级 star，和平台 `skill_installs/downloads` 分开；不把 monorepo 整仓 star 当单个 Skill 热度。

## 当前全平台总榜 Top 15

| # | Skill | 领域 | 跨平台 | 信号 |
|---:|---|---|---:|---:|
| 1 | [self-improving agent](https://clawhub.ai/pskoett/skills/self-improving-agent) | 智能体与通用工具 / Skill 发现 / 创建 / 记忆 | 3/4 | 0.840 |
| 2 | [Self-Improving + Proactive Agent](https://clawhub.ai/ivangdavila/skills/self-improving) | 智能体与通用工具 / Skill 发现 / 创建 / 记忆 | 3/4 | 0.820 |
| 3 | [find-skills](https://skills.sh/vercel-labs/skills/find-skills) | 智能体与通用工具 / Skill 发现 / 创建 / 记忆 | 2/4 | 0.800 |
| 4 | [Skill Vetter](https://clawhub.ai/spclaudehome/skills/skill-vetter) | 安全与合规 / 漏洞 / 安全扫描 | 3/4 | 0.791 |
| 5 | [frontend-design](https://modelscope.cn/skills/@anthropics/frontend-design) | 创意与媒体 / 视觉 / UI 设计 | 2/4 | 0.782 |
| 6 | [Github](https://clawhub.ai/steipete/skills/github) | 研发 / 软件 / DevOps / 云 / 部署 | 3/4 | 0.777 |
| 7 | [腾讯文档 TENCENT DOCS](https://skillhub.cn/skills/tencent-docs) | 办公 / 文档 / Word | 1/4 | 0.760 |
| 8 | [全国电子印章互认平台](https://skillhub.cn/skills/cic) | 商业与运营 / 财务 / 法务 / 合同 | 1/4 | 0.756 |
| 9 | [视频号爆款短视频拆解（付费版：全能）【零一数科·出品】](https://skillhub.cn/skills/lingyi-wx-video-decomposer-plus) | 商业与运营 / 营销 / 增长 / 社媒 | 1/4 | 0.749 |
| 10 | [Proactive Agent](https://clawhub.ai/halthelobster/skills/proactive-agent) | 智能体与通用工具 / Skill 发现 / 创建 / 记忆 | 2/4 | 0.748 |
| 11 | [视频短视频图片音乐音频配音口播数字人全能创作](https://skillhub.cn/skills/beatra) | 创意与媒体 / 视频 / 音频 / 动画 | 1/4 | 0.746 |
| 12 | [ima-skills](https://skillhub.cn/skills/ima-skills) | 办公 / 项目 / 知识库 / 文件管理 | 1/4 | 0.743 |
| 13 | [技能发现·Find Skills](https://skillhub.cn/skills/find-skills) | 智能体与通用工具 / Skill 发现 / 创建 / 记忆 | 1/4 | 0.737 |
| 14 | [视频号挂车爆单短视频脚本生成【零一数科·出品】](https://skillhub.cn/skills/lingyi-wx-video-script-creator-plus) | 商业与运营 / 营销 / 增长 / 社媒 | 1/4 | 0.730 |
| 15 | [ontology](https://clawhub.ai/oswalpalash/skills/ontology) | 智能体与通用工具 / Skill 发现 / 创建 / 记忆 | 2/4 | 0.726 |

## 当前教育候选榜 Top 10

| # | Skill | 主类 | 许可状态 | 候选信号 |
|---:|---|---|---|---:|
| 1 | [pptx](../skills/open-source/education/courseware/pptx/README.md) | 课件 / PPT | Apache-2.0（已保留独立 LICENSE/COPYING 文件） | 0.943 |
| 2 | [docx](../skills/open-source/education/document/docx/README.md) | 文档与讲义 | Apache-2.0（已保留独立 LICENSE/COPYING 文件） | 0.928 |
| 3 | [xlsx](../skills/open-source/education/data_visual/xlsx/README.md) | 成绩 / 学情数据与图表 | Apache-2.0（已保留独立 LICENSE/COPYING 文件） | 0.928 |
| 4 | [k12-lesson-prep](../skills/open-source/education/lesson_design/k12-lesson-prep/README.md) | 教案与教学设计 | Apache-2.0（已保留独立 LICENSE/COPYING 文件） | 0.924 |
| 5 | [k12-check-for-understanding](../skills/open-source/education/lesson_design/k12-check-for-understanding/README.md) | 教案与教学设计 | Apache-2.0（已保留独立 LICENSE/COPYING 文件） | 0.895 |
| 6 | [pptx-generator](../skills/open-source/education/courseware/pptx-generator/README.md) | 课件 / PPT | MIT（已保留独立 LICENSE/COPYING 文件） | 0.822 |
| 7 | [html-ppt](../skills/open-source/education/courseware/html-ppt/README.md) | 课件 / PPT | MIT（已保留独立 LICENSE/COPYING 文件） | 0.782 |
| 8 | [assessment-architect](../skills/open-source/education/assessment/assessment-architect/README.md) | 出题 / 作业 / 测评 | MIT（已保留独立 LICENSE/COPYING 文件） | 0.776 |
| 9 | [lab-forge](../skills/open-source/education/assessment/lab-forge/README.md) | 出题 / 作业 / 测评 | MIT（已保留独立 LICENSE/COPYING 文件） | 0.776 |
| 10 | [student-mentor](../skills/open-source/education/grading/student-mentor/README.md) | 批改与反馈 | MIT（已保留独立 LICENSE/COPYING 文件） | 0.776 |

## 口径与限制

- **ModelScope**：没有官方下载量榜；按公开目录扫描（`89,612/89,626`，99.98%）本地按下载量排序，不是官方榜，14 条无分类项未覆盖。
- **操作口径**：观察池 400 条 Top-100 + 100 条教育定向只作元数据发现；只有四门禁通过且许可允许再分发的条目才发布源码。
- **不混用**：全平台总榜不按领域加权；教育候选榜不伪装成全平台质量榜；没有最终质量总分。
- **后续**：4×500 扩量前先汇报 4×100 + 定向 100 小跑结果；Bench/LLM rubric/行为扫描属于后续阶段。
