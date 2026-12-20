#!/usr/bin/env python3
"""Rebuild the public InnoSkillHub site from catalog JSON files.

Sources of truth (written by the private crawler/exporter):
  catalog/index.json              published high_quality_candidate entries only
  catalog/observed.json           metadata-only discovery pool (no source)
  catalog/global-leaderboard.json 4-platform Top-100 total board
  catalog/domain-leaderboards.json per-domain discovery boards
  catalog/taxonomy.json           9 domains + granular subcategories
  catalog/ranking-config.json     global and published-board weights

This script uses only the Python standard library so GitHub Actions can run it
without installing crawler dependencies. It never runs candidate code and never
computes a quality score or Bench result.
"""
from __future__ import annotations

import html
import json
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CATALOG = ROOT / "catalog"
DOMAIN_DIR = ROOT / "domains"
CATEGORY_DIR = ROOT / "categories"
SKILLS = ROOT / "skills"

PLATFORM_LABELS = {
    "clawhub": "ClawHub",
    "skillhub": "SkillHub",
    "modelscope": "ModelScope",
    "skills_sh": "Skills.sh",
    "github": "GitHub",
}
CANDIDATE_STATUS = "high_quality_candidate"
CLASS_META = {
    "inno-spark-only": {
        "label": "第一类：InnoSpark 专属",
        "badge": "注册 InnoSpark 使用",
        "source": "不公开源码",
        "description": "只展示使用场景、适用对象、输出格式和使用入口；只接收自有或合作方明确授权、仅在 InnoSpark 内提供的内容。",
    },
    "commercial-apply": {
        "label": "第二类：授权商用",
        "badge": "商用需申请",
        "source": "场景 + 源码（仅权利允许再分发的内容）",
        "description": "展示场景和源码；只接收我方或合作方拥有再分发权的内容。第三方 MIT/Apache/BSD 代码不能单方面改成商用限制。",
    },
    "open-source": {
        "label": "第三类：开源溯源",
        "badge": "按原许可证使用",
        "source": "场景 + 源码 + 来源/许可证",
        "description": "主要放抓取到的开源 Skill。仅在许可证允许再分发时公开源码，并保留原仓库、路径、commit、作者、LICENSE/NOTICE。",
    },
}
AUTHORITY_SCORES = {
    "official_org": 1.0,
    "benchmark_author": 0.95,
    "verified_publisher": 0.85,
    "registry_verified_publisher": 0.85,
    "curated_registry": 0.80,
    "known_maintainer": 0.75,
    "github_author": 0.65,
    "registry_author": 0.55,
    "community": 0.50,
}
CORE_EDUCATION = {"courseware", "lesson_design", "assessment", "grading", "tutoring"}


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


def weighted_components(components: dict, weights: dict) -> tuple[float, dict]:
    used = {k: float(weights.get(k, 0.0)) for k in (components or {}) if weights.get(k, 0.0) > 0}
    total = sum(used.values())
    if total <= 0:
        return 0.0, {}
    score = sum(clip(components.get(k)) * w for k, w in used.items()) / total
    return round(clip(score), 4), {k: round(w / total, 4) for k, w in used.items()}


def platform_score_text(item: dict, limit: int = 4) -> str:
    parts = []
    entries = sorted(
        [e for e in item.get("platform_entries") or [] if e.get("platform")],
        key=lambda e: (
            0 if e.get("raw_rank") is not None else 1,
            e.get("raw_rank") if e.get("raw_rank") is not None else 9999,
            PLATFORM_LABELS.get(str(e.get("platform")), str(e.get("platform"))),
        ),
    )
    for entry in entries[:limit]:
        label = PLATFORM_LABELS.get(str(entry.get("platform")), str(entry.get("platform")))
        rank = entry.get("raw_rank")
        if rank is not None:
            parts.append(f"{label} #{rank}")
        elif entry.get("search_rank") is not None:
            parts.append(f"{label} 搜索#{entry.get('search_rank')}")
        else:
            parts.append(label)
    if len(entries) > limit:
        parts.append(f"+{len(entries) - limit}")
    return "、".join(parts) or "—"


def primary_source_url(item: dict) -> str:
    if item.get("source_url"):
        return str(item["source_url"])
    entries = sorted([e for e in item.get("platform_entries") or [] if e.get("source_url")],
                     key=lambda e: e.get("raw_rank") if e.get("raw_rank") is not None else 9999)
    if entries:
        return str(entries[0]["source_url"])
    if item.get("repo"):
        return f"https://github.com/{item['repo']}"
    return ""


def skill_link(item: dict) -> str:
    return f"{item['path']}/README.md"


def source_short(item: dict) -> str:
    if item.get("repo"):
        return f"{item['repo']}{'/' + item['repo_path'] if item.get('repo_path') and item['repo_path'] != '.' else ''}"
    if item.get("source_platform"):
        return str(item.get("source_platform"))
    entries = sorted(
        [e for e in item.get("platform_entries") or [] if e.get("platform")],
        key=lambda e: (
            0 if e.get("raw_rank") is not None else 1,
            e.get("raw_rank") if e.get("raw_rank") is not None else 9999,
        ),
    )
    if entries:
        e = entries[0]
        label = PLATFORM_LABELS.get(str(e.get("platform")), str(e.get("platform")))
        owner = e.get("source_developer") or e.get("owner") or "unknown"
        pid = e.get("platform_id") or ""
        return f"{label}:{owner}/{pid}" if pid else f"{label}:{owner}"
    return str(item.get("source_url") or "platform metadata")


def license_status_label(item: dict) -> str:
    status = str(item.get("license_status") or "unknown")
    labels = {
        "verified_file": "已保留独立 LICENSE/COPYING 文件",
        "frontmatter_declared": "仅 SKILL.md frontmatter 声明，无独立 LICENSE 文件",
        "declared_only": "仅声明，未复制独立文件",
        "notice_only": "仅 NOTICE 文件",
        "pending": "待核验",
    }
    return labels.get(status, status)


def license_status_pill(item: dict) -> str:
    if item.get("license_status") == "frontmatter_declared":
        return f"{', '.join(item.get('license') or ['待确认'])}（frontmatter-only，无独立 LICENSE 文件）"
    return f"{', '.join(item.get('license') or ['待确认'])}（{license_status_label(item)}）"


def class_counts(published: list[dict]) -> dict:
    counts = Counter(str(i.get("class") or "unknown") for i in published)
    return {key: counts.get(key, 0) for key in CLASS_META}


def domain_count_map(items: list[dict]) -> dict:
    counts = Counter(str(i.get("domain") or "unsorted") for i in items)
    return counts


def ensure_structure(published: dict, observed: dict, global_board: dict, taxonomy: dict, config: dict) -> tuple[dict, dict, dict]:
    global_weights = (config.get("global_leaderboard") or {}).get("weights") or {}
    published_weights = (config.get("published_candidate_board") or {}).get("weights") or {}

    for item in global_board.get("items") or []:
        components = item.get("global_signal_components") or {}
        if global_weights:
            score, used = weighted_components(components, global_weights)
            item["global_signal_score"] = score
            item["weights_used"] = used
    global_items = sorted(global_board.get("items") or [], key=lambda x: (
        -(x.get("global_signal_score") or 0.0),
        -int(x.get("global_cross_platform_count") or 0),
        x.get("best_rank") if x.get("best_rank") is not None else 9999,
        x.get("freshness_age_days") if x.get("freshness_age_days") is not None else 9999,
        str(x.get("display_name") or "").casefold(),
    ))
    for rank, item in enumerate(global_items, 1):
        item["global_rank"] = rank
    global_board["items"] = global_items
    global_by_id = {item.get("id"): item for item in global_items}

    obs_items = observed.get("items") or []
    for item in obs_items:
        g = global_by_id.get(item.get("id"))
        if g:
            item["global_rank"] = g.get("global_rank")
            item["global_signal_score"] = g.get("global_signal_score")
            item["global_signal_components"] = g.get("global_signal_components")
            item["weights_used"] = g.get("weights_used")
    observed["items"] = obs_items

    pub_items = published.get("items") or []
    for item in pub_items:
        components = item.get("published_signal_components") or {}
        if published_weights and components:
            score, used = weighted_components(components, published_weights)
            item["published_signal_score"] = score
            item["published_weights_used"] = used
            item["ranking"] = {
                "signal_score": score,
                "signal_components": components,
                "weights_used": used,
                "scope": "published_education_candidate_board",
                "is_quality_score": False,
            }
    return published, observed, global_board


def sorted_published(items: list[dict]) -> list[dict]:
    return sorted(items, key=lambda x: (
        -(x.get("published_signal_score") or (x.get("ranking") or {}).get("signal_score") or 0.0),
        x.get("freshness_days") if isinstance(x.get("freshness_days"), (int, float)) else 9999,
        str(x.get("display_name") or ""),
    ))


def render_readme(published: dict, observed: dict, global_board: dict, taxonomy: dict, config: dict, metrics: dict, compatibility: dict) -> str:
    pub_items = sorted_published(published.get("items") or [])
    obs_items = observed.get("items") or []
    global_items = global_board.get("items") or []
    obs_counts = observed.get("counts") or {}
    classes = class_counts(pub_items)
    domains = taxonomy.get("domains") or {}
    domain_order = taxonomy.get("domain_order") or list(domains)
    pages = published.get("pages_url") or "https://cloudlove93.github.io/InnoSkillHub/"
    generated = published.get("generated_at") or observed.get("generated_at") or ""
    run_id = published.get("run_id") or observed.get("run_id") or metrics.get("run_id") or ""

    lines = [
        "# InnoSkillHub · 全领域 Skill 总榜与开源目录",
        "",
        "面向 **9 个领域** 的公开 Skill 发现目录：既有 4 平台 Top-100 的全领域总榜和观察池，也有通过规范/许可/安全/静态门禁的公开源码候选。**不是质量评分/Bench**，本阶段未运行 LLM rubric、judge，未执行候选代码。",
        "",
        f"- **最近更新**：`{generated}`",
        f"- **数据批次**：`{run_id}`",
        f"- **全平台总榜输入**：4 平台 × Top-100 = **{obs_counts.get('platform_top_rows', 0)}** 条原始行，严格身份聚合后 **{obs_counts.get('global_leaderboard_identities', 0)}** 个 Skill 身份；跨平台出现 2 平台 **{(obs_counts.get('global_cross_platform_counts') or {}).get('2', 0)}** 个、3 平台 **{(obs_counts.get('global_cross_platform_counts') or {}).get('3', 0)}** 个、4 平台 **{(obs_counts.get('global_cross_platform_counts') or {}).get('4', 0)}** 个（不按同名合并）。",
        f"- **观察池**：**{obs_counts.get('identities', 0)}** 个身份（含教育定向检索 100 条）；只展示元数据/来源链接，`gate_status=not_evaluated`，不发布源码。",
        f"- **已发布源码候选**：**{len(pub_items)}** 条 `high_quality_candidate`；第三类开源溯源 {classes.get('open-source', 0)} 条，第一类/第二类当前 {classes.get('inno-spark-only', 0)}/{classes.get('commercial-apply', 0)} 条（等待明确授权内容）。",
        f"- **在线查询**：<{pages.rstrip('/')}/search/>（全平台总榜 / 9 领域 / 教育 10 子类 / 科研细分 / 观察池筛选）。",
        "",
        "## 全平台总榜 Top 15（跨平台与榜单信号，不是质量分）",
        "",
        "| # | Skill | 领域 / 子类 | 出现平台 | 最佳名次 | 总榜信号 |",
        "|---:|---|---|---|---:|---:|",
    ]
    for item in global_items[:15]:
        name = md(item.get("display_name") or "skill")
        url = primary_source_url(item)
        name_cell = f"[{name}]({html.escape(url)})" if url else name
        dom = item.get("domain")
        dom_text = f"{md(item.get('domain_label') or '待分类')} / {md(item.get('subcategory_label') or '—')}"
        cov = f"{item.get('global_cross_platform_count', 0)}/4 · {platform_score_text(item, 3)}"
        best = item.get("best_rank")
        best_text = f"{best}（{PLATFORM_LABELS.get(str(item.get('best_rank_platform')), str(item.get('best_rank_platform')))}）" if best is not None else "—"
        lines.append(f"| {item.get('global_rank')} | {name_cell} | {dom_text} | {md(cov)} | {md(best_text)} | {item.get('global_signal_score', 0):.3f} |")
    lines.extend([
        "",
        "完整总榜：[`catalog/global-leaderboard.json`](catalog/global-leaderboard.json)；观察池：[`catalog/observed.json`](catalog/observed.json)；权重与身份匹配规则：[`docs/ranking.md`](docs/ranking.md)。",
        "",
        "## 9 个领域（不是只有教育；不设 general 域）",
        "",
        "| 领域 | 观察池 | 全平台总榜 | 已发布候选 | 子类 | 入口 |",
        "|---|---:|---:|---:|---:|---|",
    ])
    pub_domain_counts = domain_count_map(pub_items)
    for domain in domain_order:
        meta = domains.get(domain) or {}
        subcats = meta.get("subcategories") or []
        lines.append(
            f"| {md(meta.get('label') or domain)} | {(obs_counts.get('domain_counts') or {}).get(domain, 0)} | "
            f"{(obs_counts.get('global_domain_counts') or {}).get(domain, 0)} | {pub_domain_counts.get(domain, 0)} | {len(subcats)} | "
            f"[`domains/{domain}.md`](domains/{domain}.md) |"
        )
    lines.extend([
        "",
        f"证据不足的观察条目保持 `unsorted`：**{obs_counts.get('unsorted', 0)}** 条（{float(obs_counts.get('unsorted_rate') or 0):.2%}），不硬塞到任何领域。跨领域能力只打 `also_general` 标签，不设 `general` 主类或通用 lane。",
        "",
        "## 教育专区：10 个主类",
        "",
        "教育里的科研教学归 `research_teaching`；通用科研单独归 `research` 领域并细分为文献、阅读、实验、写作、引用、审稿、科研数据和项目等。",
        "",
        "| 主类 | 已发布候选 | 观察池 | Top 候选 |",
        "|---|---:|---:|---|",
    ])
    for sub in (domains.get("education", {}).get("subcategories") or []):
        sub_id = sub["id"]
        sub_label = sub["label"]
        pub_sub = [i for i in pub_items if i.get("subcategory") == sub_id]
        obs_sub = [i for i in obs_items if i.get("domain") == "education" and i.get("subcategory") == sub_id]
        top_text = "、".join(f"[{md(i.get('display_name') or i.get('slug'))}]({skill_link(i)})" for i in pub_sub[:3]) or "—"
        lines.append(f"| [{md(sub_label)}](categories/{sub_id}.md) | {len(pub_sub)} | {len(obs_sub)} | {top_text} |")
    lines.extend([
        "",
        "分类页：[`categories/`](categories/README.md)。科研细分域：[`domains/research.md`](domains/research.md)。",
        "",
        "## 三类内容与版权规则",
        "",
        "| 类别 | 当前数量 | 展示 | 源码 | 标注 | 说明 |",
        "|---|---:|---|---|---|---|",
    ])
    for key, meta in CLASS_META.items():
        lines.append(f"| {meta['label']} | {classes.get(key, 0)} | 使用场景 | {meta['source']} | **{meta['badge']}** | {meta['description']} |")
    lines.extend([
        "",
        "> 第一类、第二类目前没有已授权内容，保持 0 条；没有把第三方开源 Skill 改标签塞进去。第三类里的 `course-scheduling-plan` 为 `frontmatter_declared`（只在 SKILL.md frontmatter 写 MIT，无独立 LICENSE 文件），页面已明确标注，未伪造 LICENSE 文件。",
        "",
        "## 数据文件与自动化",
        "",
        "- `catalog/index.json`：已过门禁的 `high_quality_candidate`（29 条，含公开源码与来源）。",
        "- `catalog/observed.json`：所有平台 Top-100 + 教育定向元数据观察池（无源码，未门禁）。",
        "- `catalog/global-leaderboard.json`：全平台总榜（4×Top-100，无领域偏置）。",
        "- `catalog/domain-leaderboards.json`、`catalog/taxonomy.json`、`catalog/ranking-config.json`、`catalog/metrics.json`。",
        "- `scripts/build_display.py` 重建 README、领域页、教育分类页、榜单和搜索页数据；`scripts/validate_catalog.py` 做发布前校验。",
        "- 定时任务：`.github/workflows/rebuild.yml` 每日重建；`validate.yml` 每次 push 校验；`pages.yml` 部署搜索页。",
        "- 说明：[`docs/usage.md`](docs/usage.md)、[`docs/license-policy.md`](docs/license-policy.md)、[`docs/ranking.md`](docs/ranking.md)、[`docs/discovery.md`](docs/discovery.md)。",
        "",
        "## 口径与边界",
        "",
        "- **ModelScope**：没有官方下载量榜；本目录按公开目录扫描（当前 `89,612/89,626`，99.98%）本地按下载量排序，明确标注“非官方榜”，14 条无分类项未覆盖。",
        "- **平台指标与仓库 star 分开**：平台下载/安装量 ≠ 单 Skill 热度 ≠ GitHub 仓库 star；跨平台指标不做简单相加。",
        "- **观察池不等于候选**：400 条 Top-100 和 100 条定向结果不会冒充 `high_quality_candidate`；未运行源码门禁就不发布源码。",
        "- **不是质量评分**：全平台总榜和候选榜都只是抓取/发现信号；本阶段未做 LLM rubric、Bench、judge 或候选代码执行。",
        "- 第三方源码按各自 `skills/open-source/.../licenses/` 下的原许可证使用；顶层 LICENSE 仅覆盖本仓库自有脚本/文档，不重授权第三方内容。",
        "",
    ])
    return "\n".join(lines)


def render_domain(domain: str, taxonomy: dict, observed: dict, published: dict) -> str:
    meta = (taxonomy.get("domains") or {}).get(domain) or {}
    label = meta.get("label") or domain
    obs_items = [i for i in observed.get("items") or [] if i.get("domain") == domain]
    pub_items = sorted_published([i for i in published.get("items") or [] if i.get("domain") == domain])
    # Keep global-top items first, then targeted-only discoveries.
    obs_items = sorted(obs_items, key=lambda x: (
        0 if x.get("in_global_leaderboard") else 1,
        -(x.get("global_signal_score") or 0.0),
        x.get("best_rank") if x.get("best_rank") is not None else 9999,
        str(x.get("display_name") or "").casefold(),
    ))
    subcats = meta.get("subcategories") or []
    lines = [
        f"# {label}",
        "",
        f"> 返回总览：[README](../README.md) · 全部领域：[domains/README.md](README.md)",
        "",
        meta.get("description") or "",
        "",
        f"- 观察池：**{len(obs_items)}** 条（全平台总榜命中 {sum(1 for x in obs_items if x.get('in_global_leaderboard'))} 条）",
        f"- 已发布源码候选：**{len(pub_items)}** 条",
        f"- 子类：{len(subcats)} 个",
        "",
        "## 子类",
        "",
        "| 子类 | 观察池 | 全平台总榜 | 已发布候选 |",
        "|---|---:|---:|---:|",
    ]
    for sub in subcats:
        sid, slabel = sub["id"], sub["label"]
        o = sum(1 for i in obs_items if i.get("subcategory") == sid)
        g = sum(1 for i in obs_items if i.get("subcategory") == sid and i.get("in_global_leaderboard"))
        p = sum(1 for i in pub_items if i.get("subcategory") == sid)
        if domain == "education":
            cell = f"[{md(slabel)}](../categories/{sid}.md)"
        else:
            cell = md(slabel)
        lines.append(f"| {cell} | {o} | {g} | {p} |")
    if pub_items:
        lines.extend([
            "",
            "## 已发布源码候选",
            "",
            "| Skill | 子类 | 许可 | 候选信号 |",
            "|---|---|---|---:|",
        ])
        for item in pub_items:
            lines.append(f"| [{md(item.get('display_name') or item.get('slug'))}](../{skill_link(item)}) | {md(item.get('subcategory_label') or '')} | {md(license_status_pill(item))} | {item.get('published_signal_score', 0):.3f} |")
    lines.extend([
        "",
        "## 观察池（元数据，不是候选）",
        "",
        "| # | Skill | 子类 | 平台 / 名次 | 跨平台 | 总榜信号 | 来源 |",
        "|---:|---|---|---|---:|---:|---|",
    ])
    for idx, item in enumerate(obs_items[:80], 1):
        name = md(item.get("display_name") or "skill")
        url = primary_source_url(item)
        name_cell = f"[{name}]({html.escape(url)})" if url else name
        score = f"{item.get('global_signal_score'):.3f}" if item.get("global_signal_score") is not None else "—"
        rank = f"#{item.get('global_rank')}" if item.get("global_rank") else "定向/未入总榜"
        lines.append(
            f"| {rank} | {name_cell} | {md(item.get('subcategory_label') or '待分类')} | {md(platform_score_text(item, 3))} | "
            f"{item.get('cross_platform_count', 0)}/4 | {score} | {md(source_short(item))} |"
        )
    if not obs_items:
        lines.append("| — | 暂无观察条目 | — | — | — | — | — |")
    if len(obs_items) > 80:
        lines.extend(["", f"> 仅展示前 80 条；完整数据见 [`catalog/observed.json`](../catalog/observed.json)。"])
    lines.extend(["", "> 观察池只保留平台元数据与来源链接，未跑源码门禁、未复制源码；不是 `high_quality_candidate`。"])
    return "\n".join(lines) + "\n"


def render_category(category: str, taxonomy: dict, observed: dict, published: dict) -> str:
    edu = (taxonomy.get("domains") or {}).get("education") or {}
    label = category
    # taxonomy exported as list of {id,label}
    for sub in edu.get("subcategories") or []:
        if isinstance(sub, dict) and sub.get("id") == category:
            label = sub.get("label") or label
    pub_items = sorted_published([i for i in published.get("items") or [] if i.get("domain") == "education" and i.get("subcategory") == category])
    obs_items = [i for i in observed.get("items") or [] if i.get("domain") == "education" and i.get("subcategory") == category]
    obs_items = sorted(obs_items, key=lambda x: (
        0 if x.get("in_global_leaderboard") else 1,
        -(x.get("global_signal_score") or 0.0),
        str(x.get("display_name") or "").casefold(),
    ))
    lines = [
        f"# 教育 · {label}",
        "",
        "> 返回教育领域：[../domains/education.md](../domains/education.md) · 全部教育主类：[categories/README.md](README.md) · 总览：[../README.md](../README.md)",
        "",
        f"- 已发布 `high_quality_candidate`：**{len(pub_items)}** 条",
        f"- 教育观察池：**{len(obs_items)}** 条（未门禁，只有元数据）",
        "",
        "## 已发布源码候选（按教育候选信号排序，不是质量分）",
        "",
        "| Skill | 许可 | 门禁 | 候选信号 |",
        "|---|---|---|---:|",
    ]
    for item in pub_items:
        gates = item.get("gates") or {}
        gate_text = " / ".join(f"{k}:{v}" for k, v in gates.items())
        lines.append(
            f"| [{md(item.get('display_name') or item.get('slug'))}](../{skill_link(item)}) | {md(license_status_pill(item))} | {md(gate_text)} | {item.get('published_signal_score', 0):.3f} |"
        )
    if not pub_items:
        lines.append("| — | — | — | — |")
    lines.extend([
        "",
        "## 观察池中的同子类条目（未门禁，不发布源码）",
        "",
        "| Skill | 平台 / 名次 | 跨平台 | 来源 |",
        "|---|---|---:|---|",
    ])
    for item in obs_items[:60]:
        name = md(item.get("display_name") or "skill")
        url = primary_source_url(item)
        name_cell = f"[{name}]({html.escape(url)})" if url else name
        lines.append(f"| {name_cell} | {md(platform_score_text(item, 3))} | {item.get('cross_platform_count', 0)}/4 | {md(source_short(item))} |")
    if not obs_items:
        lines.append("| — | — | — | — |")
    lines.extend([
        "",
        "> 教育 10 个主类看主导交付物；科研教学归 `research_teaching`，通用科研归独立 `research` 领域。通用型只在标签中记 `also_general`，不设 general 类别。",
    ])
    return "\n".join(lines) + "\n"


def render_skill(item: dict) -> str:
    name = md(item.get("display_name") or item.get("slug"))
    meta = CLASS_META.get(item.get("class"), {})
    ranking = item.get("ranking") or {}
    lines = [
        f"# {name}",
        "",
        "**状态**：`high_quality_candidate`（抓取/筛选候选；不是质量评分、不是 Bench、不是 verified/recommended）  ",
        f"**领域**：{md(item.get('domain_label') or '教育')} / {md(item.get('subcategory_label') or item.get('primary_category_label') or '')}  ",
        f"**收录类别**：{meta.get('label', item.get('class'))} · **{meta.get('badge', '')}**  ",
        f"**受众**：{md('/'.join(item.get('audience') or ['unknown']))}  ",
        f"**输出格式**：{md(', '.join(item.get('output_format') or ['other']))} · **可编辑性**：{md(item.get('editability') or 'unknown')}  ",
        f"**许可**：{md(license_status_pill(item))}  ",
        f"**规范**：{md(item.get('spec_status') or 'unknown')} · **安全**：{md(item.get('security_status') or 'unknown')} · **静态质量**：{md(item.get('static_quality_status') or 'unknown')}  ",
        f"**候选排序信号**：`{ranking.get('signal_score', item.get('published_signal_score', 0)):.3f}`（不是质量分）",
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
    if item.get("source_url"):
        lines.append(f"- 来源链接：<{html.escape(str(item.get('source_url')))}>")
    if item.get("author"):
        lines.append(f"- 作者/组织：{md(item['author'])}")
    lines.append(f"- 许可：{md(', '.join(item.get('license') or ['待确认']))}（`{md(item.get('license_status') or 'unknown')}`）")
    if item.get("license_basis"):
        lines.append(f"- 许可依据：{md(item.get('license_basis'))}")
    if item.get("license_note"):
        lines.append(f"- 许可说明：{md(item.get('license_note'))}")
    if item.get("license_files"):
        lines.append("- 许可证文件：" + "、".join(f"`{md(x)}`" for x in item["license_files"]))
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
        "| 候选信号分量 | 归一化值 | 权重 |",
        "|---|---:|---:|",
    ])
    for key, value in (ranking.get("signal_components") or item.get("published_signal_components") or {}).items():
        lines.append(f"| {md(key)} | {float(value):.3f} | {(ranking.get('weights_used') or item.get('published_weights_used') or {}).get(key, 0):.2f} |")
    lines.extend([
        "",
        "> 该候选排序只用于教育候选目录展示（来源权威、更新、门禁、平台热度、仓库信号、教育交付物匹配）；本阶段未做 LLM rubric、Bench 或最终质量评分。它不参与全平台总榜。",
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


def render_ranking(config: dict, global_board: dict, published: dict, observed: dict) -> str:
    gw = (config.get("global_leaderboard") or {}).get("weights") or {}
    pw = (config.get("published_candidate_board") or {}).get("weights") or {}
    gdefs = (config.get("global_leaderboard") or {}).get("definitions") or {}
    pdefs = (config.get("published_candidate_board") or {}).get("definitions") or {}
    global_items = global_board.get("items") or []
    pub_items = sorted_published(published.get("items") or [])
    obs_counts = observed.get("counts") or {}
    lines = [
        "# 榜单、权重与跨平台身份口径",
        "",
        "**两套榜单都不是质量分/Bench。** 本阶段未运行 LLM rubric、adapter、B/S、judge，未执行候选代码，没有外部模型 token。权重在 [`catalog/ranking-config.json`](../catalog/ranking-config.json)，修改后运行 `python3 scripts/build_display.py` 重建。",
        "",
        "## 1. 全平台总榜（全领域，无教育/教师偏置）",
        "",
        f"范围：4 平台 Top-100（400 条原始行）→ **{obs_counts.get('global_leaderboard_identities', 0)}** 个严格身份。不会因为 Skill 属于教育、科研或办公而加减分。",
        "",
        "| 分量 | 权重 | 含义 |",
        "|---|---:|---|",
    ]
    for key, weight in gw.items():
        lines.append(f"| {md(key)} | {float(weight):.0%} | {md(gdefs.get(key, ''))} |")
    lines.extend([
        "",
        f"当前样本跨平台分布：2 平台 **{(obs_counts.get('global_cross_platform_counts') or {}).get('2', 0)}**、3 平台 **{(obs_counts.get('global_cross_platform_counts') or {}).get('3', 0)}**、4 平台 **{(obs_counts.get('global_cross_platform_counts') or {}).get('4', 0)}**。不同作者的同名 Skill 不合并；同名数量仍保留在数据里供人工查看。",
        "",
        "**为什么没有仓库 star 分量：** 平台 Top 条目大多没有可比的单 Skill star，monorepo 整仓 star 会把整个仓库的热度误算到单个 Skill；因此仓库 star 只单独展示，并在已发布教育候选榜中占 10%，不进入全平台总榜。",
        "**为什么只有一个总榜权重：** 不按领域强行调权重；9 个领域页共用同一套跨平台信号做过滤，只有已发布教育候选榜单独使用教育交付物分量，且不参与全平台总榜。",
        "",
        "### 跨平台身份匹配规则（保守）",
        "",
        "1. 同 GitHub `repo` + 同 `repo_path`/skill slug；",
        "2. 同发布者 + 同平台 skill slug（包括 SkillHub `clawhub_*` 镜像账号）；",
        "3. 同平台原生 ID（仅用于合并同一平台 Top-100 与定向搜索的同一条目；同 slug 不同作者不合并）；",
        "4. ModelScope 的 `source_developer` / `raw_identity` 和 Skills.sh 的 repo 信息用于回源匹配；",
        "5. **绝不按名称单独合并**。比如 `agent-browser`、`skill-creator` 在多个平台有不同作者，本榜不会虚构 4/4 平台命中。",
        "",
        "## 2. 已发布教育候选榜（只用于教育候选页）",
        "",
        "范围：只包含已过 spec / license / security / static 四门禁且允许再分发源码的 `high_quality_candidate`（当前 29 条教育候选）。该榜**不参与全平台总榜**，教师/教育匹配只在这里作为交付物排序信号。",
        "",
        "| 分量 | 权重 | 含义 |",
        "|---|---:|---|",
    ])
    for key, weight in pw.items():
        lines.append(f"| {md(key)} | {float(weight):.0%} | {md(pdefs.get(key, ''))} |")
    lines.extend([
        "",
        "计算规则：缺失分量不参与，按剩余权重归一化；四舍五入到 4 位。`repo_stars` 是仓库级 star，和平台 `skill_installs/downloads` 分开；不把 monorepo 整仓 star 当单个 Skill 热度。",
        "",
        "## 当前全平台总榜 Top 15",
        "",
        "| # | Skill | 领域 | 跨平台 | 信号 |",
        "|---:|---|---|---:|---:|",
    ])
    for item in global_items[:15]:
        name = md(item.get("display_name") or "skill")
        url = primary_source_url(item)
        name_cell = f"[{name}]({html.escape(url)})" if url else name
        lines.append(f"| {item.get('global_rank')} | {name_cell} | {md(item.get('domain_label') or '待分类')} / {md(item.get('subcategory_label') or '—')} | {item.get('global_cross_platform_count', 0)}/4 | {item.get('global_signal_score', 0):.3f} |")
    lines.extend([
        "",
        "## 当前教育候选榜 Top 10",
        "",
        "| # | Skill | 主类 | 许可状态 | 候选信号 |",
        "|---:|---|---|---|---:|",
    ])
    for idx, item in enumerate(pub_items[:10], 1):
        lines.append(f"| {idx} | [{md(item.get('display_name') or item.get('slug'))}](../{skill_link(item)}) | {md(item.get('subcategory_label') or '')} | {md(license_status_pill(item))} | {item.get('published_signal_score', 0):.3f} |")
    lines.extend([
        "",
        "## 口径与限制",
        "",
        "- **ModelScope**：没有官方下载量榜；按公开目录扫描（`89,612/89,626`，99.98%）本地按下载量排序，不是官方榜，14 条无分类项未覆盖。",
        "- **操作口径**：观察池 400 条 Top-100 + 100 条教育定向只作元数据发现；只有四门禁通过且许可允许再分发的条目才发布源码。",
        "- **不混用**：全平台总榜不按领域加权；教育候选榜不伪装成全平台质量榜；没有最终质量总分。",
        "- **后续**：4×500 扩量前先汇报 4×100 + 定向 100 小跑结果；Bench/LLM rubric/行为扫描属于后续阶段。",
        "",
    ])
    return "\n".join(lines)


def render_discovery(observed: dict, global_board: dict, taxonomy: dict) -> str:
    counts = observed.get("counts") or {}
    global_items = global_board.get("items") or []
    domains = taxonomy.get("domains") or {}
    lines = [
        "# 发现池与全平台总榜",
        "",
        "本页解释 `catalog/observed.json` 与 `catalog/global-leaderboard.json`。它们都是**发现阶段数据**，不是 `high_quality_candidate`，默认不发布源码。",
        "",
        "## 本次小跑范围",
        "",
        f"- 4 平台 Top-100：{counts.get('platform_top_rows', 0)} 条原始行（ClawHub / SkillHub / ModelScope / Skills.sh 各 100）",
        f"- 教育定向检索：{counts.get('targeted_rows', 0)} 条",
        f"- 合并后观察池：{counts.get('identities', 0)} 个身份（其中仅定向发现、未入 Top-100 的 {counts.get('targeted_only_identities', 0)} 个）",
        f"- 全平台总榜身份：{counts.get('global_leaderboard_identities', 0)} 个（来自 400 条 Top-100）",
        f"- 证据不足保持 `unsorted`：{counts.get('unsorted', 0)} 个（{float(counts.get('unsorted_rate') or 0):.2%}）",
        "",
        "## 观察池 vs 已发布候选",
        "",
        "| 层级 | 文件 | 状态 | 是否发布源码 | 是否已跑门禁 |",
        "|---|---|---|---|---|",
        "| 平台观察池 | `catalog/observed.json` | `observed` | 否 | 否（`not_evaluated`） |",
        "| 全平台总榜 | `catalog/global-leaderboard.json` | 观察排序 | 否 | 否 |",
        "| 已发布候选 | `catalog/index.json` | `high_quality_candidate` | 仅许可允许的开源源 | 是（spec/license/security/static） |",
        "",
        "## 全平台总榜（全部领域）",
        "",
        "| # | Skill | 领域 / 子类 | 出现平台 | 最佳名次 | 信号 |",
        "|---:|---|---|---|---:|---:|",
    ]
    for item in global_items[:80]:
        name = md(item.get("display_name") or "skill")
        url = primary_source_url(item)
        name_cell = f"[{name}]({html.escape(url)})" if url else name
        best = item.get("best_rank")
        best_text = f"{best}" if best is not None else "—"
        lines.append(
            f"| {item.get('global_rank')} | {name_cell} | {md(item.get('domain_label') or '待分类')} / {md(item.get('subcategory_label') or '—')} | "
            f"{item.get('global_cross_platform_count', 0)}/4 · {md(platform_score_text(item, 3))} | {best_text} | {item.get('global_signal_score', 0):.3f} |"
        )
    if len(global_items) > 80:
        lines.append(f"\n> 这里列出总榜前 80 条；完整 {len(global_items)} 条见 [`catalog/global-leaderboard.json`](../catalog/global-leaderboard.json) 或在线搜索页。")
    lines.extend([
        "",
        "## 9 个领域覆盖（观察池）",
        "",
        "| 领域 | 观察身份 | 全平台总榜 | 子类数 | 页面 |",
        "|---|---:|---:|---:|---|",
    ])
    for domain in taxonomy.get("domain_order") or []:
        meta = domains.get(domain) or {}
        lines.append(
            f"| {md(meta.get('label') or domain)} | {(counts.get('domain_counts') or {}).get(domain, 0)} | "
            f"{(counts.get('global_domain_counts') or {}).get(domain, 0)} | {len(meta.get('subcategories') or [])} | "
            f"[`domains/{domain}.md`](../domains/{domain}.md) |"
        )
    lines.extend([
        "",
        "## 已知边界",
        "",
        "- ModelScope 的“榜”是从公开目录本地计算的下载排序，不是官方榜。",
        "- 跨平台身份严格匹配，宁可少算也不把不同作者的同名 Skill 合并。当前小跑没有 4/4 平台身份。",
        "- Skills.sh 本轮已能通过公开 `/api/skills/all-time/` 接口取得 Top-100；早期 `/api/v1/skills` 的 401 不再作为本轮阻塞。",
        "- 发现池只是一轮小跑；后续 4×500 扩量需要先汇报后再跑。",
        "",
    ])
    return "\n".join(lines)


def render_compatibility(compat: dict) -> str:
    items = compat.get("items") or []
    lines = [
        "# 兼容 / 待核验（暂不发布源码）",
        "",
        "这里列出主题相关但暂时没有进入公开源码目录的来源。不要求上游改规范，也不绕过硬门禁；只展示元数据和上游链接。",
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
        lines.extend(["", "## 口径说明", ""] + [f"- {md(n, 600)}" for n in notes])
    lines.extend([
        "",
        "> 待核验不是质量结论；只是公开源码/版权边界的保守处理。全平台观察池在 `catalog/observed.json`，不等于这里的待核验清单，也不等于候选。",
    ])
    return "\n".join(lines) + "\n"


def render_notice(published_items: list[dict], observed: dict) -> str:
    lines = [
        "# NOTICE / 第三方来源与顶层许可边界",
        "",
        "本仓库顶层 [`LICENSE`](LICENSE) 仅覆盖 InnoSkillHub 自有的脚本、文档和站点生成材料，**不重新授权或改变** `skills/open-source/` 下第三方 Skill 的许可证。第三方源码以各自 `licenses/` 和上游 LICENSE/NOTICE 为准；如版权方认为来源/许可/署名不准确，请提交 Issue，我们核验后更正或移除。",
        "",
        "## 已发布源码的第三方来源",
        "",
        "| Skill | 来源 | 固定 commit | 许可证 | 许可证据 | 公开位置 |",
        "|---|---|---|---|---|---|",
    ]
    for item in sorted_published(published_items):
        if not item.get("has_source"):
            continue
        lines.append(
            f"| {md(item.get('display_name') or item.get('slug'))} | {md(source_short(item))} | `{md(item.get('commit') or '')}` | "
            f"{md(', '.join(item.get('license') or []))} | {md(item.get('license_status') or 'unknown')} | [`{md(item.get('path'))}/`]({item.get('path')}/) |"
        )
    counts = observed.get("counts") or {}
    lines.extend([
        "",
        "## 观察池元数据",
        "",
        f"`catalog/observed.json` 包含 {counts.get('identities', 0)} 个平台观察身份（400 条 Top-100 + 100 条教育定向），只保存名称、描述摘要、排名/指标、来源链接和分类，不复制第三方源码。名称、描述和商标归原作者/平台所有，仅用于发现与导航。",
        "",
    ])
    return "\n".join(lines)


def search_published_projection(item: dict) -> dict:
    keys = (
        "id", "display_name", "slug", "class", "class_label", "candidate_status",
        "domain", "domain_label", "subcategory", "subcategory_label", "primary_category", "primary_category_label",
        "audience", "subject", "grade", "output_format", "editability", "tags", "scene", "description",
        "source_platform", "platform_id", "repo", "repo_path", "commit", "source_url", "author",
        "source_tier", "authority", "repo_stars", "repo_stars_scope", "freshness_days", "freshness_limit_days",
        "license", "license_status", "license_basis", "license_note", "spec_status", "security_status",
        "static_quality_status", "gates", "platform_metrics", "skill_downloads", "skill_installs",
        "crawl_rank", "path", "has_source", "collected_at", "published_signal_score",
        "published_signal_components", "published_weights_used", "ranking",
    )
    return {k: item.get(k) for k in keys if k in item}


def search_observed_projection(item: dict) -> dict:
    keys = (
        "id", "status", "display_name", "normalized_name", "description", "domain", "subcategory",
        "domain_label", "subcategory_label", "classification_status", "classification_confidence",
        "classification_method", "classification_evidence", "source_platforms", "global_platforms",
        "cross_platform_count", "global_cross_platform_count", "in_global_leaderboard", "sample_scopes",
        "best_rank", "best_rank_platform", "best_rank_metric", "global_rank", "global_signal_score",
        "global_signal_components", "weights_used", "freshness_age_days", "match_basis", "match_confidence",
        "repo", "repo_path", "license_hints", "license_status", "gate_status", "has_source",
        "published_candidate_id", "published_path", "platform_entries", "same_name_identity_count",
    )
    return {k: item.get(k) for k in keys if k in item}


def search_projection(published: dict, observed: dict, global_board: dict, taxonomy: dict, config: dict, metrics: dict, compatibility: dict) -> dict:
    return {
        "schema_version": 2,
        "site": "InnoSkillHub",
        "generated_at": published.get("generated_at") or observed.get("generated_at"),
        "repo_url": published.get("repo_url") or "https://github.com/Cloudlove93/InnoSkillHub",
        "pages_url": published.get("pages_url") or "https://cloudlove93.github.io/InnoSkillHub/",
        "note": "全平台总榜/观察池不是 high_quality_candidate；本阶段没有质量评分或 Bench。",
        "platform_labels": PLATFORM_LABELS,
        "taxonomy": taxonomy,
        "ranking_config": config,
        "metrics": {
            "published": metrics.get("published"),
            "observed_pool": metrics.get("observed_pool"),
            "global_leaderboard": metrics.get("global_leaderboard"),
            "platforms": metrics.get("platforms"),
            "external_model_tokens": 0,
            "candidate_code_executions": 0,
            "llm_rubric_calls": 0,
            "judge_calls": 0,
            "bench_runs": 0,
        },
        "published": [search_published_projection(x) for x in sorted_published(published.get("items") or [])],
        "observed": [search_observed_projection(x) for x in (observed.get("items") or [])],
        "global_leaderboard": {
            "scope": global_board.get("scope"),
            "counts": global_board.get("counts"),
            "top_ids": [x.get("id") for x in (global_board.get("items") or [])],
        },
        "compatibility": compatibility.get("items") or [],
    }


def main() -> int:
    published = load_json(CATALOG / "index.json", {})
    observed = load_json(CATALOG / "observed.json", {})
    global_board = load_json(CATALOG / "global-leaderboard.json", {})
    taxonomy = load_json(CATALOG / "taxonomy.json", {})
    config = load_json(CATALOG / "ranking-config.json", {})
    compatibility = load_json(CATALOG / "compatibility.json", {"items": []})
    metrics = load_json(CATALOG / "metrics.json", {})
    domain_boards = load_json(CATALOG / "domain-leaderboards.json", {})

    if not published.get("items"):
        print("catalog/index.json missing published items; run the exporter first", file=sys.stderr)
        return 1
    if not observed.get("items") or not global_board.get("items") or not taxonomy.get("domains"):
        print("observed/global/taxonomy artifacts missing; run the exporter first", file=sys.stderr)
        return 1

    published, observed, global_board = ensure_structure(published, observed, global_board, taxonomy, config)
    pub_items = published.get("items") or []
    obs_items = observed.get("items") or []

    # Domain boards are rebuilt from the observed pool and published candidates
    # so they remain consistent when weights are edited.
    domains = {}
    for domain in taxonomy.get("domain_order") or []:
        obs_domain = [x for x in obs_items if x.get("domain") == domain]
        obs_domain.sort(key=lambda x: (
            0 if x.get("in_global_leaderboard") else 1,
            -(x.get("global_signal_score") or 0.0),
            x.get("best_rank") if x.get("best_rank") is not None else 9999,
            str(x.get("display_name") or "").casefold(),
        ))
        pub_domain = sorted_published([x for x in pub_items if x.get("domain") == domain])
        domains[domain] = {
            "domain": domain,
            "label": (taxonomy.get("domains") or {}).get(domain, {}).get("label", domain),
            "count": len(obs_domain),
            "global_leaderboard_count": sum(1 for x in obs_domain if x.get("in_global_leaderboard")),
            "published_count": len(pub_domain),
            "items": obs_domain[:100],
            "published_items": pub_domain[:100],
        }
    domains["unsorted"] = {
        "domain": None,
        "label": "待分类",
        "count": sum(1 for x in obs_items if not x.get("domain")),
        "items": [x for x in obs_items if not x.get("domain")][:100],
    }
    domain_boards = {
        "schema_version": 2,
        "generated_at": published.get("generated_at") or observed.get("generated_at"),
        "as_of": observed.get("as_of"),
        "note": "按领域过滤的观察榜；全平台总榜在前，定向/搜索发现仅在无 Top-100 排名时列后。",
        "domains": domains,
    }

    # Keep metrics in sync with editable weights (without changing the run
    # timestamp or any run counts).
    if isinstance(metrics, dict):
        if not isinstance(metrics.get("global_leaderboard"), dict):
            metrics["global_leaderboard"] = {}
        metrics["global_leaderboard"]["weights"] = (config.get("global_leaderboard") or {}).get("weights") or {}
        metrics.setdefault("published", {})["candidate_status"] = CANDIDATE_STATUS
        write_json(CATALOG / "metrics.json", metrics)

    # Write canonical normalized JSON files.
    published["items"] = sorted(pub_items, key=lambda x: str(x.get("id") or ""))
    write_json(CATALOG / "index.json", published)
    write_json(CATALOG / "observed.json", observed)
    write_json(CATALOG / "global-leaderboard.json", global_board)
    write_json(CATALOG / "domain-leaderboards.json", domain_boards)
    write_json(CATALOG / "leaderboard.json", {
        "schema_version": 2,
        "generated_at": published.get("generated_at"),
        "scope": "published_education_candidate_board",
        "is_quality_score": False,
        "note": "已发布教育候选榜：抓取/门禁/热度信号排序，不是质量分/Bench；不影响全平台总榜。",
        "weights": (config.get("published_candidate_board") or {}).get("weights") or {},
        "items": [
            {k: item.get(k) for k in (
                "id", "display_name", "slug", "class", "candidate_status", "domain", "domain_label",
                "subcategory", "subcategory_label", "primary_category",
                "source_tier", "authority", "repo", "repo_path", "commit", "source_url",
                "license", "license_status", "repo_stars", "freshness_days", "platform_metrics",
                "published_signal_score", "published_signal_components", "published_weights_used",
                "ranking", "path", "has_source",
            ) if k in item}
            for item in sorted_published(pub_items)
        ],
    })

    # Render human-readable pages.
    write_text(ROOT / "README.md", render_readme(published, observed, global_board, taxonomy, config, metrics, compatibility))
    write_text(DOMAIN_DIR / "README.md", "# 9 个领域\n\n" + "\n".join(
        f"- [{(taxonomy.get('domains') or {}).get(d, {}).get('label', d)}]({d}.md) — 子类 {len(((taxonomy.get('domains') or {}).get(d, {}) or {}).get('subcategories') or [])} 个"
        for d in (taxonomy.get("domain_order") or [])
    ) + "\n\n> 不设 `general` 领域；证据不足保持 `unsorted`，跨领域能力只写 `also_general` 标签。\n")
    for domain in taxonomy.get("domain_order") or []:
        write_text(DOMAIN_DIR / f"{domain}.md", render_domain(domain, taxonomy, observed, published))

    edu_subcats = ((taxonomy.get("domains") or {}).get("education") or {}).get("subcategories") or []
    write_text(CATEGORY_DIR / "README.md", "# 教育 10 个主类\n\n" + "\n".join(
        f"- [{s['label']}]({s['id']}.md)" for s in edu_subcats if isinstance(s, dict)
    ) + "\n\n返回 [9 个领域](../domains/README.md)；通用科研见 [research](../domains/research.md)，教研见 [research_teaching](research_teaching.md)。\n")
    for sub in edu_subcats:
        if isinstance(sub, dict):
            write_text(CATEGORY_DIR / f"{sub['id']}.md", render_category(sub["id"], taxonomy, observed, published))

    for item in pub_items:
        path = ROOT / item["path"]
        write_text(path / "README.md", render_skill(item))

    write_text(ROOT / "docs/ranking.md", render_ranking(config, global_board, published, observed))
    write_text(ROOT / "docs/discovery.md", render_discovery(observed, global_board, taxonomy))
    write_text(ROOT / "docs/compatibility.md", render_compatibility(compatibility))
    write_text(ROOT / "NOTICE.md", render_notice(pub_items, observed))
    write_json(ROOT / "docs/data/index.json", search_projection(published, observed, global_board, taxonomy, config, metrics, compatibility))
    print(f"built {len(pub_items)} published candidates, {len(obs_items)} observed identities, {len(global_board.get('items') or [])} global leaderboard identities")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
