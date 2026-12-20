# 许可、版权与下架策略

InnoSkillHub 是一个公开目录，不拥有第三方 Skill 的版权，也不改变任何上游许可证。本页口径与 `catalog/index.json`、`catalog/observed.json` 和 `catalog/ranking-config.json` 对应。

## 1. 顶层 LICENSE 的边界

顶层 [`LICENSE`](../LICENSE) 采用 MIT，**只覆盖 InnoSkillHub 自有的脚本、文档、目录元数据和站点生成代码**。

- 不覆盖 `skills/open-source/` 下的第三方源码；这些源码按各自 `licenses/` 中的原许可证和上游 LICENSE/NOTICE 使用。
- 不扩大 `skills/inno-spark-only/`、`skills/commercial-apply/` 中任何条目的权利；这些条目按各自授权记录使用。
- `catalog/observed.json`、`catalog/global-leaderboard.json` 只展示平台元数据摘要和来源链接，不复制第三方源码。

## 2. 三类内容的权利边界

| 类别 | 徽标 | 展示 | 源码 | 准入条件 |
|---|---|---|---|---|
| 第一类 `inno-spark-only` | **注册 InnoSpark 使用** | 只用场景、对象、格式、入口 | 不公开 | 我方或合作方明确授权，仅在 InnoSpark 内提供；当前 0 条 |
| 第二类 `commercial-apply` | **商用需申请** | 场景 + 源码/下载包 | 仅权利允许再分发时公开 | 我方/合作方拥有再分发权；当前 0 条 |
| 第三类 `open-source` | **按原许可证使用** | 场景 + 源码 + 来源/许可 | 许可证允许再分发时公开 | 四门禁通过、来源/commit/许可可追溯；当前 29 条教育候选 |

**不能做的事：**

- 不能把第三方 MIT / Apache / BSD 代码单方面改成“商用需申请”；
- 不能把第三方开源 Skill 改标签塞进第一类或第二类；
- 不能用“高权威 / 高 star”豁免许可、安全和静态门禁；
- 不能把 GPL / AGPL / CC BY-SA / NOASSERTION / 许可不清的包直接复制到公开源码目录。

## 3. 第三类：逐 Skill 许可证据

每个条目都保存 `provenance.json` 和 `licenses/`。`license_status` 区分以下状态：

### `verified_file`

在 Skill 包或上游仓库中找到独立的 `LICENSE` / `LICENCE` / `COPYING` 文件，并复制到 `licenses/package/` 或 `licenses/upstream/`；原 `NOTICE` 若存在也一并保留。当前 28 条为 `verified_file`。

### `frontmatter_declared`（frontmatter-only）

仅在 `SKILL.md` YAML frontmatter 中声明 SPDX 许可（例如 `license: MIT`），上游包和仓库没有独立 `LICENSE` 文件。

- 当前案例：`skills/open-source/education/communication_admin/course-scheduling-plan/`（MIT，`frontmatter_declared`）。
- 该条目仍明确标注 `frontmatter_only`，不声称“已复制独立 LICENSE 文件”。
- 不补造、不冒用上游 LICENSE 文本；`licenses/README.md` 记录声明依据、来源 URL、版本/commit 和“未发现独立 LICENSE 文件”。
- 只有许可门禁允许且声明为宽松许可时才保留源码；如果后续政策要求必须有独立 LICENSE 文本，可把这类移到待核验清单。
- 该状态与 `verified_file` 分开统计；全平台总榜不因为许可状态改变排名权重，但候选门禁报表会单独列出。

### 不公布源码的状态

`pending`、`declared_only`、`notice_only` 或非宽松许可：不进入公开源码目录，只在 `docs/compatibility.md` 或观察池中保留元数据/来源链接。

## 4. 观察池与候选的区别

- `catalog/observed.json` 的 475 个观察身份（4 平台 Top-100 + 教育定向）**未跑源码门禁**，`has_source=false`、`gate_status=not_evaluated`，只展示名称/描述摘要/榜单指标/来源链接。
- `license_hints` 只是平台提示，不等于许可确认；不得据此复制源码。
- 只有 `catalog/index.json` 中的 `high_quality_candidate` 才经过四门禁并有公开源码。

## 5. ModelScope 与平台镜像

- **ModelScope**：没有官方下载量榜；本目录按公开目录扫描（`89,612/89,626`，99.98%）本地按下载量排序，明确标注“非官方榜”，14 条无分类项未覆盖。
- **Skills.sh**：使用公开 `/api/skills/all-time/` 接口获取本期 Top-100；早期需要认证的 `/api/v1/skills` 401 不作为本轮数据来源。
- 平台镜像只作入口；第三类源码必须能回源到原仓库/平台、固定 commit 或版本、作者和许可。跨平台身份不按同名合并（详见 `docs/ranking.md`）。

## 6. 下架与更正

如你是版权方并认为某个条目的来源、许可或署名不准确：请在本仓库提交 Issue。我们会核对：

1. 上游来源、固定 commit/版本和原许可；
2. 是否误把声明、镜像或许可不清的内容放进公开源码目录；
3. 是否需要更正署名、补充证据、移除源码或下架整个条目。

核验后会尽快处理并保留更正记录；不会因为“已经抓取”而拒绝下架请求。
