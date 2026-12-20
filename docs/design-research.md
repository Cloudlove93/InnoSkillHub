# 排行榜前端调研与 InnoSkillHub 设计落地

日期：2026-12-20。本文只记录公开页面的版式观察，不复制第三方源码、图片或数据。调研目的是回答“排行榜类页面怎样看起来像一个真正的产品，而不是一堆卡片”。

## 1. 调研对象（公开页面，轻量只读）

| 来源 | 地址 | 获取结果 | 看到的关键形式 |
|---|---|---|---|
| Skills.sh | <https://skills.sh/> | HTTP 200 | 榜单是**表格/列表**：`# / Skill / 8W Activity / Installs`；顶部有 `All Time / Trending (24h) / Hot` 三个时间/热度标签；搜索框带 `/` 快捷键提示；数字和表头使用等宽字体；安装量右对齐；行内用小 sparkline 表达趋势 |
| OpenRouter Rankings | <https://openrouter.ai/rankings> | HTTP 200 | 多榜单分区（Top Models、by task、Market Share、Benchmarks）；表格列 `Rank / Model / Author / tokens processed / Change`；有涨跌色、Absolute/Percentage 切换、Show more、搜索/过滤 |
| Artificial Analysis | <https://artificialanalysis.ai/leaderboards/models> | HTTP 200 | 宽比较表；列很多但有清晰列组（Intelligence / Price / Speed / Latency / Features / Model）；顶部有 Weights / Size / Price / Reasoning / Status 多条件过滤；支持 Expand columns 与表头排序 |
| GitHub Trending | <https://github.com/trending> | HTTP 200 | 极简列表行：粗体仓库名、描述、语言色点、右侧 star；不依赖卡片，扫读速度快 |
| SWE-bench Leaderboards | <https://www.swebench.com/> | HTTP 200 | 顶部按 benchmark（Verified / Multimodal / Multilingual / Lite / Full）分段；Compare results；每行是 agent/model 结果和右对齐指标 |
| ClawHub | <https://clawhub.ai/> | HTTP 200 | 顶部 Featured / Trending / Official / New 内容标签；搜索、分类下拉；技能浏览以列表/网格混合呈现 |
| LMArena Leaderboard | <https://lmarena.ai/leaderboard> | 20s 超时 | 本轮未取得页面，不绕过、不伪造观察；后续可单独复核 |

## 2. 看到的共同规律

1. **排行榜主角是“排序列表”，不是营销卡片**。Skills.sh、OpenRouter、SWE-bench 都是高密度行，用户能一眼比较名次和指标。卡片适合“发现/浏览”，不适合主排行榜。
2. **顶部先切换口径，再做搜索和筛选**。Skills.sh 的 `All Time / Trending / Hot`、SWE-bench 的 benchmark 标签、OpenRouter 的榜单分区，都先明确“现在看的是哪张榜”。
3. **数字右对齐、等宽、弱化标签**。名次、install/token、百分比、分数用 `tabular-nums` / mono；单位与说明用更小的灰字，不把每个数字包成大号徽章。
4. **表头是可读的列名，不是装饰**。OpenRouter/AA 用明确列名 + 可排序/可展开列；Skills.sh 用大写小号表头；这比卡片里堆 pill 更容易横向比较。
5. **筛选是侧边栏，或一行紧凑筛选器**。Artificial Analysis 把 Weights/Size/Price/Reasoning/Status 放在顶部；OpenRouter 用按钮组/下拉；我们的领域有 9 个，适合左侧轻量领域列表 + 折叠的筛选控件。
6. **真实趋势才画趋势，没有历史就不画假 sparkline**。Skills.sh 的 sparkline 有 8 周真实 install 数据；我们当前只有单次快照，所以只画真实的 score bar、平台覆盖条和名次，不编造历史曲线。
7. **细节按需展开**。列表保持干净，点击行或“详情”再展开完整来源、平台指标、门禁与许可；不要把所有字段都塞进每张卡片。
8. **视觉克制**：浅底、细边框、轻 hover、少量强调色、圆角小、间距稳定。Skills.sh 使用 Geist Sans/Mono 风格的字体对比，AA/OpenRouter 使用密集表格与弱分隔线，视觉层级靠字重和灰度而不是彩虹渐变。

## 3. InnoSkillHub 具体落地

> 本节设计已落地到 `docs/search/index.html`（2026-12-20 更新）：桌面默认排行榜表格，移动端默认卡片；点击行打开右侧详情抽屉。

### 主视图

- 默认就是**全平台总榜表格**：`# | Skill | 领域 | 平台覆盖 | 最佳名次 | 信号 | 详情`。
- `Skill` 列：粗体名称 + 一行来源/描述；`#` 与数字列用等宽、tabular-nums。
- `平台覆盖` 列：4 格平台覆盖条 + `3/4`；格子的颜色对应 ClawHub / SkillHub / ModelScope / Skills.sh；hover/点击详情可看每个平台的名次与下载/安装量。
- `信号` 列：数字 + 真实 `global_signal_score` 条形；没有历史曲线就不画假趋势。
- 已发布候选切到专门列：`# | Skill | 教育主类 | 许可 | 门禁 | 候选信号`，不把观察池和已通过四门禁的候选混在一起。

### 导航和筛选

- 顶部主标签：`全平台总榜 / 观察池 / 已发布候选`，每个标签直接显示数量。
- 左侧轻量领域列表：9 个领域 + 待分类，带观察数和细 bar；点击即筛选。
- 紧凑筛选：子类、平台共现、平台、许可；搜索框支持 `/` 快捷键；有“表格 / 卡片”视图切换（移动端默认卡片）。
- 移动端：表格列压缩，或切到卡片；不横向撑爆屏幕。

### 详情抽屉

- 点击任意排行榜行打开右侧抽屉（移动端为底部面板）：
  - 名称、状态、领域/子类、描述；
  - 各平台的原始名次、owner、下载/安装；
  - 信号分量条（coverage / rank / popularity / freshness / authority）；
  - 来源、仓库、许可提示、匹配依据；
  - 已发布候选额外显示四门禁、许可依据、本地 README/source/licenses 链接。
- 这样列表保持干净，信息又不丢失。

### 视觉

- 浅灰白底、白色表面、发丝线边框、单主色 teal + 少量平台/领域点色；不使用大面积渐变和彩虹卡片。
- Top 3 仅用克制的金/银/铜排名数字与淡底色，不做夸张 Podium。
- 所有数值和来源都直接来自 `catalog/observed.json`、`catalog/global-leaderboard.json`、`catalog/index.json`，不把“观察池”伪装成候选，不显示伪造的 `verified`/`recommended` 或质量分。

### 不采用的部分

- 不复制 Skills.sh 的 sparkline：我们没有 8 周历史安装数据；用真实分数条和平台覆盖条代替。
- 不采用“卡片瀑布流当主榜”：卡片保留为可切换视图，主入口仍是榜单表格。
- 不引入外部 CDN/字体/图标库：页面保持无外部依赖，字体使用系统 sans/mono 回退；SVG 图标由本地 CSS/内联字符/本地生成资源提供。

## 4. 后续可加（需数据支持）

- 跨周期快照后，再加“名次变化 / 7 日新增 / 新上榜”字段，届时才画真实趋势。
- 若需要“对比模式”，可参考 SWE-bench Compare / AA 多列比较，但必须先有足够稳定字段，不凭 UI 先造功能。
