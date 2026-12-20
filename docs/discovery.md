# 发现池与全平台总榜

本页解释 `catalog/observed.json` 与 `catalog/global-leaderboard.json`。它们都是**发现阶段数据**，不是 `high_quality_candidate`，默认不发布源码。

## 本次小跑范围

- 4 平台 Top-100：400 条原始行（ClawHub / SkillHub / ModelScope / Skills.sh 各 100）
- 教育定向检索：100 条
- 合并后观察池：475 个身份（其中仅定向发现、未入 Top-100 的 96 个）
- 全平台总榜身份：379 个（来自 400 条 Top-100）
- 证据不足保持 `unsorted`：27 个（5.68%）

## 历史快照

当前共有 **3** 个真实每日快照；上一快照新上榜 **3**、下榜 **3**。策略：one latest complete snapshot per UTC day, same 4-platform row scope; current day always uses the current run; no synthetic history。

| 日期 | 快照 run | 平台行 | 身份数 | 当前 |
|---|---|---:|---:|---|
| 2026-12-18 | `edu-20261218-v02-pilot` | 400 | 372 | 否 |
| 2026-12-19 | `edu-20261219-v02-fetch-fix-discovery-r3` | 400 | 379 | 否 |
| 2026-12-20 | `edu-20261220-v02-token-pilot-full` | 400 | 379 | 是 |

> 历史趋势来自本项目真实 4 平台 Top-100 每日快照（每个 UTC 日取最新完整快照）；平台榜单变化与采集/回源修正都会反映到趋势里，不按同名合并，也不代表质量分。

## 观察池 vs 已发布候选

| 层级 | 文件 | 状态 | 是否发布源码 | 是否已跑门禁 |
|---|---|---|---|---|
| 平台观察池 | `catalog/observed.json` | `observed` | 否 | 否（`not_evaluated`） |
| 全平台总榜 | `catalog/global-leaderboard.json` | 观察排序 | 否 | 否 |
| 已发布候选 | `catalog/index.json` | `high_quality_candidate` | 仅许可允许的开源源 | 是（spec/license/security/static） |

## 全平台总榜（全部领域）

| # | Skill | 领域 / 子类 | 出现平台 | 最佳名次 | 信号 |
|---:|---|---|---|---:|---:|
| 1 | [self-improving agent](https://clawhub.ai/pskoett/skills/self-improving-agent) | 智能体与通用工具 / Skill 发现 / 创建 / 记忆 | 3/4 · ClawHub #1、SkillHub #9、ModelScope #23 | 1 | 0.840 |
| 2 | [Self-Improving + Proactive Agent](https://clawhub.ai/ivangdavila/skills/self-improving) | 智能体与通用工具 / Skill 发现 / 创建 / 记忆 | 3/4 · ClawHub #3、ModelScope #25、SkillHub #37 | 3 | 0.820 |
| 3 | [find-skills](https://skills.sh/vercel-labs/skills/find-skills) | 智能体与通用工具 / Skill 发现 / 创建 / 记忆 | 2/4 · Skills.sh #1、ModelScope #18 | 1 | 0.800 |
| 4 | [Skill Vetter](https://clawhub.ai/spclaudehome/skills/skill-vetter) | 安全与合规 / 漏洞 / 安全扫描 | 3/4 · ClawHub #2、ModelScope #50、SkillHub #85 | 2 | 0.791 |
| 5 | [frontend-design](https://modelscope.cn/skills/@anthropics/frontend-design) | 创意与媒体 / 视觉 / UI 设计 | 2/4 · ModelScope #8、Skills.sh #14 | 8 | 0.782 |
| 6 | [Github](https://clawhub.ai/steipete/skills/github) | 研发 / 软件 / DevOps / 云 / 部署 | 3/4 · ClawHub #4、ModelScope #75、SkillHub #81 | 4 | 0.777 |
| 7 | [腾讯文档 TENCENT DOCS](https://skillhub.cn/skills/tencent-docs) | 办公 / 文档 / Word | 1/4 · SkillHub #1 | 1 | 0.760 |
| 8 | [全国电子印章互认平台](https://skillhub.cn/skills/cic) | 商业与运营 / 财务 / 法务 / 合同 | 1/4 · SkillHub #2 | 2 | 0.756 |
| 9 | [视频号爆款短视频拆解（付费版：全能）【零一数科·出品】](https://skillhub.cn/skills/lingyi-wx-video-decomposer-plus) | 商业与运营 / 营销 / 增长 / 社媒 | 1/4 · SkillHub #4 | 4 | 0.749 |
| 10 | [Proactive Agent](https://clawhub.ai/halthelobster/skills/proactive-agent) | 智能体与通用工具 / Skill 发现 / 创建 / 记忆 | 2/4 · ClawHub #8、SkillHub #44 | 8 | 0.748 |
| 11 | [视频短视频图片音乐音频配音口播数字人全能创作](https://skillhub.cn/skills/beatra) | 创意与媒体 / 视频 / 音频 / 动画 | 1/4 · SkillHub #5 | 5 | 0.746 |
| 12 | [ima-skills](https://skillhub.cn/skills/ima-skills) | 办公 / 项目 / 知识库 / 文件管理 | 1/4 · SkillHub #6 | 6 | 0.743 |
| 13 | [技能发现·Find Skills](https://skillhub.cn/skills/find-skills) | 智能体与通用工具 / Skill 发现 / 创建 / 记忆 | 1/4 · SkillHub #8 | 8 | 0.737 |
| 14 | [视频号挂车爆单短视频脚本生成【零一数科·出品】](https://skillhub.cn/skills/lingyi-wx-video-script-creator-plus) | 商业与运营 / 营销 / 增长 / 社媒 | 1/4 · SkillHub #10 | 10 | 0.730 |
| 15 | [ontology](https://clawhub.ai/oswalpalash/skills/ontology) | 智能体与通用工具 / Skill 发现 / 创建 / 记忆 | 2/4 · ClawHub #5、SkillHub #95 | 5 | 0.726 |
| 16 | [Humanizer](https://clawhub.ai/biostartechnology/skills/humanizer) | 创意与媒体 / 文案 / 写作 / 润色 | 2/4 · ClawHub #12、SkillHub #65 | 12 | 0.726 |
| 17 | [dev-expert](https://modelscope.cn/skills/ebandao/dev-expert) | 研发 / 软件 / 代码生成与编辑 | 1/4 · ModelScope #1 | 1 | 0.724 |
| 18 | [AdMapix](https://clawhub.ai/fly0pants/skills/admapix) | 商业与运营 / 营销 / 增长 / 社媒 | 2/4 · ClawHub #13、SkillHub #67 | 13 | 0.723 |
| 19 | [agent-browser](https://skills.sh/vercel-labs/agent-browser/agent-browser) | 智能体与通用工具 / 浏览器 / 搜索 | 1/4 · Skills.sh #2 | 2 | 0.720 |
| 20 | [Skill Creator](https://clawhub.ai/chindden/skills/skill-creator) | 智能体与通用工具 / Skill 发现 / 创建 / 记忆 | 2/4 · ClawHub #19、SkillHub #48 | 19 | 0.720 |
| 21 | [视频号爆款文案生成（体验版）【零一数科·出品】](https://skillhub.cn/skills/lingyi-wx-viral-script-generator) | 商业与运营 / 营销 / 增长 / 社媒 | 1/4 · SkillHub #14 | 14 | 0.719 |
| 22 | [育儿专家](https://skillhub.cn/skills/parenting-expert) | 智能体与通用工具 / 其他智能体与个人助手 | 1/4 · SkillHub #3 | 3 | 0.718 |
| 23 | [Weather](https://clawhub.ai/steipete/skills/weather) | 智能体与通用工具 / 浏览器 / 搜索 | 2/4 · ClawHub #9、ModelScope #36 | 9 | 0.713 |
| 24 | [remotion-best-practices](https://skills.sh/remotion-dev/skills/remotion-best-practices) | 创意与媒体 / 视频 / 音频 / 动画 | 2/4 · Skills.sh #25、ModelScope #73 | 25 | 0.705 |
| 25 | [防骗大师.Skill](https://skillhub.cn/skills/anti-fraud) | 智能体与通用工具 / 通讯 / 消息 / 电话 | 1/4 · SkillHub #7 | 7 | 0.705 |
| 26 | [爆款内容预检（付费版）【零一数科·出品】](https://skillhub.cn/skills/lingyi-content-quality-check) | 商业与运营 / 营销 / 增长 / 社媒 | 1/4 · SkillHub #20 | 20 | 0.703 |
| 27 | [文案去AI味+真人点评](https://skillhub.cn/skills/lingyi-copy-de-ai-human-eval) | 创意与媒体 / 文案 / 写作 / 润色 | 1/4 · SkillHub #23 | 23 | 0.695 |
| 28 | [文章去AI味工具](https://skillhub.cn/skills/unclecheng-reduce-ai-perception-v2) | 创意与媒体 / 文案 / 写作 / 润色 | 1/4 · SkillHub #11 | 11 | 0.693 |
| 29 | [anti-fraud](https://skillhub.cn/skills/anti-fraud) | 智能体与通用工具 / 通讯 / 消息 / 电话 | 1/4 · SkillHub #12 | 12 | 0.690 |
| 30 | [育儿专家](https://skillhub.cn/skills/parenting-expert) | 智能体与通用工具 / 其他智能体与个人助手 | 1/4 · SkillHub #13 | 13 | 0.687 |
| 31 | [腾讯文档在线协作自动化](https://skillhub.cn/skills/tencent-docs) | 办公 / 文档 / Word | 1/4 · SkillHub #26 | 26 | 0.686 |
| 32 | [Word / DOCX](https://clawhub.ai/ivangdavila/skills/word-docx) | 办公 / 文档 / Word | 2/4 · ClawHub #22、SkillHub #99 | 22 | 0.684 |
| 33 | [反诈专家](https://skillhub.cn/skills/anti-fraud) | 安全与合规 / 合规 / 隐私 / 凭证 | 1/4 · SkillHub #15 | 15 | 0.682 |
| 34 | [parenting-expert](https://skillhub.cn/skills/parenting-expert) | 智能体与通用工具 / 其他智能体与个人助手 | 1/4 · SkillHub #16 | 16 | 0.679 |
| 35 | [WPS Office 全家桶](https://skillhub.cn/skills/wps-office-suite) | 办公 / 文档 / Word | 1/4 · SkillHub #17 | 17 | 0.676 |
| 36 | [Excel / XLSX](https://clawhub.ai/ivangdavila/skills/excel-xlsx) | 办公 / 表格 / Excel | 2/4 · ClawHub #30、SkillHub #88 | 30 | 0.673 |
| 37 | [天机商查(完全免费)](https://skillhub.cn/skills/tianji-business-search) | 商业与运营 / 销售 / CRM / 招投标 | 1/4 · SkillHub #18 | 18 | 0.673 |
| 38 | [OneSkills](https://modelscope.cn/skills/OneScience/oneskills) | 科研 / 科研项目、专利与成果管理 | 1/4 · ModelScope #2 | 2 | 0.671 |
| 39 | [AI定制歌曲｜送人的生日歌·婚礼表白歌·Suno写歌](https://skillhub.cn/skills/dev-god) | 创意与媒体 / 视频 / 音频 / 动画 | 1/4 · SkillHub #31 | 31 | 0.671 |
| 40 | [Agent Browser](https://skillhub.cn/skills/agent-browser) | 智能体与通用工具 / 浏览器 / 搜索 | 1/4 · SkillHub #19 | 19 | 0.670 |
| 41 | [李白.Skill](https://skillhub.cn/skills/libai) | 创意与媒体 / 文案 / 写作 / 润色 | 1/4 · SkillHub #21 | 21 | 0.665 |
| 42 | [ppt-generator-skill](https://skillhub.cn/skills/ppt-generator-skill) | 办公 / 演示 / PPT | 1/4 · SkillHub #22 | 22 | 0.662 |
| 43 | [秘书材料星公文写作-妙笔skill](https://skillhub.cn/skills/gongwen-writting-2) | 办公 / 文档 / Word | 1/4 · SkillHub #35 | 35 | 0.660 |
| 44 | [design-mobile-apps](https://skills.sh/designed-by-ai/skills/design-mobile-apps) | 创意与媒体 / 视觉 / UI 设计 | 1/4 · Skills.sh #3 | 3 | 0.658 |
| 45 | [天机商查(完全免费)](https://skillhub.cn/skills/tiandao-tianji-business-search) | 商业与运营 / 销售 / CRM / 招投标 | 1/4 · SkillHub #24 | 24 | 0.657 |
| 46 | [hyperframes-cli](https://skills.sh/heygen-com/hyperframes/hyperframes-cli) | 创意与媒体 / 视频 / 音频 / 动画 | 1/4 · Skills.sh #4 | 4 | 0.654 |
| 47 | [全能金融爬虫](https://skillhub.cn/skills/cnfinancialscraper) | 数据与 AI / 数据分析与指标 | 1/4 · SkillHub #25 | 25 | 0.654 |
| 48 | [AIGC过程存证](https://skillhub.cn/skills/aigccertspro) | 安全与合规 / 合规 / 隐私 / 凭证 | 1/4 · SkillHub #38 | 38 | 0.653 |
| 49 | [hyperframes](https://skills.sh/heygen-com/hyperframes/hyperframes) | 创意与媒体 / 视频 / 音频 / 动画 | 1/4 · Skills.sh #5 | 5 | 0.651 |
| 50 | [skill-creator](https://modelscope.cn/skills/@anthropics/skill-creator) | 智能体与通用工具 / Skill 发现 / 创建 / 记忆 | 1/4 · ModelScope #6 | 6 | 0.650 |
| 51 | [WPS Office 全家桶](https://skillhub.cn/skills/wps-office-suite) | 办公 / 办公自动化与套件集成 | 1/4 · SkillHub #27 | 27 | 0.648 |
| 52 | [media-use](https://skills.sh/heygen-com/hyperframes/media-use) | 创意与媒体 / 视频 / 音频 / 动画 | 1/4 · Skills.sh #6 | 6 | 0.647 |
| 53 | [WPS全家桶·办公管家.Skill](https://skillhub.cn/skills/wps-office-suite) | 办公 / 文档 / Word | 1/4 · SkillHub #28 | 28 | 0.645 |
| 54 | [grill-me](https://skills.sh/mattpocock/skills/grill-me) | 待分类 / 证据不足，暂不硬分类 | 1/4 · Skills.sh #7 | 7 | 0.643 |
| 55 | [libai-skill](https://skillhub.cn/skills/libai) | 创意与媒体 / 文案 / 写作 / 润色 | 1/4 · SkillHub #29 | 29 | 0.642 |
| 56 | [电商零售·商品种草短视频成片·过程存证](https://skillhub.cn/skills/aigcvid01) | 商业与运营 / 财务 / 法务 / 合同 | 1/4 · SkillHub #42 | 42 | 0.641 |
| 57 | [reddit-automation](https://skills.sh/flowkit-labs/skills/reddit-automation) | 商业与运营 / 营销 / 增长 / 社媒 | 1/4 · Skills.sh #8 | 8 | 0.640 |
| 58 | [经营分析skill](https://skillhub.cn/skills/parenting-expert) | 商业与运营 / 运营 / 人事 / 行政 | 1/4 · SkillHub #30 | 30 | 0.639 |
| 59 | [金融票据·以图搜图检索](https://skillhub.cn/skills/aigc-vcr-05-01) | 安全与合规 / 合规 / 隐私 / 凭证 | 1/4 · SkillHub #43 | 43 | 0.638 |
| 60 | [hyperframes-registry](https://skills.sh/heygen-com/hyperframes/hyperframes-registry) | 创意与媒体 / 视频 / 音频 / 动画 | 1/4 · Skills.sh #9 | 9 | 0.637 |
| 61 | [Memory Setup](https://skillhub.cn/skills/memory-setup) | 智能体与通用工具 / Skill 发现 / 创建 / 记忆 | 2/4 · SkillHub #55、ClawHub #60 | 55 | 0.634 |
| 62 | [育儿专家](https://skillhub.cn/skills/parenting-expert) | 智能体与通用工具 / 其他智能体与个人助手 | 1/4 · SkillHub #32 | 32 | 0.633 |
| 63 | [客户服务·客服问答Agent搭建](https://skillhub.cn/skills/aigc-agt-01-01) | 商业与运营 / 客服与支持 | 1/4 · SkillHub #45 | 45 | 0.632 |
| 64 | [grill-with-docs](https://skills.sh/mattpocock/skills/grill-with-docs) | 待分类 / 证据不足，暂不硬分类 | 1/4 · Skills.sh #10 | 10 | 0.631 |
| 65 | [Summarize](https://skillhub.cn/skills/summarize) | 办公 / 文档 / Word | 1/4 · SkillHub #33 | 33 | 0.631 |
| 66 | [销售支持·客服问答Agent搭建](https://skillhub.cn/skills/aigc-agt-01-02) | 商业与运营 / 客服与支持 | 1/4 · SkillHub #46 | 46 | 0.629 |
| 67 | [PPT master](https://skillhub.cn/skills/ai-ppt-skill) | 办公 / 演示 / PPT | 1/4 · SkillHub #34 | 34 | 0.628 |
| 68 | [improve-codebase-architecture](https://skills.sh/mattpocock/skills/improve-codebase-architecture) | 研发 / 软件 / 架构 / 系统 / 数据库设计 | 1/4 · Skills.sh #11 | 11 | 0.628 |
| 69 | [tdd](https://skills.sh/mattpocock/skills/tdd) | 研发 / 软件 / 调试与测试 | 1/4 · Skills.sh #12 | 12 | 0.625 |
| 70 | [docx](https://modelscope.cn/skills/@anthropics/docx) | 办公 / 文档 / Word | 1/4 · ModelScope #13 | 13 | 0.623 |
| 71 | [深知公文写作](https://skillhub.cn/skills/dknowc-official-doc-writer-skillhub) | 办公 / 文档 / Word | 1/4 · SkillHub #36 | 36 | 0.623 |
| 72 | [财务分析·客服问答Agent搭建](https://skillhub.cn/skills/aigc-agt-01-03) | 商业与运营 / 客服与支持 | 1/4 · SkillHub #49 | 49 | 0.622 |
| 73 | [grilling](https://skills.sh/mattpocock/skills/grilling) | 待分类 / 证据不足，暂不硬分类 | 1/4 · Skills.sh #13 | 13 | 0.621 |
| 74 | [Gog](https://clawhub.ai/steipete/skills/gog) | 办公 / 邮件 / 日历 / 会议 | 1/4 · ClawHub #6 | 6 | 0.620 |
| 75 | [API Gateway](https://clawhub.ai/byungkyu/skills/api-gateway) | 研发 / 软件 / DevOps / 云 / 部署 | 1/4 · ClawHub #28 | 28 | 0.619 |
| 76 | [BrowserSkill](https://skillhub.cn/skills/browserskill) | 智能体与通用工具 / 浏览器 / 搜索 | 1/4 · SkillHub #50 | 50 | 0.619 |
| 77 | [humanizer](https://skillhub.cn/skills/unclecheng-reduce-ai-perception-v2) | 创意与媒体 / 文案 / 写作 / 润色 | 1/4 · SkillHub #39 | 39 | 0.615 |
| 78 | [setup-matt-pocock-skills](https://skills.sh/mattpocock/skills/setup-matt-pocock-skills) | 待分类 / 证据不足，暂不硬分类 | 1/4 · Skills.sh #15 | 15 | 0.614 |
| 79 | [标书写作专家【百炼标书】](https://skillhub.cn/skills/biaoshu-bailian) | 商业与运营 / 销售 / CRM / 招投标 | 1/4 · SkillHub #52 | 52 | 0.613 |
| 80 | [律师助手](https://skillhub.cn/skills/qilinbashe) | 商业与运营 / 财务 / 法务 / 合同 | 1/4 · SkillHub #40 | 40 | 0.612 |

> 这里列出总榜前 80 条；完整 379 条见 [`catalog/global-leaderboard.json`](../catalog/global-leaderboard.json) 或在线搜索页。

## 9 个领域覆盖（观察池）

| 领域 | 观察身份 | 全平台总榜 | 子类数 | 页面 |
|---|---:|---:|---:|---|
| 教育 | 58 | 1 | 10 | [`domains/education.md`](../domains/education.md) |
| 科研 | 20 | 11 | 9 | [`domains/research.md`](../domains/research.md) |
| 办公 | 103 | 86 | 8 | [`domains/office.md`](../domains/office.md) |
| 研发 / 软件 | 48 | 48 | 6 | [`domains/software.md`](../domains/software.md) |
| 数据与 AI | 17 | 12 | 7 | [`domains/data_ai.md`](../domains/data_ai.md) |
| 创意与媒体 | 68 | 68 | 6 | [`domains/creative.md`](../domains/creative.md) |
| 商业与运营 | 55 | 52 | 6 | [`domains/business.md`](../domains/business.md) |
| 安全与合规 | 7 | 7 | 5 | [`domains/security.md`](../domains/security.md) |
| 智能体与通用工具 | 72 | 71 | 5 | [`domains/agent_tools.md`](../domains/agent_tools.md) |

## 已知边界

- ModelScope 的“榜”是从公开目录本地计算的下载排序，不是官方榜。
- 跨平台身份严格匹配，但该合并的有证据条目会合并（含 repo+同名）；不同作者的同名 Skill 不合并。当前小跑没有 4/4 平台身份。
- Skills.sh 本轮已能通过公开 `/api/skills/all-time/` 接口取得 Top-100；早期 `/api/v1/skills` 的 401 不再作为本轮阻塞。
- 发现池只是一轮小跑；后续 4×500 扩量需要先汇报后再跑。
