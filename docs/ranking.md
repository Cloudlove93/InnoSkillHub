# 榜单、权重与跨平台口径

所有榜单用于发现、比较和导航；状态只到 `high_quality_candidate`，本阶段不做最终质量评分或 Bench。权重在 [`catalog/ranking-config.json`](../catalog/ranking-config.json)，修改后运行 `python3 scripts/build_display.py` 重建。

## 1. 全平台总榜（全领域）

范围：4 平台 Top-100（400 条原始行）→ **379** 个严格身份。不按领域、教育或教师身份加减分。

| 分量 | 权重 | 含义 |
|---|---:|---|
| platform_coverage | 30% | 在 4 个平台 Top-100 中出现的平台数 / 4；仅严格身份匹配，不按同名合并。 |
| platform_rank | 25% | 各平台名次归一化（1 - (rank-1)/99）后：0.6*best + 0.4*mean。 |
| platform_popularity | 20% | 各平台内下载/安装量按平台最大值取 log 归一化，再对有指标的平台取平均；不跨平台相加。 |
| freshness | 15% | 1 - 最近更新时间距今 / 180 天（以快照采集时间 as_of 计算）。 |
| authority | 10% | 平台官方标记或已知官方组织 1.0；平台认证发布者 0.85；社区/个人 0.5。 |

当前跨平台分布：2 平台 **13**、3 平台 **4**、4 平台 **0**。

**仓库 star 的处理：** 仓库 star 是仓库级信号，不能当作单个 Skill 的平台热度，因此不进入全平台总榜；它单独展示，并在 GitHub 热榜和已发布教育候选榜中计权。

### 跨平台身份匹配

1. 同 GitHub `repo` + 同 `repo_path` / skill slug；
2. 同 GitHub `repo` + 同 Skill 名称（允许平台 slug 改名）；
3. 同发布者 + 同平台 skill slug（包括 SkillHub `clawhub_*` 镜像账号）；
4. 同平台原生 ID；
5. ModelScope 的 `source_developer` / `raw_identity` 和 Skills.sh 的 repo / upstream source 用于回源匹配；
6. **绝不按名称单独合并**；同名不同作者保留为不同身份。

## 2. 分平台榜

每个平台保留自己的 Top-100 排序，不把不同平台的下载量、安装量或仓库 star 相加。

| 平台 | 条数 | 口径 |
|---|---:|---|
| **ClawHub** | 100 | 平台原生下载量 Top-100 |
| **SkillHub** | 100 | 平台原生下载量 Top-100 |
| **ModelScope** | 100 | 公开目录扫描后按下载量计算（非官方下载榜） |
| **Skills.sh** | 100 | 公开 all-time 安装量 |
| **GitHub** | 130 | 仓库 star + 机构权威 + 更新 + 技能覆盖（仓库级） |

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

范围：29 个通过 spec / license / security / static 四门禁、且许可允许再分发的 `high_quality_candidate`。该榜不参与全平台总榜。

| 分量 | 权重 | 含义 |
|---|---:|---|
| gate_strength | 25% | spec/license/security/static 四门禁；全过 1.0（SkillSpector partial 0.9）。 |
| source_authority | 20% | official_org / benchmark_author / known_maintainer / community 等来源权威。 |
| freshness | 20% | 1 - 更新天数 / 新鲜度窗口；T1 或窄领域可按 365 天；稳定窗口默认 180 天。 |
| skill_popularity | 15% | 平台 Skill 安装/下载量 log10(1+v)/7；缺失时跳过。 |
| repo_signal | 10% | 仓库级 star log10(1+stars)/5；只代表仓库，不等于单 Skill 热度。 |
| education_deliverable | 10% | 仅教育候选使用的交付物匹配：核心教育类、教师受众、课件可编辑性；also_general 略降权。 |

计算规则：缺失分量不参与，按剩余权重归一化。`repo_stars` 与平台 `skill_installs/downloads` 分列，不混用。

## 当前全平台总榜 Top 15

| # | Skill | 领域 | 跨平台 | 权威 | 信号 |
|---:|---|---|---:|---|---:|
| 1 | [self-improving agent](https://clawhub.ai/pskoett/skills/self-improving-agent) | 智能体与工具 / Skill 发现 / 创建 / 记忆 | 3/4 | 社区 / 个人 | 0.840 |
| 2 | [Self-Improving + Proactive Agent](https://clawhub.ai/ivangdavila/skills/self-improving) | 智能体与工具 / Skill 发现 / 创建 / 记忆 | 3/4 | 社区 / 个人 | 0.820 |
| 3 | [find-skills](https://skills.sh/vercel-labs/skills/find-skills) | 智能体与工具 / Skill 发现 / 创建 / 记忆 | 2/4 | 官方组织 | 0.800 |
| 4 | [Skill Vetter](https://clawhub.ai/spclaudehome/skills/skill-vetter) | 安全与合规 / 漏洞 / 安全扫描 | 3/4 | 社区 / 个人 | 0.790 |
| 5 | [frontend-design](https://modelscope.cn/skills/@anthropics/frontend-design) | 创意与媒体 / 视觉 / UI 设计 | 2/4 | 官方组织 | 0.782 |
| 6 | [Github](https://clawhub.ai/steipete/skills/github) | 研发 / 软件 / DevOps / 云 / 部署 | 3/4 | 社区 / 个人 | 0.777 |
| 7 | [腾讯文档 TENCENT DOCS](https://skillhub.cn/skills/tencent-docs) | 办公 / 文档 / Word | 1/4 | 认证发布者 | 0.760 |
| 8 | [全国电子印章互认平台](https://skillhub.cn/skills/cic) | 金融与法务 / 知识产权 / 印章 / 存证 | 1/4 | 认证发布者 | 0.756 |
| 9 | [视频号爆款短视频拆解（付费版：全能）【零一数科·出品】](https://skillhub.cn/skills/lingyi-wx-video-decomposer-plus) | 商业与运营 / 营销 / 增长 / 社媒 | 1/4 | 认证发布者 | 0.749 |
| 10 | [Proactive Agent](https://clawhub.ai/halthelobster/skills/proactive-agent) | 智能体与工具 / Skill 发现 / 创建 / 记忆 | 2/4 | 社区 / 个人 | 0.748 |
| 11 | [视频短视频图片音乐音频配音口播数字人全能创作](https://skillhub.cn/skills/beatra) | 创意与媒体 / 视频 / 音频 / 动画 | 1/4 | 认证发布者 | 0.746 |
| 12 | [ima-skills](https://skillhub.cn/skills/ima-skills) | 办公 / 项目 / 知识库 / 文件管理 | 1/4 | 认证发布者 | 0.743 |
| 13 | [技能发现·Find Skills](https://skillhub.cn/skills/find-skills) | 智能体与工具 / Skill 发现 / 创建 / 记忆 | 1/4 | 认证发布者 | 0.737 |
| 14 | [视频号挂车爆单短视频脚本生成【零一数科·出品】](https://skillhub.cn/skills/lingyi-wx-video-script-creator-plus) | 商业与运营 / 营销 / 增长 / 社媒 | 1/4 | 认证发布者 | 0.730 |
| 15 | [ontology](https://clawhub.ai/oswalpalash/skills/ontology) | 智能体与工具 / Skill 发现 / 创建 / 记忆 | 2/4 | 社区 / 个人 | 0.726 |

## 当前 GitHub 热榜 Top 10

| # | 仓库 | 主领域 | 仓库 star | 权威 | 信号 |
|---:|---|---|---:|---|---:|
| 1 | [anthropics/skills](https://github.com/anthropics/skills) | 办公 | 210.1k | 官方组织 | 0.958 |
| 2 | [google-gemini/gemini-cli](https://github.com/google-gemini/gemini-cli) | 研发 / 软件 | 110.1k | 官方组织 | 0.932 |
| 3 | [bytedance/deer-flow](https://github.com/bytedance/deer-flow) | 科研 | 86.6k | 官方组织 | 0.926 |
| 4 | [microsoft/ai-agents-for-beginners](https://github.com/microsoft/ai-agents-for-beginners) | 研发 / 软件 | 83.6k | 官方组织 | 0.906 |
| 5 | [nextlevelbuilder/ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) | 创意与媒体 | 166k | 机构维护者 | 0.899 |
| 6 | [morluto/rea](https://github.com/morluto/rea) | 研发 / 软件 | 505.4k | 社区 / 个人 | 0.892 |
| 7 | [paperclipai/paperclip](https://github.com/paperclipai/paperclip) | 研发 / 软件 | 123.3k | 机构维护者 | 0.891 |
| 8 | [nexu-io/open-design](https://github.com/nexu-io/open-design) | 创意与媒体 | 112.9k | 机构维护者 | 0.887 |
| 9 | [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) | 创意与媒体 | 110.9k | 机构维护者 | 0.886 |
| 10 | [KnowifyLab/Understand-Anything](https://github.com/KnowifyLab/Understand-Anything) | 研发 / 软件 | 97.1k | 机构维护者 | 0.881 |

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

## 数据口径

- **ModelScope**：没有官方下载量榜；按公开目录扫描（89,612/89,626，99.98%）后计算下载量排序，14 条未分类条目不进入计算榜。
- **Skills.sh**：使用公开 all-time 接口获取 Top-100；安装量与下载量分平台记录，不跨平台相加。
- **历史趋势**：只使用真实每日快照；当前共有 3 个快照，新上榜 3、上升 110、下降 108。
- **阶段边界**：本阶段不做 LLM rubric、最终质量评分或 Bench，不执行候选代码；自动发现与抓取详见 [`docs/discovery.md`](discovery.md)。
