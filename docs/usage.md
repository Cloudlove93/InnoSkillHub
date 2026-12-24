# InnoSkillHub 使用与维护说明

InnoSkillHub 是面向 **12 个领域** 的 Skill 公开发现目录：包含 4 平台 Top-500 的全平台总榜、分平台榜、GitHub 热榜、领域分榜、观察池，以及通过四门禁的 `high_quality_candidate` 公开源码。

## 目录结构

```text
catalog/index.json                  # 已过四门禁的 high_quality_candidate（134 条）
catalog/observed.json               # 观察池：4×Top-500 + 教育定向 100，1990 个身份（无源码）
catalog/global-leaderboard.json     # 全平台总榜（2000 条原始行 → 1902 个严格身份，含历史趋势）
catalog/platform-leaderboards.json  # ClawHub / SkillHub / ModelScope / Skills.sh / GitHub 分平台榜
catalog/github-leaderboard.json     # GitHub 热榜（仓库 star + 机构权威 + 更新 + 技能覆盖）
catalog/domain-leaderboards.json    # 12 个领域 + unsorted 的领域分榜（domain_rank）
catalog/history.json                # 真实每日快照、rank_change / new / down / removed
catalog/leaderboard.json            # 已发布教育候选榜
catalog/taxonomy.json               # 12 个领域与子类（教育 10、科研 9）
catalog/ranking-config.json         # 全平台 / 分平台 / GitHub / 候选权重
catalog/compatibility.json          # 兼容性与待核验来源
catalog/metrics.json                # 平台、领域、权威、star、门禁统计
domains/<domain>.md                 # 12 个领域分榜页
categories/<education_subcat>.md    # 教育 10 个主类页（兼容旧入口）
docs/search/index.html              # 在线排行榜：总榜 / 分平台 / 领域 / 观察 / 候选
docs/data/index.json                # 首屏紧凑数据
docs/data/platforms.json            # 分平台榜懒加载数据
docs/data/github.json               # GitHub 热榜懒加载数据
docs/data/details/<domain>.json     # 行详情懒加载的完整观察元数据
docs/taxonomy.md                    # 分类体系与领域边界
docs/ranking.md                     # 权重与身份匹配口径
docs/history-trends.md              # 历史趋势与领域分榜字段
docs/assets/                        # build_display.py 生成的 SVG 横幅、统计卡和图表
docs/templates/                     # 三类内容模板
skills/inno-spark-only/             # 第一类：不公开源码，注册 InnoSpark 使用
skills/commercial-apply/            # 第二类：场景 + 源码，商用需申请
skills/open-source/                 # 第三类：场景 + 源码 + 来源/许可
scripts/build_display.py            # 从 catalog JSON 重建展示文件
scripts/validate_catalog.py         # 发布前 fail-closed 校验
```

## 分类体系：12 个领域

完整规则和子类见 [`docs/taxonomy.md`](taxonomy.md)。

1. `education` 教育：10 个主类（`courseware`、`lesson_design`、`assessment`、`grading`、`tutoring`、`document`、`data_visual`、`communication_admin`、`research_teaching`、`tools_integration`），教育科研在 `research_teaching`。
2. `research` 科研：文献综述、论文阅读、实验设计、科研写作、引用管理、同行评审、科研数据、科研项目、其他。
3. `office` 办公：文档、表格、演示、PDF/OCR、邮件日历会议、项目知识库、办公自动化、其他。
4. `software` 研发/软件：代码、调试测试、代码审查、DevOps/云、架构设计、其他。
5. `data_ai` 数据与 AI：数据分析、可视化、机器学习、LLM/智能体、评测、数据库、其他。
6. `creative` 创意与媒体：图像、视频音频、视觉/UI、文案写作、媒体处理、其他。
7. `business` 商业与运营：营销、销售/CRM、招投标采购、客服、运营人事、其他。
8. `finance_legal` 金融与法务：股票量化、财务会计、法律合同、知识产权与印章存证、其他。
9. `security` 安全与合规：应用安全、漏洞扫描、监控应急、合规隐私、其他。
10. `agent_tools` 智能体与工具：Skill 发现/创建/记忆、浏览器搜索、自动化连接器、通讯、其他。
11. `engineering` 工程与制造：过程安全/HAZOP、可靠性与维护/RCM、产品核验、制造与工业自动化、其他。
12. `lifestyle` 生活与健康：育儿家庭、健康睡眠、消费防骗、家居天气、出行地图、文化娱乐、其他。

分类规则：

- 每个 Skill 只归属一个主领域；主领域看**主导交付物或主要使用场景**。
- 没有 `general` 领域或通用 lane；跨领域能力只写 `tags: ["also_general"]`。
- 规则分类不调用 LLM；每条记录保留 `classification_method`、`confidence`、`evidence`。
- 证据不足保持 `classification_status: "unsorted"`、`domain: null`，页面和 JSON 都保留该状态。

## 榜单与权重

### 全平台总榜

数据为 4 平台 Top-500（2000 条原始行）按严格身份聚合的 1902 个身份。

| 分量 | 权重 | 说明 |
|---|---:|---|
| `platform_coverage` | 30% | 进入 Top-500 的平台数 / 4 |
| `platform_rank` | 25% | 平台名次按本轮平台榜规模 N 归一化（`1 - (rank-1)/(N-1)`）后：0.6×best + 0.4×mean |
| `platform_popularity` | 20% | 各平台内下载/安装量 log 归一化后取平均，不跨平台相加 |
| `freshness` | 15% | 按快照 `as_of` 计算，窗口 180 天 |
| `authority` | 10% | 官方组织 1.0 / 平台认证 0.85 / 社区 0.5 |

全平台总榜不按领域或教师加权，也不使用仓库 star。仓库 star 与平台下载/安装量分列存储和展示。

### 分平台榜

ClawHub / SkillHub / ModelScope / Skills.sh 各自保留原生 Top-500 名次；GitHub 单独为仓库级热榜。不同平台的下载量、安装量和 star 不相加。

### GitHub 热榜

跨 12 个领域，只纳入非 archived、非 fork、许可证为 MIT / Apache / BSD / ISC / CC0 等宽松许可、且至少有一个有效 `SKILL.md` 的仓库。排序权重：仓库 star 55% · 机构权威 20% · 更新 15% · 技能覆盖 10%。`star_scope` 固定为 `repository`，不代表单个 Skill 热度。

### 领域分榜

每个领域使用与全平台总榜相同的抓取信号，只在领域内排序（`domain_rank`），不另外编造领域权重。

### 已发布教育候选榜

只用于教育候选页：`gate_strength 25%`、`source_authority 20%`、`freshness 20%`、`skill_popularity 15%`、`repo_signal 10%`、`education_deliverable 10%`。不参与全平台总榜。

## 三类内容

- **第一类 InnoSpark 专属**：当前 0 条。使用 `docs/templates/inno-spark-only.md`，不创建 `source/`，标注“注册 InnoSpark 使用”。
- **第二类 授权商用**：当前 0 条。使用 `docs/templates/commercial-apply.md`，标注“商用需申请”，仅在拥有再分发权时放源码；第三方 MIT/Apache/BSD 不能单方面改成商用限制。
- **第三类 开源溯源**：当前 134 条。使用 `docs/templates/open-source.md`，保留 `provenance.json`、`licenses/`、原仓库/路径/commit、作者和来源 URL；四门禁通过且许可允许再分发时公开源码。`frontmatter_declared` 必须明确标注“仅 frontmatter 声明，无独立 LICENSE 文件”。

## 自动更新

1. 私有爬虫 `InnoAgent-SkillHarvest` 自动运行 4 平台 Top-500 + 教育定向 100、GitHub 仓库发现与 `SKILL.md` 验证、回源、四门禁、去重和分类；`source_registry` 记录新源、健康度、ETag、cursor 和增量状态。
2. 导出器写入本仓库 `catalog/`，并只复制许可允许的第三类源码。
3. GitHub Actions：`validate.yml` 运行 `python3 scripts/validate_catalog.py`；`rebuild.yml` 运行 `python3 scripts/build_display.py`；`pages.yml` 部署 `docs/` 到 GitHub Pages。
4. 凭据只从运行环境读取，不写入仓库。

## 搜索页

在线入口：<https://cloudlove93.github.io/InnoSkillHub/search/>

页面支持：全平台总榜、分平台榜（5 个平台切换）、领域分榜总览与单领域分榜、全部观察池、已发布候选；领域、子类、来源权威、仓库 star、平台覆盖、平台、许可、关键词筛选；排序、表格/卡片切换、移动端布局、懒加载详情抽屉。

## 口径

- ModelScope：公开目录分区扫描后本地按下载量计算排序（覆盖约 99.98%，少量无分类项未覆盖，非官方榜）。
- Skills.sh：公开 all-time 接口 Top-500；安装量与下载量分平台记录。
- 观察池只展示来源元数据；已发布状态只到 `high_quality_candidate`。
- 当前为 4×500 + 教育定向 100；20k 与插件全量未开启。
- 排行榜前端调研见 [`docs/design-research.md`](design-research.md)。
