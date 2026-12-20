<div align="center">
  <img src="docs/assets/hero-banner.svg" alt="InnoSkillHub 全领域 Skill 总榜与开源目录" width="100%">
</div>

<p align="center">
  <a href="https://cloudlove93.github.io/InnoSkillHub/search/"><b>在线排行榜</b></a> · <a href="docs/taxonomy.md">分类体系</a> · <a href="docs/ranking.md">权重口径</a> · <a href="docs/discovery.md">发现与自动更新</a> · <a href="docs/license-policy.md">许可政策</a> · <a href="catalog/global-leaderboard.json">总榜 JSON</a>
</p>

> 数据批次 `edu-20261220-v02-daily-3` · 最近更新 `2026-12-20T16:50:01.418847+00:00` · 已发布状态只到 `high_quality_candidate`。

<p align="center">
  <img src="docs/assets/stat-global.svg" width="190" alt="379 个全平台总榜身份">
  <img src="docs/assets/stat-observed.svg" width="190" alt="474 个观察池身份">
  <img src="docs/assets/stat-github.svg" width="190" alt="130 个 GitHub 技能仓库">
  <img src="docs/assets/stat-published.svg" width="190" alt="29 个已发布源码候选">
  <img src="docs/assets/stat-domains.svg" width="190" alt="12 个领域，教育 10 主类，科研 9 子类">
</p>

## 四句话看懂

- **全平台总榜**：4 个平台 Top-100 里谁同时上榜、名次如何、平台内热度如何；跨平台出现是核心信号，同名不同作者不合并。
- **分平台榜**：ClawHub / SkillHub / ModelScope / Skills.sh 各自保留原生名次，不把不同平台的热度相加。
- **GitHub 热榜 + 领域分榜**：GitHub 按仓库 star、机构权威、更新和技能覆盖排序；12 个领域各自有分榜，教育保留 10 主类，科研细分 9 个子类。
- **观察池 / 已发布候选**：观察池（474 个身份）只看来源元数据；已发布候选（29 条）通过规范 / 许可 / 安全 / 静态四门禁，公开源码并保留来源和许可证。

## 榜单层级

| 榜单 | 数量 | 口径 | 数据 |
|---|---:|---|---|
| **全平台总榜** | **379** 个身份 | 4 平台 Top-100（400 条原始行）跨平台聚合 | [`catalog/global-leaderboard.json`](catalog/global-leaderboard.json) |
| **分平台榜** | **400** 条 | 4 个平台各自 Top-100，保留原平台名次 | [`catalog/platform-leaderboards.json`](catalog/platform-leaderboards.json) |
| **GitHub 热榜** | **130** 个仓库 | 12 领域；宽松许可；有效 `SKILL.md`；非 archived/fork | [`catalog/github-leaderboard.json`](catalog/github-leaderboard.json) |
| **领域分榜** | **12** 个领域 | 同领域内按跨平台信号排序（`domain_rank`） | [`catalog/domain-leaderboards.json`](catalog/domain-leaderboards.json) |
| **观察池** | **474** 个身份 | Top-100 + 教育定向 100 条；只展示元数据 | [`catalog/observed.json`](catalog/observed.json) |
| **已发布候选** | **29** 条 | 四门禁通过；状态固定 `high_quality_candidate` | [`catalog/index.json`](catalog/index.json) |

## 全平台总榜 Top 10

<img src="docs/assets/top-global.svg" alt="全平台总榜 Top 10" width="100%">

跨平台分布：2 平台 **13** 个、3 平台 **4** 个、4 平台 **0** 个。总榜权重：跨平台覆盖 30% · 平台名次 25% · 平台内热度 20% · 更新 15% · 权威 10%。仓库 star 单独展示，不进入全平台总榜。

<details>
<summary>Top 10 链接列表</summary>

| # | Skill | 领域 / 子类 | 平台覆盖 | 最佳名次 | 权威 | 信号 |
|---:|---|---|---|---:|---|---:|
| 1 | [self-improving agent](https://clawhub.ai/pskoett/skills/self-improving-agent) | 智能体与工具 / Skill 发现 / 创建 / 记忆 | 3/4 | 1（ClawHub） | 社区 / 个人 | 0.840 |
| 2 | [Self-Improving + Proactive Agent](https://clawhub.ai/ivangdavila/skills/self-improving) | 智能体与工具 / Skill 发现 / 创建 / 记忆 | 3/4 | 3（ClawHub） | 社区 / 个人 | 0.820 |
| 3 | [find-skills](https://skills.sh/vercel-labs/skills/find-skills) | 智能体与工具 / Skill 发现 / 创建 / 记忆 | 2/4 | 1（Skills.sh） | 官方组织 | 0.800 |
| 4 | [Skill Vetter](https://clawhub.ai/spclaudehome/skills/skill-vetter) | 安全与合规 / 漏洞 / 安全扫描 | 3/4 | 2（ClawHub） | 社区 / 个人 | 0.790 |
| 5 | [frontend-design](https://modelscope.cn/skills/@anthropics/frontend-design) | 创意与媒体 / 视觉 / UI 设计 | 2/4 | 8（ModelScope） | 官方组织 | 0.782 |
| 6 | [Github](https://clawhub.ai/steipete/skills/github) | 研发 / 软件 / DevOps / 云 / 部署 | 3/4 | 4（ClawHub） | 社区 / 个人 | 0.777 |
| 7 | [腾讯文档 TENCENT DOCS](https://skillhub.cn/skills/tencent-docs) | 办公 / 文档 / Word | 1/4 | 1（SkillHub） | 认证发布者 | 0.760 |
| 8 | [全国电子印章互认平台](https://skillhub.cn/skills/cic) | 金融与法务 / 知识产权 / 印章 / 存证 | 1/4 | 2（SkillHub） | 认证发布者 | 0.756 |
| 9 | [视频号爆款短视频拆解（付费版：全能）【零一数科·出品】](https://skillhub.cn/skills/lingyi-wx-video-decomposer-plus) | 商业与运营 / 营销 / 增长 / 社媒 | 1/4 | 4（SkillHub） | 认证发布者 | 0.749 |
| 10 | [Proactive Agent](https://clawhub.ai/halthelobster/skills/proactive-agent) | 智能体与工具 / Skill 发现 / 创建 / 记忆 | 2/4 | 8（ClawHub） | 社区 / 个人 | 0.748 |

</details>

## GitHub 热榜 Top 10

<img src="docs/assets/github-top.svg" alt="GitHub 热榜 Top 10" width="100%">

GitHub 榜跨 12 个领域，只收录宽松许可、非 archived/fork、含有效 `SKILL.md` 的活跃仓库。排序权重：仓库 star 55% · 机构权威 20% · 更新 15% · 技能覆盖 10%；star 是仓库级信号，不等于单个 Skill 的安装量。

| # | 仓库 | 主领域 | 仓库 star | 权威 | 技能数 | 信号 |
|---:|---|---|---:|---|---:|---:|
| 1 | [anthropics/skills](https://github.com/anthropics/skills) | 办公 | 210.1k | 官方组织 | 9 | 0.958 |
| 2 | [google-gemini/gemini-cli](https://github.com/google-gemini/gemini-cli) | 研发 / 软件 | 110.1k | 官方组织 | 9 | 0.932 |
| 3 | [bytedance/deer-flow](https://github.com/bytedance/deer-flow) | 科研 | 86.6k | 官方组织 | 10 | 0.926 |
| 4 | [microsoft/ai-agents-for-beginners](https://github.com/microsoft/ai-agents-for-beginners) | 研发 / 软件 | 83.6k | 官方组织 | 6 | 0.906 |
| 5 | [nextlevelbuilder/ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) | 创意与媒体 | 166k | 机构维护者 | 9 | 0.899 |
| 6 | [morluto/rea](https://github.com/morluto/rea) | 研发 / 软件 | 505.4k | 社区 / 个人 | 8 | 0.892 |
| 7 | [paperclipai/paperclip](https://github.com/paperclipai/paperclip) | 研发 / 软件 | 123.3k | 机构维护者 | 10 | 0.891 |
| 8 | [nexu-io/open-design](https://github.com/nexu-io/open-design) | 创意与媒体 | 112.9k | 机构维护者 | 10 | 0.887 |
| 9 | [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) | 创意与媒体 | 110.9k | 机构维护者 | 10 | 0.886 |
| 10 | [KnowifyLab/Understand-Anything](https://github.com/KnowifyLab/Understand-Anything) | 研发 / 软件 | 97.1k | 机构维护者 | 10 | 0.881 |

完整数据：[`catalog/github-leaderboard.json`](catalog/github-leaderboard.json)。

## 分平台榜

| 平台 | Top-N | 排序口径 |
|---|---:|---|
| **ClawHub** | 100 | 平台原生 Top-100 |
| **SkillHub** | 100 | 平台原生 Top-100 |
| **ModelScope** | 100 | ModelScope 公开目录下载量（计算榜） |
| **Skills.sh** | 100 | Skills.sh 安装量 |
| **GitHub** | 130 | 仓库 star + 权威 + 更新 + 技能覆盖 |

分平台榜保留每个平台自己的 Top-100 名次；在[在线排行榜](https://cloudlove93.github.io/InnoSkillHub/search/?view=platform) 顶部切换到“分平台榜”查看各平台明细。

## 领域分榜（12 个领域）

<img src="docs/assets/domain-distribution.svg" alt="12 个领域的观察池与全平台总榜分布" width="100%">

| 场景组 | 领域 | 观察池 | 全平台总榜 | 已发布 | 子类 | 入口 |
|---|---|---:|---:|---:|---:|---|
| 学习与科研 | **教育** | 58 | 2 | 29 | 10 | [`education.md`](domains/education.md) |
| 学习与科研 | **科研** | 18 | 11 | — | 9 | [`research.md`](domains/research.md) |
| 工作与研发 | **办公** | 105 | 86 | — | 8 | [`office.md`](domains/office.md) |
| 工作与研发 | **研发 / 软件** | 48 | 48 | — | 6 | [`software.md`](domains/software.md) |
| 工作与研发 | **数据与 AI** | 13 | 7 | — | 7 | [`data_ai.md`](domains/data_ai.md) |
| 内容与商业 | **创意与媒体** | 71 | 70 | — | 6 | [`creative.md`](domains/creative.md) |
| 内容与商业 | **商业与运营** | 35 | 34 | — | 6 | [`business.md`](domains/business.md) |
| 内容与商业 | **金融与法务** | 23 | 23 | — | 5 | [`finance_legal.md`](domains/finance_legal.md) |
| 专业与生活 | **安全与合规** | 4 | 4 | — | 5 | [`security.md`](domains/security.md) |
| 工作与研发 | **智能体与工具** | 70 | 69 | — | 5 | [`agent_tools.md`](domains/agent_tools.md) |
| 专业与生活 | **工程与制造** | 1 | 1 | — | 5 | [`engineering.md`](domains/engineering.md) |
| 专业与生活 | **生活与健康** | 14 | 13 | — | 7 | [`lifestyle.md`](domains/lifestyle.md) |

证据不足的条目保持 `unsorted`：**14** 个（2.95%），不硬塞。分类依据、领域边界和子类定义见 [`docs/taxonomy.md`](docs/taxonomy.md)。

## 历史趋势

<img src="docs/assets/history-summary.svg" alt="历史趋势摘要" width="100%">

历史趋势基于 **3** 个真实每日快照（2026-12-18 → 2026-12-20）：较上一快照新上榜 **3**、上升 **110**、下降 **108**、下榜 **3**。

趋势来自真实每日快照的排名变化，`NEW` / `▲` / `▼` 都对应真实快照；没有历史点时不画曲线、不插值。资料：[`catalog/history.json`](catalog/history.json)、[`docs/history-trends.md`](docs/history-trends.md)。

## 教育专区：10 个主类

<img src="docs/assets/education-categories.svg" alt="教育 10 主类的已发布候选分布" width="100%">

教育主类按主导交付物唯一归类：课件→`courseware`、教案→`lesson_design`、试卷/作业→`assessment`、批改→`grading`，其余 6 类依次覆盖辅导、讲义、学情图表、家校教务、教研和教学平台。教育科研归 `research_teaching`；通用科研单独在 `research` 领域。

| 教育主类 | 已发布候选 | 观察池 | Top 候选 |
|---|---:|---:|---|
| [课件 / PPT](categories/courseware.md) | 8 | 1 | [pptx](skills/open-source/education/courseware/pptx/README.md)、[pptx-generator](skills/open-source/education/courseware/pptx-generator/README.md)、[html-ppt](skills/open-source/education/courseware/html-ppt/README.md) |
| [教案与教学设计](categories/lesson_design.md) | 2 | 11 | [k12-lesson-prep](skills/open-source/education/lesson_design/k12-lesson-prep/README.md)、[k12-check-for-understanding](skills/open-source/education/lesson_design/k12-check-for-understanding/README.md) |
| [出题 / 作业 / 测评](categories/assessment.md) | 5 | 3 | [assessment-architect](skills/open-source/education/assessment/assessment-architect/README.md)、[lab-forge](skills/open-source/education/assessment/lab-forge/README.md)、[ai-resilient-assignment-redesign](skills/open-source/education/assessment/ai-resilient-assignment-redesign/README.md) |
| [批改与反馈](categories/grading.md) | 1 | 10 | [student-mentor](skills/open-source/education/grading/student-mentor/README.md) |
| [辅导与答疑](categories/tutoring.md) | 6 | 12 | [math-tutor](skills/open-source/education/tutoring/math-tutor/README.md)、[programming-tutor](skills/open-source/education/tutoring/programming-tutor/README.md)、[tutor](skills/open-source/education/tutoring/tutor/README.md) |
| [文档与讲义](categories/document.md) | 2 | 5 | [docx](skills/open-source/education/document/docx/README.md)、[extract-slide-text](skills/open-source/education/document/extract-slide-text/README.md) |
| [成绩 / 学情数据与图表](categories/data_visual.md) | 1 | 0 | [xlsx](skills/open-source/education/data_visual/xlsx/README.md) |
| [家校沟通与教务](categories/communication_admin.md) | 2 | 4 | [course-scheduling-plan](skills/open-source/education/communication_admin/course-scheduling-plan/README.md)、[academic-correspondence](skills/open-source/education/communication_admin/academic-correspondence/README.md) |
| [教研与教育科研](categories/research_teaching.md) | 1 | 3 | [peer-review](skills/open-source/education/research_teaching/peer-review/README.md) |
| [教学工具与平台集成](categories/tools_integration.md) | 1 | 9 | [edu-ai-tools](skills/open-source/education/tools_integration/edu-ai-tools/README.md) |

分类页：[`categories/`](categories/README.md) · 教育领域页：[`domains/education.md`](domains/education.md)。

## 科研：独立领域，9 个子类

| 子类 | 中文 | 主要放什么 |
|---|---|---|
| `literature_review` | 文献检索与综述 | 检索、综述、证据综合 |
| `paper_reading` | 论文阅读与解析 | 单篇/多篇论文拆解 |
| `experiment_design` | 实验设计与方法 | 假设、方案、方法协议 |
| `scientific_writing` | 科研写作与投稿 | 论文写作、基金、科研绘图 |
| `citation_management` | 引用与文献管理 | 引用核查、BibTeX、Zotero |
| `peer_review` | 同行评审与审稿 | 审稿、回复审稿人 |
| `research_data` | 科研数据、复现与计算 | 科研数据、复现、生信流水线 |
| `research_projects` | 科研项目、专利与成果管理 | 科研项目、伦理、专利成果 |
| `other` | 其他科研 | 其他科研工作流 |

入口：[`domains/research.md`](domains/research.md)。教育科研见 [`categories/research_teaching.md`](categories/research_teaching.md)。

## 三类内容与许可

| 类别 | 当前数量 | 展示 | 源码 | 标注 |
|---|---:|---|---|---|
| **第一类：InnoSpark 专属** | 0 | 使用场景 | 不公开源码 | **注册 InnoSpark 使用** |
| **第二类：授权商用** | 0 | 使用场景 | 场景 + 源码（仅权利允许再分发的内容） | **商用需申请** |
| **第三类：开源溯源** | 29 | 使用场景 | 场景 + 源码 + 来源/许可证 | **按原许可证使用** |

第三类当前 29 条，其中 28 条有独立 LICENSE 文件，1 条是 `frontmatter_declared`（`course-scheduling-plan`）。第一类、第二类当前均为 0，等待明确授权内容。规则与模板：[`docs/license-policy.md`](docs/license-policy.md)、[`docs/templates/`](docs/templates/)、[`NOTICE.md`](NOTICE.md)。

## 仓库里有什么

| 文件 / 目录 | 用途 |
|---|---|
| [`catalog/index.json`](catalog/index.json) | 29 个已过四门禁的 `high_quality_candidate` |
| [`catalog/observed.json`](catalog/observed.json) | 474 个观察身份（无源码） |
| [`catalog/global-leaderboard.json`](catalog/global-leaderboard.json) | 全平台总榜（4×Top-100，含历史趋势） |
| [`catalog/platform-leaderboards.json`](catalog/platform-leaderboards.json) | 4 平台原生分榜 + GitHub 入口 |
| [`catalog/github-leaderboard.json`](catalog/github-leaderboard.json) | GitHub 热榜（仓库 star、权威、更新、技能覆盖） |
| [`catalog/domain-leaderboards.json`](catalog/domain-leaderboards.json) | 12 个领域 + unsorted 的领域分榜 |
| [`catalog/history.json`](catalog/history.json) | 真实每日快照、趋势计数与下榜记录 |
| [`catalog/taxonomy.json`](catalog/taxonomy.json) | 12 个领域、教育 10 主类、科研 9 子类 |
| [`catalog/ranking-config.json`](catalog/ranking-config.json) | 总榜、分平台、GitHub 与候选权重 |
| [`docs/taxonomy.md`](docs/taxonomy.md) | 分类体系与领域边界 |
| [`docs/search/index.html`](docs/search/index.html) | 在线排行榜：总榜 / 分平台 / 领域 / 观察 / 候选 |
| [`scripts/build_display.py`](scripts/build_display.py) | 重建 README、领域页、图表和页面数据 |

## 自动更新

- 私有爬虫 `InnoAgent-SkillHarvest` 自动运行 4×100 + 教育定向 100、GitHub 仓库发现与 `SKILL.md` 验证、回源、四门禁和分类；`source_registry` 自动记录新源、健康度、ETag 和增量状态。
- 本仓库 `scripts/build_display.py` 重建展示、SVG 图表和页面数据；`scripts/validate_catalog.py` 在 push 前校验。
- 仓库 star 与平台安装/下载量分开存储、分开展示；跨平台指标不简单相加，同名不同作者不合并。
- ModelScope 使用公开目录扫描后计算下载量排序（89,612/89,626，99.98%）；Skills.sh 使用公开 all-time 接口。
- 本阶段不做 LLM rubric、最终质量评分或 Bench，也不执行候选代码。

更多说明：[`docs/ranking.md`](docs/ranking.md) · [`docs/taxonomy.md`](docs/taxonomy.md) · [`docs/discovery.md`](docs/discovery.md) · [`docs/history-trends.md`](docs/history-trends.md) · [`docs/license-policy.md`](docs/license-policy.md) · [`docs/design-research.md`](docs/design-research.md) · [`docs/compatibility.md`](docs/compatibility.md)
