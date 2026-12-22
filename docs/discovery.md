# 发现池、分平台榜与全平台总榜

本页解释 `catalog/observed.json`、`catalog/global-leaderboard.json`、`catalog/platform-leaderboards.json` 和 `catalog/github-leaderboard.json`。

## 当前范围

- 4 平台 Top-500：2000 条原始行（ClawHub / SkillHub / ModelScope / Skills.sh 各 500）
- 教育定向检索：100 条
- 合并观察池：1990 个身份（仅定向发现 88 个）
- 全平台总榜：1902 个身份
- GitHub 热榜：191 个仓库、959 个已分类 Skill
- 证据不足保持 `unsorted`：365 个（18.34%）

## 数据层级

| 层级 | 文件 | 状态 | 源码 | 门禁 |
|---|---|---|---|---|
| 平台观察池 | `catalog/observed.json` | `observed` | 否 | 未跑（`not_evaluated`） |
| 全平台总榜 | `catalog/global-leaderboard.json` | 观察排序 | 否 | 未跑 |
| 分平台榜 | `catalog/platform-leaderboards.json` | 各平台原生 Top-500 | 否 | 未跑 |
| GitHub 热榜 | `catalog/github-leaderboard.json` | 仓库级发现榜 | 否 | 仓库/逐 Skill 许可 + SKILL.md 已验证 |
| 已发布候选 | `catalog/index.json` | `high_quality_candidate` | 仅许可允许的开源源 | spec / license / security / static 四门禁 |

## 自动发现与定期获取

- `source_registry` 记录种子、自动发现和人工白名单源的 kind / adapter / tier / cadence / ETag / cursor / last_run / health / discovered_from。
- `source_discovery` 按 taxonomy 能力词自动跑 GitHub repo search、topic / org 监听、awesome 2-hop、registry 搜索；有 Token 时开启 `filename:SKILL.md` code search，无 Token 时记录阻塞并继续 repo search。
- 新源先验证：非 archived / 非 fork、宽松仓库许可、有效 `SKILL.md`、最近更新时间、star / 机构权威门槛；通过才写入 registry。
- `scheduler` 覆盖 `discover_sources` 24h、`crawl_new` 6h、`crawl_incremental` 24h、`refresh_top` / `revalidate` 周、`full_backfill` 月。未变化使用 ETag / HEAD / cursor 跳过；连续失败、无产出或 archived 自动降级/禁用。
- 自动发现只加入候选源；不会绕过许可、安全或静态门禁，也不执行候选代码或调用 LLM 评分。

## 平台覆盖

| 平台 | 本榜数量 | 口径 |
|---|---:|---|
| **ClawHub** | 500 | 平台原生 Top-500 |
| **SkillHub** | 500 | 平台原生 Top-500 |
| **ModelScope** | 500 | 公开目录扫描后本地计算下载量 |
| **Skills.sh** | 500 | 公开 all-time 安装量 |
| **GitHub** | 191 | 仓库 star / 权威 / 更新 / 技能覆盖 |

## 12 个领域覆盖（观察池）

| 领域 | 观察身份 | 全平台总榜 | 子类数 | 页面 |
|---|---:|---:|---:|---|
| 教育 | 98 | 49 | 10 | [`domains/education.md`](../domains/education.md) |
| 科研 | 78 | 71 | 9 | [`domains/research.md`](../domains/research.md) |
| 办公 | 277 | 255 | 8 | [`domains/office.md`](../domains/office.md) |
| 研发 / 软件 | 244 | 243 | 6 | [`domains/software.md`](../domains/software.md) |
| 数据与 AI | 59 | 54 | 7 | [`domains/data_ai.md`](../domains/data_ai.md) |
| 创意与媒体 | 281 | 281 | 6 | [`domains/creative.md`](../domains/creative.md) |
| 商业与运营 | 137 | 137 | 6 | [`domains/business.md`](../domains/business.md) |
| 金融与法务 | 82 | 81 | 5 | [`domains/finance_legal.md`](../domains/finance_legal.md) |
| 安全与合规 | 37 | 37 | 5 | [`domains/security.md`](../domains/security.md) |
| 智能体与工具 | 295 | 294 | 5 | [`domains/agent_tools.md`](../domains/agent_tools.md) |
| 工程与制造 | 5 | 5 | 5 | [`domains/engineering.md`](../domains/engineering.md) |
| 生活与健康 | 32 | 32 | 7 | [`domains/lifestyle.md`](../domains/lifestyle.md) |

## 全平台总榜（前 80）

| # | Skill | 领域 / 子类 | 出现平台 | 最佳名次 | 权威 | 信号 |
|---:|---|---|---|---:|---|---:|
| 1 | [self-improving agent](https://clawhub.ai/pskoett/skills/self-improving-agent) | 智能体与工具 / Skill 发现 / 创建 / 记忆 | 3/4 · ClawHub #1、SkillHub #9、ModelScope #23 | 1 | 社区 / 个人 | 0.848 |
| 2 | [Self-Improving + Proactive Agent](https://clawhub.ai/ivangdavila/skills/self-improving) | 智能体与工具 / Skill 发现 / 创建 / 记忆 | 3/4 · ClawHub #3、ModelScope #24、SkillHub #37 | 3 | 社区 / 个人 | 0.839 |
| 3 | [Skill Vetter](https://clawhub.ai/spclaudehome/skills/skill-vetter) | 安全与合规 / 漏洞 / 安全扫描 | 3/4 · ClawHub #2、ModelScope #52、SkillHub #86 | 2 | 社区 / 个人 | 0.828 |
| 4 | [Weather](https://clawhub.ai/steipete/skills/weather) | 生活与健康 / 家居 / 智能家居 / 天气 | 3/4 · ClawHub #9、ModelScope #36、SkillHub #113 | 9 | 社区 / 个人 | 0.824 |
| 5 | [Github](https://clawhub.ai/steipete/skills/github) | 研发 / 软件 / DevOps / 云 / 部署 | 3/4 · ClawHub #4、ModelScope #76、SkillHub #83 | 4 | 社区 / 个人 | 0.823 |
| 6 | [ontology](https://clawhub.ai/oswalpalash/skills/ontology) | 智能体与工具 / Skill 发现 / 创建 / 记忆 | 3/4 · ClawHub #5、SkillHub #97、ModelScope #107 | 5 | 社区 / 个人 | 0.818 |
| 7 | [Proactive Agent](https://clawhub.ai/halthelobster/skills/proactive-agent) | 智能体与工具 / Skill 发现 / 创建 / 记忆 | 3/4 · ClawHub #8、SkillHub #43、ModelScope #276 | 8 | 社区 / 个人 | 0.808 |
| 8 | [find-skills](https://skills.sh/vercel-labs/skills/find-skills) | 智能体与工具 / Skill 发现 / 创建 / 记忆 | 2/4 · Skills.sh #1、ModelScope #18 | 1 | 官方组织 | 0.806 |
| 9 | [frontend-design](https://modelscope.cn/skills/@anthropics/frontend-design) | 创意与媒体 / 视觉 / UI 设计 | 2/4 · ModelScope #8、Skills.sh #14 | 8 | 官方组织 | 0.797 |
| 10 | [skill-creator](https://modelscope.cn/skills/@anthropics/skill-creator) | 智能体与工具 / Skill 发现 / 创建 / 记忆 | 2/4 · ModelScope #6、Skills.sh #212 | 6 | 官方组织 | 0.775 |
| 11 | [remotion-best-practices](https://skills.sh/remotion-dev/skills/remotion-best-practices) | 创意与媒体 / 视频 / 音频 / 动画 | 2/4 · Skills.sh #25、ModelScope #72 | 25 | 官方组织 | 0.772 |
| 12 | [Humanizer](https://clawhub.ai/biostartechnology/skills/humanizer) | 创意与媒体 / 文案 / 写作 / 润色 | 2/4 · ClawHub #12、SkillHub #65 | 12 | 社区 / 个人 | 0.769 |
| 13 | [AdMapix](https://clawhub.ai/fly0pants/skills/admapix) | 商业与运营 / 营销 / 增长 / 社媒 | 2/4 · ClawHub #13、SkillHub #67 | 13 | 社区 / 个人 | 0.769 |
| 14 | [Skill Creator](https://clawhub.ai/chindden/skills/skill-creator) | 智能体与工具 / Skill 发现 / 创建 / 记忆 | 2/4 · ClawHub #19、SkillHub #49 | 19 | 社区 / 个人 | 0.768 |
| 15 | [腾讯文档 TENCENT DOCS](https://skillhub.cn/skills/tencent-docs) | 办公 / 文档 / Word | 1/4 · SkillHub #1 | 1 | 认证发布者 | 0.760 |
| 16 | [全国电子印章互认平台](https://skillhub.cn/skills/cic) | 金融与法务 / 知识产权 / 印章 / 存证 | 1/4 · SkillHub #2 | 2 | 认证发布者 | 0.758 |
| 17 | [Word / DOCX](https://clawhub.ai/ivangdavila/skills/word-docx) | 办公 / 文档 / Word | 2/4 · ClawHub #22、SkillHub #99 | 22 | 社区 / 个人 | 0.757 |
| 18 | [视频号爆款短视频拆解（付费版：全能）【零一数科·出品】](https://skillhub.cn/skills/lingyi-wx-video-decomposer-plus) | 商业与运营 / 营销 / 增长 / 社媒 | 1/4 · SkillHub #4 | 4 | 认证发布者 | 0.755 |
| 19 | [Excel / XLSX](https://clawhub.ai/ivangdavila/skills/excel-xlsx) | 办公 / 表格 / Excel | 2/4 · ClawHub #30、SkillHub #87 | 30 | 社区 / 个人 | 0.755 |
| 20 | [Auto-Updater Skill](https://clawhub.ai/maximeprades/skills/auto-updater) | 智能体与工具 / 自动化 / 连接器 / 工作流 | 2/4 · ClawHub #21、SkillHub #121 | 21 | 社区 / 个人 | 0.755 |
| 21 | [Gog](https://clawhub.ai/steipete/skills/gog) | 办公 / 邮件 / 日历 / 会议 | 2/4 · ClawHub #6、SkillHub #201 | 6 | 社区 / 个人 | 0.754 |
| 22 | [视频短视频图片音乐音频配音口播数字人全能创作](https://skillhub.cn/skills/beatra) | 创意与媒体 / 视频 / 音频 / 动画 | 1/4 · SkillHub #5 | 5 | 认证发布者 | 0.754 |
| 23 | [ima-skills](https://skillhub.cn/skills/ima-skills) | 办公 / 项目 / 知识库 / 文件管理 | 1/4 · SkillHub #6 | 6 | 认证发布者 | 0.753 |
| 24 | [vercel-react-best-practices](https://skills.sh/vercel-labs/agent-skills/vercel-react-best-practices) | 研发 / 软件 / 代码生成与编辑 | 2/4 · Skills.sh #50、ModelScope #135 | 50 | 官方组织 | 0.752 |
| 25 | [docx](https://modelscope.cn/skills/@anthropics/docx) | 办公 / 文档 / Word | 2/4 · ModelScope #13、Skills.sh #333 | 13 | 官方组织 | 0.751 |
| 26 | [技能发现·Find Skills](https://skillhub.cn/skills/find-skills) | 智能体与工具 / Skill 发现 / 创建 / 记忆 | 1/4 · SkillHub #8 | 8 | 认证发布者 | 0.751 |
| 27 | [Agent Browser](https://clawhub.ai/matrixy/skills/agent-browser-clawdbot) | 智能体与工具 / 浏览器 / 搜索 | 2/4 · ClawHub #11、SkillHub #204 | 11 | 社区 / 个人 | 0.750 |
| 28 | [视频号挂车爆单短视频脚本生成【零一数科·出品】](https://skillhub.cn/skills/lingyi-wx-video-script-creator-plus) | 商业与运营 / 营销 / 增长 / 社媒 | 1/4 · SkillHub #11 | 11 | 认证发布者 | 0.748 |
| 29 | [Nano Banana Pro](https://clawhub.ai/steipete/skills/nano-banana-pro) | 创意与媒体 / 图像生成与编辑 | 2/4 · ClawHub #17、SkillHub #189 | 17 | 社区 / 个人 | 0.747 |
| 30 | [Memory Setup](https://skillhub.cn/skills/memory-setup) | 智能体与工具 / Skill 发现 / 创建 / 记忆 | 2/4 · SkillHub #53、ClawHub #60 | 53 | 社区 / 个人 | 0.746 |
| 31 | [视频号爆款文案生成（体验版）【零一数科·出品】](https://skillhub.cn/skills/lingyi-wx-viral-script-generator) | 商业与运营 / 营销 / 增长 / 社媒 | 1/4 · SkillHub #13 | 13 | 认证发布者 | 0.746 |
| 32 | [Baidu web search](https://clawhub.ai/ide-rea/skills/baidu-search) | 智能体与工具 / 浏览器 / 搜索 | 2/4 · ClawHub #24、SkillHub #179 | 24 | 社区 / 个人 | 0.744 |
| 33 | [Openai Whisper](https://clawhub.ai/steipete/skills/openai-whisper) | 创意与媒体 / 视频 / 音频 / 动画 | 2/4 · ClawHub #25、SkillHub #191 | 25 | 社区 / 个人 | 0.742 |
| 34 | [Tavily Search](https://clawhub.ai/jacky1n7/skills/openclaw-tavily-search) | 智能体与工具 / 浏览器 / 搜索 | 2/4 · ClawHub #16、SkillHub #232 | 16 | 社区 / 个人 | 0.742 |
| 35 | [Find Skills Skill](https://clawhub.ai/fangkelvin/skills/find-skills-skill) | 智能体与工具 / 浏览器 / 搜索 | 2/4 · ClawHub #39、SkillHub #145 | 39 | 社区 / 个人 | 0.741 |
| 36 | [Nano Pdf](https://clawhub.ai/steipete/skills/nano-pdf) | 办公 / PDF / OCR | 2/4 · ClawHub #14、SkillHub #262 | 14 | 社区 / 个人 | 0.740 |
| 37 | [爆款内容预检（付费版）【零一数科·出品】](https://skillhub.cn/skills/lingyi-content-quality-check) | 商业与运营 / 营销 / 增长 / 社媒 | 1/4 · SkillHub #22 | 22 | 认证发布者 | 0.740 |
| 38 | [pdf](https://modelscope.cn/skills/@anthropics/pdf) | 办公 / PDF / OCR | 2/4 · ModelScope #33、Skills.sh #328、ModelScope 搜索#5 | 33 | 官方组织 | 0.739 |
| 39 | [文案去AI味+真人点评](https://skillhub.cn/skills/lingyi-copy-de-ai-human-eval) | 创意与媒体 / 文案 / 写作 / 润色 | 1/4 · SkillHub #23 | 23 | 认证发布者 | 0.739 |
| 40 | [腾讯文档在线协作自动化](https://skillhub.cn/skills/tencent-docs) | 办公 / 文档 / Word | 1/4 · SkillHub #25 | 25 | 认证发布者 | 0.737 |
| 41 | [web-design-guidelines](https://skills.sh/vercel-labs/agent-skills/web-design-guidelines) | 创意与媒体 / 视觉 / UI 设计 | 2/4 · Skills.sh #51、ModelScope #246 | 51 | 官方组织 | 0.737 |
| 42 | [xlsx](https://modelscope.cn/skills/@anthropics/xlsx) | 办公 / 表格 / Excel | 2/4 · ModelScope #37、Skills.sh #341 | 37 | 官方组织 | 0.734 |
| 43 | [Browser Use](https://clawhub.ai/shawnpana/skills/browser-use) | 智能体与工具 / 浏览器 / 搜索 | 2/4 · ClawHub #34、SkillHub #225 | 34 | 社区 / 个人 | 0.733 |
| 44 | [Agent Memory](https://skillhub.cn/skills/agent-memory) | 智能体与工具 / Skill 发现 / 创建 / 记忆 | 2/4 · SkillHub #72、ClawHub #87 | 72 | 社区 / 个人 | 0.733 |
| 45 | [AI定制歌曲｜送人的生日歌·婚礼表白歌·Suno写歌](https://skillhub.cn/skills/dev-god) | 创意与媒体 / 视频 / 音频 / 动画 | 1/4 · SkillHub #31 | 31 | 认证发布者 | 0.732 |
| 46 | [Markdown Converter](https://clawhub.ai/steipete/skills/markdown-converter) | 办公 / 文档 / Word | 2/4 · ClawHub #51、SkillHub #170 | 51 | 社区 / 个人 | 0.730 |
| 47 | [Self Improving Agent](https://clawhub.ai/xiucheng/skills/xiucheng-self-improving-agent) | 智能体与工具 / Skill 发现 / 创建 / 记忆 | 2/4 · ClawHub #52、SkillHub #166 | 52 | 社区 / 个人 | 0.730 |
| 48 | [Notion](https://clawhub.ai/steipete/skills/notion) | 办公 / 项目 / 知识库 / 文件管理 | 2/4 · ClawHub #18、SkillHub #333 | 18 | 社区 / 个人 | 0.729 |
| 49 | [秘书材料星公文写作-妙笔skill](https://skillhub.cn/skills/gongwen-writting-2) | 办公 / 文档 / Word | 1/4 · SkillHub #36 | 36 | 认证发布者 | 0.729 |
| 50 | [AIGC过程存证](https://skillhub.cn/skills/aigccertspro) | 金融与法务 / 知识产权 / 印章 / 存证 | 1/4 · SkillHub #38 | 38 | 认证发布者 | 0.728 |
| 51 | [Automation Workflows](https://clawhub.ai/jk-0001/skills/automation-workflows) | 智能体与工具 / 自动化 / 连接器 / 工作流 | 2/4 · ClawHub #31、SkillHub #297 | 31 | 社区 / 个人 | 0.726 |
| 52 | [API Gateway](https://clawhub.ai/byungkyu/skills/api-gateway) | 研发 / 软件 / DevOps / 云 / 部署 | 2/4 · ClawHub #28、SkillHub #327 | 28 | 社区 / 个人 | 0.724 |
| 53 | [dev-expert](https://modelscope.cn/skills/ebandao/dev-expert) | 研发 / 软件 / 代码生成与编辑 | 1/4 · ModelScope #1 | 1 | 社区 / 个人 | 0.724 |
| 54 | [电商零售·商品种草短视频成片·过程存证](https://skillhub.cn/skills/aigcvid01) | 创意与媒体 / 视频 / 音频 / 动画 | 1/4 · SkillHub #42 | 42 | 认证发布者 | 0.724 |
| 55 | [Web Search](https://clawhub.ai/billyutw/skills/web-search) | 智能体与工具 / 浏览器 / 搜索 | 2/4 · ClawHub #70、SkillHub #155 | 70 | 社区 / 个人 | 0.723 |
| 56 | [agent-browser](https://skills.sh/vercel-labs/agent-browser/agent-browser) | 智能体与工具 / 浏览器 / 搜索 | 1/4 · Skills.sh #2 | 2 | 官方组织 | 0.722 |
| 57 | [金融票据·以图搜图检索](https://skillhub.cn/skills/aigc-vcr-05-01) | 金融与法务 / 财务 / 会计 / 发票 | 1/4 · SkillHub #44 | 44 | 认证发布者 | 0.722 |
| 58 | [育儿专家](https://skillhub.cn/skills/parenting-expert) | 生活与健康 / 育儿 / 家庭 | 1/4 · SkillHub #3 | 3 | 社区 / 个人 | 0.722 |
| 59 | [客户服务·客服问答Agent搭建](https://skillhub.cn/skills/aigc-agt-01-01) | 商业与运营 / 客服与支持 | 1/4 · SkillHub #45 | 45 | 认证发布者 | 0.721 |
| 60 | [BrowserSkill](https://skillhub.cn/skills/browserskill) | 智能体与工具 / 浏览器 / 搜索 | 1/4 · SkillHub #46 | 46 | 认证发布者 | 0.721 |
| 61 | [Free Ride - Unlimited free AI](https://clawhub.ai/shaivpidadi/skills/free-ride) | 智能体与工具 / 自动化 / 连接器 / 工作流 | 2/4 · ClawHub #36、SkillHub #324 | 36 | 社区 / 个人 | 0.720 |
| 62 | [销售支持·客服问答Agent搭建](https://skillhub.cn/skills/aigc-agt-01-02) | 商业与运营 / 客服与支持 | 1/4 · SkillHub #48 | 48 | 认证发布者 | 0.719 |
| 63 | [财务分析·客服问答Agent搭建](https://skillhub.cn/skills/aigc-agt-01-03) | 商业与运营 / 客服与支持 | 1/4 · SkillHub #51 | 51 | 认证发布者 | 0.718 |
| 64 | [Data Analysis](https://clawhub.ai/ivangdavila/skills/data-analysis) | 数据与 AI / 数据分析与指标 | 2/4 · ClawHub #62、SkillHub #228 | 62 | 社区 / 个人 | 0.717 |
| 65 | [防骗大师.Skill](https://skillhub.cn/skills/anti-fraud) | 生活与健康 / 消费防骗 / 权益 | 1/4 · SkillHub #7 | 7 | 社区 / 个人 | 0.717 |
| 66 | [Powerpoint / PPTX](https://clawhub.ai/ivangdavila/skills/powerpoint-pptx) | 办公 / 演示 / PPT | 2/4 · ClawHub #44、SkillHub #318 | 44 | 社区 / 个人 | 0.716 |
| 67 | [标书写作专家【百炼标书】](https://skillhub.cn/skills/biaoshu-bailian) | 商业与运营 / 招投标 / 采购 / 商机 | 1/4 · SkillHub #54 | 54 | 认证发布者 | 0.716 |
| 68 | [腾讯会议MCP](https://skillhub.cn/skills/tencent-meeting-mcp) | 办公 / 邮件 / 日历 / 会议 | 1/4 · SkillHub #55 | 55 | 认证发布者 | 0.715 |
| 69 | [MysteelAI - 智能问数](https://skillhub.cn/skills/mysteel-datasearch) | 商业与运营 / 运营 / 人事 / 行政 | 1/4 · SkillHub #56 | 56 | 认证发布者 | 0.714 |
| 70 | [人力资源·客服问答Agent搭建](https://skillhub.cn/skills/aigc-agt-01-04) | 商业与运营 / 客服与支持 | 1/4 · SkillHub #57 | 57 | 认证发布者 | 0.714 |
| 71 | [文章去AI味工具](https://skillhub.cn/skills/unclecheng-reduce-ai-perception-v2) | 创意与媒体 / 文案 / 写作 / 润色 | 1/4 · SkillHub #10 | 10 | 社区 / 个人 | 0.714 |
| 72 | [Deep Research Pro](https://clawhub.ai/parags/skills/deep-research-pro) | 科研 / 文献检索与综述 | 2/4 · ClawHub #76、SkillHub #208 | 76 | 社区 / 个人 | 0.713 |
| 73 | [AI数字人口播与虚拟主播视频](https://skillhub.cn/skills/talking-avatar-video) | 创意与媒体 / 视频 / 音频 / 动画 | 1/4 · SkillHub #59 | 59 | 认证发布者 | 0.712 |
| 74 | [anti-fraud](https://skillhub.cn/skills/anti-fraud) | 生活与健康 / 消费防骗 / 权益 | 1/4 · SkillHub #12 | 12 | 社区 / 个人 | 0.712 |
| 75 | [Stock Analysis](https://clawhub.ai/udiedrichsen/skills/stock-analysis) | 金融与法务 / 股票 / 量化 / 金融数据 | 2/4 · ClawHub #43、SkillHub #359 | 43 | 社区 / 个人 | 0.711 |
| 76 | [法务辅助·客服问答Agent搭建](https://skillhub.cn/skills/aigc-agt-01-05) | 商业与运营 / 客服与支持 | 1/4 · SkillHub #61 | 61 | 认证发布者 | 0.711 |
| 77 | [育儿专家](https://skillhub.cn/skills/parenting-expert) | 生活与健康 / 育儿 / 家庭 | 1/4 · SkillHub #14 | 14 | 社区 / 个人 | 0.710 |
| 78 | [新春祝福GIF动图生成](https://skillhub.cn/skills/dev-expert-pro) | 创意与媒体 / 图像生成与编辑 | 1/4 · SkillHub #62 | 62 | 认证发布者 | 0.710 |
| 79 | [反诈专家](https://skillhub.cn/skills/anti-fraud) | 生活与健康 / 消费防骗 / 权益 | 1/4 · SkillHub #15 | 15 | 社区 / 个人 | 0.710 |
| 80 | [parenting-expert](https://skillhub.cn/skills/parenting-expert) | 生活与健康 / 育儿 / 家庭 | 1/4 · SkillHub #16 | 16 | 社区 / 个人 | 0.709 |

> 这里列出前 80 条；完整 1902 条见 [`catalog/global-leaderboard.json`](../catalog/global-leaderboard.json)。

## 历史快照

当前共有 **2** 个真实每日快照；上一快照新上榜 **3**、下榜 **2**。

| 日期 | 快照 run | 平台行 | 身份数 | 当前 |
|---|---|---:|---:|---|
| 2026-12-21 | `edu-20261221-v02-top500-gate-3` | 2000 | 1901 | 否 |
| 2026-12-22 | `edu-20261222-v02-daily` | 2000 | 1902 | 是 |

历史策略：每个 UTC 日取最新完整快照，平台行数一致才比较；没有历史点不插值、不按同名合并。

## 数据口径

- ModelScope 为公开目录扫描后本地计算下载量排序，不是官方下载榜。
- 仓库 star 与平台安装/下载量分开存储；star 是仓库级信号，不当作单个 Skill 热度。
- 跨平台身份只按 repo + path/slug、repo + 同名、同发布者 + slug、平台原生 ID 合并；绝不按名称单独合并。
