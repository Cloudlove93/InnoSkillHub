# 排行榜前端调研与 InnoSkillHub 设计落地

日期：2026-12-20。本文记录对公开排行榜页面的只读观察，以及 InnoSkillHub 页面和信息架构的落地方式；不复制第三方源码、图片或数据。

## 1. 调研对象

| 来源 | 地址 | 本轮结果 | 关键设计 |
|---|---|---|---|
| Skills.sh | <https://skills.sh/> | HTTP 200 | 高密度排行列表；顶部 `All Time / Trending (24h) / Hot` 口径切换；`/` 搜索；主题和 agent 标签；行内小 sparkline；数字用等宽字体 |
| OpenRouter Rankings | <https://openrouter.ai/rankings> | HTTP 200 | 多榜单分区（Top Models、by task、Market Share、Benchmarks）；`Rank / Model / Author / tokens processed / Change` 表格；时间窗口与涨跌列 |
| SWE-bench Leaderboards | <https://www.swebench.com/> | HTTP 200 | 按 benchmark 变体分段；Compare results；指标右对齐；详情 viewer 与主榜分离 |
| GitHub Trending | <https://github.com/trending> | HTTP 200 | 极简仓库列表：粗体仓库名、描述、语言色点、右侧 star；日期/语言筛选 |
| ClawHub | <https://clawhub.ai/> | HTTP 200 | 顶部 Trending / Official / New 入口；官方创作者区；搜索、分类和排序 |
| Hugging Face Spaces | <https://huggingface.co/spaces> | HTTP 200 | 卡片发现流 + 排序/筛选；适合探索，不适合作为高密度数值主榜 |
| Artificial Analysis | <https://artificialanalysis.ai/leaderboards/models> | 本轮连接超时 | 之前观察到宽比较表与多列展开；未把超时结果当新证据 |
| LMArena | <https://lmarena.ai/leaderboard> | 本轮连接超时 | 未取得页面，不绕过、不伪造观察 |

## 2. 共同规律

1. **主榜是高密度排序列表**：用户先比较名次和指标，卡片用于浏览和发现，不作为默认主榜。
2. **先切口径，再筛选**：时间窗口、平台、领域、榜单类型放在最前，避免在一张表里混不同口径。
3. **指标分列而不是堆徽章**：名次、热度、变化、权威各自成列；数字右对齐、等宽；单位和说明弱化。
4. **筛选轻量、可组合**：侧边栏或一行紧凑筛选器；搜索有 `/` 快捷键；移动端收起或横向滚动。
5. **真实趋势才画线**：没有历史就显示 `—`，不插值造 sparkline。
6. **详情按需展开**：主表保持干净，行点击打开抽屉显示平台明细、信号构成、来源、许可和门禁。
7. **视觉克制**：浅底、细边框、轻 hover、单主色；Top 3 只用低位强调色，不做夸张领奖台。

## 3. InnoSkillHub 落地

> 已落地到 `docs/search/index.html`（2026-12-20），搜索页采用排行榜产品结构，不依赖外部 CDN/字体/图标库。

### 顶栏和总览

- 顶部五个主标签：`全平台总榜 / 分平台榜 / 领域分榜 / 全部观察池 / 已发布候选`，每个标签带数量。
- 统计条显示：全平台总榜身份、观察池、GitHub 验证仓库、已发布候选、领域数。
- 右上角显示最近更新时间与历史快照摘要；不再重复展示技术免责声明。

### 十二个领域，但分组展示

- 领域数从 9 增至 12：新增 `finance_legal`（金融与法务）、`engineering`（工程与制造）、`lifestyle`（生活与健康）。
- 左侧导航按 4 个场景组排列：学习与科研、工作与研发、内容与商业、专业与生活；组标题是轻量小字，不是额外分类层级。
- 点击“领域分榜”进入 **领域总览网格**：12 张领域卡，每张显示观察数、总榜数、前 3 名和“进入分榜”；避免一上来堆 12 张长表。
- 单领域分榜仍使用高密度表格，并保留权威、仓库 star、跨平台覆盖、趋势列。

### 分平台榜与 GitHub 热榜

- `分平台榜` 标签下用一排平台胶囊切换：ClawHub / SkillHub / ModelScope / Skills.sh / GitHub，各自保留自己的平台 Top-N 名次（当前 500）。
- GitHub 视图使用仓库级表格：仓库、主领域、仓库 star、权威、技能数、更新、GitHub 信号；点击打开 GitHub 仓库抽屉，显示固定 commit、许可证、领域分布和抽样的 `SKILL.md`。
- 仓库 star 始终标注为仓库级信号，不当作单 Skill 安装量。

### 权威与高星焦点

- 左侧筛选提供：来源权威（官方组织 / 认证精选 / 机构维护者 / 社区）、仓库 star（1k+ / 100+ / 20+ / 有数据 / 未知）。
- 列表上方增加“焦点”快捷筛选：`全部 / 官方·认证 / 高星仓库 / 新上榜·上升`。
- 表格与卡片都显示权威标签和 star 标签；排序菜单支持按权威、star、更新、信号排序。

### 详情抽屉

- 行点击打开右侧抽屉（移动端底部面板）：
  - 领域/子类、权威、仓库 star、描述；
  - 历史趋势和真实 sparkline；
  - 平台增加（各平台名次、热度、更新时间）；
  - 信号分量条（覆盖、名次、热度、更新、权威）；
  - 来源、匹配依据、许可线索和上游链接；
  - 已发布候选额外显示四门禁、许可证据和 README/provenance/licenses 链接。
- 列表数据与详情数据拆分：首屏只加载紧凑列表，分平台榜、GitHub 榜和详情按需加载。

## 4. 不采用的部分

- 不把卡片瀑布流作为默认主榜；卡片只作为可切换视图。
- 不把仓库 star 混入全平台总榜；独立 GitHub 榜单独计权。
- 不引入外部 CDN/字体/图标库，避免 GitHub Pages 依赖不稳定。
- 不为没有历史数据的条目伪造 sparkline。
