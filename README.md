<div align="center">
  <img src="docs/assets/hero-banner.svg" alt="InnoSkillHub 全领域 Skill 总榜与开源目录" width="100%">
</div>

<p align="center">
  <a href="https://cloudlove93.github.io/InnoSkillHub/search/"><b>在线搜索与总榜</b></a> · <a href="docs/ranking.md">权重口径</a> · <a href="docs/discovery.md">发现池说明</a> · <a href="docs/license-policy.md">许可政策</a> · <a href="catalog/global-leaderboard.json">总榜 JSON</a>
</p>

> [!NOTE]
> 数据批次 `edu-20261220-v02-token-pilot-full` · 最近更新 `2026-12-20T12:32:51.054857+00:00`。这是抓取/筛选/展示目录，**不是质量评分/Bench**；已发布状态只到 `high_quality_candidate`，本阶段 0 次 LLM rubric/judge、0 次候选代码执行。

<p align="center">
  <img src="docs/assets/stat-global.svg" width="210" alt="379 个全平台总榜身份">
  <img src="docs/assets/stat-observed.svg" width="210" alt="475 个观察池身份">
  <img src="docs/assets/stat-published.svg" width="210" alt="29 个已发布源码候选">
  <img src="docs/assets/stat-domains.svg" width="210" alt="9 个领域，教育 10 主类，科研 9 子类">
</p>

## 三句话看懂

- **全平台总榜**：看 4 个平台 Top-100 里“谁同时上榜、名次如何、平台内热度如何”。跨平台出现是强信号，但**不同作者同名不合并**。
- **观察池**：看平台上都抓到了什么，包含 100 条教育定向；只有元数据与来源链接，未跑源码门禁、不复制源码。
- **已发布候选**：过了规范/许可/安全/静态四门禁、且许可允许再分发的 `high_quality_candidate`，才公开源码并保留来源、版本和许可证。

## 三层数据，不要混在一起

| 层级 | 数量 | 里面有什么 | 源码 | 门禁 |
|---|---:|---|---|---|
| **全平台总榜** | **379** 个身份 | 4 平台 Top-100（400 条原始行）按严格身份聚合；看跨平台、名次、热度、更新和权威 | 不发布 | `not_evaluated` |
| **观察池** | **475** 个身份 | Top-100 + 教育定向 100 条；只保留元数据/来源链接 | 不发布 | `not_evaluated` |
| **已发布候选** | **29** 条 | 四门禁通过且许可允许再分发；状态固定 `high_quality_candidate` | 仅第三类开源源 | 四门禁通过 |

```mermaid
flowchart LR
    A["4 平台 Top-100<br/>400 条原始行"] --> C["严格身份合并<br/>379 个身份"]
    B["教育定向 100 条"] --> D["观察池<br/>475 个身份"]
    C --> E["全平台总榜"]
    C --> D
    D --> F["规则分类 / 去重 / 信号"]
    F --> G{"spec / license / security / static"}
    G -->|"通过且许可允许"| H["high_quality_candidate<br/>公开源码候选"]
    G -->|"未通过或许可不清"| I["待核验 / 不发布源码"]
```

## 全平台总榜 Top 10

<img src="docs/assets/top-global.svg" alt="全平台总榜 Top 10" width="100%">

跨平台分布：2 平台 **13** 个、3 平台 **4** 个、4 平台 **0** 个。总榜不使用仓库 star，避免 monorepo 整仓 star 误导；也不按教育/教师加分。完整数据见 [`catalog/global-leaderboard.json`](catalog/global-leaderboard.json)，权重见 [`docs/ranking.md`](docs/ranking.md)。

<details>
<summary>Top 10 链接列表（点击展开）</summary>

| # | Skill | 领域 / 子类 | 平台覆盖 | 最佳名次 | 信号 |
|---:|---|---|---|---:|---:|
| 1 | [self-improving agent](https://clawhub.ai/pskoett/skills/self-improving-agent) | 智能体与通用工具 / Skill 发现 / 创建 / 记忆 | 3/4 · ClawHub #1、SkillHub #9、+1 | 1（ClawHub） | 0.840 |
| 2 | [Self-Improving + Proactive Agent](https://clawhub.ai/ivangdavila/skills/self-improving) | 智能体与通用工具 / Skill 发现 / 创建 / 记忆 | 3/4 · ClawHub #3、ModelScope #25、+1 | 3（ClawHub） | 0.820 |
| 3 | [find-skills](https://skills.sh/vercel-labs/skills/find-skills) | 智能体与通用工具 / Skill 发现 / 创建 / 记忆 | 2/4 · Skills.sh #1、ModelScope #18 | 1（Skills.sh） | 0.800 |
| 4 | [Skill Vetter](https://clawhub.ai/spclaudehome/skills/skill-vetter) | 安全与合规 / 漏洞 / 安全扫描 | 3/4 · ClawHub #2、ModelScope #50、+1 | 2（ClawHub） | 0.791 |
| 5 | [frontend-design](https://modelscope.cn/skills/@anthropics/frontend-design) | 创意与媒体 / 视觉 / UI 设计 | 2/4 · ModelScope #8、Skills.sh #14 | 8（ModelScope） | 0.782 |
| 6 | [Github](https://clawhub.ai/steipete/skills/github) | 研发 / 软件 / DevOps / 云 / 部署 | 3/4 · ClawHub #4、ModelScope #75、+1 | 4（ClawHub） | 0.777 |
| 7 | [腾讯文档 TENCENT DOCS](https://skillhub.cn/skills/tencent-docs) | 办公 / 文档 / Word | 1/4 · SkillHub #1 | 1（SkillHub） | 0.760 |
| 8 | [全国电子印章互认平台](https://skillhub.cn/skills/cic) | 商业与运营 / 财务 / 法务 / 合同 | 1/4 · SkillHub #2 | 2（SkillHub） | 0.756 |
| 9 | [视频号爆款短视频拆解（付费版：全能）【零一数科·出品】](https://skillhub.cn/skills/lingyi-wx-video-decomposer-plus) | 商业与运营 / 营销 / 增长 / 社媒 | 1/4 · SkillHub #4 | 4（SkillHub） | 0.749 |
| 10 | [Proactive Agent](https://clawhub.ai/halthelobster/skills/proactive-agent) | 智能体与通用工具 / Skill 发现 / 创建 / 记忆 | 2/4 · ClawHub #8、SkillHub #44 | 8（ClawHub） | 0.748 |

</details>

## 历史趋势与领域分榜

<img src="docs/assets/history-summary.svg" alt="历史趋势摘要" width="100%">

历史趋势基于 **3** 个真实每日快照（2026-12-18 → 2026-12-20）：较上一快照新上榜 **3**、上升 **83**、下降 **57**、下榜 **3**。

趋势来自真实的跨日 Top-100 快照，不用假曲线、不插值；表中 `NEW`、`▲/▼` 和 sparkline 都来自快照之间的排名变化。每个领域页是独立**领域分榜**：用同一套跨平台信号在该领域内排序（`domain_rank`），不改变全平台总榜。

资料：[`catalog/history.json`](catalog/history.json)、[`docs/history-trends.md`](docs/history-trends.md)、[`catalog/domain-leaderboards.json`](catalog/domain-leaderboards.json)。

## 9 个领域（每个都是独立分榜；不设 general 域）

<img src="docs/assets/domain-distribution.svg" alt="9 个领域的观察池与全平台总榜分布" width="100%">

| 领域 | 观察池 | 全平台总榜 | 已发布 | 子类 | 入口 |
|---|---:|---:|---:|---:|---|
| **教育** | 58 | 1 | 29 | 10 | [`education.md`](domains/education.md) |
| **科研** | 20 | 11 | — | 9 | [`research.md`](domains/research.md) |
| **办公** | 103 | 86 | — | 8 | [`office.md`](domains/office.md) |
| **研发 / 软件** | 48 | 48 | — | 6 | [`software.md`](domains/software.md) |
| **数据与 AI** | 17 | 12 | — | 7 | [`data_ai.md`](domains/data_ai.md) |
| **创意与媒体** | 68 | 68 | — | 6 | [`creative.md`](domains/creative.md) |
| **商业与运营** | 55 | 52 | — | 6 | [`business.md`](domains/business.md) |
| **安全与合规** | 7 | 7 | — | 5 | [`security.md`](domains/security.md) |
| **智能体与通用工具** | 72 | 71 | — | 5 | [`agent_tools.md`](domains/agent_tools.md) |

证据不足的观察条目保持 `unsorted`：**27** 个（5.68%），不硬塞。跨领域能力只写 `also_general` 标签，不设 `general` 主类或通用 lane。

> 点任一领域进入分榜：教育内科研看 `research_teaching`，通用科研在独立 `research` 分榜（再细分 9 个子类）；分榜不是质量分。

## 教育专区：10 个主类

<img src="docs/assets/education-categories.svg" alt="教育 10 主类的已发布候选分布" width="100%">

教育里的科研教学归 `research_teaching`；通用科研单独归 `research` 领域。通用型 Skill 只打 `also_general` 标签，不单设类别。

| 教育主类 | 已发布候选 | 观察池 | Top 候选 |
|---|---:|---:|---|
| [课件 / PPT](categories/courseware.md) | 8 | 3 | [pptx](skills/open-source/education/courseware/pptx/README.md)、[pptx-generator](skills/open-source/education/courseware/pptx-generator/README.md)、[html-ppt](skills/open-source/education/courseware/html-ppt/README.md) |
| [教案与教学设计](categories/lesson_design.md) | 2 | 10 | [k12-lesson-prep](skills/open-source/education/lesson_design/k12-lesson-prep/README.md)、[k12-check-for-understanding](skills/open-source/education/lesson_design/k12-check-for-understanding/README.md) |
| [出题 / 作业 / 测评](categories/assessment.md) | 5 | 7 | [assessment-architect](skills/open-source/education/assessment/assessment-architect/README.md)、[lab-forge](skills/open-source/education/assessment/lab-forge/README.md)、[ai-resilient-assignment-redesign](skills/open-source/education/assessment/ai-resilient-assignment-redesign/README.md) |
| [批改与反馈](categories/grading.md) | 1 | 8 | [student-mentor](skills/open-source/education/grading/student-mentor/README.md) |
| [辅导与答疑](categories/tutoring.md) | 6 | 12 | [math-tutor](skills/open-source/education/tutoring/math-tutor/README.md)、[programming-tutor](skills/open-source/education/tutoring/programming-tutor/README.md)、[tutor](skills/open-source/education/tutoring/tutor/README.md) |
| [文档与讲义](categories/document.md) | 2 | 3 | [docx](skills/open-source/education/document/docx/README.md)、[extract-slide-text](skills/open-source/education/document/extract-slide-text/README.md) |
| [成绩 / 学情数据与图表](categories/data_visual.md) | 1 | 0 | [xlsx](skills/open-source/education/data_visual/xlsx/README.md) |
| [家校沟通与教务](categories/communication_admin.md) | 2 | 9 | [course-scheduling-plan](skills/open-source/education/communication_admin/course-scheduling-plan/README.md)、[academic-correspondence](skills/open-source/education/communication_admin/academic-correspondence/README.md) |
| [教研与教育科研](categories/research_teaching.md) | 1 | 1 | [peer-review](skills/open-source/education/research_teaching/peer-review/README.md) |
| [教学工具与平台集成](categories/tools_integration.md) | 1 | 5 | [edu-ai-tools](skills/open-source/education/tools_integration/edu-ai-tools/README.md) |

分类页：[`categories/`](categories/README.md) · 教育领域页：[`domains/education.md`](domains/education.md)。

## 科研：独立领域，9 个细分

科研不再混在教育里，也不挤成一个“research”大桶：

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

入口：[`domains/research.md`](domains/research.md)。教育科研看 [`categories/research_teaching.md`](categories/research_teaching.md)。

## 三类内容与许可

| 类别 | 当前数量 | 展示 | 源码 | 标注 |
|---|---:|---|---|---|
| **第一类：InnoSpark 专属** | 0 | 使用场景 | 不公开源码 | **注册 InnoSpark 使用** |
| **第二类：授权商用** | 0 | 使用场景 | 场景 + 源码（仅权利允许再分发的内容） | **商用需申请** |
| **第三类：开源溯源** | 29 | 使用场景 | 场景 + 源码 + 来源/许可证 | **按原许可证使用** |

> [!IMPORTANT]
> 第三类当前 29 条，其中 28 条有独立 LICENSE 文件，1 条是 `frontmatter_declared`（`course-scheduling-plan`：只在上游 `SKILL.md` frontmatter 声明 MIT，没有独立 LICENSE 文件，页面已明确标注，未伪造 LICENSE 文本）。
> 第一类/第二类目前都是 0 条，等待明确授权内容；没有把第三方开源 Skill 硬塞进去。顶层 MIT `LICENSE` 只覆盖本项目自有脚本/文档，不重授权第三方源码。

规则与模板：[`docs/license-policy.md`](docs/license-policy.md)、[`docs/templates/`](docs/templates/)、[`NOTICE.md`](NOTICE.md)。

## 仓库里有什么

| 目录/文件 | 用途 |
|---|---|
| [`catalog/index.json`](catalog/index.json) | 29 个已过四门禁的 `high_quality_candidate` |
| [`catalog/observed.json`](catalog/observed.json) | 475 个观察身份（无源码、未门禁） |
| [`catalog/global-leaderboard.json`](catalog/global-leaderboard.json) | 全平台总榜（4×Top-100，严格身份聚合，含历史趋势字段） |
| [`catalog/history.json`](catalog/history.json) | 真实每日快照、趋势计数与下榜记录 |
| [`catalog/domain-leaderboards.json`](catalog/domain-leaderboards.json) | 9 个领域 + unsorted 的领域分榜（domain_rank） |
| [`catalog/taxonomy.json`](catalog/taxonomy.json) | 9 个领域、教育 10 主类、科研 9 子类 |
| [`catalog/ranking-config.json`](catalog/ranking-config.json) | 总榜权重 + 已发布教育候选权重 |
| [`domains/`](domains/README.md) | 9 个领域页 |
| [`categories/`](categories/README.md) | 教育 10 主类页 |
| [`skills/`](skills/README.md) | 第一/二/三类内容；目前只有第三类 29 条有源码 |
| [`docs/search/index.html`](docs/search/index.html) | GitHub Pages 在线搜索/总榜/领域分榜/筛选页 |
| [`docs/history-trends.md`](docs/history-trends.md) | 历史趋势与领域分榜口径 |
| [`docs/data/details/`](docs/data/details/) | 按领域懒加载的完整观察元数据（首屏不加载） |
| [`scripts/build_display.py`](scripts/build_display.py) | 重建 README、领域页、分类页、榜单、图表和页面数据 |
| [`scripts/validate_catalog.py`](scripts/validate_catalog.py) | 发布前 fail-closed 校验 |

## 自动更新与边界

- 私有爬虫 `InnoAgent-SkillHarvest` 完成 4 平台 Top-100 + 教育定向、回源、四门禁、去重和分类后，导出 `catalog/` 与合规源码。
- 本仓库 `scripts/build_display.py` 定期重建展示、SVG 图表和搜索数据；`scripts/validate_catalog.py` 在每次 push 时校验。
- **ModelScope** 没有官方下载量榜：本批按公开目录扫描（`89,612/89,626`，99.98%）本地按下载量排序，明确标注“非官方榜”，14 条无分类项未覆盖。
- **Skills.sh** 使用公开 `/api/skills/all-time/` 接口获取 Top-100；旧 `/api/v1/skills` 401 不作为本轮数据来源。
- 仓库 star 与平台安装/下载量分开；跨平台指标不简单相加；同名不同作者不合并。
- **本阶段未做质量评分/Bench**：0 次 LLM rubric/adapter/B/S/judge、0 次候选代码执行、0 外部模型 token。

更多说明：[`docs/usage.md`](docs/usage.md) · [`docs/ranking.md`](docs/ranking.md) · [`docs/discovery.md`](docs/discovery.md) · [`docs/history-trends.md`](docs/history-trends.md) · [`docs/license-policy.md`](docs/license-policy.md) · [`docs/design-research.md`](docs/design-research.md) · [`docs/compatibility.md`](docs/compatibility.md)
