# InnoSkillHub 使用与维护说明

InnoSkillHub 是面向 **9 个领域** 的 Skill 公开发现目录：既有 4 平台 Top-100 的全领域总榜和观察池，也有通过门禁的 `high_quality_candidate` 公开源码。本阶段只做抓取/整理/筛选/展示，**不做最终质量评分、Bench、LLM rubric 或候选代码执行**。

## 目录结构

```text
catalog/index.json               # 已过四门禁的 high_quality_candidate（29 条）
catalog/observed.json            # 观察池：4×Top-100 + 教育定向，共 475 身份（无源码）
catalog/global-leaderboard.json  # 全平台总榜：400 条原始行 → 379 严格身份（含历史趋势字段）
catalog/history.json             # 真实每日快照、rank_change/new/down 与移除记录
catalog/domain-leaderboards.json # 9 个领域 + unsorted 的领域分榜（domain_rank）
catalog/leaderboard.json         # 已发布教育候选榜（不是全平台总榜）
catalog/taxonomy.json            # 9 个领域与子类（教育 10、科研 9）
catalog/ranking-config.json      # 全局权重 + 教育候选权重
catalog/compatibility.json       # 兼容/待核验（不发布源码）
catalog/metrics.json             # 平台/任务/门禁统计
domains/<domain>.md              # 9 个领域页
categories/<education_subcat>.md # 教育 10 个主类页（兼容旧入口）
docs/search/index.html           # GitHub Pages 搜索/总榜/领域分榜/趋势/详情抽屉
docs/data/index.json             # 首屏紧凑列表数据（不含完整描述/详情）
docs/data/details/<domain>.json  # 点击详情时按领域懒加载的完整元数据
docs/history-trends.md           # 历史趋势口径、快照策略与字段说明
docs/assets/                     # build_display.py 自动生成的 SVG 横幅/统计卡/图表
docs/templates/                  # 三类内容模板
skills/inno-spark-only/          # 第一类：不公开源码，注册 InnoSpark 使用
skills/commercial-apply/         # 第二类：场景 + 源码，商用需申请
skills/open-source/              # 第三类：场景 + 源码 + 来源/许可
scripts/build_display.py         # 从 catalog JSON 重建展示文件
scripts/validate_catalog.py      # 发布前 fail-closed 校验
```

## 分类：9 个领域，不设 general

1. `education` 教育：保留原 10 个主类（`courseware`、`lesson_design`、`assessment`、`grading`、`tutoring`、`document`、`data_visual`、`communication_admin`、`research_teaching`、`tools_integration`）。教育里的科研教学归 `research_teaching`。
2. `research` 科研：文献综述、论文阅读、实验设计、科研写作、引用管理、同行评审、科研数据、科研项目、其他。
3. `office` 办公：文档、表格、演示、PDF/OCR、邮件日历会议、项目知识库、办公自动化、其他。
4. `software` 研发/软件：代码、调试测试、代码审查、DevOps/云、架构设计、其他。
5. `data_ai` 数据与 AI：数据分析、可视化、机器学习、LLM/智能体、评测、数据库、其他。
6. `creative` 创意与媒体：图像、视频音频、视觉/UI、文案写作、媒体处理、其他。
7. `business` 商业与运营：营销、销售/CRM/招投标、客服、财务法务、运营人事、其他。
8. `security` 安全与合规：应用安全、漏洞扫描、监控应急、合规隐私、其他。
9. `agent_tools` 智能体与通用工具：Skill 发现/创建/记忆、浏览器搜索、自动化连接器、通讯、其他。

- **没有 `general` 领域/主类，也没有通用 lane**：跨领域能力只写 `tags: ["also_general"]`。
- 规则分类不调 LLM；每条观察记录保留 `classification_method`、`confidence`、`evidence`。
- 证据不足保持 `classification_status: "unsorted"`、`domain: null`；不硬塞。
- 教育主类看主导交付物：幻灯片/课件→`courseware`，教案/教学设计→`lesson_design`，试卷/作业/测评→`assessment`，批改/反馈→`grading`，等等。

## 两套排序（都不是质量分）

### 全平台总榜 `global_leaderboard`

只取 4 平台 Top-100（400 条原始行），按严格身份聚合为 379 个身份。权重：

| 分量 | 权重 | 说明 |
|---|---:|---|
| `platform_coverage` | 30% | 进入 Top-100 的平台数 / 4 |
| `platform_rank` | 25% | 平台名次归一化：0.6×best + 0.4×mean |
| `platform_popularity` | 20% | 平台内下载/安装量 log 归一化，再取平均；不跨平台相加 |
| `freshness` | 15% | 按快照 `as_of` 计算，窗口 180 天 |
| `authority` | 10% | 官方标记 1.0 / 平台认证 0.85 / 其他 0.5 |

没有教育/教师偏置。全平台总榜不使用仓库 star（避免 monorepo 整仓 star 误导；仓库 star 单独展示，并在已发布教育候选榜占 10%）。跨平台身份按 `repo+path/slug`、同发布者+平台 slug、平台原生 ID 匹配；**绝不按同名合并**。9 个领域页只做同权重过滤，不按领域临时编造权重。

### 已发布教育候选榜 `leaderboard.json`

只用于教育候选页，权重：`gate_strength 25%`、`source_authority 20%`、`freshness 20%`、`skill_popularity 15%`、`repo_signal 10%`、`education_deliverable 10%`。它不参与全平台总榜，避免“教师优先”污染全领域排序。

## 三类内容如何新增

### 第一类：InnoSpark 专属（当前 0 条）

- 使用 [`docs/templates/inno-spark-only.md`](templates/inno-spark-only.md)；
- 放在 `skills/inno-spark-only/<domain>/<subcategory>/<slug>/README.md`；
- **不创建 `source/`**，必须标注“注册 InnoSpark 使用”；
- 只有自有或合作方明确授权的内容才能加入。

### 第二类：授权商用（当前 0 条）

- 使用 [`docs/templates/commercial-apply.md`](templates/commercial-apply.md)；
- 放在 `skills/commercial-apply/<domain>/<subcategory>/<slug>/`；
- 标注“商用需申请”，仅当拥有再分发权时放源码/下载包；
- 第三方 MIT/Apache/BSD 不能单方面加商用限制。

### 第三类：开源溯源

- 使用 [`docs/templates/open-source.md`](templates/open-source.md)；
- 放在 `skills/open-source/<domain>/<subcategory>/<slug>/`；
- 必须保留 `provenance.json`、`licenses/`、原仓库/路径/commit、作者、来源 URL 和门禁结果；
- 只在 spec/license/security/static 四门禁通过且许可允许再分发时公开源码；
- `frontmatter_declared` 必须在页面和 `licenses/README.md` 明确标注“仅 frontmatter 声明，无独立 LICENSE 文件”。

## 自动化流程

1. 私有爬虫 `InnoAgent-SkillHarvest` 完成 4 平台 Top-100 + 教育定向、GitHub 自动发现与回源、四门禁、去重、教育 10 类分类和配额排序。
2. 导出器写入本仓库的 `catalog/index.json`、`observed.json`、`global-leaderboard.json`、`domain-leaderboards.json`、`taxonomy.json`、`ranking-config.json`、`compatibility.json`、`metrics.json`，并只复制许可允许的第三类源码。
3. 提交后 GitHub Actions：
   - `validate.yml` 运行 `python3 scripts/validate_catalog.py`；
   - `rebuild.yml` 每天或手动运行 `python3 scripts/build_display.py`，重建 README、领域页、分类页、榜单和搜索数据；
   - `pages.yml` 把 `docs/` 部署到 GitHub Pages。
4. 仓库不放爬虫 token 或扫描依赖；凭据只在服务器环境中。

## 搜索页

在线入口：<https://cloudlove93.github.io/InnoSkillHub/search/>

页面支持：全平台总榜、全部观察池、已发布候选、9 个领域、教育 10 子类、科研细分、平台共现（1/2/3/4）、平台、许可状态、关键词与排序。`docs/data/index.json` 是页面数据源。

## 口径提醒

- **ModelScope** 不是官方榜：公开目录扫描 `89,612/89,626`（99.98%）本地按下载量排序，14 条无分类项未覆盖。
- **Skills.sh** 本轮已用公开 `/api/skills/all-time/` 接口取得 Top-100；早期 401 不再作为本轮阻塞。
- **观察池 ≠ 候选**：400 条 Top-100 和 100 条定向不会冒充 `high_quality_candidate`。
- **排序 ≠ 质量分**：本阶段 0 次 LLM rubric/adapter/B/S/judge、0 次候选代码执行、0 外部模型 token。
- 当前是 **4×100 + 定向 100** 小跑；确认后再决定是否跑 4×500。

- 排行榜前端调研与本项目设计落地见 [`docs/design-research.md`](design-research.md)。
