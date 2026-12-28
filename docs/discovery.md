# 发现池、分平台榜与全平台总榜

本页解释 `catalog/observed.json`、`catalog/global-leaderboard.json`、`catalog/platform-leaderboards.json` 和 `catalog/github-leaderboard.json`。

## 当前范围

- 4 平台 Top-500：2000 条原始行（ClawHub / SkillHub / ModelScope / Skills.sh 各 500）
- 教育定向检索：100 条
- 合并观察池：1996 个身份（仅定向发现 88 个）
- 全平台总榜：1908 个身份
- GitHub 热榜：276 个仓库、1194 个已分类 Skill
- 证据不足保持 `unsorted`：410 个（20.54%）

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
| **GitHub** | 276 | 仓库 star / 权威 / 更新 / 技能覆盖 |

## 12 个领域覆盖（观察池）

| 领域 | 观察身份 | 全平台总榜 | 子类数 | 页面 |
|---|---:|---:|---:|---|
| 教育 | 99 | 50 | 10 | [`domains/education.md`](../domains/education.md) |
| 科研 | 84 | 77 | 9 | [`domains/research.md`](../domains/research.md) |
| 办公 | 260 | 238 | 8 | [`domains/office.md`](../domains/office.md) |
| 研发 / 软件 | 255 | 254 | 6 | [`domains/software.md`](../domains/software.md) |
| 数据与 AI | 60 | 55 | 7 | [`domains/data_ai.md`](../domains/data_ai.md) |
| 创意与媒体 | 244 | 244 | 6 | [`domains/creative.md`](../domains/creative.md) |
| 商业与运营 | 132 | 132 | 6 | [`domains/business.md`](../domains/business.md) |
| 金融与法务 | 81 | 80 | 5 | [`domains/finance_legal.md`](../domains/finance_legal.md) |
| 安全与合规 | 38 | 38 | 5 | [`domains/security.md`](../domains/security.md) |
| 智能体与工具 | 293 | 292 | 5 | [`domains/agent_tools.md`](../domains/agent_tools.md) |
| 工程与制造 | 6 | 6 | 5 | [`domains/engineering.md`](../domains/engineering.md) |
| 生活与健康 | 34 | 34 | 7 | [`domains/lifestyle.md`](../domains/lifestyle.md) |

## 全平台总榜（前 80）

| # | Skill | 领域 / 子类 | 出现平台 | 最佳名次 | 权威 | 信号 |
|---:|---|---|---|---:|---|---:|
| 1 | [self-improving agent](https://clawhub.ai/pskoett/skills/self-improving-agent) | 智能体与工具 / Skill 发现 / 创建 / 记忆 | 3/4 · ClawHub #1、SkillHub #10、ModelScope #23 | 1 | 社区 / 个人 | 0.848 |
| 2 | [Self-Improving + Proactive Agent](https://clawhub.ai/ivangdavila/skills/self-improving) | 智能体与工具 / Skill 发现 / 创建 / 记忆 | 3/4 · ClawHub #3、ModelScope #24、SkillHub #38 | 3 | 社区 / 个人 | 0.839 |
| 3 | [Skill Vetter](https://clawhub.ai/spclaudehome/skills/skill-vetter) | 安全与合规 / 漏洞 / 安全扫描 | 3/4 · ClawHub #2、ModelScope #52、SkillHub #91 | 2 | 社区 / 个人 | 0.828 |
| 4 | [Weather](https://clawhub.ai/steipete/skills/weather) | 生活与健康 / 家居 / 智能家居 / 天气 | 3/4 · ClawHub #9、ModelScope #36、SkillHub #117 | 9 | 社区 / 个人 | 0.823 |
| 5 | [Github](https://clawhub.ai/steipete/skills/github) | 研发 / 软件 / DevOps / 云 / 部署 | 3/4 · ClawHub #4、ModelScope #75、SkillHub #86 | 4 | 社区 / 个人 | 0.823 |
| 6 | [ontology](https://clawhub.ai/oswalpalash/skills/ontology) | 智能体与工具 / Skill 发现 / 创建 / 记忆 | 3/4 · ClawHub #5、SkillHub #98、ModelScope #109 | 5 | 社区 / 个人 | 0.818 |
| 7 | [Proactive Agent](https://clawhub.ai/halthelobster/skills/proactive-agent) | 智能体与工具 / Skill 发现 / 创建 / 记忆 | 3/4 · ClawHub #8、SkillHub #42、ModelScope #283 | 8 | 社区 / 个人 | 0.808 |
| 8 | [find-skills](https://skills.sh/vercel-labs/skills/find-skills) | 智能体与工具 / Skill 发现 / 创建 / 记忆 | 2/4 · Skills.sh #1、ModelScope #18 | 1 | 官方组织 | 0.801 |
| 9 | [frontend-design](https://modelscope.cn/skills/@anthropics/frontend-design) | 创意与媒体 / 视觉 / UI 设计 | 2/4 · ModelScope #8、Skills.sh #12 | 8 | 官方组织 | 0.793 |
| 10 | [skill-creator](https://modelscope.cn/skills/@anthropics/skill-creator) | 智能体与工具 / Skill 发现 / 创建 / 记忆 | 2/4 · ModelScope #6、Skills.sh #145 | 6 | 官方组织 | 0.777 |
| 11 | [remotion-best-practices](https://skills.sh/remotion-dev/skills/remotion-best-practices) | 创意与媒体 / 视频 / 音频 / 动画 | 2/4 · Skills.sh #17、ModelScope #69 | 17 | 官方组织 | 0.771 |
| 12 | [Humanizer](https://clawhub.ai/biostartechnology/skills/humanizer) | 创意与媒体 / 文案 / 写作 / 润色 | 2/4 · ClawHub #12、SkillHub #63 | 12 | 社区 / 个人 | 0.770 |
| 13 | [AdMapix](https://clawhub.ai/fly0pants/skills/admapix) | 商业与运营 / 营销 / 增长 / 社媒 | 2/4 · ClawHub #13、SkillHub #66 | 13 | 社区 / 个人 | 0.769 |
| 14 | [Skill Creator](https://clawhub.ai/chindden/skills/skill-creator) | 智能体与工具 / Skill 发现 / 创建 / 记忆 | 2/4 · ClawHub #19、SkillHub #45 | 19 | 社区 / 个人 | 0.768 |
| 15 | [腾讯文档 TENCENT DOCS](https://skillhub.cn/skills/tencent-docs) | 办公 / 文档 / Word | 1/4 · SkillHub #1 | 1 | 认证发布者 | 0.760 |
| 16 | [全国电子印章互认平台](https://skillhub.cn/skills/cic) | 金融与法务 / 知识产权 / 印章 / 存证 | 1/4 · SkillHub #2 | 2 | 认证发布者 | 0.759 |
| 17 | [Word / DOCX](https://clawhub.ai/ivangdavila/skills/word-docx) | 办公 / 文档 / Word | 2/4 · ClawHub #22、SkillHub #102 | 22 | 社区 / 个人 | 0.757 |
| 18 | [docx](https://modelscope.cn/skills/@anthropics/docx) | 办公 / 文档 / Word | 2/4 · ModelScope #13、Skills.sh #224 | 13 | 官方组织 | 0.757 |
| 19 | [vercel-react-best-practices](https://skills.sh/vercel-labs/agent-skills/vercel-react-best-practices) | 研发 / 软件 / 代码生成与编辑 | 2/4 · Skills.sh #24、ModelScope #138 | 24 | 官方组织 | 0.757 |
| 20 | [Auto-Updater Skill](https://clawhub.ai/maximeprades/skills/auto-updater) | 智能体与工具 / 自动化 / 连接器 / 工作流 | 2/4 · ClawHub #20、SkillHub #119 | 20 | 社区 / 个人 | 0.756 |
| 21 | [视频号爆款短视频拆解（付费版：全能）【零一数科·出品】](https://skillhub.cn/skills/lingyi-wx-video-decomposer-plus) | 商业与运营 / 营销 / 增长 / 社媒 | 1/4 · SkillHub #4 | 4 | 认证发布者 | 0.755 |
| 22 | [Excel / XLSX](https://clawhub.ai/ivangdavila/skills/excel-xlsx) | 办公 / 表格 / Excel | 2/4 · ClawHub #30、SkillHub #90 | 30 | 社区 / 个人 | 0.755 |
| 23 | [ima-skills](https://skillhub.cn/skills/ima-skills) | 办公 / 项目 / 知识库 / 文件管理 | 1/4 · SkillHub #5 | 5 | 认证发布者 | 0.754 |
| 24 | [视频短视频图片音乐音频配音口播数字人全能创作](https://skillhub.cn/skills/beatra) | 创意与媒体 / 视频 / 音频 / 动画 | 1/4 · SkillHub #6 | 6 | 认证发布者 | 0.753 |
| 25 | [Gog](https://clawhub.ai/steipete/skills/gog) | 办公 / 邮件 / 日历 / 会议 | 2/4 · ClawHub #6、SkillHub #217 | 6 | 社区 / 个人 | 0.753 |
| 26 | [技能发现·Find Skills](https://skillhub.cn/skills/find-skills) | 智能体与工具 / Skill 发现 / 创建 / 记忆 | 1/4 · SkillHub #8 | 8 | 认证发布者 | 0.751 |
| 27 | [Agent Browser](https://clawhub.ai/matrixy/skills/agent-browser-clawdbot) | 智能体与工具 / 浏览器 / 搜索 | 2/4 · ClawHub #11、SkillHub #216 | 11 | 社区 / 个人 | 0.749 |
| 28 | [视频号挂车爆单短视频脚本生成【零一数科·出品】](https://skillhub.cn/skills/lingyi-wx-video-script-creator-plus) | 商业与运营 / 营销 / 增长 / 社媒 | 1/4 · SkillHub #11 | 11 | 认证发布者 | 0.748 |
| 29 | [Memory Setup](https://skillhub.cn/skills/memory-setup) | 智能体与工具 / Skill 发现 / 创建 / 记忆 | 2/4 · SkillHub #51、ClawHub #60 | 51 | 社区 / 个人 | 0.747 |
| 30 | [Nano Banana Pro](https://clawhub.ai/steipete/skills/nano-banana-pro) | 创意与媒体 / 图像生成与编辑 | 2/4 · ClawHub #17、SkillHub #198 | 17 | 社区 / 个人 | 0.746 |
| 31 | [pdf](https://modelscope.cn/skills/@anthropics/pdf) | 办公 / PDF / OCR | 2/4 · ModelScope #33、Skills.sh #222、ModelScope 搜索#5 | 33 | 官方组织 | 0.745 |
| 32 | [视频号爆款文案生成（体验版）【零一数科·出品】](https://skillhub.cn/skills/lingyi-wx-viral-script-generator) | 商业与运营 / 营销 / 增长 / 社媒 | 1/4 · SkillHub #15 | 15 | 认证发布者 | 0.745 |
| 33 | [Baidu web search](https://clawhub.ai/ide-rea/skills/baidu-search) | 智能体与工具 / 浏览器 / 搜索 | 2/4 · ClawHub #25、SkillHub #185 | 25 | 社区 / 个人 | 0.743 |
| 34 | [web-design-guidelines](https://skills.sh/vercel-labs/agent-skills/web-design-guidelines) | 创意与媒体 / 视觉 / UI 设计 | 2/4 · Skills.sh #23、ModelScope #252 | 23 | 官方组织 | 0.743 |
| 35 | [Openai Whisper](https://clawhub.ai/steipete/skills/openai-whisper) | 创意与媒体 / 视频 / 音频 / 动画 | 2/4 · ClawHub #26、SkillHub #190 | 26 | 社区 / 个人 | 0.742 |
| 36 | [Find Skills Skill](https://clawhub.ai/fangkelvin/skills/find-skills-skill) | 智能体与工具 / 浏览器 / 搜索 | 2/4 · ClawHub #39、SkillHub #145 | 39 | 社区 / 个人 | 0.741 |
| 37 | [Tavily Search](https://clawhub.ai/jacky1n7/skills/openclaw-tavily-search) | 智能体与工具 / 浏览器 / 搜索 | 2/4 · ClawHub #16、SkillHub #245 | 16 | 社区 / 个人 | 0.741 |
| 38 | [xlsx](https://modelscope.cn/skills/@anthropics/xlsx) | 办公 / 表格 / Excel | 2/4 · ModelScope #37、Skills.sh #232 | 37 | 官方组织 | 0.740 |
| 39 | [腾讯文档在线协作自动化](https://skillhub.cn/skills/tencent-docs) | 办公 / 文档 / Word | 1/4 · SkillHub #22 | 22 | 认证发布者 | 0.740 |
| 40 | [爆款内容预检（付费版）【零一数科·出品】](https://skillhub.cn/skills/lingyi-content-quality-check) | 商业与运营 / 营销 / 增长 / 社媒 | 1/4 · SkillHub #24 | 24 | 认证发布者 | 0.738 |
| 41 | [Nano Pdf](https://clawhub.ai/steipete/skills/nano-pdf) | 办公 / PDF / OCR | 2/4 · ClawHub #14、SkillHub #279 | 14 | 社区 / 个人 | 0.738 |
| 42 | [文案去AI味+真人点评](https://skillhub.cn/skills/lingyi-copy-de-ai-human-eval) | 创意与媒体 / 文案 / 写作 / 润色 | 1/4 · SkillHub #26 | 26 | 认证发布者 | 0.737 |
| 43 | [AI定制歌曲｜送人的生日歌·婚礼表白歌·Suno写歌](https://skillhub.cn/skills/dev-god) | 创意与媒体 / 视频 / 音频 / 动画 | 1/4 · SkillHub #29 | 29 | 认证发布者 | 0.734 |
| 44 | [Agent Memory](https://skillhub.cn/skills/agent-memory) | 智能体与工具 / Skill 发现 / 创建 / 记忆 | 2/4 · SkillHub #73、ClawHub #87 | 73 | 社区 / 个人 | 0.732 |
| 45 | [Browser Use](https://clawhub.ai/shawnpana/skills/browser-use) | 智能体与工具 / 浏览器 / 搜索 | 2/4 · ClawHub #34、SkillHub #238 | 34 | 社区 / 个人 | 0.731 |
| 46 | [Self Improving Agent](https://clawhub.ai/xiucheng/skills/xiucheng-self-improving-agent) | 智能体与工具 / Skill 发现 / 创建 / 记忆 | 2/4 · ClawHub #52、SkillHub #170 | 52 | 社区 / 个人 | 0.730 |
| 47 | [Markdown Converter](https://clawhub.ai/steipete/skills/markdown-converter) | 办公 / 文档 / Word | 2/4 · ClawHub #51、SkillHub #175 | 51 | 社区 / 个人 | 0.730 |
| 48 | [秘书材料星公文写作-妙笔skill](https://skillhub.cn/skills/gongwen-writting-2) | 办公 / 文档 / Word | 1/4 · SkillHub #36 | 36 | 认证发布者 | 0.729 |
| 49 | [AIGC过程存证](https://skillhub.cn/skills/aigccertspro) | 金融与法务 / 知识产权 / 印章 / 存证 | 1/4 · SkillHub #37 | 37 | 认证发布者 | 0.729 |
| 50 | [Notion](https://clawhub.ai/steipete/skills/notion) | 办公 / 项目 / 知识库 / 文件管理 | 2/4 · ClawHub #18、SkillHub #346 | 18 | 社区 / 个人 | 0.728 |
| 51 | [Automation Workflows](https://clawhub.ai/jk-0001/skills/automation-workflows) | 智能体与工具 / 自动化 / 连接器 / 工作流 | 2/4 · ClawHub #31、SkillHub #313 | 31 | 社区 / 个人 | 0.725 |
| 52 | [dev-expert](https://modelscope.cn/skills/ebandao/dev-expert) | 研发 / 软件 / 代码生成与编辑 | 1/4 · ModelScope #1 | 1 | 社区 / 个人 | 0.724 |
| 53 | [Web Search](https://clawhub.ai/billyutw/skills/web-search) | 智能体与工具 / 浏览器 / 搜索 | 2/4 · ClawHub #70、SkillHub #155 | 70 | 社区 / 个人 | 0.724 |
| 54 | [agent-browser](https://skills.sh/vercel-labs/agent-browser/agent-browser) | 智能体与工具 / 浏览器 / 搜索 | 1/4 · Skills.sh #2 | 2 | 官方组织 | 0.723 |
| 55 | [BrowserSkill](https://skillhub.cn/skills/browserskill) | 智能体与工具 / 浏览器 / 搜索 | 1/4 · SkillHub #43 | 43 | 认证发布者 | 0.723 |
| 56 | [API Gateway](https://clawhub.ai/byungkyu/skills/api-gateway) | 研发 / 软件 / DevOps / 云 / 部署 | 2/4 · ClawHub #29、SkillHub #344 | 29 | 社区 / 个人 | 0.722 |
| 57 | [电商零售·商品种草短视频成片·过程存证](https://skillhub.cn/skills/aigcvid01) | 创意与媒体 / 视频 / 音频 / 动画 | 1/4 · SkillHub #44 | 44 | 认证发布者 | 0.722 |
| 58 | [育儿专家](https://skillhub.cn/skills/parenting-expert) | 生活与健康 / 育儿 / 家庭 | 1/4 · SkillHub #3 | 3 | 社区 / 个人 | 0.721 |
| 59 | [金融票据·以图搜图检索](https://skillhub.cn/skills/aigc-vcr-05-01) | 金融与法务 / 财务 / 会计 / 发票 | 1/4 · SkillHub #47 | 47 | 认证发布者 | 0.720 |
| 60 | [客户服务·客服问答Agent搭建](https://skillhub.cn/skills/aigc-agt-01-01) | 商业与运营 / 客服与支持 | 1/4 · SkillHub #49 | 49 | 认证发布者 | 0.719 |
| 61 | [Free Ride - Unlimited free AI](https://clawhub.ai/shaivpidadi/skills/free-ride) | 智能体与工具 / 自动化 / 连接器 / 工作流 | 2/4 · ClawHub #36、SkillHub #339 | 36 | 社区 / 个人 | 0.718 |
| 62 | [销售支持·客服问答Agent搭建](https://skillhub.cn/skills/aigc-agt-01-02) | 商业与运营 / 客服与支持 | 1/4 · SkillHub #52 | 52 | 认证发布者 | 0.717 |
| 63 | [腾讯会议MCP](https://skillhub.cn/skills/tencent-meeting-mcp) | 办公 / 邮件 / 日历 / 会议 | 1/4 · SkillHub #53 | 53 | 认证发布者 | 0.717 |
| 64 | [防骗大师.Skill](https://skillhub.cn/skills/anti-fraud) | 生活与健康 / 消费防骗 / 权益 | 1/4 · SkillHub #7 | 7 | 社区 / 个人 | 0.716 |
| 65 | [Data Analysis](https://clawhub.ai/ivangdavila/skills/data-analysis) | 数据与 AI / 数据分析与指标 | 2/4 · ClawHub #62、SkillHub #236 | 62 | 社区 / 个人 | 0.716 |
| 66 | [canvas-design](https://modelscope.cn/skills/@anthropics/canvas-design) | 创意与媒体 / 视觉 / UI 设计 | 2/4 · ModelScope #66、Skills.sh #293 | 66 | 官方组织 | 0.716 |
| 67 | [标书写作专家【百炼标书】](https://skillhub.cn/skills/biaoshu-bailian) | 商业与运营 / 招投标 / 采购 / 商机 | 1/4 · SkillHub #55 | 55 | 认证发布者 | 0.715 |
| 68 | [财务分析·客服问答Agent搭建](https://skillhub.cn/skills/aigc-agt-01-03) | 商业与运营 / 客服与支持 | 1/4 · SkillHub #56 | 56 | 认证发布者 | 0.715 |
| 69 | [文章去AI味工具](https://skillhub.cn/skills/unclecheng-reduce-ai-perception-v2) | 创意与媒体 / 文案 / 写作 / 润色 | 1/4 · SkillHub #9 | 9 | 社区 / 个人 | 0.714 |
| 70 | [Powerpoint / PPTX](https://clawhub.ai/ivangdavila/skills/powerpoint-pptx) | 办公 / 演示 / PPT | 2/4 · ClawHub #44、SkillHub #337 | 44 | 社区 / 个人 | 0.714 |
| 71 | [MysteelAI - 智能问数](https://skillhub.cn/skills/mysteel-datasearch) | 商业与运营 / 运营 / 人事 / 行政 | 1/4 · SkillHub #57 | 57 | 认证发布者 | 0.714 |
| 72 | [Deep Research Pro](https://clawhub.ai/parags/skills/deep-research-pro) | 科研 / 文献检索与综述 | 2/4 · ClawHub #76、SkillHub #208 | 76 | 社区 / 个人 | 0.713 |
| 73 | [人力资源·客服问答Agent搭建](https://skillhub.cn/skills/aigc-agt-01-04) | 商业与运营 / 客服与支持 | 1/4 · SkillHub #58 | 58 | 认证发布者 | 0.713 |
| 74 | [数字人口播视频·AI数字人与虚拟主播](https://skillhub.cn/skills/talking-avatar-video) | 创意与媒体 / 视频 / 音频 / 动画 | 1/4 · SkillHub #59 | 59 | 认证发布者 | 0.712 |
| 75 | [WPS Office 全家桶](https://skillhub.cn/skills/wps-office-suite) | 办公 / 文档 / Word | 1/4 · SkillHub #12 | 12 | 社区 / 个人 | 0.712 |
| 76 | [新春祝福GIF动图生成](https://skillhub.cn/skills/dev-expert-pro) | 创意与媒体 / 图像生成与编辑 | 1/4 · SkillHub #60 | 60 | 认证发布者 | 0.712 |
| 77 | [anti-fraud](https://skillhub.cn/skills/anti-fraud) | 生活与健康 / 消费防骗 / 权益 | 1/4 · SkillHub #13 | 13 | 社区 / 个人 | 0.711 |
| 78 | [反诈专家](https://skillhub.cn/skills/anti-fraud) | 生活与健康 / 消费防骗 / 权益 | 1/4 · SkillHub #14 | 14 | 社区 / 个人 | 0.710 |
| 79 | [法务辅助·客服问答Agent搭建](https://skillhub.cn/skills/aigc-agt-01-05) | 商业与运营 / 客服与支持 | 1/4 · SkillHub #62 | 62 | 认证发布者 | 0.710 |
| 80 | [Stock Analysis](https://clawhub.ai/udiedrichsen/skills/stock-analysis) | 金融与法务 / 股票 / 量化 / 金融数据 | 2/4 · ClawHub #43、SkillHub #382 | 43 | 社区 / 个人 | 0.709 |

> 这里列出前 80 条；完整 1908 条见 [`catalog/global-leaderboard.json`](../catalog/global-leaderboard.json)。

## 历史快照

当前共有 **8** 个真实每日快照；上一快照新上榜 **0**、下榜 **0**。

| 日期 | 快照 run | 平台行 | 身份数 | 当前 |
|---|---|---:|---:|---|
| 2026-12-21 | `edu-20261221-v02-top500-gate-3` | 2000 | 1901 | 否 |
| 2026-12-22 | `edu-20261222-v02-daily` | 2000 | 1902 | 否 |
| 2026-12-23 | `edu-20261223-v02-daily-gate` | 2000 | 1902 | 否 |
| 2026-12-24 | `edu-20261224-v02-daily-gate` | 2000 | 1904 | 否 |
| 2026-12-25 | `edu-20261225-v02-daily-gate` | 2000 | 1905 | 否 |
| 2026-12-26 | `edu-20261226-v02-daily-gate` | 2000 | 1907 | 否 |
| 2026-12-27 | `edu-20261227-v02-daily-gate` | 2000 | 1908 | 否 |
| 2026-12-28 | `edu-20261228-v02-daily` | 2000 | 1908 | 是 |

历史策略：每个 UTC 日取最新完整快照，平台行数一致才比较；没有历史点不插值、不按同名合并。

## 数据口径

- ModelScope 为公开目录扫描后本地计算下载量排序，不是官方下载榜。
- 仓库 star 与平台安装/下载量分开存储；star 是仓库级信号，不当作单个 Skill 热度。
- 跨平台身份只按 repo + path/slug、repo + 同名、同发布者 + slug、平台原生 ID 合并；绝不按名称单独合并。
