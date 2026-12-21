# 发现池、分平台榜与全平台总榜

本页解释 `catalog/observed.json`、`catalog/global-leaderboard.json`、`catalog/platform-leaderboards.json` 和 `catalog/github-leaderboard.json`。

## 当前范围

- 4 平台 Top-100：400 条原始行（ClawHub / SkillHub / ModelScope / Skills.sh 各 100）
- 教育定向检索：100 条
- 合并观察池：475 个身份（仅定向发现 96 个）
- 全平台总榜：379 个身份
- GitHub 热榜：146 个仓库、816 个已分类 Skill
- 证据不足保持 `unsorted`：11 个（2.32%）

## 数据层级

| 层级 | 文件 | 状态 | 源码 | 门禁 |
|---|---|---|---|---|
| 平台观察池 | `catalog/observed.json` | `observed` | 否 | 未跑（`not_evaluated`） |
| 全平台总榜 | `catalog/global-leaderboard.json` | 观察排序 | 否 | 未跑 |
| 分平台榜 | `catalog/platform-leaderboards.json` | 各平台原生 Top-100 | 否 | 未跑 |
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
| **ClawHub** | 100 | 平台原生 Top-100 |
| **SkillHub** | 100 | 平台原生 Top-100 |
| **ModelScope** | 100 | 公开目录扫描后本地计算下载量 |
| **Skills.sh** | 100 | 公开 all-time 安装量 |
| **GitHub** | 146 | 仓库 star / 权威 / 更新 / 技能覆盖 |

## 12 个领域覆盖（观察池）

| 领域 | 观察身份 | 全平台总榜 | 子类数 | 页面 |
|---|---:|---:|---:|---|
| 教育 | 58 | 2 | 10 | [`domains/education.md`](../domains/education.md) |
| 科研 | 20 | 11 | 9 | [`domains/research.md`](../domains/research.md) |
| 办公 | 106 | 85 | 8 | [`domains/office.md`](../domains/office.md) |
| 研发 / 软件 | 49 | 49 | 6 | [`domains/software.md`](../domains/software.md) |
| 数据与 AI | 12 | 7 | 7 | [`domains/data_ai.md`](../domains/data_ai.md) |
| 创意与媒体 | 70 | 70 | 6 | [`domains/creative.md`](../domains/creative.md) |
| 商业与运营 | 36 | 34 | 6 | [`domains/business.md`](../domains/business.md) |
| 金融与法务 | 23 | 23 | 5 | [`domains/finance_legal.md`](../domains/finance_legal.md) |
| 安全与合规 | 4 | 4 | 5 | [`domains/security.md`](../domains/security.md) |
| 智能体与工具 | 70 | 69 | 5 | [`domains/agent_tools.md`](../domains/agent_tools.md) |
| 工程与制造 | 3 | 1 | 5 | [`domains/engineering.md`](../domains/engineering.md) |
| 生活与健康 | 13 | 13 | 7 | [`domains/lifestyle.md`](../domains/lifestyle.md) |

## 全平台总榜（前 80）

| # | Skill | 领域 / 子类 | 出现平台 | 最佳名次 | 权威 | 信号 |
|---:|---|---|---|---:|---|---:|
| 1 | [self-improving agent](https://clawhub.ai/pskoett/skills/self-improving-agent) | 智能体与工具 / Skill 发现 / 创建 / 记忆 | 3/4 · ClawHub #1、SkillHub #9、ModelScope #23 | 1 | 社区 / 个人 | 0.840 |
| 2 | [Self-Improving + Proactive Agent](https://clawhub.ai/ivangdavila/skills/self-improving) | 智能体与工具 / Skill 发现 / 创建 / 记忆 | 3/4 · ClawHub #3、ModelScope #25、SkillHub #37 | 3 | 社区 / 个人 | 0.820 |
| 3 | [find-skills](https://skills.sh/vercel-labs/skills/find-skills) | 智能体与工具 / Skill 发现 / 创建 / 记忆 | 2/4 · Skills.sh #1、ModelScope #18 | 1 | 官方组织 | 0.799 |
| 4 | [Skill Vetter](https://clawhub.ai/spclaudehome/skills/skill-vetter) | 安全与合规 / 漏洞 / 安全扫描 | 3/4 · ClawHub #2、ModelScope #52、SkillHub #85 | 2 | 社区 / 个人 | 0.791 |
| 5 | [frontend-design](https://modelscope.cn/skills/@anthropics/frontend-design) | 创意与媒体 / 视觉 / UI 设计 | 2/4 · ModelScope #8、Skills.sh #14 | 8 | 官方组织 | 0.782 |
| 6 | [Github](https://clawhub.ai/steipete/skills/github) | 研发 / 软件 / DevOps / 云 / 部署 | 3/4 · ClawHub #4、ModelScope #75、SkillHub #80 | 4 | 社区 / 个人 | 0.778 |
| 7 | [腾讯文档 TENCENT DOCS](https://skillhub.cn/skills/tencent-docs) | 办公 / 文档 / Word | 1/4 · SkillHub #1 | 1 | 认证发布者 | 0.760 |
| 8 | [全国电子印章互认平台](https://skillhub.cn/skills/cic) | 金融与法务 / 知识产权 / 印章 / 存证 | 1/4 · SkillHub #2 | 2 | 认证发布者 | 0.756 |
| 9 | [视频号爆款短视频拆解（付费版：全能）【零一数科·出品】](https://skillhub.cn/skills/lingyi-wx-video-decomposer-plus) | 商业与运营 / 营销 / 增长 / 社媒 | 1/4 · SkillHub #4 | 4 | 认证发布者 | 0.749 |
| 10 | [Proactive Agent](https://clawhub.ai/halthelobster/skills/proactive-agent) | 智能体与工具 / Skill 发现 / 创建 / 记忆 | 2/4 · ClawHub #8、SkillHub #44 | 8 | 社区 / 个人 | 0.748 |
| 11 | [视频短视频图片音乐音频配音口播数字人全能创作](https://skillhub.cn/skills/beatra) | 创意与媒体 / 视频 / 音频 / 动画 | 1/4 · SkillHub #5 | 5 | 认证发布者 | 0.746 |
| 12 | [ima-skills](https://skillhub.cn/skills/ima-skills) | 办公 / 项目 / 知识库 / 文件管理 | 1/4 · SkillHub #6 | 6 | 认证发布者 | 0.743 |
| 13 | [技能发现·Find Skills](https://skillhub.cn/skills/find-skills) | 智能体与工具 / Skill 发现 / 创建 / 记忆 | 1/4 · SkillHub #8 | 8 | 认证发布者 | 0.737 |
| 14 | [视频号挂车爆单短视频脚本生成【零一数科·出品】](https://skillhub.cn/skills/lingyi-wx-video-script-creator-plus) | 商业与运营 / 营销 / 增长 / 社媒 | 1/4 · SkillHub #11 | 11 | 认证发布者 | 0.728 |
| 15 | [ontology](https://clawhub.ai/oswalpalash/skills/ontology) | 智能体与工具 / Skill 发现 / 创建 / 记忆 | 2/4 · ClawHub #5、SkillHub #95 | 5 | 社区 / 个人 | 0.726 |
| 16 | [Humanizer](https://clawhub.ai/biostartechnology/skills/humanizer) | 创意与媒体 / 文案 / 写作 / 润色 | 2/4 · ClawHub #12、SkillHub #65 | 12 | 社区 / 个人 | 0.726 |
| 17 | [dev-expert](https://modelscope.cn/skills/ebandao/dev-expert) | 研发 / 软件 / 代码生成与编辑 | 1/4 · ModelScope #1 | 1 | 社区 / 个人 | 0.724 |
| 18 | [AdMapix](https://clawhub.ai/fly0pants/skills/admapix) | 商业与运营 / 营销 / 增长 / 社媒 | 2/4 · ClawHub #13、SkillHub #67 | 13 | 社区 / 个人 | 0.722 |
| 19 | [视频号爆款文案生成（体验版）【零一数科·出品】](https://skillhub.cn/skills/lingyi-wx-viral-script-generator) | 商业与运营 / 营销 / 增长 / 社媒 | 1/4 · SkillHub #13 | 13 | 认证发布者 | 0.722 |
| 20 | [agent-browser](https://skills.sh/vercel-labs/agent-browser/agent-browser) | 智能体与工具 / 浏览器 / 搜索 | 1/4 · Skills.sh #2 | 2 | 官方组织 | 0.720 |
| 21 | [Skill Creator](https://clawhub.ai/chindden/skills/skill-creator) | 智能体与工具 / Skill 发现 / 创建 / 记忆 | 2/4 · ClawHub #19、SkillHub #48 | 19 | 社区 / 个人 | 0.720 |
| 22 | [育儿专家](https://skillhub.cn/skills/parenting-expert) | 生活与健康 / 育儿 / 家庭 | 1/4 · SkillHub #3 | 3 | 社区 / 个人 | 0.718 |
| 23 | [Weather](https://clawhub.ai/steipete/skills/weather) | 生活与健康 / 家居 / 智能家居 / 天气 | 2/4 · ClawHub #9、ModelScope #36 | 9 | 社区 / 个人 | 0.712 |
| 24 | [防骗大师.Skill](https://skillhub.cn/skills/anti-fraud) | 生活与健康 / 消费防骗 / 权益 | 1/4 · SkillHub #7 | 7 | 社区 / 个人 | 0.705 |
| 25 | [remotion-best-practices](https://skills.sh/remotion-dev/skills/remotion-best-practices) | 创意与媒体 / 视频 / 音频 / 动画 | 2/4 · Skills.sh #25、ModelScope #73 | 25 | 官方组织 | 0.704 |
| 26 | [爆款内容预检（付费版）【零一数科·出品】](https://skillhub.cn/skills/lingyi-content-quality-check) | 商业与运营 / 营销 / 增长 / 社媒 | 1/4 · SkillHub #21 | 21 | 认证发布者 | 0.700 |
| 27 | [skill-creator](https://modelscope.cn/skills/@anthropics/skill-creator) | 智能体与工具 / Skill 发现 / 创建 / 记忆 | 1/4 · ModelScope #6 | 6 | 官方组织 | 0.699 |
| 28 | [文章去AI味工具](https://skillhub.cn/skills/unclecheng-reduce-ai-perception-v2) | 创意与媒体 / 文案 / 写作 / 润色 | 1/4 · SkillHub #10 | 10 | 社区 / 个人 | 0.695 |
| 29 | [文案去AI味+真人点评](https://skillhub.cn/skills/lingyi-copy-de-ai-human-eval) | 创意与媒体 / 文案 / 写作 / 润色 | 1/4 · SkillHub #23 | 23 | 认证发布者 | 0.695 |
| 30 | [anti-fraud](https://skillhub.cn/skills/anti-fraud) | 生活与健康 / 消费防骗 / 权益 | 1/4 · SkillHub #12 | 12 | 社区 / 个人 | 0.690 |
| 31 | [腾讯文档在线协作自动化](https://skillhub.cn/skills/tencent-docs) | 办公 / 文档 / Word | 1/4 · SkillHub #26 | 26 | 认证发布者 | 0.686 |
| 32 | [育儿专家](https://skillhub.cn/skills/parenting-expert) | 生活与健康 / 育儿 / 家庭 | 1/4 · SkillHub #14 | 14 | 社区 / 个人 | 0.684 |
| 33 | [Word / DOCX](https://clawhub.ai/ivangdavila/skills/word-docx) | 办公 / 文档 / Word | 2/4 · ClawHub #22、SkillHub #99 | 22 | 社区 / 个人 | 0.684 |
| 34 | [反诈专家](https://skillhub.cn/skills/anti-fraud) | 生活与健康 / 消费防骗 / 权益 | 1/4 · SkillHub #15 | 15 | 社区 / 个人 | 0.682 |
| 35 | [parenting-expert](https://skillhub.cn/skills/parenting-expert) | 生活与健康 / 育儿 / 家庭 | 1/4 · SkillHub #16 | 16 | 社区 / 个人 | 0.679 |
| 36 | [WPS Office 全家桶](https://skillhub.cn/skills/wps-office-suite) | 办公 / 文档 / Word | 1/4 · SkillHub #17 | 17 | 社区 / 个人 | 0.676 |
| 37 | [Excel / XLSX](https://clawhub.ai/ivangdavila/skills/excel-xlsx) | 办公 / 表格 / Excel | 2/4 · ClawHub #30、SkillHub #88 | 30 | 社区 / 个人 | 0.673 |
| 38 | [天机商查(完全免费)](https://skillhub.cn/skills/tianji-business-search) | 金融与法务 / 股票 / 量化 / 金融数据 | 1/4 · SkillHub #18 | 18 | 社区 / 个人 | 0.673 |
| 39 | [docx](https://modelscope.cn/skills/@anthropics/docx) | 办公 / 文档 / Word | 1/4 · ModelScope #13 | 13 | 官方组织 | 0.672 |
| 40 | [AI定制歌曲｜送人的生日歌·婚礼表白歌·Suno写歌](https://skillhub.cn/skills/dev-god) | 创意与媒体 / 视频 / 音频 / 动画 | 1/4 · SkillHub #31 | 31 | 认证发布者 | 0.671 |
| 41 | [OneSkills](https://modelscope.cn/skills/OneScience/oneskills) | 科研 / 其他科研 | 1/4 · ModelScope #2 | 2 | 社区 / 个人 | 0.670 |
| 42 | [Agent Browser](https://skillhub.cn/skills/agent-browser) | 智能体与工具 / 浏览器 / 搜索 | 1/4 · SkillHub #19 | 19 | 社区 / 个人 | 0.670 |
| 43 | [ppt-generator-skill](https://skillhub.cn/skills/ppt-generator-skill) | 办公 / 演示 / PPT | 1/4 · SkillHub #20 | 20 | 社区 / 个人 | 0.667 |
| 44 | [李白.Skill](https://skillhub.cn/skills/libai) | 创意与媒体 / 文案 / 写作 / 润色 | 1/4 · SkillHub #22 | 22 | 社区 / 个人 | 0.662 |
| 45 | [秘书材料星公文写作-妙笔skill](https://skillhub.cn/skills/gongwen-writting-2) | 办公 / 文档 / Word | 1/4 · SkillHub #36 | 36 | 认证发布者 | 0.658 |
| 46 | [design-mobile-apps](https://skills.sh/designed-by-ai/skills/design-mobile-apps) | 创意与媒体 / 视觉 / UI 设计 | 1/4 · Skills.sh #3 | 3 | 社区 / 个人 | 0.658 |
| 47 | [天机商查(完全免费)](https://skillhub.cn/skills/tiandao-tianji-business-search) | 金融与法务 / 股票 / 量化 / 金融数据 | 1/4 · SkillHub #24 | 24 | 社区 / 个人 | 0.656 |
| 48 | [hyperframes-cli](https://skills.sh/heygen-com/hyperframes/hyperframes-cli) | 创意与媒体 / 视频 / 音频 / 动画 | 1/4 · Skills.sh #4 | 4 | 社区 / 个人 | 0.654 |
| 49 | [全能金融爬虫](https://skillhub.cn/skills/cnfinancialscraper) | 金融与法务 / 股票 / 量化 / 金融数据 | 1/4 · SkillHub #25 | 25 | 社区 / 个人 | 0.654 |
| 50 | [AIGC过程存证](https://skillhub.cn/skills/aigccertspro) | 金融与法务 / 知识产权 / 印章 / 存证 | 1/4 · SkillHub #38 | 38 | 认证发布者 | 0.653 |
| 51 | [hyperframes](https://skills.sh/heygen-com/hyperframes/hyperframes) | 创意与媒体 / 视频 / 音频 / 动画 | 1/4 · Skills.sh #5 | 5 | 社区 / 个人 | 0.651 |
| 52 | [WPS Office 全家桶](https://skillhub.cn/skills/wps-office-suite) | 办公 / 文档 / Word | 1/4 · SkillHub #27 | 27 | 社区 / 个人 | 0.648 |
| 53 | [media-use](https://skills.sh/heygen-com/hyperframes/media-use) | 创意与媒体 / 视频 / 音频 / 动画 | 1/4 · Skills.sh #6 | 6 | 社区 / 个人 | 0.647 |
| 54 | [WPS全家桶·办公管家.Skill](https://skillhub.cn/skills/wps-office-suite) | 办公 / 文档 / Word | 1/4 · SkillHub #28 | 28 | 社区 / 个人 | 0.645 |
| 55 | [grill-me](https://skills.sh/mattpocock/skills/grill-me) | 待分类 / 证据不足，暂不硬分类 | 1/4 · Skills.sh #7 | 7 | 社区 / 个人 | 0.643 |
| 56 | [libai-skill](https://skillhub.cn/skills/libai) | 创意与媒体 / 文案 / 写作 / 润色 | 1/4 · SkillHub #29 | 29 | 社区 / 个人 | 0.642 |
| 57 | [电商零售·商品种草短视频成片·过程存证](https://skillhub.cn/skills/aigcvid01) | 创意与媒体 / 视频 / 音频 / 动画 | 1/4 · SkillHub #42 | 42 | 认证发布者 | 0.641 |
| 58 | [reddit-automation](https://skills.sh/flowkit-labs/skills/reddit-automation) | 商业与运营 / 营销 / 增长 / 社媒 | 1/4 · Skills.sh #8 | 8 | 社区 / 个人 | 0.640 |
| 59 | [经营分析skill](https://skillhub.cn/skills/parenting-expert) | 商业与运营 / 运营 / 人事 / 行政 | 1/4 · SkillHub #30 | 30 | 社区 / 个人 | 0.639 |
| 60 | [金融票据·以图搜图检索](https://skillhub.cn/skills/aigc-vcr-05-01) | 金融与法务 / 财务 / 会计 / 发票 | 1/4 · SkillHub #43 | 43 | 认证发布者 | 0.638 |
| 61 | [hyperframes-registry](https://skills.sh/heygen-com/hyperframes/hyperframes-registry) | 创意与媒体 / 视频 / 音频 / 动画 | 1/4 · Skills.sh #9 | 9 | 社区 / 个人 | 0.637 |
| 62 | [Memory Setup](https://skillhub.cn/skills/memory-setup) | 智能体与工具 / Skill 发现 / 创建 / 记忆 | 2/4 · SkillHub #54、ClawHub #60 | 54 | 社区 / 个人 | 0.636 |
| 63 | [Summarize](https://skillhub.cn/skills/summarize) | 办公 / 文档 / Word | 1/4 · SkillHub #32 | 32 | 社区 / 个人 | 0.633 |
| 64 | [客户服务·客服问答Agent搭建](https://skillhub.cn/skills/aigc-agt-01-01) | 商业与运营 / 客服与支持 | 1/4 · SkillHub #45 | 45 | 认证发布者 | 0.632 |
| 65 | [grill-with-docs](https://skills.sh/mattpocock/skills/grill-with-docs) | 待分类 / 证据不足，暂不硬分类 | 1/4 · Skills.sh #10 | 10 | 社区 / 个人 | 0.631 |
| 66 | [育儿专家](https://skillhub.cn/skills/parenting-expert) | 生活与健康 / 育儿 / 家庭 | 1/4 · SkillHub #33 | 33 | 社区 / 个人 | 0.631 |
| 67 | [销售支持·客服问答Agent搭建](https://skillhub.cn/skills/aigc-agt-01-02) | 商业与运营 / 客服与支持 | 1/4 · SkillHub #46 | 46 | 认证发布者 | 0.629 |
| 68 | [PPT master](https://skillhub.cn/skills/ai-ppt-skill) | 办公 / 演示 / PPT | 1/4 · SkillHub #34 | 34 | 社区 / 个人 | 0.628 |
| 69 | [improve-codebase-architecture](https://skills.sh/mattpocock/skills/improve-codebase-architecture) | 研发 / 软件 / 架构 / 系统 / 数据库设计 | 1/4 · Skills.sh #11 | 11 | 社区 / 个人 | 0.628 |
| 70 | [深知公文写作](https://skillhub.cn/skills/dknowc-official-doc-writer-skillhub) | 办公 / 文档 / Word | 1/4 · SkillHub #35 | 35 | 社区 / 个人 | 0.625 |
| 71 | [tdd](https://skills.sh/mattpocock/skills/tdd) | 研发 / 软件 / 调试与测试 | 1/4 · Skills.sh #12 | 12 | 社区 / 个人 | 0.625 |
| 72 | [BrowserSkill](https://skillhub.cn/skills/browserskill) | 智能体与工具 / 浏览器 / 搜索 | 1/4 · SkillHub #49 | 49 | 认证发布者 | 0.622 |
| 73 | [grilling](https://skills.sh/mattpocock/skills/grilling) | 待分类 / 证据不足，暂不硬分类 | 1/4 · Skills.sh #13 | 13 | 社区 / 个人 | 0.621 |
| 74 | [Gog](https://clawhub.ai/steipete/skills/gog) | 办公 / 邮件 / 日历 / 会议 | 1/4 · ClawHub #6 | 6 | 社区 / 个人 | 0.619 |
| 75 | [财务分析·客服问答Agent搭建](https://skillhub.cn/skills/aigc-agt-01-03) | 商业与运营 / 客服与支持 | 1/4 · SkillHub #50 | 50 | 认证发布者 | 0.619 |
| 76 | [API Gateway](https://clawhub.ai/byungkyu/skills/api-gateway) | 研发 / 软件 / DevOps / 云 / 部署 | 1/4 · ClawHub #28 | 28 | 社区 / 个人 | 0.619 |
| 77 | [pdf](https://modelscope.cn/skills/@anthropics/pdf) | 办公 / PDF / OCR | 1/4 · ModelScope #32、Skills.sh 搜索#1 | 32 | 官方组织 | 0.615 |
| 78 | [humanizer](https://skillhub.cn/skills/unclecheng-reduce-ai-perception-v2) | 创意与媒体 / 文案 / 写作 / 润色 | 1/4 · SkillHub #39 | 39 | 社区 / 个人 | 0.615 |
| 79 | [setup-matt-pocock-skills](https://skills.sh/mattpocock/skills/setup-matt-pocock-skills) | 待分类 / 证据不足，暂不硬分类 | 1/4 · Skills.sh #15 | 15 | 社区 / 个人 | 0.614 |
| 80 | [律师助手](https://skillhub.cn/skills/qilinbashe) | 金融与法务 / 法律 / 合同 / 诉讼 | 1/4 · SkillHub #40 | 40 | 社区 / 个人 | 0.612 |

> 这里列出前 80 条；完整 379 条见 [`catalog/global-leaderboard.json`](../catalog/global-leaderboard.json)。

## 历史快照

当前共有 **4** 个真实每日快照；上一快照新上榜 **1**、下榜 **1**。

| 日期 | 快照 run | 平台行 | 身份数 | 当前 |
|---|---|---:|---:|---|
| 2026-12-18 | `edu-20261218-v02-pilot` | 400 | 372 | 否 |
| 2026-12-19 | `edu-20261219-v02-fetch-fix-discovery-r3` | 400 | 379 | 否 |
| 2026-12-20 | `edu-20261220-v02-daily-3` | 400 | 379 | 否 |
| 2026-12-21 | `edu-20261221-v02-daily` | 400 | 379 | 是 |

历史策略：每个 UTC 日取最新完整快照，平台行数一致才比较；没有历史点不插值、不按同名合并。

## 数据口径

- ModelScope 为公开目录扫描后本地计算下载量排序，不是官方下载榜。
- 仓库 star 与平台安装/下载量分开存储；star 是仓库级信号，不当作单个 Skill 热度。
- 跨平台身份只按 repo + path/slug、repo + 同名、同发布者 + slug、平台原生 ID 合并；绝不按名称单独合并。
