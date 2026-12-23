# 榜单、权重与跨平台口径

所有榜单用于发现、比较和导航；状态只到 `high_quality_candidate`，本阶段不做最终质量评分或 Bench。权重在 [`catalog/ranking-config.json`](../catalog/ranking-config.json)，修改后运行 `python3 scripts/build_display.py` 重建。

## 1. 全平台总榜（全领域）

范围：4 平台 Top-500（2000 条原始行）→ **1902** 个严格身份。不按领域、教育或教师身份加减分。

| 分量 | 权重 | 含义 |
|---|---:|---|
| platform_coverage | 30% | 在 4 个平台 Top-500 中出现的平台数 / 4；仅严格身份匹配，不按同名合并。 |
| platform_rank | 25% | 各平台名次按本轮平台榜规模 N 归一化（1 - (rank-1)/(N-1)）后：0.6*best + 0.4*mean。 |
| platform_popularity | 20% | 各平台内下载/安装量按平台最大值取 log 归一化，再对有指标的平台取平均；不跨平台相加。 |
| freshness | 15% | 1 - 最近更新时间距今 / 180 天（以快照采集时间 as_of 计算）。 |
| authority | 10% | 平台官方标记或已知官方组织 1.0；平台认证发布者 0.85；社区/个人 0.5。 |

当前跨平台分布：2 平台 **75**、3 平台 **7**、4 平台 **0**。

**仓库 star 的处理：** 仓库 star 是仓库级信号，不能当作单个 Skill 的平台热度，因此不进入全平台总榜；它单独展示，并在 GitHub 热榜和已发布教育候选榜中计权。

### 跨平台身份匹配

1. 同 GitHub `repo` + 同 `repo_path` / skill slug；
2. 同 GitHub `repo` + 同 Skill 名称（允许平台 slug 改名）；
3. 同发布者 + 同平台 skill slug（包括 SkillHub `clawhub_*` 镜像账号）；
4. 同平台原生 ID；
5. ModelScope 的 `source_developer` / `raw_identity` 和 Skills.sh 的 repo / upstream source 用于回源匹配；
6. **绝不按名称单独合并**；同名不同作者保留为不同身份。

## 2. 分平台榜

每个平台保留自己的 Top-500 排序，不把不同平台的下载量、安装量或仓库 star 相加。

| 平台 | 条数 | 口径 |
|---|---:|---|
| **ClawHub** | 500 | 平台原生下载量 Top-500 |
| **SkillHub** | 500 | 平台原生下载量 Top-500 |
| **ModelScope** | 500 | 公开目录扫描后按下载量计算（非官方下载榜） |
| **Skills.sh** | 500 | 公开 all-time 安装量 |
| **GitHub** | 208 | 仓库 star + 机构权威 + 更新 + 技能覆盖（仓库级） |

数据：[`catalog/platform-leaderboards.json`](../catalog/platform-leaderboards.json) · 交互视图：[在线排行榜](https://cloudlove93.github.io/InnoSkillHub/search/?view=platform)。

## 3. 领域分榜

共 **12** 个领域，每个领域都在本领域内按同一套跨平台信号排序（`domain_rank`），不改变全平台总榜。

- 教育保留 10 个主类（按主导交付物唯一分类）；教育科研在 `research_teaching`。
- 通用科研独立为 `research` 领域，并细分 9 个子类。
- 证据不足的条目保持 `unsorted`，不硬塞；没有 `general` 领域。
- 领域与子类定义见 [`docs/taxonomy.md`](taxonomy.md)。

## 4. GitHub 热榜

跨 12 个领域筛选活跃 GitHub 仓库；只有非 archived、非 fork、仓库许可证或每个抽样 Skill 的独立许可证为 MIT / Apache / BSD / ISC / CC0 等宽松许可、且至少一个 `SKILL.md` frontmatter 有效的仓库进入主榜。

| 分量 | 权重 | 含义 |
|---|---:|---|
| stars | 55% | 仓库级 log10(1+stars) 归一化；不代表单个 Skill 热度。 |
| authority | 20% | 官方组织 1.0、精选/认证源 0.85、机构维护者 0.75、社区 0.5。 |
| freshness | 15% | 1 - 最近 push 天数 / 180 天。 |
| skill_breadth | 10% | 已抽样的有效 SKILL.md 数量 log 归一化。 |

**star 口径：** GitHub 榜中的 star 始终是仓库级 star（`star_scope: repository`），不是单个 Skill 的热度；权威分为官方组织、精选/认证源、机构维护者和社区/个人四档。

## 5. 已发布教育候选榜

范围：132 个通过 spec / license / security / static 四门禁、且许可允许再分发的 `high_quality_candidate`。该榜不参与全平台总榜。

| 分量 | 权重 | 含义 |
|---|---:|---|
| gate_strength | 20% | spec/license/security/static 四门禁；全过 1.0（SkillSpector partial 0.9）。 |
| source_authority | 20% | official_org / benchmark_author / known_maintainer / community 等来源权威。 |
| freshness | 10% | 1 - 更新天数 / 新鲜度窗口；T1 或窄领域可按 365 天；稳定窗口默认 180 天。 |
| skill_popularity | 10% | 平台 Skill 安装/下载量 log10(1+v)/7；缺失时跳过。 |
| repo_signal | 15% | 仓库级 star log10(1+stars)/5；只代表仓库，不等于单 Skill 热度。 |
| education_deliverable | 25% | 仅教育候选使用的交付物匹配：核心教育类、教师受众、课件可编辑性；also_general 明显降权。 |

计算规则：缺失分量不参与，按剩余权重归一化。`repo_stars` 与平台 `skill_installs/downloads` 分列，不混用。

优先级与教师专项：P0/P1/P2 继承 taxonomy 的主类默认优先级，实际数量受四门禁供给与主类保底约束，不为了配额删除 P2 类别。未带 `also_general` 的条目标为教师/教育专项；通用工具仍可保留，但在教育交付物分量中明显降权。

## 当前全平台总榜 Top 15

| # | Skill | 领域 | 跨平台 | 权威 | 信号 |
|---:|---|---|---:|---|---:|
| 1 | [self-improving agent](https://clawhub.ai/pskoett/skills/self-improving-agent) | 智能体与工具 / Skill 发现 / 创建 / 记忆 | 3/4 | 社区 / 个人 | 0.848 |
| 2 | [Self-Improving + Proactive Agent](https://clawhub.ai/ivangdavila/skills/self-improving) | 智能体与工具 / Skill 发现 / 创建 / 记忆 | 3/4 | 社区 / 个人 | 0.839 |
| 3 | [Skill Vetter](https://clawhub.ai/spclaudehome/skills/skill-vetter) | 安全与合规 / 漏洞 / 安全扫描 | 3/4 | 社区 / 个人 | 0.828 |
| 4 | [Weather](https://clawhub.ai/steipete/skills/weather) | 生活与健康 / 家居 / 智能家居 / 天气 | 3/4 | 社区 / 个人 | 0.824 |
| 5 | [Github](https://clawhub.ai/steipete/skills/github) | 研发 / 软件 / DevOps / 云 / 部署 | 3/4 | 社区 / 个人 | 0.823 |
| 6 | [ontology](https://clawhub.ai/oswalpalash/skills/ontology) | 智能体与工具 / Skill 发现 / 创建 / 记忆 | 3/4 | 社区 / 个人 | 0.818 |
| 7 | [Proactive Agent](https://clawhub.ai/halthelobster/skills/proactive-agent) | 智能体与工具 / Skill 发现 / 创建 / 记忆 | 3/4 | 社区 / 个人 | 0.808 |
| 8 | [find-skills](https://skills.sh/vercel-labs/skills/find-skills) | 智能体与工具 / Skill 发现 / 创建 / 记忆 | 2/4 | 官方组织 | 0.805 |
| 9 | [frontend-design](https://modelscope.cn/skills/@anthropics/frontend-design) | 创意与媒体 / 视觉 / UI 设计 | 2/4 | 官方组织 | 0.797 |
| 10 | [skill-creator](https://modelscope.cn/skills/@anthropics/skill-creator) | 智能体与工具 / Skill 发现 / 创建 / 记忆 | 2/4 | 官方组织 | 0.781 |
| 11 | [remotion-best-practices](https://skills.sh/remotion-dev/skills/remotion-best-practices) | 创意与媒体 / 视频 / 音频 / 动画 | 2/4 | 官方组织 | 0.774 |
| 12 | [Humanizer](https://clawhub.ai/biostartechnology/skills/humanizer) | 创意与媒体 / 文案 / 写作 / 润色 | 2/4 | 社区 / 个人 | 0.769 |
| 13 | [AdMapix](https://clawhub.ai/fly0pants/skills/admapix) | 商业与运营 / 营销 / 增长 / 社媒 | 2/4 | 社区 / 个人 | 0.768 |
| 14 | [Skill Creator](https://clawhub.ai/chindden/skills/skill-creator) | 智能体与工具 / Skill 发现 / 创建 / 记忆 | 2/4 | 社区 / 个人 | 0.768 |
| 15 | [vercel-react-best-practices](https://skills.sh/vercel-labs/agent-skills/vercel-react-best-practices) | 研发 / 软件 / 代码生成与编辑 | 2/4 | 官方组织 | 0.761 |

## 当前 GitHub 热榜 Top 10

| # | 仓库 | 主领域 | 仓库 star | 权威 | 信号 |
|---:|---|---|---:|---|---:|
| 1 | [anthropics/skills](https://github.com/anthropics/skills) | 办公 | 211k | 官方组织 | 0.959 |
| 2 | [google-gemini/gemini-cli](https://github.com/google-gemini/gemini-cli) | 研发 / 软件 | 110.2k | 官方组织 | 0.932 |
| 3 | [openai/codex](https://github.com/openai/codex) | 智能体与工具 | 139.7k | 官方组织 | 0.927 |
| 4 | [bytedance/deer-flow](https://github.com/bytedance/deer-flow) | 科研 | 86.7k | 官方组织 | 0.926 |
| 5 | [microsoft/ai-agents-for-beginners](https://github.com/microsoft/ai-agents-for-beginners) | 研发 / 软件 | 83.9k | 官方组织 | 0.903 |
| 6 | [nextlevelbuilder/ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) | 创意与媒体 | 167.4k | 机构维护者 | 0.900 |
| 7 | [morluto/rea](https://github.com/morluto/rea) | 研发 / 软件 | 508k | 社区 / 个人 | 0.892 |
| 8 | [paperclipai/paperclip](https://github.com/paperclipai/paperclip) | 研发 / 软件 | 123.8k | 机构维护者 | 0.891 |
| 9 | [nexu-io/open-design](https://github.com/nexu-io/open-design) | 创意与媒体 | 113.1k | 机构维护者 | 0.887 |
| 10 | [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) | 创意与媒体 | 112.3k | 机构维护者 | 0.887 |

## 当前教育候选榜 Top 10

| # | Skill | 主类 | 许可状态 | 候选信号 |
|---:|---|---|---|---:|
| 1 | [pptx-import](../skills/open-source/education/courseware/pptx-import/README.md) | 课件 / PPT | MIT（已保留独立 LICENSE/COPYING 文件） | 0.906 |
| 2 | [feynman-learning](../skills/open-source/education/tutoring/feynman-learning/README.md) | 辅导与答疑 | MIT（已保留独立 LICENSE/COPYING 文件） | 0.892 |
| 3 | [k12-core-literacy-planning](../skills/open-source/education/lesson_design/k12-core-literacy-planning/README.md) | 教案与教学设计 | MIT（已保留独立 LICENSE/COPYING 文件） | 0.892 |
| 4 | [k12-lesson-prep](../skills/open-source/education/lesson_design/k12-lesson-prep/README.md) | 教案与教学设计 | Apache-2.0（已保留独立 LICENSE/COPYING 文件） | 0.883 |
| 5 | [pbl-tutor](../skills/open-source/education/tutoring/pbl-tutor/README.md) | 辅导与答疑 | MIT（已保留独立 LICENSE/COPYING 文件） | 0.878 |
| 6 | [k12-check-for-understanding](../skills/open-source/education/lesson_design/k12-check-for-understanding/README.md) | 教案与教学设计 | Apache-2.0（已保留独立 LICENSE/COPYING 文件） | 0.861 |
| 7 | [slide-decks](../skills/open-source/education/courseware/slide-decks/README.md) | 课件 / PPT | MIT（已保留独立 LICENSE/COPYING 文件） | 0.844 |
| 8 | [pptx](../skills/open-source/education/courseware/pptx/README.md) | 课件 / PPT | Apache-2.0（已保留独立 LICENSE/COPYING 文件） | 0.838 |
| 9 | [socratic-tutor](../skills/open-source/education/tutoring/socratic-tutor/README.md) | 辅导与答疑 | MIT（已保留独立 LICENSE/COPYING 文件） | 0.838 |
| 10 | [chart-visualization](../skills/open-source/education/data_visual/chart-visualization/README.md) | 成绩 / 学情数据与图表 | MIT（已保留独立 LICENSE/COPYING 文件） | 0.837 |

## 数据口径

- **ModelScope**：没有官方下载量榜；按公开目录分区扫描后本地按下载量计算，少量无分类项未覆盖，非官方榜。
- **Skills.sh**：使用公开 all-time 接口获取 Top-500；安装量与下载量分平台记录，不跨平台相加。
- **历史趋势**：只使用真实每日快照；当前共有 3 个快照，新上榜 159、上升 1172、下降 481。
- **阶段边界**：本阶段不做 LLM rubric、最终质量评分或 Bench，不执行候选代码；自动发现与抓取详见 [`docs/discovery.md`](discovery.md)。
