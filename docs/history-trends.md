# 历史趋势与领域分榜

本页解释 `catalog/history.json`、条目中的 `history` / `rank_change` / `domain_rank` 字段，以及搜索页的趋势列和领域分榜。所有趋势都来自真实快照。

## 快照策略

- 每个 UTC 日只取最新完整 4 平台快照；平台行数必须与当前快照一致；当前日固定使用当前 run；不会把同日多次刷新混成多个趋势点。
- 只选择与当前快照平台行数相同的历史快照（当前为 4 平台 × Top-500）。
- 没有历史点时保持缺席，不插值、不生成假 sparkline。

## 本次快照

| 日期 | 快照 run | as_of | 平台行 | 身份数 | 当前 |
|---|---|---|---:|---:|---|
| 2026-12-21 | `edu-20261221-v02-top500-gate-3` | `2026-12-21T17:39:03.328913+00:00` | 2000 | 1901 | 否 |
| 2026-12-22 | `edu-20261222-v02-daily` | `2026-12-22T02:30:54.630043+00:00` | 2000 | 1902 | 否 |
| 2026-12-23 | `edu-20261223-v02-daily-gate` | `2026-12-23T02:33:30.991174+00:00` | 2000 | 1902 | 否 |
| 2026-12-24 | `edu-20261224-v02-daily-gate` | `2026-12-24T02:31:08.279560+00:00` | 2000 | 1904 | 否 |
| 2026-12-25 | `edu-20261225-v02-daily` | `2026-12-25T02:33:54.739857+00:00` | 2000 | 1905 | 是 |

## 当前变化

- 当前身份：**1905** · 上一快照身份：**1904**
- 新上榜：**4** · 下榜：**3**
- 上升：**737** · 下降：**834** · 持平：**330**
- 覆盖增加：**0** · 覆盖减少：**1** · 覆盖持平：**1900**

## 字段口径

- `history`：每个当前身份在每日快照中的紧凑序列：`day`、`present`、`rank`（全平台名次）、`domain_rank`（领域分榜名次）、`score`（信号分）、`coverage`（出现平台数）。
- `previous_rank` / `rank_change`：上一快照全榜名次与 `上一快照名次 - 当前名次`；正数=上升，负数=下降。
- `is_new`：上一快照不在榜（相对上一快照新上榜）。
- `previous_coverage` / `coverage_change`：跨平台出现数变化。
- `domain_rank` / `domain_previous_rank` / `domain_rank_change` / `domain_is_new` / `domain_trend`：领域分榜的同类字段；仅在实际领域中计算，`unsorted` 不强行分榜。
- `appeared_in_snapshots`、`first_seen_day`：当前身份在本次窗口内出现过的快照数与最早日期。
- `platform_rank_changes`：各平台上次/本次榜单名次与变化（详情抽屉显示）。

## 领域分榜

搜索页的“领域分榜”和 `domains/<domain>.md` 使用 `domain_rank`：

- 领域内使用与全平台总榜**相同的抓取信号口径**，只是在当前领域内排序；不另外编造领域权重。
- 教育领域保留 10 个主类，教育科研在 `research_teaching`；通用科研在独立 `research` 分榜的 9 个子类中。
- 领域分榜包含观察池中的 Top-500 与教育定向条目；只有进入全平台 Top-500 的条目才有历史趋势，定向-only 条目显示 `—`。

## 相关文件

- 全平台总榜：`catalog/global-leaderboard.json`，`global_rank` 与 `global_signal_score`。
- 领域分榜：`catalog/domain-leaderboards.json` 与 `domains/<domain>.md`，`domain_rank`。
- 已发布教育候选：`catalog/index.json` / `catalog/leaderboard.json`，状态只到 `high_quality_candidate`。

> 历史趋势来自本项目真实 4 平台 Top-500 每日快照（每个 UTC 日取最新完整快照，仅与同规模快照对比）；平台榜单变化与采集/回源修正都会反映到趋势里，不按同名合并，也不代表质量分。
