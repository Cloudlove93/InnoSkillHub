# InnoSkillHub · 全领域 Skill 总榜与开源目录

面向 **9 个领域** 的公开 Skill 发现目录：既有 4 平台 Top-100 的全领域总榜和观察池，也有通过规范/许可/安全/静态门禁的公开源码候选。**不是质量评分/Bench**，本阶段未运行 LLM rubric、judge，未执行候选代码。

- **最近更新**：`2026-12-20T06:57:43.158882+00:00`
- **数据批次**：`edu-20261220-v02-token-pilot-full`
- **全平台总榜输入**：4 平台 × Top-100 = **400** 条原始行，严格身份聚合后 **380** 个 Skill 身份；跨平台出现 2 平台 **12** 个、3 平台 **4** 个、4 平台 **0** 个（不按同名合并）。
- **观察池**：**476** 个身份（含教育定向检索 100 条）；只展示元数据/来源链接，`gate_status=not_evaluated`，不发布源码。
- **已发布源码候选**：**29** 条 `high_quality_candidate`；第三类开源溯源 29 条，第一类/第二类当前 0/0 条（等待明确授权内容）。
- **在线查询**：<https://cloudlove93.github.io/InnoSkillHub/search/>（全平台总榜 / 9 领域 / 教育 10 子类 / 科研细分 / 观察池筛选）。

## 全平台总榜 Top 15（跨平台与榜单信号，不是质量分）

| # | Skill | 领域 / 子类 | 出现平台 | 最佳名次 | 总榜信号 |
|---:|---|---|---|---:|---:|
| 1 | [self-improving agent](https://clawhub.ai/pskoett/skills/self-improving-agent) | 智能体与通用工具 / Skill 发现 / 创建 / 记忆 | 3/4 · ClawHub #1、SkillHub #9、ModelScope #23 | 1（ClawHub） | 0.840 |
| 2 | [Self-Improving + Proactive Agent](https://clawhub.ai/ivangdavila/skills/self-improving) | 智能体与通用工具 / Skill 发现 / 创建 / 记忆 | 3/4 · ClawHub #3、ModelScope #25、SkillHub #37 | 3（ClawHub） | 0.820 |
| 3 | [find-skills](https://skills.sh/vercel-labs/skills/find-skills) | 智能体与通用工具 / Skill 发现 / 创建 / 记忆 | 2/4 · Skills.sh #1、ModelScope #18 | 1（Skills.sh） | 0.800 |
| 4 | [Skill Vetter](https://clawhub.ai/spclaudehome/skills/skill-vetter) | 安全与合规 / 漏洞 / 安全扫描 | 3/4 · ClawHub #2、ModelScope #50、SkillHub #85 | 2（ClawHub） | 0.791 |
| 5 | [frontend-design](https://modelscope.cn/skills/@anthropics/frontend-design) | 创意与媒体 / 视觉 / UI 设计 | 2/4 · ModelScope #8、Skills.sh #14 | 8（ModelScope） | 0.782 |
| 6 | [Github](https://clawhub.ai/steipete/skills/github) | 研发 / 软件 / DevOps / 云 / 部署 | 3/4 · ClawHub #4、ModelScope #75、SkillHub #81 | 4（ClawHub） | 0.777 |
| 7 | [腾讯文档 TENCENT DOCS](https://skillhub.cn/skills/tencent-docs) | 办公 / 文档 / Word | 1/4 · SkillHub #1 | 1（SkillHub） | 0.760 |
| 8 | [全国电子印章互认平台](https://skillhub.cn/skills/cic) | 商业与运营 / 财务 / 法务 / 合同 | 1/4 · SkillHub #2 | 2（SkillHub） | 0.756 |
| 9 | [视频号爆款短视频拆解（付费版：全能）【零一数科·出品】](https://skillhub.cn/skills/lingyi-wx-video-decomposer-plus) | 商业与运营 / 营销 / 增长 / 社媒 | 1/4 · SkillHub #4 | 4（SkillHub） | 0.749 |
| 10 | [Proactive Agent](https://clawhub.ai/halthelobster/skills/proactive-agent) | 智能体与通用工具 / Skill 发现 / 创建 / 记忆 | 2/4 · ClawHub #8、SkillHub #44 | 8（ClawHub） | 0.748 |
| 11 | [视频短视频图片音乐音频配音口播数字人全能创作](https://skillhub.cn/skills/beatra) | 创意与媒体 / 视频 / 音频 / 动画 | 1/4 · SkillHub #5 | 5（SkillHub） | 0.746 |
| 12 | [ima-skills](https://skillhub.cn/skills/ima-skills) | 办公 / 项目 / 知识库 / 文件管理 | 1/4 · SkillHub #6 | 6（SkillHub） | 0.743 |
| 13 | [技能发现·Find Skills](https://skillhub.cn/skills/find-skills) | 智能体与通用工具 / Skill 发现 / 创建 / 记忆 | 1/4 · SkillHub #8 | 8（SkillHub） | 0.737 |
| 14 | [视频号挂车爆单短视频脚本生成【零一数科·出品】](https://skillhub.cn/skills/lingyi-wx-video-script-creator-plus) | 商业与运营 / 营销 / 增长 / 社媒 | 1/4 · SkillHub #10 | 10（SkillHub） | 0.730 |
| 15 | [ontology](https://clawhub.ai/oswalpalash/skills/ontology) | 智能体与通用工具 / Skill 发现 / 创建 / 记忆 | 2/4 · ClawHub #5、SkillHub #95 | 5（ClawHub） | 0.726 |

完整总榜：[`catalog/global-leaderboard.json`](catalog/global-leaderboard.json)；观察池：[`catalog/observed.json`](catalog/observed.json)；权重与身份匹配规则：[`docs/ranking.md`](docs/ranking.md)。

## 9 个领域（不是只有教育；不设 general 域）

| 领域 | 观察池 | 全平台总榜 | 已发布候选 | 子类 | 入口 |
|---|---:|---:|---:|---:|---|
| 教育 | 58 | 1 | 29 | 10 | [`domains/education.md`](domains/education.md) |
| 科研 | 20 | 11 | 0 | 9 | [`domains/research.md`](domains/research.md) |
| 办公 | 103 | 86 | 0 | 8 | [`domains/office.md`](domains/office.md) |
| 研发 / 软件 | 48 | 48 | 0 | 6 | [`domains/software.md`](domains/software.md) |
| 数据与 AI | 17 | 12 | 0 | 7 | [`domains/data_ai.md`](domains/data_ai.md) |
| 创意与媒体 | 69 | 69 | 0 | 6 | [`domains/creative.md`](domains/creative.md) |
| 商业与运营 | 55 | 52 | 0 | 6 | [`domains/business.md`](domains/business.md) |
| 安全与合规 | 7 | 7 | 0 | 5 | [`domains/security.md`](domains/security.md) |
| 智能体与通用工具 | 72 | 71 | 0 | 5 | [`domains/agent_tools.md`](domains/agent_tools.md) |

证据不足的观察条目保持 `unsorted`：**27** 条（5.67%），不硬塞到任何领域。跨领域能力只打 `also_general` 标签，不设 `general` 主类或通用 lane。

## 教育专区：10 个主类

教育里的科研教学归 `research_teaching`；通用科研单独归 `research` 领域并细分为文献、阅读、实验、写作、引用、审稿、科研数据和项目等。

| 主类 | 已发布候选 | 观察池 | Top 候选 |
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

分类页：[`categories/`](categories/README.md)。科研细分域：[`domains/research.md`](domains/research.md)。

## 三类内容与版权规则

| 类别 | 当前数量 | 展示 | 源码 | 标注 | 说明 |
|---|---:|---|---|---|---|
| 第一类：InnoSpark 专属 | 0 | 使用场景 | 不公开源码 | **注册 InnoSpark 使用** | 只展示使用场景、适用对象、输出格式和使用入口；只接收自有或合作方明确授权、仅在 InnoSpark 内提供的内容。 |
| 第二类：授权商用 | 0 | 使用场景 | 场景 + 源码（仅权利允许再分发的内容） | **商用需申请** | 展示场景和源码；只接收我方或合作方拥有再分发权的内容。第三方 MIT/Apache/BSD 代码不能单方面改成商用限制。 |
| 第三类：开源溯源 | 29 | 使用场景 | 场景 + 源码 + 来源/许可证 | **按原许可证使用** | 主要放抓取到的开源 Skill。仅在许可证允许再分发时公开源码，并保留原仓库、路径、commit、作者、LICENSE/NOTICE。 |

> 第一类、第二类目前没有已授权内容，保持 0 条；没有把第三方开源 Skill 改标签塞进去。第三类里的 `course-scheduling-plan` 为 `frontmatter_declared`（只在 SKILL.md frontmatter 写 MIT，无独立 LICENSE 文件），页面已明确标注，未伪造 LICENSE 文件。

## 数据文件与自动化

- `catalog/index.json`：已过门禁的 `high_quality_candidate`（29 条，含公开源码与来源）。
- `catalog/observed.json`：所有平台 Top-100 + 教育定向元数据观察池（无源码，未门禁）。
- `catalog/global-leaderboard.json`：全平台总榜（4×Top-100，无领域偏置）。
- `catalog/domain-leaderboards.json`、`catalog/taxonomy.json`、`catalog/ranking-config.json`、`catalog/metrics.json`。
- `scripts/build_display.py` 重建 README、领域页、教育分类页、榜单和搜索页数据；`scripts/validate_catalog.py` 做发布前校验。
- 定时任务：`.github/workflows/rebuild.yml` 每日重建；`validate.yml` 每次 push 校验；`pages.yml` 部署搜索页。
- 说明：[`docs/usage.md`](docs/usage.md)、[`docs/license-policy.md`](docs/license-policy.md)、[`docs/ranking.md`](docs/ranking.md)、[`docs/discovery.md`](docs/discovery.md)。

## 口径与边界

- **ModelScope**：没有官方下载量榜；本目录按公开目录扫描（当前 `89,612/89,626`，99.98%）本地按下载量排序，明确标注“非官方榜”，14 条无分类项未覆盖。
- **平台指标与仓库 star 分开**：平台下载/安装量 ≠ 单 Skill 热度 ≠ GitHub 仓库 star；跨平台指标不做简单相加。
- **观察池不等于候选**：400 条 Top-100 和 100 条定向结果不会冒充 `high_quality_candidate`；未运行源码门禁就不发布源码。
- **不是质量评分**：全平台总榜和候选榜都只是抓取/发现信号；本阶段未做 LLM rubric、Bench、judge 或候选代码执行。
- 第三方源码按各自 `skills/open-source/.../licenses/` 下的原许可证使用；顶层 LICENSE 仅覆盖本仓库自有脚本/文档，不重授权第三方内容。
