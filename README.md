# InnoSpark 教育 Skill 库 · InnoSkillHub

面向教师的 10 类教育 Skill 公开目录，按权益和许可分成三类，保留来源、许可证和抓取信号。

- **最近更新**：`2026-12-20T06:30:30.039995+00:00`
- **数据批次**：`edu-20261220-v02-token-pilot-full`
- **已收录**：**29** 条；第三类开源溯源 29 条，第一类/第二类目前 0/0 条（等待授权内容）。
- **在线查询**：<https://cloudlove93.github.io/InnoSkillHub/search/>（首次需在仓库 Settings → Pages 选择 GitHub Actions；未开启时可直接看 `docs/search/index.html` 或 `catalog/index.json`）。
- **边界**：本仓库是抓取/整理/展示目录，**不是质量评分或 Bench**；`signal_score` 只是抓取信号排序，不是质量分。

## 三类内容与版权规则

| 类别 | 当前数量 | 展示 | 源码 | 标注 | 说明 |
|---|---:|---|---|---|---|
| 第一类：InnoSpark 专属 | 0 | 使用场景 | 不公开源码 | **注册 InnoSpark 使用** | 只展示使用场景、适用对象和使用入口。只接收我们自有或合作方明确授权、只在 InnoSpark 内提供的内容。 |
| 第二类：授权商用 | 0 | 使用场景 | 场景 + 源码（仅权利允许再分发的内容） | **商用需申请** | 展示场景和源码；只接收我方或合作方拥有再分发权的内容。原项目的 LICENSE/NOTICE 仍保留，不能把第三方 MIT/Apache 代码单方面改成商用限制。 |
| 第三类：开源溯源 | 29 | 使用场景 | 场景 + 源码 + 来源/许可证 | **按原许可证使用** | 主要放爬取到的开源 Skill。只在许可证允许再分发时公开源码，并保留原仓库、路径、commit、作者、LICENSE/NOTICE。 |

> 爬取来的开源 Skill 主要放第三类。只有许可证允许再分发、来源和 LICENSE/NOTICE 完整的包才公开源码；许可不清、限制再分发、缺规范/缺安全扫描的条目只放元数据或单独列为待核验，不偷放源码，也不把第三方 MIT/Apache 代码改成“商用需申请”。

## 抓取信号榜 Top 10（不是质量分）

| # | Skill | 主类 | 来源层级 | 信号分 | 来源 |
|---:|---|---|---|---:|---|
| 1 | [k12-lesson-prep](skills/open-source/lesson_design/k12-lesson-prep/README.md) | 教案与教学设计 | T1_official_benchmark | 0.971 | anthropics/k12-teacher-skills/plugin/skills/k12-lesson-prep |
| 2 | [k12-check-for-understanding](skills/open-source/lesson_design/k12-check-for-understanding/README.md) | 教案与教学设计 | T1_official_benchmark | 0.960 | anthropics/k12-teacher-skills/plugin/skills/k12-check-for-understanding |
| 3 | [pptx](skills/open-source/courseware/pptx/README.md) | 课件 / PPT | T1_official_benchmark | 0.913 | anthropics/skills/skills/pptx |
| 4 | [assessment-architect](skills/open-source/assessment/assessment-architect/README.md) | 出题 / 作业 / 测评 | T4_long_tail | 0.872 | YujxZJCN/teaching-skills/assessment-architect |
| 5 | [lab-forge](skills/open-source/assessment/lab-forge/README.md) | 出题 / 作业 / 测评 | T4_long_tail | 0.872 | YujxZJCN/teaching-skills/lab-forge |
| 6 | [student-mentor](skills/open-source/grading/student-mentor/README.md) | 批改与反馈 | T4_long_tail | 0.872 | YujxZJCN/teaching-skills/student-mentor |
| 7 | [deck-template-retouch](skills/open-source/courseware/deck-template-retouch/README.md) | 课件 / PPT | T4_long_tail | 0.846 | DongFFF/courseware-skills/skills/deck-template-retouch |
| 8 | [textbook-to-courseware](skills/open-source/courseware/textbook-to-courseware/README.md) | 课件 / PPT | T4_long_tail | 0.846 | DongFFF/courseware-skills/skills/textbook-to-courseware |
| 9 | [pptx-generator](skills/open-source/courseware/pptx-generator/README.md) | 课件 / PPT | T3_high_star_repo | 0.826 | MiniMax-AI/skills/skills/pptx-generator |
| 10 | [academic-correspondence](skills/open-source/communication_admin/academic-correspondence/README.md) | 家校沟通与教务 | T4_long_tail | 0.825 | EtherealMingo/university-teacher-skills/skills/academic-correspondence |

完整榜单：[`catalog/leaderboard.json`](catalog/leaderboard.json)；权重和计算方式：[`docs/ranking.md`](docs/ranking.md)。

## 10 个教育主类

| 主类 | 数量 | 信号分 Top 3 |
|---|---:|---|
| [课件 / PPT](categories/courseware.md) | 8 | [pptx](skills/open-source/courseware/pptx/README.md)、[deck-template-retouch](skills/open-source/courseware/deck-template-retouch/README.md)、[textbook-to-courseware](skills/open-source/courseware/textbook-to-courseware/README.md) |
| [教案与教学设计](categories/lesson_design.md) | 2 | [k12-lesson-prep](skills/open-source/lesson_design/k12-lesson-prep/README.md)、[k12-check-for-understanding](skills/open-source/lesson_design/k12-check-for-understanding/README.md) |
| [出题 / 作业 / 测评](categories/assessment.md) | 5 | [assessment-architect](skills/open-source/assessment/assessment-architect/README.md)、[lab-forge](skills/open-source/assessment/lab-forge/README.md)、[ai-resilient-assignment-redesign](skills/open-source/assessment/ai-resilient-assignment-redesign/README.md) |
| [批改与反馈](categories/grading.md) | 1 | [student-mentor](skills/open-source/grading/student-mentor/README.md) |
| [辅导与答疑](categories/tutoring.md) | 6 | [math-tutor](skills/open-source/tutoring/math-tutor/README.md)、[programming-tutor](skills/open-source/tutoring/programming-tutor/README.md)、[tutor](skills/open-source/tutoring/tutor/README.md) |
| [文档处理](categories/document.md) | 2 | [docx](skills/open-source/document/docx/README.md)、[extract-slide-text](skills/open-source/document/extract-slide-text/README.md) |
| [数据 / 表格 / 图表](categories/data_visual.md) | 1 | [xlsx](skills/open-source/data_visual/xlsx/README.md) |
| [家校沟通与教务](categories/communication_admin.md) | 2 | [academic-correspondence](skills/open-source/communication_admin/academic-correspondence/README.md)、[course-scheduling-plan](skills/open-source/communication_admin/course-scheduling-plan/README.md) |
| [教研与科研](categories/research_teaching.md) | 1 | [peer-review](skills/open-source/research_teaching/peer-review/README.md) |
| [教学工具与平台集成](categories/tools_integration.md) | 1 | [edu-ai-tools](skills/open-source/tools_integration/edu-ai-tools/README.md) |

分类页面：[`categories/`](categories/README.md)。

## 兼容/待核验

- 当前有 **6** 条需要补 frontmatter、补许可或通过门禁的来源；只展示场景/来源链接，不发布源码。
- 详情：[`docs/compatibility.md`](docs/compatibility.md)。
- 我们**不要求上游改规范**；能兼容展示的在目录里标注 `兼容/待补`，但不伪装成“标准通过”或候选。

## 自动化与数据

- 数据源：`catalog/index.json`；生成的榜单：`catalog/leaderboard.json`；搜索页数据：`docs/data/index.json`。
- 服务器侧爬虫跑完后更新目录和合规源码；仓库内 `scripts/build_display.py` 重建 README、分类页、榜单和搜索数据。
- 定时任务：`.github/workflows/rebuild.yml`（每天重建并提交变化）；`pages.yml` 部署搜索页；`validate.yml` 校验目录。
- 说明：[`docs/usage.md`](docs/usage.md)、[`docs/license-policy.md`](docs/license-policy.md)、[`docs/ranking.md`](docs/ranking.md)。

## 抓取口径提醒

- **ModelScope** 没有官方下载量榜；本目录里的 ModelScope 信号来自公开目录扫描（当前覆盖 `89,612/89,626`，99.98%），由本地按下载量计算，明确标注“非官方榜”，14 条无分类项暂未覆盖。
- `repo_stars` 是**仓库级**信号，不是单个 Skill 的下载/安装量；平台下载/安装量单独记录。
- 第三方源码按各自 `skills/<class>/<category>/<slug>/licenses/` 下的原许可证使用；本仓库不更改原许可。如版权方要求下架，请提 Issue，我们核验后处理。
