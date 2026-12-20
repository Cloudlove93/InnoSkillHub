#!/usr/bin/env python3
"""Build InnoSkillHub README, leaderboard, category pages and Pages data.

The catalog JSON is the source of truth.  This script uses only the Python
standard library so the same file can run in GitHub Actions without extra
dependencies.
"""
from __future__ import annotations

import html
import json
import math
import os
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CATALOG = ROOT / "catalog"
CATEGORY_DIR = ROOT / "categories"
SKILLS = ROOT / "skills"

CATEGORY_LABELS = {
    "courseware": "课件 / PPT",
    "lesson_design": "教案与教学设计",
    "assessment": "出题 / 作业 / 测评",
    "grading": "批改与反馈",
    "tutoring": "辅导与答疑",
    "document": "文档处理",
    "data_visual": "数据 / 表格 / 图表",
    "communication_admin": "家校沟通与教务",
    "research_teaching": "教研与科研",
    "tools_integration": "教学工具与平台集成",
}
CLASS_META = {
    "inno-spark-only": {
        "label": "第一类：InnoSpark 专属",
        "badge": "注册 InnoSpark 使用",
        "source": "不公开源码",
        "description": "只展示使用场景、适用对象和使用入口。只接收我们自有或合作方明确授权、只在 InnoSpark 内提供的内容。",
    },
    "commercial-apply": {
        "label": "第二类：授权商用",
        "badge": "商用需申请",
        "source": "场景 + 源码（仅权利允许再分发的内容）",
        "description": "展示场景和源码；只接收我方或合作方拥有再分发权的内容。原项目的 LICENSE/NOTICE 仍保留，不能把第三方 MIT/Apache 代码单方面改成商用限制。",
    },
    "open-source": {
        "label": "第三类：开源溯源",
        "badge": "按原许可证使用",
        "source": "场景 + 源码 + 来源/许可证",
        "description": "主要放爬取到的开源 Skill。只在许可证允许再分发时公开源码，并保留原仓库、路径、commit、作者、LICENSE/NOTICE。",
    },
}
AUTHORITY_SCORES = {
    "official_org": 1.0,
    "benchmark_author": 0.95,
    "verified_publisher": 0.85,
    "registry_verified_publisher": 0.85,
    "curated_registry": 0.8,
    "known_maintainer": 0.75,
    "github_author": 0.65,
    "registry_author": 0.55,
    "community": 0.5,
}
CORE_EDUCATION = {"courseware", "lesson_design", "assessment", "grading", "tutoring"}
DEFAULT_WEIGHTS = {
    "education_fit": 0.45,
    "source_authority": 0.15,
    "freshness": 0.15,
    "gate_strength": 0.10,
    "repo_signal": 0.05,
    "skill_popularity": 0.10,
}


def load_json(path: Path, default=None):
    if not path.is_file():
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def write_json(path: Path, value) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def clean(value, limit: int = 1200) -> str:
    text = re.sub(r"\s+", " ", str(value or "")).strip()
    text = "".join(ch for ch in text if ch == "\n" or ch == "\t" or ord(ch) >= 32)
    return text[:limit] + ("…" if len(text) > limit else "")


def md(value, limit: int = 1200) -> str:
    text = clean(value, limit)
    return (text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            .replace("|", "\\|").replace("`", "'"))


def clip(value) -> float:
    try:
        number = float(value)
    except (TypeError, ValueError):
        return 0.0
    return round(max(0.0, min(1.0, number)), 4)


def signal_ranking(item: dict, config: dict) -> dict:
    weights = {k: float(v) for k, v in (config.get("weights") or DEFAULT_WEIGHTS).items()}
    components = {}

    category = str(item.get("primary_category") or "")
    score = 1.0 if category in CORE_EDUCATION else 0.85
    audience = set(item.get("audience") or [])
    if "teacher" in audience or "both" in audience:
        score += 0.05
    elif audience == {"student"}:
        score -= 0.05
    tags = set(item.get("tags") or [])
    score += -0.25 if "also_general" in tags else 0.05
    if category == "courseware":
        formats = set(item.get("output_format") or [])
        editability = str(item.get("editability") or "")
        if editability == "editable":
            score += 0.10
        elif editability == "image_only":
            score -= 0.15
        elif "html" in formats and "pptx" not in formats:
            score -= 0.10
        if "pptx" in formats and editability != "image_only":
            score += 0.05
    components["education_fit"] = clip(score)

    authority = str(item.get("authority") or "").casefold()
    if authority in AUTHORITY_SCORES:
        components["source_authority"] = clip(AUTHORITY_SCORES[authority])
    else:
        tier = str(item.get("source_tier") or "")
        components["source_authority"] = clip(0.95 if tier.startswith("T1") else 0.8 if tier.startswith("T2") else 0.65 if tier.startswith("T3") else 0.55)

    age, limit = item.get("freshness_days"), item.get("freshness_limit_days")
    if isinstance(age, (int, float)) and isinstance(limit, (int, float)) and limit > 0:
        components["freshness"] = clip(1.0 - age / limit)

    gates = item.get("gates") or {}
    values = [gates.get(k) for k in ("spec_valid", "license_clear", "security_pass", "static_quality_pass")]
    if any(v == "fail" for v in values):
        components["gate_strength"] = 0.0
    elif all(v == "pass" for v in values):
        components["gate_strength"] = 0.9 if item.get("security_completeness") == "partial_skillspector" else 1.0
    else:
        components["gate_strength"] = 0.5

    stars = item.get("repo_stars")
    if isinstance(stars, (int, float)) and stars >= 0:
        components["repo_signal"] = clip(math.log10(1 + stars) / 5.0)

    popularity = []
    for metric in item.get("platform_metrics") or []:
        value = metric.get("installs") if isinstance(metric.get("installs"), (int, float)) and metric["installs"] > 0 else metric.get("downloads")
        if isinstance(value, (int, float)) and value > 0:
            popularity.append(clip(math.log10(1 + value) / 7.0))
    if popularity:
        components["skill_popularity"] = clip(sum(popularity) / len(popularity))

    used = {k: weights.get(k, 0.0) for k in components if weights.get(k, 0.0) > 0}
    total_weight = sum(used.values())
    signal_score = sum(components[k] * used[k] for k in used) / total_weight if total_weight else 0.0
    return {"signal_score": round(signal_score, 4), "signal_components": components, "weights_used": used}


def load_catalog() -> dict:
    data = load_json(CATALOG / "index.json", {})
    if not isinstance(data, dict):
        data = {}
    return data


def sorted_items(items: list[dict]) -> list[dict]:
    return sorted(items, key=lambda x: (-(x.get("ranking") or {}).get("signal_score", 0.0),
                                         x.get("freshness_days") if isinstance(x.get("freshness_days"), (int, float)) else 9999,
                                         str(x.get("display_name") or "")))


def category_counts(items: list[dict]) -> dict:
    counts = Counter(str(i.get("primary_category") or "unknown") for i in items)
    return {key: counts.get(key, 0) for key in CATEGORY_LABELS}


def class_counts(items: list[dict]) -> dict:
    counts = Counter(str(i.get("class") or "unknown") for i in items)
    return {key: counts.get(key, 0) for key in CLASS_META}


def source_short(item: dict) -> str:
    if item.get("repo"):
        return f"{item['repo']}{'/' + item['repo_path'] if item.get('repo_path') and item['repo_path'] != '.' else ''}"
    return str(item.get("source_platform") or item.get("source_url") or "unknown")


def skill_link(item: dict) -> str:
    return f"{item['path']}/README.md"


def category_link(category: str) -> str:
    return f"categories/{category}.md"


def render_readme(catalog: dict, metrics: dict, compatibility: dict, config: dict) -> str:
    items = sorted_items(catalog.get("items") or [])
    counts = category_counts(items)
    classes = class_counts(items)
    generated = catalog.get("generated_at") or ""
    run_id = catalog.get("run_id") or metrics.get("run_id") or ""
    pages = catalog.get("pages_url") or "https://cloudlove93.github.io/InnoSkillHub/"
    lines = [
        "# InnoSpark 教育 Skill 库 · InnoSkillHub",
        "",
        "面向教师的 10 类教育 Skill 公开目录，按权益和许可分成三类，保留来源、许可证和抓取信号。",
        "",
        f"- **最近更新**：`{generated}`",
        f"- **数据批次**：`{run_id}`",
        f"- **已收录**：**{len(items)}** 条；第三类开源溯源 {classes.get('open-source', 0)} 条，第一类/第二类目前 {classes.get('inno-spark-only', 0)}/{classes.get('commercial-apply', 0)} 条（等待授权内容）。",
        f"- **在线查询**：<{pages.rstrip('/')}/search/>（首次需在仓库 Settings → Pages 选择 GitHub Actions；未开启时可直接看 `docs/search/index.html` 或 `catalog/index.json`）。",
        "- **边界**：本仓库是抓取/整理/展示目录，**不是质量评分或 Bench**；`signal_score` 只是抓取信号排序，不是质量分。",
        "",
        "## 三类内容与版权规则",
        "",
        "| 类别 | 当前数量 | 展示 | 源码 | 标注 | 说明 |",
        "|---|---:|---|---|---|---|",
    ]
    for key, meta in CLASS_META.items():
        lines.append(f"| {meta['label']} | {classes.get(key, 0)} | 使用场景 | {meta['source']} | **{meta['badge']}** | {meta['description']} |")
    lines.extend([
        "",
        "> 爬取来的开源 Skill 主要放第三类。只有许可证允许再分发、来源和 LICENSE/NOTICE 完整的包才公开源码；许可不清、限制再分发、缺规范/缺安全扫描的条目只放元数据或单独列为待核验，不偷放源码，也不把第三方 MIT/Apache 代码改成“商用需申请”。",
        "",
        "## 抓取信号榜 Top 10（不是质量分）",
        "",
        "| # | Skill | 主类 | 来源层级 | 信号分 | 来源 |",
        "|---:|---|---|---|---:|---|",
    ])
    for rank, item in enumerate(items[:10], 1):
        name = md(item.get("display_name") or item.get("slug") or "skill")
        lines.append(f"| {rank} | [{name}]({skill_link(item)}) | {CATEGORY_LABELS.get(item.get('primary_category'), item.get('primary_category'))} | {md(item.get('source_tier') or '')} | {(item.get('ranking') or {}).get('signal_score', 0):.3f} | {md(source_short(item))} |")
    lines.extend([
        "",
        "完整榜单：[`catalog/leaderboard.json`](catalog/leaderboard.json)；权重和计算方式：[`docs/ranking.md`](docs/ranking.md)。",
        "",
        "## 10 个教育主类",
        "",
        "| 主类 | 数量 | 信号分 Top 3 |",
        "|---|---:|---|",
    ])
    for category, label in CATEGORY_LABELS.items():
        top = [i for i in items if i.get("primary_category") == category][:3]
        top_text = "、".join(f"[{md(i.get('display_name') or i.get('slug'))}]({skill_link(i)})" for i in top) or "—"
        lines.append(f"| [{label}]({category_link(category)}) | {counts.get(category, 0)} | {top_text} |")
    lines.extend([
        "",
        "分类页面：[`categories/`](categories/README.md)。",
        "",
        "## 兼容/待核验",
        "",
        f"- 当前有 **{len(compatibility.get('items') or [])}** 条需要补 frontmatter、补许可或通过门禁的来源；只展示场景/来源链接，不发布源码。",
        "- 详情：[`docs/compatibility.md`](docs/compatibility.md)。",
        "- 我们**不要求上游改规范**；能兼容展示的在目录里标注 `兼容/待补`，但不伪装成“标准通过”或候选。",
        "",
        "## 自动化与数据",
        "",
        "- 数据源：`catalog/index.json`；生成的榜单：`catalog/leaderboard.json`；搜索页数据：`docs/data/index.json`。",
        "- 服务器侧爬虫跑完后更新目录和合规源码；仓库内 `scripts/build_display.py` 重建 README、分类页、榜单和搜索数据。",
        "- 定时任务：`.github/workflows/rebuild.yml`（每天重建并提交变化）；`pages.yml` 部署搜索页；`validate.yml` 校验目录。",
        "- 说明：[`docs/usage.md`](docs/usage.md)、[`docs/license-policy.md`](docs/license-policy.md)、[`docs/ranking.md`](docs/ranking.md)。",
        "",
        "## 抓取口径提醒",
        "",
        "- **ModelScope** 没有官方下载量榜；本目录里的 ModelScope 信号来自公开目录扫描（当前覆盖 `89,612/89,626`，99.98%），由本地按下载量计算，明确标注“非官方榜”，14 条无分类项暂未覆盖。",
        "- `repo_stars` 是**仓库级**信号，不是单个 Skill 的下载/安装量；平台下载/安装量单独记录。",
        "- 第三方源码按各自 `skills/<class>/<category>/<slug>/licenses/` 下的原许可证使用；本仓库不更改原许可。如版权方要求下架，请提 Issue，我们核验后处理。",
        "",
    ])
    return "\n".join(lines)


def render_category(category: str, items: list[dict]) -> str:
    label = CATEGORY_LABELS.get(category, category)
    rows = sorted_items([i for i in items if i.get("primary_category") == category])
    lines = [f"# {label}", "", "> 返回总览：[README](../README.md) · 全部类别：[categories/README.md](README.md)", "", f"共 {len(rows)} 条；按抓取信号分排序，不是质量分。", "", "| Skill | 类别/层级 | 格式 / 可编辑性 | 许可 | 信号分 | 来源 |", "|---|---|---|---|---:|---|"]
    for item in rows:
        name = md(item.get("display_name") or item.get("slug"))
        fmt = ", ".join(item.get("output_format") or ["other"])
        edit = item.get("editability") or "unknown"
        lines.append(f"| [{name}](../{skill_link(item)}) | {md(item.get('source_tier') or '')} | {md(fmt)} / {md(edit)} | {md(', '.join(item.get('license') or []))} | {(item.get('ranking') or {}).get('signal_score', 0):.3f} | {md(source_short(item))} |")
    if not rows:
        lines.append("| — | — | — | — | — | 当前无条目 |")
    return "\n".join(lines) + "\n"


def render_skill(item: dict) -> str:
    name = md(item.get("display_name") or item.get("slug"))
    meta = CLASS_META.get(item.get("class"), {})
    ranking = item.get("ranking") or {}
    lines = [
        f"# {name}",
        "",
        f"**类别**：{CATEGORY_LABELS.get(item.get('primary_category'), item.get('primary_category'))}  ",
        f"**收录类别**：{meta.get('label', item.get('class'))} · **{meta.get('badge', '')}**  ",
        f"**受众**：{md('/'.join(item.get('audience') or ['unknown']))}  ",
        f"**输出格式**：{md(', '.join(item.get('output_format') or ['other']))} · **可编辑性**：{md(item.get('editability') or 'unknown')}  ",
        f"**许可**：{md(', '.join(item.get('license') or ['待确认']))} · **规范**：{md(item.get('spec_status') or 'unknown')}  ",
        f"**抓取信号分**：`{ranking.get('signal_score', 0):.3f}`（不是质量分）",
        "",
        "## 使用场景",
        "",
        md(item.get("scene") or ""),
        "",
        md(item.get("description") or "", 2000),
        "",
        "## 来源与许可",
        "",
    ]
    if item.get("repo"):
        lines.append(f"- 原仓库：`{md(item['repo'])}`")
        if item.get("repo_path"):
            lines.append(f"- 仓库内路径：`{md(item['repo_path'])}`")
        if item.get("commit"):
            lines.append(f"- 固定 commit：`{md(item['commit'])}`")
    lines.append(f"- 来源链接：<{html.escape(str(item.get('source_url') or ''))}>")
    if item.get("author"):
        lines.append(f"- 作者/组织：{md(item['author'])}")
    lines.append(f"- 许可：{md(', '.join(item.get('license') or ['待确认']))}")
    if item.get("license_files"):
        lines.append("- 许可证文件：" + "、".join(f"`{md(x)}`" for x in item['license_files']))
    if item.get("class") == "open-source" and item.get("has_source"):
        lines.append("- 源码目录：[`source/`](source/)")
    elif item.get("class") == "inno-spark-only":
        lines.append("- 源码：**不公开**；注册 InnoSpark 使用。")
    elif item.get("class") == "commercial-apply":
        lines.append("- 源码：仅按授权范围公开；商用需申请。")
    else:
        lines.append("- 源码：当前未发布，详见 `docs/compatibility.md` 或上游链接。")
    lines.extend([
        "",
        "## 抓取信号与门禁",
        "",
        "| 项目 | 值 |",
        "|---|---|",
        f"| 来源层级 | {md(item.get('source_tier') or '')} |",
        f"| authority | {md(item.get('authority') or '')} |",
        f"| repo stars（仓库级） | {item.get('repo_stars') if item.get('repo_stars') is not None else '未知'} |",
        f"| 更新天数 / 窗口 | {item.get('freshness_days')} / {item.get('freshness_limit_days')} |",
        f"| 平台下载/安装 | {md(json.dumps(item.get('platform_metrics') or [], ensure_ascii=False))} |",
        f"| spec / license / security / static | {md(json.dumps(item.get('gates') or {}, ensure_ascii=False))} |",
        "",
        "| 信号分量 | 归一化值 | 权重 |",
        "|---|---:|---:|",
    ])
    for key, value in (ranking.get("signal_components") or {}).items():
        lines.append(f"| {md(key)} | {value:.3f} | {(ranking.get('weights_used') or {}).get(key, 0):.2f} |")
    lines.extend([
        "",
        "> 信号分只用于目录排序（来源权威、教育匹配、更新、门禁、仓库信号、平台热度可见）。本阶段未做 LLM rubric、Bench 或最终质量评分；它不是“质量认证”。",
        "",
        "## 其它文件",
        "",
    ])
    if item.get("has_source"):
        lines.append("- [`provenance.json`](provenance.json) · [`source/`](source/) · [`licenses/`](licenses/)")
    else:
        lines.append("- [`provenance.json`](provenance.json)")
    lines.extend(["", f"> 目录生成时间：`{item.get('collected_at') or ''}`。第三方内容版权归原作者，按原许可证使用。"])
    return "\n".join(lines) + "\n"


def render_ranking(config: dict, items: list[dict]) -> str:
    weights = config.get("weights") or DEFAULT_WEIGHTS
    pct = lambda key: f"{float(weights.get(key, 0)):.0%}"
    meanings = {
        "education_fit": "教育/教师匹配：主类、教师受众、是否 also_general、课件输出格式与可编辑性",
        "source_authority": "来源权威：official_org / benchmark_author / known_maintainer / community",
        "freshness": "更新新鲜度：1 - 更新天数 / 当前层级更新窗口；窄领域教师/PPT 专项可放宽到 365 天",
        "gate_strength": "门禁完整度：spec、license、security、static 全通过；部分 SkillSpector caveat 略降权",
        "repo_signal": "仓库级信号：log10(1+repo_stars)/5，只代表仓库，不代表单 Skill 热度",
        "skill_popularity": "平台 Skill 热度：ClawHub/SkillHub/ModelScope/Skills.sh 的下载或安装量按 log 归一化；没有平台指标时不参与该分量",
    }
    lines = [
        "# 抓取信号榜与权重口径",
        "",
        "**这是抓取/发现排序，不是质量分。** 本阶段没有运行 LLM rubric、Bench、judge 或最终质量评分。权重配置在 [`catalog/ranking-config.json`](../catalog/ranking-config.json)，修改后运行 `python3 scripts/build_display.py` 即可重建。",
        "",
        "## 当前权重",
        "",
        "| 分量 | 权重 | 含义 |",
        "|---|---:|---|",
    ]
    for key, weight in weights.items():
        lines.append(f"| {md(key)} | {float(weight):.2f} | {meanings.get(key, '')} |")
    lines.extend([
        "",
        "计算规则：缺失的分量不参与，按剩余权重重新归一化；最后四舍五入到 4 位。这样不会因为某个平台没有下载量就把 Skill 直接判低。",
        "",
        "## 为什么这样设计",
        "",
        f"- **教育/教师匹配 {pct('education_fit')}**：这是教育库，优先教师真正要用的课件、教案、测评和辅导；通用编程/高星通用 PPT 不应压过教师专项。课件里原生可编辑 PPTX 优先于 HTML 或图片式输出。",
        f"- **来源权威 {pct('source_authority')}**：官方/基准作者、已知维护者、社区分开；高权威也不能跳过许可、安全和规范门禁。",
        f"- **新鲜度 {pct('freshness')}**：默认 120 天，稳定/精选 180 天，T1 可到 365 天；教师/PPT 窄领域 T3/T4 专项按 365 天窗口保留，只影响抓取信号，不代替许可/安全检查。",
        f"- **门禁完整度 {pct('gate_strength')}**：spec、license、security、static 全过才进入公开候选；SkillSpector partial caveat 的候选稍微降权。",
        f"- **仓库信号 {pct('repo_signal')}**：只使用仓库 star 的对数，不把它当单 Skill 的下载量。",
        f"- **平台热度 {pct('skill_popularity')}**：只使用 ClawHub/SkillHub/ModelScope/Skills.sh 的平台下载/安装量，缺失时跳过该分量。",
        "",
        "## 口径与限制",
        "",
        "- **ModelScope**：没有官方下载量榜；本目录使用公开目录扫描（当前 `89,612/89,626`，99.98%）后本地按下载量计算，不是官方热门榜，14 条无分类项未覆盖。",
        "- **同一 Skill 跨平台**：保留各自的平台指标；不把镜像热度、monorepo 整仓 star 和单 Skill 下载量混成一个数字。",
        "- **三类内容**：第一类只展示场景，第二类仅展示有权再分发的源码，第三类展示开源来源和原许可；`signal_score` 不改变版权/许可归属。",
        "- **质量评估**：以后如果要做 Bench/人工质量评估，会新增独立字段和单独报告，不复用本榜的 `signal_score` 冒充质量分。",
        "",
        "当前 Top 10：",
        "",
    ])
    for i, item in enumerate(sorted_items(items)[:10], 1):
        lines.append(f"{i}. [{md(item.get('display_name') or item.get('slug'))}](../{item['path']}/README.md) — `{(item.get('ranking') or {}).get('signal_score', 0):.3f}`")
    return "\n".join(lines) + "\n"


def render_compatibility(compat: dict) -> str:
    items = compat.get("items") or []
    lines = [
        "# 兼容 / 待核验（暂不发布源码）",
        "",
        "这里列出**主题相关但暂时没有进入公开源码目录**的来源。我们不要求上游改规范，也不绕过许可、规范和岗位门禁；只展示元数据和上游链接，等补全后再入正式目录。",
        "",
        "| 名称/仓库 | 状态 | 原因 | 上游 |",
        "|---|---|---|---|",
    ]
    for item in items:
        name = md(item.get("display_name") or item.get("repo") or "—")
        repo = md(item.get("repo") or "—")
        reason = md(item.get("reason") or item.get("spec_issue") or "")
        url = html.escape(str(item.get("source_url") or (f"https://github.com/{item.get('repo')}" if item.get("repo") else "")))
        lines.append(f"| {name} (`{repo}`) | {md(item.get('status') or 'pending')} | {reason} | {('<'+url+'>') if url else '—'} |")
    if not items:
        lines.append("| — | — | 当前无 | — |")
    notes = compat.get("notes") or []
    if notes:
        lines.extend(["", "## 口径说明", ""] + [f"- {md(n, 500)}" for n in notes])
    lines.extend([
        "",
        "当前说明：",
        "",
        "- `jiangding9/courseware-skill`：缺少 YAML frontmatter，保留为 `needs_spec`；不发布源码。",
        "- `op7418/NanoBanana-PPT-Skills`：缺少 YAML frontmatter，且属于图片/视频 PPT 路线；保留为 `needs_spec`，不冒充可编辑 PPTX。",
        "- `gooqijun/primary-math-lesson-plans-skill`：中文名 `小学数学备课` 不符合 skill-validator 小写 kebab-case，且 PPTX/DOCX 附件许可范围不清楚；没有为了保留它绕过硬门禁。",
        "- `GarethManning/education-agent-skills`：CC BY-SA 4.0，仅参考，不发布源码。",
        "",
        "> 待核验不是质量结论，也不是“不能用”；只是本仓库在公开源码/版权边界上采取的保守做法。",
    ])
    return "\n".join(lines) + "\n"


def render_notice(items: list[dict]) -> str:
    lines = [
        "# NOTICE / 第三方来源",
        "",
        "本仓库的 `skills/open-source/` 下包含第三方 Skill 源码，均按各自许可证保留来源和许可证文件。**顶层文档/脚本不对第三方代码重新授权**；请以各 Skill 目录下 `licenses/` 和上游仓库的 LICENSE/NOTICE 为准。",
        "",
        "| Skill | 来源 | 固定 commit | 许可证 | 公开位置 |",
        "|---|---|---|---|---|",
    ]
    for item in sorted_items([i for i in items if i.get("has_source")]):
        lines.append(f"| {md(item.get('display_name') or item.get('slug'))} | {md(source_short(item))} | `{md(item.get('commit') or '')}` | {md(', '.join(item.get('license') or []))} | [`{md(item.get('path'))}/`]({item.get('path')}/) |")
    lines.extend([
        "",
        "如你是版权方并认为某个条目来源、许可或署名不准确：请在本仓库提交 Issue，我们会核对并移除/更正源码或元数据。",
    ])
    return "\n".join(lines) + "\n"


def search_projection(catalog: dict) -> dict:
    keys = ("id", "display_name", "slug", "class", "primary_category", "primary_category_label",
            "audience", "subject", "grade", "output_format", "editability", "tags", "scene",
            "description", "source_platform", "repo", "repo_path", "commit", "source_url", "author",
            "source_tier", "authority", "repo_stars", "repo_stars_scope", "freshness_days",
            "freshness_limit_days", "license", "license_status", "spec_status", "security_status",
            "static_quality_status", "gates", "platform_metrics", "skill_downloads", "skill_installs",
            "crawl_rank", "path", "has_source", "collected_at", "ranking")
    return {"generated_at": catalog.get("generated_at"), "repo_url": catalog.get("repo_url") or "https://github.com/Cloudlove93/InnoSkillHub", "items": [{k: item.get(k) for k in keys if k in item} for item in (catalog.get("items") or [])]}


def main() -> int:
    catalog = load_catalog()
    if not catalog.get("items"):
        print("catalog/index.json missing items; run the exporter first", file=sys.stderr)
        return 1
    config = load_json(CATALOG / "ranking-config.json", {"weights": DEFAULT_WEIGHTS})
    compatibility = load_json(CATALOG / "compatibility.json", {"items": []})
    metrics = load_json(CATALOG / "metrics.json", {})
    for item in catalog["items"]:
        item["ranking"] = signal_ranking(item, config)
    items = sorted_items(catalog["items"])
    catalog["items"] = sorted(items, key=lambda x: str(x.get("id") or ""))
    # Keep the canonical catalog in id order; leaderboard is explicitly sorted.
    write_json(CATALOG / "index.json", catalog)
    write_json(CATALOG / "leaderboard.json", {
        "generated_at": catalog.get("generated_at"),
        "config": config,
        "note": "抓取信号榜，不是质量分/Bench；排序按 signal_score 降序。",
        "items": [{k: item.get(k) for k in ("id", "display_name", "slug", "class", "primary_category", "source_tier", "authority", "repo", "repo_path", "commit", "source_url", "license", "repo_stars", "freshness_days", "platform_metrics", "signal_score", "ranking", "path") if k in item} for item in items],
    })
    write_json(ROOT / "docs/data/index.json", search_projection(catalog))
    write_text(ROOT / "README.md", render_readme(catalog, metrics, compatibility, config))
    write_text(ROOT / "categories/README.md", "# 教育主类\n\n" + "\n".join(f"- [{label}]({key}.md)" for key, label in CATEGORY_LABELS.items()) + "\n")
    for category in CATEGORY_LABELS:
        write_text(CATEGORY_DIR / f"{category}.md", render_category(category, catalog["items"]))
    for item in catalog["items"]:
        path = ROOT / item["path"]
        write_text(path / "README.md", render_skill(item))
    write_text(ROOT / "docs/ranking.md", render_ranking(config, catalog["items"]))
    write_text(ROOT / "docs/compatibility.md", render_compatibility(compatibility))
    write_text(ROOT / "NOTICE.md", render_notice(catalog["items"]))
    print(f"built {len(catalog['items'])} catalog items")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
