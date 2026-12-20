# 使用与维护说明

InnoSkillHub 是 InnoSpark 的教育 Skill 公开目录。它只做抓取、整理、分类、来源和许可能力展示，不做最终质量评分、Bench、LLM rubric 或候选代码执行。

## 目录结构

```text
catalog/index.json          # 所有条目的机器可读索引（source of truth）
catalog/leaderboard.json    # 抓取信号榜（不是质量分）
catalog/ranking-config.json # 信号权重配置
catalog/compatibility.json  # 兼容/待核验来源，不发布源码
skills/inno-spark-only/     # 第一类：只展示场景，注册 InnoSpark 使用
skills/commercial-apply/    # 第二类：场景 + 源码，商用需申请
skills/open-source/         # 第三类：场景 + 源码 + 来源/许可
categories/                 # 10 个教育主类的自动网页
docs/search/index.html      # GitHub Pages 静态搜索/筛选页
scripts/build_display.py    # 从 catalog/index.json 重建展示文件
scripts/validate_catalog.py # 发布前校验
```

## 10 个主类

`courseware`、`lesson_design`、`assessment`、`grading`、`tutoring`、`document`、`data_visual`、`communication_admin`、`research_teaching`、`tools_integration`。不设 `general` 主类；通用能力只打 `also_general` 标签。

每个条目同时记录 `audience`（teacher/student/both）、`subject`、`grade`、`output_format`、`editability`；不明确的字段写 `unknown`，不猜。

## 三类收录规则

1. **第一类：InnoSpark 专属（`skills/inno-spark-only/`）**：只展示使用场景、适用对象、输出格式和入口，**不放源码**，标注“注册 InnoSpark 使用”。只接收我们自有或合作方明确授权的内容；不能把随机爬来的开源包放到这里。
2. **第二类：授权商用（`skills/commercial-apply/`）**：展示场景 + 源码，标注“商用需申请”。只接收我方或合作方拥有再分发权的内容；原项目是 MIT/Apache 等开源许可时，不能单方面改成商用限制。
3. **第三类：开源溯源（`skills/open-source/`）**：爬取来的 Skill 主要放这里。展示场景 + 源码 + 来源仓库/路径/commit/作者/LICENSE/NOTICE。只有许可证允许再分发时才放源码；许可不清、限制再分发或未过门禁的只放元数据/链接。

## 自动化

- 私有爬虫 `InnoAgent-SkillHarvest` 跑完 4 平台 + GitHub 发现、回源、静态门禁、去重和分类后，导出 `catalog/index.json`、`catalog/compatibility.json` 和合规的 `skills/open-source/` 目录。
- 导出结果提交到本仓库后，GitHub Actions 运行 `scripts/build_display.py`，自动重建 README、分类页、榜单和搜索数据；`scripts/validate_catalog.py` 在每次 push 时校验。
- 仓库不需要保存爬虫 token、扫描器或大依赖；爬虫凭据只在服务器环境中。
- `docs/search/index.html` 用 GitHub Pages 部署；在仓库 Settings → Pages → Source 选择 GitHub Actions 一次即可。
- 文件没有变化时 Action 不提交；目录更新时会自动生成新的 commit。

## 如何新增条目

### 第一类

在 `catalog/index.json` 增加条目，`class` 设为 `inno-spark-only`，`has_source` 设为 `false`；不要创建 `source/` 目录。页面必须显示“注册 InnoSpark 使用”。

### 第二类

在 `catalog/index.json` 增加条目，`class` 设为 `commercial-apply`；只有确认拥有再分发权时才放入 `source/`，并保留原 `licenses/` 和 `provenance.json`。页面显示“商用需申请”。

### 第三类

从固定 commit 导出原 Skill 到 `skills/open-source/<category>/<slug>/source/`，同时保存：
- `provenance.json`：原仓库、路径、commit、作者、来源 URL、许可证、门禁状态；
- `licenses/`：从包内或原仓库复制的 LICENSE/NOTICE；
- `catalog/index.json` 条目：`has_source: true`，`license` 和 `license_status` 必须明确。

不确定许可证、GPL/AGPL/CC BY-SA、NOASSERTION、缺少 frontmatter/安全扫描的条目，放到 `catalog/compatibility.json` 或暂存区，不公开源码。

## 榜单说明

`signal_score` 是抓取信号排序（教育匹配、来源权威、更新、门禁、仓库信号、平台热度），**不是质量分**。权重在 `catalog/ranking-config.json`；修改后执行 `python3 scripts/build_display.py` 重建。不同平台下载/安装量、仓库 star 和模型质量不混为一谈。

## 数据口径

- **ModelScope**：没有官方下载量榜；本目录的 ModelScope 指标来自公开目录分区扫描（当前覆盖 `89,612/89,626`，约 99.98%），由本地按 `DownloadCount` 计算，并在数据中标注非官方榜；14 条无分类项尚未覆盖。
- **Skills.sh**：使用公开 `/api/skills/all-time/{page}` 接口，不使用需要认证的 `/api/v1/skills`，不绕过 401。
- **ClawHub / SkillHub**：各自公开下载榜；榜单来源保留在 `platform_metrics`。
- 高星/官方/权威不能免检；许可、安全、规范和静态门禁都保留。
