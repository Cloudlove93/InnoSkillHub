# 第三类：开源溯源

- **展示**：使用场景 + 源码 + 原仓库/路径/commit/作者/许可证
- **标注**：**按原许可证使用**
- **当前数量**：128 条 `high_quality_candidate`（全部为教育候选；其中 12 条为 `frontmatter_declared`）

目录规范：`skills/open-source/<domain>/<subcategory>/<slug>/`，例如教育课件位于 `skills/open-source/education/courseware/<slug>/`。每个条目包含：

- `README.md`：使用场景、来源、许可证与门禁；
- `provenance.json`：原仓库/来源、路径、固定版本、作者、许可证证据；
- `source/`：仅在许可证允许再分发时公开的源码；
- `licenses/`：原 LICENSE/NOTICE，或明确说明仅有 frontmatter 声明的 `README.md`（不伪造 LICENSE）。

只有通过 spec / license / security / static 四门禁、`archived=false` 且许可允许再分发的条目才放在本目录。观察池与待核验条目分别在 `catalog/observed.json` 和 `docs/compatibility.md`。
模板：[`docs/templates/open-source.md`](../../docs/templates/open-source.md) · 规则：[`docs/license-policy.md`](../../docs/license-policy.md)
