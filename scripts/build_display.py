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
ASSETS_DIR = ROOT / "docs" / "assets"
DATA_DIR = ROOT / "docs" / "data"
DETAILS_DIR = DATA_DIR / "details"

DOMAIN_COLORS = {
    "education": "#2dd4bf",
    "research": "#a78bfa",
    "office": "#60a5fa",
    "software": "#94a3b8",
    "data_ai": "#22d3ee",
    "creative": "#f472b6",
    "business": "#fbbf24",
    "security": "#fb7185",
    "agent_tools": "#818cf8",
    "unsorted": "#64748b",
}
SVG_DOMAIN_FG = {
    "education": "#5eead4",
    "research": "#c4b5fd",
    "office": "#93c5fd",
    "software": "#cbd5e1",
    "data_ai": "#67e8f9",
    "creative": "#f9a8d4",
    "business": "#fde68a",
    "security": "#fda4af",
    "agent_tools": "#a5b4fc",
    "unsorted": "#94a3b8",
}
RESEARCH_SUBCATEGORY_HINTS = {
    "literature_review": "检索、综述、证据综合",
    "paper_reading": "单篇/多篇论文拆解",
    "experiment_design": "假设、方案、方法协议",
    "scientific_writing": "论文写作、基金、科研绘图",
    "citation_management": "引用核查、BibTeX、Zotero",
    "peer_review": "审稿、回复审稿人",
    "research_data": "科研数据、复现、生信流水线",
    "research_projects": "科研项目、伦理、专利成果",
    "other": "其他科研工作流",
}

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


def write_json_compact(path: Path, value) -> None:
    """Minified machine-readable payload for Pages (keeps 4x500 payloads small)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")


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

    # Domain sub-board ranks use the same global signal within each domain;
    # they never feed back into the global leaderboard.
    domain_rank_by_id: dict[str, int] = {}
    for domain in taxonomy.get("domain_order") or []:
        group = [item for item in obs_items if item.get("domain") == domain]
        group.sort(key=lambda item: (
            0 if item.get("in_global_leaderboard") else 1,
            item.get("global_rank") if item.get("global_rank") is not None else 9999,
            -(item.get("global_signal_score") or 0.0),
            item.get("best_rank") if item.get("best_rank") is not None else 9999,
            str(item.get("display_name") or "").casefold(),
        ))
        for idx, item in enumerate(group, 1):
            item["domain_rank"] = idx
            domain_rank_by_id[str(item.get("id"))] = idx
    for item in obs_items:
        if not item.get("domain"):
            item["domain_rank"] = None
    for item in global_items:
        if str(item.get("id")) in domain_rank_by_id:
            item["domain_rank"] = domain_rank_by_id[str(item.get("id"))]
        elif not item.get("domain"):
            item["domain_rank"] = None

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



def _esc(value) -> str:
    return html.escape(str(value or ""), quote=True)


def _short(value, limit: int = 28) -> str:
    text = clean(value, limit + 20)
    return text if len(text) <= limit else text[:limit - 1] + "…"


def _svg_text(x, y, text, *, size=14, fill="#e2e8f0", weight=400, anchor="start", opacity=1.0):
    family = "ui-sans-serif, -apple-system, 'Segoe UI', 'PingFang SC', 'Microsoft YaHei', sans-serif"
    return (
        f'<text x="{x}" y="{y}" font-family="{family}" font-size="{size}" '
        f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}" opacity="{opacity}">'
        f'{_esc(text)}</text>'
    )


def _write_svg(name: str, body: str, width: int, height: int, label: str) -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{width}" height="{height}" role="img" aria-label="{_esc(label)}">\n'
        f'{body}\n</svg>\n'
    )
    (ASSETS_DIR / name).write_text(svg, encoding="utf-8")


def write_visual_assets(published: dict, observed: dict, global_board: dict, taxonomy: dict, history: dict | None = None) -> None:
    """Generate README/Pages SVG cards and charts from the catalog data."""
    obs_counts = observed.get("counts") or {}
    pub_items = published.get("items") or []
    global_items = global_board.get("items") or []
    domains = taxonomy.get("domains") or {}
    domain_order = taxonomy.get("domain_order") or list(domains)

    # 1) Hero banner
    hero = [
        '<defs>',
        '<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">',
        '<stop offset="0" stop-color="#071a2b"/><stop offset=".58" stop-color="#0b3442"/><stop offset="1" stop-color="#10535c"/>',
        '</linearGradient>',
        '<linearGradient id="bar" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#39c6b5"/><stop offset="1" stop-color="#7dd3fc"/></linearGradient>',
        '</defs>',
        '<rect width="1200" height="260" rx="24" fill="url(#bg)"/>',
        '<circle cx="1100" cy="15" r="210" fill="#38bdf8" opacity="0.08"/>',
        '<circle cx="1010" cy="240" r="140" fill="#34d399" opacity="0.07"/>',
        '<path d="M760 0 L1200 0 L1200 260 L950 260 Z" fill="#ffffff" opacity="0.035"/>',
        '<path d="M770 48 C890 16, 1015 28, 1160 90" fill="none" stroke="#7dd3fc" stroke-width="1.5" opacity="0.28"/>',
        '<path d="M790 210 C910 178, 1040 195, 1170 250" fill="none" stroke="#5eead4" stroke-width="1.5" opacity="0.24"/>',
        '<circle cx="770" cy="48" r="4" fill="#7dd3fc" opacity="0.8"/>',
        '<circle cx="1160" cy="90" r="4" fill="#7dd3fc" opacity="0.8"/>',
        '<circle cx="790" cy="210" r="4" fill="#5eead4" opacity="0.8"/>',
        _svg_text(48, 52, "INNOSKILLHUB / SKILL DISCOVERY", size=13, fill="#7dd3c7", weight=700),
        _svg_text(48, 112, "全领域 Skill 总榜与开源目录", size=40, fill="#ffffff", weight=700),
        _svg_text(48, 150, "4 平台 Top-100 · 9 个领域 · 教育 10 主类 · 科研细分 · 来源与许可可追溯", size=16, fill="#dbeafe", opacity=0.88),
        _svg_text(48, 190, "不是质量评分 / Bench · 已发布状态只到 high_quality_candidate", size=13, fill="#b9d5df", opacity=0.86),
        '<rect x="48" y="208" width="154" height="28" rx="14" fill="#ffffff" opacity="0.09"/>',
        _svg_text(125, 227, "4 平台 × Top-100", size=12, fill="#d7eef1", anchor="middle"),
        '<rect x="212" y="208" width="118" height="28" rx="14" fill="#ffffff" opacity="0.09"/>',
        _svg_text(271, 227, "9 个领域", size=12, fill="#d7eef1", anchor="middle"),
        '<rect x="340" y="208" width="152" height="28" rx="14" fill="#ffffff" opacity="0.09"/>',
        _svg_text(416, 227, "教育 10 主类", size=12, fill="#d7eef1", anchor="middle"),
    ]
    hero_stats = [
        ("全平台总榜", f"{obs_counts.get('global_leaderboard_identities', 0)} 个身份", "#5eead4"),
        ("观察池", f"{obs_counts.get('identities', 0)} 个身份", "#93c5fd"),
        ("已发布源码", f"{len(pub_items)} 个候选", "#fde68a"),
    ]
    for idx, (label, value, accent) in enumerate(hero_stats):
        y = 38 + idx * 64
        hero.extend([
            f'<rect x="900" y="{y}" width="250" height="52" rx="14" fill="#ffffff" opacity="0.09" stroke="#ffffff" stroke-opacity="0.14"/>',
            f'<circle cx="920" cy="{y + 26}" r="5" fill="{accent}"/>',
            _svg_text(934, y + 23, label, size=12, fill="#b9d5df"),
            _svg_text(1132, y + 32, value, size=17, fill="#ffffff", weight=700, anchor="end"),
        ])
    _write_svg("hero-banner.svg", "\n".join(hero), 1200, 260, "InnoSkillHub 全领域 Skill 总榜与开源目录")

    # 2) Stat cards
    cards = [
        ("stat-global.svg", str(obs_counts.get("global_leaderboard_identities", 0)), "全平台总榜身份",
         f"4 平台 × Top-100 = {obs_counts.get('platform_top_rows', 0)} 行", "#2dd4bf"),
        ("stat-observed.svg", str(obs_counts.get("identities", 0)), "观察池身份",
         f"Top-100 + 定向 {obs_counts.get('targeted_rows', 0)}；仅元数据", "#60a5fa"),
        ("stat-published.svg", str(len(pub_items)), "已发布源码候选",
         "high_quality_candidate；四门禁通过", "#fbbf24"),
        ("stat-domains.svg", str(len(domain_order)), "领域",
         f"教育 {len((domains.get('education') or {}).get('subcategories') or [])} 主类 · 科研 {len((domains.get('research') or {}).get('subcategories') or [])} 子类", "#a78bfa"),
    ]
    for filename, value, label, sub, accent in cards:
        body = [
            '<rect width="260" height="112" rx="16" fill="#0f1d2e" stroke="#22344a"/>',
            f'<rect x="0" y="0" width="6" height="112" rx="3" fill="{accent}"/>',
            _svg_text(22, 52, value, size=38, fill="#ffffff", weight=700),
            _svg_text(22, 77, label, size=13, fill="#a9bacd", weight=600),
            _svg_text(22, 98, sub, size=10, fill="#71849a"),
        ]
        _write_svg(filename, "\n".join(body), 260, 112, label)

    # 3) Top-10 global leaderboard chart
    top = [
        '<rect width="1200" height="600" rx="22" fill="#0d1a2b"/>',
        '<circle cx="1110" cy="20" r="190" fill="#38bdf8" opacity="0.06"/>',
        _svg_text(34, 45, "全平台总榜 Top 10", size=26, fill="#ffffff", weight=700),
        _svg_text(34, 70, "跨平台出现 30% · 平台名次 25% · 平台内热度 20% · 更新 15% · 权威 10%", size=12, fill="#93a4b8"),
        _svg_text(1166, 45, "不是质量分 / Bench", size=12, fill="#fca5a5", anchor="end"),
    ]
    for i, item in enumerate(global_items[:10]):
        y = 98 + i * 48
        rank = int(item.get("global_rank") or (i + 1))
        if rank == 1:
            badge, badge_fill = "#101827", "#f6c453"
        elif rank == 2:
            badge, badge_fill = "#101827", "#cbd5e1"
        elif rank == 3:
            badge, badge_fill = "#101827", "#d59a72"
        else:
            badge, badge_fill = "#dbeafe", "#1a2d43"
        score = float(item.get("global_signal_score") or 0.0)
        bar_w = max(10.0, min(360.0, score * 360.0))
        dom = str(item.get("domain") or "unsorted")
        cov = int(item.get("global_cross_platform_count") or 0)
        top.extend([
            f'<circle cx="32" cy="{y + 18}" r="13" fill="{badge_fill}"/>',
            _svg_text(32, y + 23, str(rank), size=12, fill=badge, weight=700, anchor="middle"),
            _svg_text(56, y + 23, _short(item.get("display_name") or "skill", 30), size=14, fill="#f1f5f9", weight=600),
            _svg_text(402, y + 23, _short(item.get("domain_label") or "待分类", 13), size=11, fill=SVG_DOMAIN_FG.get(dom, "#94a3b8")),
            f'<rect x="575" y="{y + 11}" width="360" height="10" rx="5" fill="#17283c"/>',
            f'<rect x="575" y="{y + 11}" width="{bar_w:.1f}" height="10" rx="5" fill="{DOMAIN_COLORS.get(dom, "#2dd4bf")}" opacity="0.92"/>',
            _svg_text(946, y + 22, f"{score:.3f}", size=12, fill="#dbeafe", anchor="end"),
            _svg_text(1030, y + 22, "覆盖", size=10, fill="#71849a"),
        ])
        for dot in range(4):
            fill = "#34d399" if dot < cov else "#263a52"
            top.append(f'<circle cx="{1071 + dot * 14}" cy="{y + 17}" r="4" fill="{fill}"/>')
        top.append(_svg_text(1140, y + 22, f"{cov}/4", size=11, fill="#cbd5e1", anchor="end"))
        if i < 9:
            top.append(f'<line x1="20" y1="{y + 36}" x2="1180" y2="{y + 36}" stroke="#1c2e44" stroke-width="1"/>')
    _write_svg("top-global.svg", "\n".join(top), 1200, 600, "全平台总榜前 10 名")

    # 4) Domain distribution chart
    obs_domains = (obs_counts.get("domain_counts") or {})
    glob_domains = (obs_counts.get("global_domain_counts") or {})
    max_obs = max([int(obs_domains.get(d, 0)) for d in domain_order] + [1])
    domain_svg = [
        '<rect width="1200" height="600" rx="22" fill="#0d1a2b"/>',
        _svg_text(34, 45, "9 个领域：观察池 vs 全平台总榜", size=26, fill="#ffffff", weight=700),
        _svg_text(34, 70, "观察池包含 Top-100 与教育定向；总榜只看 4 平台 Top-100", size=12, fill="#93a4b8"),
        '<circle cx="842" cy="40" r="5" fill="#2dd4bf"/>',
        _svg_text(854, 45, "观察池身份", size=12, fill="#cbd5e1"),
        '<circle cx="956" cy="40" r="5" fill="#fbbf24"/>',
        _svg_text(968, 45, "全平台总榜", size=12, fill="#cbd5e1"),
    ]
    for i, domain in enumerate(domain_order):
        y = 98 + i * 52
        obs = int(obs_domains.get(domain, 0))
        glob = int(glob_domains.get(domain, 0))
        obs_w = max(0.0, obs / max_obs * 680.0)
        glob_w = max(0.0, glob / max_obs * 680.0)
        label = (domains.get(domain) or {}).get("label") or domain
        domain_svg.extend([
            f'<rect x="30" y="{y + 12}" width="10" height="22" rx="5" fill="{DOMAIN_COLORS.get(domain, "#2dd4bf")}"/>',
            _svg_text(50, y + 28, label, size=14, fill="#e2e8f0", weight=600),
            f'<rect x="218" y="{y + 9}" width="680" height="11" rx="5.5" fill="#17283c"/>',
            f'<rect x="218" y="{y + 9}" width="{obs_w:.1f}" height="11" rx="5.5" fill="#2dd4bf"/>',
            f'<rect x="218" y="{y + 25}" width="680" height="11" rx="5.5" fill="#17283c"/>',
            f'<rect x="218" y="{y + 25}" width="{glob_w:.1f}" height="11" rx="5.5" fill="#fbbf24"/>',
            _svg_text(918, y + 19, f"观察 {obs}", size=12, fill="#99f6e4"),
            _svg_text(918, y + 36, f"总榜 {glob}", size=12, fill="#fde68a"),
        ])
    domain_svg.append(_svg_text(34, 590, f"unsorted {obs_counts.get('unsorted', 0)} 个（{float(obs_counts.get('unsorted_rate') or 0):.2%}）不硬塞 · 不设 general 领域", size=11, fill="#7f91a6"))
    _write_svg("domain-distribution.svg", "\n".join(domain_svg), 1200, 600, "9 个领域的观察池与全平台总榜分布")

    # 5) Education subcategory chart
    edu = (domains.get("education") or {}).get("subcategories") or []
    # Recompute from items to avoid relying on a derived field.
    sub_pub = Counter(str(i.get("subcategory") or "") for i in pub_items)
    sub_obs = Counter(str(i.get("subcategory") or "") for i in (observed.get("items") or []) if i.get("domain") == "education")
    max_pub = max([sub_pub.get(s.get("id"), 0) for s in edu] + [1])
    edu_svg = [
        '<rect width="1200" height="600" rx="22" fill="#0d1a2b"/>',
        _svg_text(34, 45, "教育 10 主类 · 已发布候选分布", size=26, fill="#ffffff", weight=700),
        _svg_text(34, 70, "按主导交付物分类；科研教学归 research_teaching；通用科研另设 research 领域", size=12, fill="#93a4b8"),
        _svg_text(1166, 45, f"共 {len(pub_items)} 条 high_quality_candidate", size=12, fill="#fde68a", anchor="end"),
    ]
    for i, sub in enumerate(edu):
        sid = str(sub.get("id") or "")
        label = str(sub.get("label") or sid)
        y = 98 + i * 45
        count = int(sub_pub.get(sid, 0))
        observed_count = int(sub_obs.get(sid, 0))
        bar_w = max(0.0, count / max_pub * 690.0) if count else 0.0
        edu_svg.extend([
            _svg_text(34, y + 21, _short(label, 17), size=13, fill="#e2e8f0"),
            f'<rect x="266" y="{y + 9}" width="690" height="12" rx="6" fill="#17283c"/>',
            f'<rect x="266" y="{y + 9}" width="{bar_w:.1f}" height="12" rx="6" fill="#2dd4bf"/>',
            _svg_text(972, y + 21, f"{count} 条", size=12, fill="#99f6e4", weight=600),
            _svg_text(1042, y + 21, f"观察 {observed_count}", size=11, fill="#94a3b8"),
        ])
    edu_svg.append(_svg_text(34, 586, "未设 general 子类；跨领域只打 also_general 标签", size=11, fill="#7f91a6"))
    _write_svg("education-categories.svg", "\n".join(edu_svg), 1200, 600, "教育 10 主类的已发布候选分布")

    # 6) History summary card
    history = history or {}
    hsnaps = history.get("snapshots") or []
    hcounts = history.get("counts") or {}
    hist = [
        '<rect width="1200" height="270" rx="22" fill="#0d1a2b"/>',
        _svg_text(34, 43, "历史趋势 · 真实每日快照", size=25, fill="#ffffff", weight=700),
        _svg_text(34, 68, "每个 UTC 日取最新完整 4 平台快照 · 无历史点不插值 · 不是质量分", size=12, fill="#93a4b8"),
    ]
    if len(hsnaps) > 1:
        hist.extend([
            _svg_text(34, 108, f"当前 {hcounts.get('current_identities', 0)} 个身份 · 上一快照 {hcounts.get('previous_identities', 0)} 个", size=13, fill="#dbeafe", weight=600),
            _svg_text(34, 132, "快照日期与身份数", size=10, fill="#71849a"),
        ])
        xs = [62, 172, 282]
        for i, snap in enumerate(hsnaps[:3]):
            x = xs[i] if i < len(xs) else 62 + i * 110
            hist.append(f'<rect x="{x}" y="148" width="82" height="70" rx="10" fill="#ffffff" opacity="0.06" stroke="#ffffff" stroke-opacity="0.1"/>')
            hist.append(_svg_text(x + 41, 173, str(snap.get("identities", 0)), size=20, fill="#ffffff", weight=700, anchor="middle"))
            hist.append(_svg_text(x + 41, 193, str(snap.get("day", ""))[5:], size=10, fill="#8caebe", anchor="middle"))
        hist.extend([
            f'<rect x="40" y="234" width="100" height="26" rx="13" fill="#0f766e" opacity="0.24"/>',
            _svg_text(90, 252, f"NEW {hcounts.get('new', '—')}", size=11, fill="#5eead4", weight=700, anchor="middle"),
            f'<rect x="152" y="234" width="98" height="26" rx="13" fill="#14532d" opacity="0.45"/>',
            _svg_text(201, 252, f"UP {hcounts.get('up', '—')}", size=11, fill="#86efac", weight=700, anchor="middle"),
            f'<rect x="262" y="234" width="112" height="26" rx="13" fill="#7f1d1d" opacity="0.42"/>',
            _svg_text(318, 252, f"DOWN {hcounts.get('down', '—')}", size=11, fill="#fca5a5", weight=700, anchor="middle"),
            f'<rect x="386" y="234" width="120" height="26" rx="13" fill="#334155" opacity="0.6"/>',
            _svg_text(446, 252, f"REMOVED {hcounts.get('removed', '—')}", size=11, fill="#cbd5e1", weight=700, anchor="middle"),
        ])
        movers = [x for x in (global_board.get("items") or []) if x.get("is_new") or (x.get("rank_change") or 0) != 0]
        movers.sort(key=lambda x: (0 if x.get("is_new") else 1, -abs(int(x.get("rank_change") or 0)), str(x.get("display_name") or "").casefold()))
        hist.extend([
            '<line x1="590" y1="92" x2="590" y2="258" stroke="#22344a"/>',
            _svg_text(620, 104, "当前快照变动较大的条目", size=11, fill="#93a4b8", weight=600),
        ])
        for i, item in enumerate(movers[:5]):
            y = 128 + i * 27
            name = _short(item.get("display_name") or "skill", 33)
            hist.append(_svg_text(620, y, name, size=12, fill="#e2e8f0"))
            if item.get("is_new"):
                badge = "NEW"
                color = "#5eead4"
            else:
                change = int(item.get("rank_change") or 0)
                badge = ("▲" + str(change)) if change > 0 else ("▼" + str(abs(change)))
                color = "#86efac" if change > 0 else "#fca5a5"
            hist.append(_svg_text(1138, y, badge, size=11, fill=color, weight=700, anchor="end"))
    else:
        hist.append(_svg_text(34, 130, "当前仅有一期快照，后续周期会自动累计真实趋势。", size=15, fill="#dbeafe"))
    _write_svg("history-summary.svg", "\n".join(hist), 1200, 270, "真实每日快照历史趋势摘要")

    # 7) Favicon
    favicon = [
        '<rect width="64" height="64" rx="15" fill="#0b2537"/>',
        '<rect x="14" y="15" width="36" height="8" rx="4" fill="#2dd4bf"/>',
        '<rect x="14" y="28" width="25" height="8" rx="4" fill="#93c5fd"/>',
        '<rect x="14" y="41" width="32" height="8" rx="4" fill="#fbbf24"/>',
    ]
    _write_svg("favicon.svg", "\n".join(favicon), 64, 64, "InnoSkillHub")


def render_readme(published: dict, observed: dict, global_board: dict, taxonomy: dict, config: dict, metrics: dict, compatibility: dict, history: dict | None = None) -> str:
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
    cross = obs_counts.get("global_cross_platform_counts") or {}
    frontmatter_items = [i for i in pub_items if i.get("license_status") == "frontmatter_declared"]
    frontmatter_note = "、".join(f"`{md(i.get('slug') or i.get('display_name'))}`" for i in frontmatter_items) or "无"
    history = history or {}
    snapshots = history.get("snapshots") or []
    hcounts = history.get("counts") or {}
    first_day = snapshots[0].get("day") if snapshots else None
    last_day = snapshots[-1].get("day") if snapshots else None
    if len(snapshots) > 1:
        history_line = (
            f"历史趋势基于 **{len(snapshots)}** 个真实每日快照（{first_day} → {last_day}）："
            f"较上一快照新上榜 **{hcounts.get('new') if hcounts.get('new') is not None else '—'}**、"
            f"上升 **{hcounts.get('up') if hcounts.get('up') is not None else '—'}**、"
            f"下降 **{hcounts.get('down') if hcounts.get('down') is not None else '—'}**、"
            f"下榜 **{hcounts.get('removed') if hcounts.get('removed') is not None else '—'}**。"
        )
    else:
        history_line = "历史趋势需要至少两个每日快照，当前仅有一期；后续周期会自动累计。"

    lines = [
        '<div align="center">',
        '  <img src="docs/assets/hero-banner.svg" alt="InnoSkillHub 全领域 Skill 总榜与开源目录" width="100%">',
        '</div>',
        '',
        '<p align="center">',
        f'  <a href="{pages.rstrip("/")}/search/"><b>在线搜索与总榜</b></a> · '
        '<a href="docs/ranking.md">权重口径</a> · '
        '<a href="docs/discovery.md">发现池说明</a> · '
        '<a href="docs/license-policy.md">许可政策</a> · '
        '<a href="catalog/global-leaderboard.json">总榜 JSON</a>',
        '</p>',
        '',
        f"> [!NOTE]",
        f"> 数据批次 `{run_id}` · 最近更新 `{generated}`。这是抓取/筛选/展示目录，**不是质量评分/Bench**；已发布状态只到 `high_quality_candidate`，本阶段 0 次 LLM rubric/judge、0 次候选代码执行。",
        '',
        '<p align="center">',
        f'  <img src="docs/assets/stat-global.svg" width="210" alt="{obs_counts.get("global_leaderboard_identities", 0)} 个全平台总榜身份">',
        f'  <img src="docs/assets/stat-observed.svg" width="210" alt="{obs_counts.get("identities", 0)} 个观察池身份">',
        f'  <img src="docs/assets/stat-published.svg" width="210" alt="{len(pub_items)} 个已发布源码候选">',
        f'  <img src="docs/assets/stat-domains.svg" width="210" alt="9 个领域，教育 10 主类，科研 9 子类">',
        '</p>',
        '',
        "## 三句话看懂",
        '',
        "- **全平台总榜**：看 4 个平台 Top-100 里“谁同时上榜、名次如何、平台内热度如何”。跨平台出现是强信号，但**不同作者同名不合并**。",
        f"- **观察池**：看平台上都抓到了什么，包含 {obs_counts.get('targeted_rows', 0)} 条教育定向；只有元数据与来源链接，未跑源码门禁、不复制源码。",
        "- **已发布候选**：过了规范/许可/安全/静态四门禁、且许可允许再分发的 `high_quality_candidate`，才公开源码并保留来源、版本和许可证。",
        '',
        "## 三层数据，不要混在一起",
        '',
        "| 层级 | 数量 | 里面有什么 | 源码 | 门禁 |",
        "|---|---:|---|---|---|",
        f"| **全平台总榜** | **{obs_counts.get('global_leaderboard_identities', 0)}** 个身份 | 4 平台 Top-100（{obs_counts.get('platform_top_rows', 0)} 条原始行）按严格身份聚合；看跨平台、名次、热度、更新和权威 | 不发布 | `not_evaluated` |",
        f"| **观察池** | **{obs_counts.get('identities', 0)}** 个身份 | Top-100 + 教育定向 {obs_counts.get('targeted_rows', 0)} 条；只保留元数据/来源链接 | 不发布 | `not_evaluated` |",
        f"| **已发布候选** | **{len(pub_items)}** 条 | 四门禁通过且许可允许再分发；状态固定 `high_quality_candidate` | 仅第三类开源源 | 四门禁通过 |",
        '',
        "```mermaid",
        "flowchart LR",
        f'    A["4 平台 Top-100<br/>{obs_counts.get("platform_top_rows", 0)} 条原始行"] --> C["严格身份合并<br/>{obs_counts.get("global_leaderboard_identities", 0)} 个身份"]',
        f'    B["教育定向 {obs_counts.get("targeted_rows", 0)} 条"] --> D["观察池<br/>{obs_counts.get("identities", 0)} 个身份"]',
        '    C --> E["全平台总榜"]',
        '    C --> D',
        '    D --> F["规则分类 / 去重 / 信号"]',
        '    F --> G{"spec / license / security / static"}',
        '    G -->|"通过且许可允许"| H["high_quality_candidate<br/>公开源码候选"]',
        '    G -->|"未通过或许可不清"| I["待核验 / 不发布源码"]',
        "```",
        '',
        "## 全平台总榜 Top 10",
        '',
        '<img src="docs/assets/top-global.svg" alt="全平台总榜 Top 10" width="100%">',
        '',
        f"跨平台分布：2 平台 **{cross.get('2', 0)}** 个、3 平台 **{cross.get('3', 0)}** 个、4 平台 **{cross.get('4', 0)}** 个。总榜不使用仓库 star，避免 monorepo 整仓 star 误导；也不按教育/教师加分。完整数据见 [`catalog/global-leaderboard.json`](catalog/global-leaderboard.json)，权重见 [`docs/ranking.md`](docs/ranking.md)。",
        '',
        "<details>",
        "<summary>Top 10 链接列表（点击展开）</summary>",
        "",
        "| # | Skill | 领域 / 子类 | 平台覆盖 | 最佳名次 | 信号 |",
        "|---:|---|---|---|---:|---:|",
    ]
    for item in global_items[:10]:
        name = md(item.get("display_name") or "skill")
        url = primary_source_url(item)
        name_cell = f"[{name}]({html.escape(url)})" if url else name
        best = item.get("best_rank")
        best_text = f"{best}（{PLATFORM_LABELS.get(str(item.get('best_rank_platform')), str(item.get('best_rank_platform')))}）" if best is not None else "—"
        lines.append(
            f"| {item.get('global_rank')} | {name_cell} | {md(item.get('domain_label') or '待分类')} / {md(item.get('subcategory_label') or '—')} | "
            f"{item.get('global_cross_platform_count', 0)}/4 · {md(platform_score_text(item, 2))} | {md(best_text)} | {item.get('global_signal_score', 0):.3f} |"
        )
    lines.extend([
        "",
        "</details>",
        "",
        "## 历史趋势与领域分榜",
        "",
        '<img src="docs/assets/history-summary.svg" alt="历史趋势摘要" width="100%">',
        "",
        history_line,
        "",
        "趋势来自真实的跨日 Top-100 快照，不用假曲线、不插值；表中 `NEW`、`▲/▼` 和 sparkline 都来自快照之间的排名变化。每个领域页是独立**领域分榜**：用同一套跨平台信号在该领域内排序（`domain_rank`），不改变全平台总榜。",
        "",
        "资料：[`catalog/history.json`](catalog/history.json)、[`docs/history-trends.md`](docs/history-trends.md)、[`catalog/domain-leaderboards.json`](catalog/domain-leaderboards.json)。",
        "",
        "## 9 个领域（每个都是独立分榜；不设 general 域）",
        "",
        '<img src="docs/assets/domain-distribution.svg" alt="9 个领域的观察池与全平台总榜分布" width="100%">',
        "",
        "| 领域 | 观察池 | 全平台总榜 | 已发布 | 子类 | 入口 |",
        "|---|---:|---:|---:|---:|---|",
    ])
    pub_domain_counts = domain_count_map(pub_items)
    for domain in domain_order:
        meta = domains.get(domain) or {}
        subcats = meta.get("subcategories") or []
        pub_count = pub_domain_counts.get(domain, 0)
        lines.append(
            f"| **{md(meta.get('label') or domain)}** | {(obs_counts.get('domain_counts') or {}).get(domain, 0)} | "
            f"{(obs_counts.get('global_domain_counts') or {}).get(domain, 0)} | {pub_count or '—'} | {len(subcats)} | "
            f"[`{domain}.md`](domains/{domain}.md) |"
        )
    lines.extend([
        "",
        f"证据不足的观察条目保持 `unsorted`：**{obs_counts.get('unsorted', 0)}** 个（{float(obs_counts.get('unsorted_rate') or 0):.2%}），不硬塞。跨领域能力只写 `also_general` 标签，不设 `general` 主类或通用 lane。",
        "",
        "> 点任一领域进入分榜：教育内科研看 `research_teaching`，通用科研在独立 `research` 分榜（再细分 9 个子类）；分榜不是质量分。",
        "",
        "## 教育专区：10 个主类",
        "",
        '<img src="docs/assets/education-categories.svg" alt="教育 10 主类的已发布候选分布" width="100%">',
        "",
        "教育里的科研教学归 `research_teaching`；通用科研单独归 `research` 领域。通用型 Skill 只打 `also_general` 标签，不单设类别。",
        "",
        "| 教育主类 | 已发布候选 | 观察池 | Top 候选 |",
        "|---|---:|---:|---|",
    ])
    for sub in (domains.get("education") or {}).get("subcategories") or []:
        sid, slabel = sub.get("id"), sub.get("label")
        pub_sub = [i for i in pub_items if i.get("subcategory") == sid]
        obs_sub = [i for i in obs_items if i.get("domain") == "education" and i.get("subcategory") == sid]
        top_text = "、".join(f"[{md(i.get('display_name') or i.get('slug'))}]({skill_link(i)})" for i in pub_sub[:3]) or "—"
        lines.append(f"| [{md(slabel)}](categories/{sid}.md) | {len(pub_sub)} | {len(obs_sub)} | {top_text} |")
    lines.extend([
        "",
        "分类页：[`categories/`](categories/README.md) · 教育领域页：[`domains/education.md`](domains/education.md)。",
        "",
        "## 科研：独立领域，9 个细分",
        "",
        "科研不再混在教育里，也不挤成一个“research”大桶：",
        "",
        "| 子类 | 中文 | 主要放什么 |",
        "|---|---|---|",
    ])
    for sub in (domains.get("research") or {}).get("subcategories") or []:
        sid = sub.get("id")
        lines.append(f"| `{sid}` | {md(sub.get('label'))} | {md(RESEARCH_SUBCATEGORY_HINTS.get(sid, '其他科研工作流'))} |")
    lines.extend([
        "",
        "入口：[`domains/research.md`](domains/research.md)。教育科研看 [`categories/research_teaching.md`](categories/research_teaching.md)。",
        "",
        "## 三类内容与许可",
        "",
        "| 类别 | 当前数量 | 展示 | 源码 | 标注 |",
        "|---|---:|---|---|---|",
    ])
    for key, meta in CLASS_META.items():
        lines.append(f"| **{meta['label']}** | {classes.get(key, 0)} | 使用场景 | {meta['source']} | **{meta['badge']}** |")
    lines.extend([
        "",
        f"> [!IMPORTANT]",
        f"> 第三类当前 {classes.get('open-source', 0)} 条，其中 {classes.get('open-source', 0) - len(frontmatter_items)} 条有独立 LICENSE 文件，{len(frontmatter_items)} 条是 `frontmatter_declared`（{frontmatter_note}：只在上游 `SKILL.md` frontmatter 声明 MIT，没有独立 LICENSE 文件，页面已明确标注，未伪造 LICENSE 文本）。",
        "> 第一类/第二类目前都是 0 条，等待明确授权内容；没有把第三方开源 Skill 硬塞进去。顶层 MIT `LICENSE` 只覆盖本项目自有脚本/文档，不重授权第三方源码。",
        "",
        "规则与模板：[`docs/license-policy.md`](docs/license-policy.md)、[`docs/templates/`](docs/templates/)、[`NOTICE.md`](NOTICE.md)。",
        "",
        "## 仓库里有什么",
        "",
        "| 目录/文件 | 用途 |",
        "|---|---|",
        f"| [`catalog/index.json`](catalog/index.json) | {len(pub_items)} 个已过四门禁的 `high_quality_candidate` |",
        f"| [`catalog/observed.json`](catalog/observed.json) | {obs_counts.get('identities', 0)} 个观察身份（无源码、未门禁） |",
        "| [`catalog/global-leaderboard.json`](catalog/global-leaderboard.json) | 全平台总榜（4×Top-100，严格身份聚合，含历史趋势字段） |",
        "| [`catalog/history.json`](catalog/history.json) | 真实每日快照、趋势计数与下榜记录 |",
        "| [`catalog/domain-leaderboards.json`](catalog/domain-leaderboards.json) | 9 个领域 + unsorted 的领域分榜（domain_rank） |",
        "| [`catalog/taxonomy.json`](catalog/taxonomy.json) | 9 个领域、教育 10 主类、科研 9 子类 |",
        "| [`catalog/ranking-config.json`](catalog/ranking-config.json) | 总榜权重 + 已发布教育候选权重 |",
        "| [`domains/`](domains/README.md) | 9 个领域页 |",
        "| [`categories/`](categories/README.md) | 教育 10 主类页 |",
        f"| [`skills/`](skills/README.md) | 第一/二/三类内容；目前只有第三类 {classes.get('open-source', 0)} 条有源码 |",
        "| [`docs/search/index.html`](docs/search/index.html) | GitHub Pages 在线搜索/总榜/领域分榜/筛选页 |",
        "| [`docs/history-trends.md`](docs/history-trends.md) | 历史趋势与领域分榜口径 |",
        "| [`docs/data/details/`](docs/data/details/) | 按领域懒加载的完整观察元数据（首屏不加载） |",
        "| [`scripts/build_display.py`](scripts/build_display.py) | 重建 README、领域页、分类页、榜单、图表和页面数据 |",
        "| [`scripts/validate_catalog.py`](scripts/validate_catalog.py) | 发布前 fail-closed 校验 |",
        "",
        "## 自动更新与边界",
        "",
        "- 私有爬虫 `InnoAgent-SkillHarvest` 完成 4 平台 Top-100 + 教育定向、回源、四门禁、去重和分类后，导出 `catalog/` 与合规源码。",
        "- 本仓库 `scripts/build_display.py` 定期重建展示、SVG 图表和搜索数据；`scripts/validate_catalog.py` 在每次 push 时校验。",
        "- **ModelScope** 没有官方下载量榜：本批按公开目录扫描（`89,612/89,626`，99.98%）本地按下载量排序，明确标注“非官方榜”，14 条无分类项未覆盖。",
        "- **Skills.sh** 使用公开 `/api/skills/all-time/` 接口获取 Top-100；旧 `/api/v1/skills` 401 不作为本轮数据来源。",
        "- 仓库 star 与平台安装/下载量分开；跨平台指标不简单相加；同名不同作者不合并。",
        "- **本阶段未做质量评分/Bench**：0 次 LLM rubric/adapter/B/S/judge、0 次候选代码执行、0 外部模型 token。",
        "",
        "更多说明：[`docs/usage.md`](docs/usage.md) · [`docs/ranking.md`](docs/ranking.md) · [`docs/discovery.md`](docs/discovery.md) · [`docs/history-trends.md`](docs/history-trends.md) · [`docs/license-policy.md`](docs/license-policy.md) · [`docs/design-research.md`](docs/design-research.md) · [`docs/compatibility.md`](docs/compatibility.md)",
        "",
    ])
    return "\n".join(lines)


def trend_mark(item: dict, *, domain: bool = False) -> str:
    if domain:
        change = item.get("domain_rank_change")
        is_new = item.get("domain_is_new")
        trend = item.get("domain_trend")
    else:
        change = item.get("rank_change")
        is_new = item.get("is_new")
        trend = item.get("trend")
    if is_new or trend == "new":
        return "NEW"
    if change is None:
        return "—"
    if change > 0:
        return f"▲{change}"
    if change < 0:
        return f"▼{abs(change)}"
    return "–"


def render_domain(domain: str, taxonomy: dict, observed: dict, published: dict, history: dict | None = None) -> str:
    meta = (taxonomy.get("domains") or {}).get(domain) or {}
    label = meta.get("label") or domain
    history = history or {}
    obs_items = [i for i in (observed.get("items") or []) if i.get("domain") == domain]
    pub_items = sorted_published([i for i in (published.get("items") or []) if i.get("domain") == domain])
    obs_items = sorted(obs_items, key=lambda x: (
        x.get("domain_rank") if x.get("domain_rank") is not None else 9999,
        0 if x.get("in_global_leaderboard") else 1,
        -(x.get("global_signal_score") or 0.0),
        str(x.get("display_name") or "").casefold(),
    ))
    subcats = meta.get("subcategories") or []
    snapshots = history.get("snapshots") or []
    domain_history = (history.get("domain_counts") or {}).get(domain) or {}
    lines = [
        f"# {label}分榜",
        "",
        f"> 返回总览：[README](../README.md) · 全部领域：[domains/README.md](README.md) · 全平台总榜：[`catalog/global-leaderboard.json`](../catalog/global-leaderboard.json)",
        "",
        meta.get("description") or "",
        "",
        "> 这是**领域分榜**：用同一套跨平台信号在本领域内排序（`domain_rank`），不改变全平台总榜，也不是质量分。观察池只展示元数据，未跑源码门禁、不发布源码。",
        "",
        f"- 观察池：**{len(obs_items)}** 条（全平台总榜命中 {sum(1 for x in obs_items if x.get('in_global_leaderboard'))} 条）",
        f"- 已发布源码候选：**{len(pub_items)}** 条",
        f"- 子类：{len(subcats)} 个",
    ]
    if len(snapshots) > 1:
        lines.append(
            f"- 历史趋势：{len(snapshots)} 个每日快照；上一期新上榜 **{domain_history.get('new', 0)}**、上升 **{domain_history.get('up', 0)}**、下降 **{domain_history.get('down', 0)}**"
        )
    lines.extend([
        "",
        "## 子类",
        "",
        "| 子类 | 观察池 | 全平台总榜 | 已发布候选 |",
        "|---|---:|---:|---:|",
    ])
    for sub in subcats:
        sid, slabel = sub["id"], sub["label"]
        o = sum(1 for i in obs_items if i.get("subcategory") == sid)
        g = sum(1 for i in obs_items if i.get("subcategory") == sid and i.get("in_global_leaderboard"))
        p = sum(1 for i in pub_items if i.get("subcategory") == sid)
        cell = f"[{md(slabel)}](../categories/{sid}.md)" if domain == "education" else md(slabel)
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
            lines.append(
                f"| [{md(item.get('display_name') or item.get('slug'))}](../{skill_link(item)}) | {md(item.get('subcategory_label') or '')} | "
                f"{md(license_status_pill(item))} | {item.get('published_signal_score', 0):.3f} |"
            )

    lines.extend([
        "",
        "## 领域分榜",
        "",
        "| 分榜 # | Skill | 子类 | 平台 / 名次 | 跨平台 | 信号 | 趋势 | 来源 |",
        "|---:|---|---|---|---:|---:|---|---|",
    ])
    for item in obs_items[:100]:
        name = md(item.get("display_name") or "skill")
        url = primary_source_url(item)
        name_cell = f"[{name}]({html.escape(url)})" if url else name
        score = f"{item.get('global_signal_score'):.3f}" if item.get("global_signal_score") is not None else "—"
        rank = f"#{item.get('domain_rank')}" if item.get("domain_rank") is not None else "—"
        trend = trend_mark(item, domain=True)
        lines.append(
            f"| {rank} | {name_cell} | {md(item.get('subcategory_label') or '待分类')} | {md(platform_score_text(item, 3))} | "
            f"{item.get('cross_platform_count', 0)}/4 | {score} | {trend} | {md(source_short(item))} |"
        )
    if not obs_items:
        lines.append("| — | 暂无观察条目 | — | — | — | — | — | — |")
    if len(obs_items) > 100:
        lines.extend(["", f"> 仅展示分榜前 100 条；完整数据见 [`catalog/domain-leaderboards.json`](../catalog/domain-leaderboards.json) 和 [`catalog/observed.json`](../catalog/observed.json)。"])
    lines.extend([
        "",
        "> 趋势为真实每日快照之间的 `domain_rank` 变化（`NEW` / `▲n` / `▼n` / `–`）；定向发现、未进入全平台 Top-100 的条目不强行计算排名。",
    ])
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


def render_ranking(config: dict, global_board: dict, published: dict, observed: dict, history: dict | None = None) -> str:
    gw = (config.get("global_leaderboard") or {}).get("weights") or {}
    pw = (config.get("published_candidate_board") or {}).get("weights") or {}
    gdefs = (config.get("global_leaderboard") or {}).get("definitions") or {}
    pdefs = (config.get("published_candidate_board") or {}).get("definitions") or {}
    global_items = global_board.get("items") or []
    pub_items = sorted_published(published.get("items") or [])
    obs_counts = observed.get("counts") or {}
    history = history or {}
    snapshots = history.get("snapshots") or []
    hcounts = history.get("counts") or {}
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
        "**为什么只有一个总榜权重：** 不按领域强行调权重；9 个领域页共用同一套跨平台信号，并各自计算领域分榜 `domain_rank`，只有已发布教育候选榜单独使用教育交付物分量，且不参与全平台总榜。",
        "",
        "### 跨平台身份匹配规则（保守，但该合并的合并）",
        "",
        "1. 同 GitHub `repo` + 同 `repo_path`/skill slug；",
        "2. 同 GitHub `repo` + 同 Skill 名称（允许平台 slug 改名，例如 `remotion` 与 `remotion-best-practices`）；",
        "3. 同发布者 + 同平台 skill slug（包括 SkillHub `clawhub_*` 镜像账号）；",
        "4. 同平台原生 ID（仅合并同一平台 Top-100 与定向搜索的同一条目；同 slug 不同作者不合并）；",
        "5. ModelScope 的 `source_developer` / `raw_identity` 和 Skills.sh 的 repo/upstream_source 用于回源匹配；",
        "6. **绝不按名称单独合并**。没有 repo、发布者或原生映射的同名条目保留为不同身份，并在页面提示同名数量。",
        "",
        "### 历史趋势与领域分榜",
        "",
        ("历史趋势来自 " + str(len(snapshots)) + " 个真实每日快照（每个 UTC 日取最新完整 4 平台快照；当前日使用当前 run）。"
         + f"当前日较上一快照：新上榜 **{hcounts.get('new') if hcounts.get('new') is not None else '—'}**、上升 **{hcounts.get('up') if hcounts.get('up') is not None else '—'}**、下降 **{hcounts.get('down') if hcounts.get('down') is not None else '—'}**、下榜 **{hcounts.get('removed') if hcounts.get('removed') is not None else '—'}**。"
         if len(snapshots) > 1 else
         "当前只有一期快照，历史趋势待后续周期累计；不会用假曲线补历史。"),
        "",
        "- `history`：每个当前身份在每日快照中的 `rank` / `domain_rank` / `score` / `coverage` 序列，只含真实观测点。",
        "- `rank_change` / `domain_rank_change`：上一快照名次 − 当前名次；正数=上升，负数=下降；`is_new` 表示上一快照不在榜。",
        "- `domain_rank`：同领域内的独立分榜排名；不改变全平台总榜，也不改变分数。",
        "- 每日快照选择、快照清单和注意事项见 [`docs/history-trends.md`](../docs/history-trends.md) 与 [`catalog/history.json`](../catalog/history.json)。",
        "- 修改总榜权重后需要重新导出才能重算历史趋势；`build_display.py` 只重算当前分数，不会伪造历史。",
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


def render_discovery(observed: dict, global_board: dict, taxonomy: dict, history: dict | None = None) -> str:
    counts = observed.get("counts") or {}
    global_items = global_board.get("items") or []
    domains = taxonomy.get("domains") or {}
    history = history or {}
    snapshots = history.get("snapshots") or []
    hcounts = history.get("counts") or {}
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
        "## 历史快照",
        "",
        ("当前共有 **" + str(len(snapshots)) + "** 个真实每日快照；上一快照新上榜 **" + str(hcounts.get('new') if hcounts.get('new') is not None else '—') + "**、下榜 **" + str(hcounts.get('removed') if hcounts.get('removed') is not None else '—') + "**。策略：" + str(history.get('policy') or '待累计') + "。"
         if snapshots else "当前只有一期快照，历史趋势待后续周期累计。"),
        "",
        "| 日期 | 快照 run | 平台行 | 身份数 | 当前 |",
        "|---|---|---:|---:|---|",
    ]
    for snap in snapshots:
        lines.append(f"| {md(snap.get('day'))} | `{md(snap.get('run_id'))}` | {snap.get('platform_rows', 0)} | {snap.get('identities', 0)} | {'是' if snap.get('is_current') else '否'} |")
    if not snapshots:
        lines.append("| — | — | — | — | — |")
    lines.extend([
        "",
        f"> {md(history.get('caveat') or '按真实快照计算，不插值、不按同名单独合并。')}",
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
    ])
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
        "- 跨平台身份严格匹配，但该合并的有证据条目会合并（含 repo+同名）；不同作者的同名 Skill 不合并。当前小跑没有 4/4 平台身份。",
        "- Skills.sh 本轮已能通过公开 `/api/skills/all-time/` 接口取得 Top-100；早期 `/api/v1/skills` 的 401 不再作为本轮阻塞。",
        "- 发现池只是一轮小跑；后续 4×500 扩量需要先汇报后再跑。",
        "",
    ])
    return "\n".join(lines)


def render_history_doc(history: dict, taxonomy: dict) -> str:
    history = history or {}
    snapshots = history.get("snapshots") or []
    counts = history.get("counts") or {}
    domains = taxonomy.get("domains") or {}
    lines = [
        "# 历史趋势与领域分榜",
        "",
        "本页解释 `catalog/history.json`、条目中的 `history`/`rank_change`/`domain_rank` 字段，以及搜索页的趋势列和领域分榜。**它不是质量评分/Bench。**",
        "",
        "## 快照策略",
        "",
        "- 每个 UTC 日只取最新完整 4 平台快照；平台行数必须与当前快照一致；当前日固定使用当前 run；不会把同日多次 smoke/refresh 混成多个趋势点。",
        "- 只选择与当前快照平台行数相同的历史快照（当前为 4 平台 × Top-100）。",
        "- 没有历史点时保持缺席，不插值、不生成假 sparkline。",
        "- 平台榜单本身、采集修复和回源变化都会反映到真实趋势里；趋势不是对“模型质量”的评价。",
        "",
        "## 本次快照",
        "",
        "| 日期 | 快照 run | as_of | 平台行 | 身份数 | 当前 |",
        "|---|---|---|---:|---:|---|",
    ]
    for snap in snapshots:
        lines.append(
            f"| {md(snap.get('day'))} | `{md(snap.get('run_id'))}` | `{md(snap.get('as_of'))}` | "
            f"{snap.get('platform_rows', 0)} | {snap.get('identities', 0)} | {'是' if snap.get('is_current') else '否'} |"
        )
    if not snapshots:
        lines.append("| — | — | — | — | — | — |")
    lines.extend([
        "",
        "## 当前变化",
        "",
        f"- 当前身份：**{counts.get('current_identities', 0)}** · 上一快照身份：**{counts.get('previous_identities', '—')}**",
        f"- 新上榜：**{counts.get('new', '—')}** · 下榜：**{counts.get('removed', '—')}**",
        f"- 上升：**{counts.get('up', '—')}** · 下降：**{counts.get('down', '—')}** · 持平：**{counts.get('flat', '—')}**",
        f"- 覆盖增加：**{counts.get('coverage_up', 0)}** · 覆盖减少：**{counts.get('coverage_down', 0)}** · 覆盖持平：**{counts.get('coverage_flat', 0)}**",
        "",
        "## 字段口径",
        "",
        "- `history`：每个当前身份在每日快照中的紧凑序列：`day`、`present`、`rank`（全平台名次）、`domain_rank`（领域分榜名次）、`score`（信号分）、`coverage`（出现平台数）。",
        "- `previous_rank` / `rank_change`：上一快照全榜名次与 `上一快照名次 - 当前名次`；正数=上升，负数=下降。",
        "- `is_new`：上一快照不在榜（不是“第一次被采集”，而是“相对上一快照新上榜”）。",
        "- `previous_coverage` / `coverage_change`：跨平台出现数变化。",
        "- `domain_rank` / `domain_previous_rank` / `domain_rank_change` / `domain_is_new` / `domain_trend`：领域分榜的同类字段；仅在实际领域中计算，`unsorted` 不强行分榜。",
        "- `appeared_in_snapshots`、`first_seen_day`：当前身份在本次窗口内出现过的快照数与最早日期。",
        "- `platform_rank_changes`：各平台上次/本次榜单名次与变化（详情抽屉显示）。",
        "",
        "## 领域分榜",
        "",
        "搜索页的“领域分榜”和 `domains/<domain>.md` 使用 `domain_rank`：",
        "",
        "- 领域内使用与全平台总榜**相同的抓取信号口径**，只是只在当前领域内排序；不另外编造领域权重。",
        "- 教育领域仍有 10 个主类，教育科研在 `research_teaching`；通用科研在独立 `research` 分榜的 9 个子类中。",
        "- 领域分榜包含观察池中的 Top-100 与教育定向条目；只有进入全平台 Top-100 的条目才有历史趋势，定向-only 条目显示 `—`。",
        "- 领域分榜不是质量分，也不改变全平台总榜名次。",
        "",
        "## 与全平台总榜的关系",
        "",
        "- 全平台总榜：`catalog/global-leaderboard.json`，`global_rank` 与 `global_signal_score`。",
        "- 领域分榜：`catalog/domain-leaderboards.json` 与 `domains/<domain>.md`，`domain_rank`。",
        "- 已发布教育候选：`catalog/index.json` / `catalog/leaderboard.json`，状态只到 `high_quality_candidate`，不参与总榜历史趋势。",
        "",
        f"> {md(history.get('caveat') or '历史只来自真实快照，不插值、不按同名合并。')}",
        "",
        "## 边界",
        "",
        "- 本阶段不跑 LLM rubric、adapter、B/S、judge、Bench，不计算最终质量分。",
        "- 修改总榜权重后，需要重新导出才能重算历史趋势；`scripts/build_display.py` 不会伪造历史重算。",
        "- 4×500 扩量前先检查快照体积；搜索页已把列表数据和按领域详情拆开懒加载。",
        "",
    ])
    return "\n".join(lines).rstrip() + "\n"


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
    """Compact list/search record for the Pages payload.

    Full descriptions and complete platform-entry details are loaded lazily
    from docs/data/details/<domain>.json when a row's drawer is opened.  This
    keeps the initial payload small enough for a future 4x500 crawl.
    """
    desc = str(item.get("description") or "")
    if len(desc) > 260:
        desc = desc[:259] + "…"
    entries = []
    for entry in item.get("platform_entries") or []:
        entries.append({
            k: entry.get(k) for k in (
                "platform", "platform_id", "owner", "source_developer", "source_url",
                "raw_rank", "search_rank", "downloads", "installs", "platform_stars", "sample_scopes",
            ) if k in entry
        })
    keys = (
        "id", "status", "display_name", "domain", "subcategory", "domain_label", "subcategory_label",
        "classification_status", "source_platforms", "global_platforms", "cross_platform_count",
        "global_cross_platform_count", "in_global_leaderboard", "best_rank", "best_rank_platform",
        "best_rank_metric", "global_rank", "domain_rank", "global_signal_score", "global_signal_components",
        "freshness_age_days", "match_basis", "match_confidence", "repo", "repo_path", "license_hints",
        "license_status", "gate_status", "has_source", "published_candidate_id", "published_path",
        "same_name_identity_count", "history", "previous_rank", "rank_change", "is_new", "trend",
        "previous_coverage", "coverage_change", "domain_previous_rank", "domain_rank_change",
        "domain_is_new", "domain_trend", "appeared_in_snapshots", "first_seen_day", "platform_rank_changes",
    )
    out = {k: item.get(k) for k in keys if k in item}
    out["description"] = desc
    out["platform_entries"] = entries
    out["has_detail"] = True
    return out


def detail_observed_projection(item: dict) -> dict:
    """Full observed record used by the lazy detail files."""
    out = dict(item)
    out.pop("normalized_name", None)
    # Keep descriptions bounded for browser rendering; upstream metadata can be
    # very long but the drawer does not need more than a few thousand chars.
    desc = str(out.get("description") or "")
    out["description"] = desc[:4000] + ("…" if len(desc) > 4000 else "")
    return out


def search_projection(published: dict, observed: dict, global_board: dict, taxonomy: dict, config: dict,
                      metrics: dict, compatibility: dict, history: dict | None = None) -> dict:
    history = history or {}
    history_payload = {
        k: history.get(k) for k in (
            "current_snapshot_id", "previous_snapshot_id", "previous_day", "has_history",
            "policy", "caveat", "snapshots", "counts", "domain_counts",
        ) if k in history
    }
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
            "history": metrics.get("history"),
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
        "history": history_payload,
        "data_files": {"search": "data/index.json", "details": "data/details/", "history": "catalog/history.json"},
        "compatibility": compatibility.get("items") or [],
    }


def write_search_data(published: dict, observed: dict, global_board: dict, taxonomy: dict, config: dict,
                      metrics: dict, compatibility: dict, history: dict) -> None:
    """Write compact search payload plus lazy per-domain detail files."""
    domain_order = list(taxonomy.get("domain_order") or [])
    detail_maps = {d: {} for d in domain_order + ["unsorted"]}
    for item in observed.get("items") or []:
        key = str(item.get("domain") or "unsorted")
        if key not in detail_maps:
            key = "unsorted"
        detail_maps[key][str(item.get("id"))] = detail_observed_projection(item)
    DETAILS_DIR.mkdir(parents=True, exist_ok=True)
    expected = {f"{d}.json" for d in detail_maps}
    for old in DETAILS_DIR.glob("*.json"):
        if old.name not in expected:
            old.unlink()
    for domain, mapping in detail_maps.items():
        write_json_compact(DETAILS_DIR / f"{domain}.json", mapping)
    write_json_compact(DATA_DIR / "index.json", search_projection(
        published, observed, global_board, taxonomy, config, metrics, compatibility, history,
    ))


def main() -> int:
    published = load_json(CATALOG / "index.json", {})
    observed = load_json(CATALOG / "observed.json", {})
    global_board = load_json(CATALOG / "global-leaderboard.json", {})
    taxonomy = load_json(CATALOG / "taxonomy.json", {})
    config = load_json(CATALOG / "ranking-config.json", {})
    compatibility = load_json(CATALOG / "compatibility.json", {"items": []})
    metrics = load_json(CATALOG / "metrics.json", {})
    history = load_json(CATALOG / "history.json", {})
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
    write_visual_assets(published, observed, global_board, taxonomy, history)
    write_text(ROOT / "README.md", render_readme(published, observed, global_board, taxonomy, config, metrics, compatibility, history))
    write_text(DOMAIN_DIR / "README.md", "# 9 个领域\n\n" + "\n".join(
        f"- [{(taxonomy.get('domains') or {}).get(d, {}).get('label', d)}]({d}.md) — 子类 {len(((taxonomy.get('domains') or {}).get(d, {}) or {}).get('subcategories') or [])} 个"
        for d in (taxonomy.get("domain_order") or [])
    ) + "\n\n> 不设 `general` 领域；证据不足保持 `unsorted`，跨领域能力只写 `also_general` 标签。\n")
    for domain in taxonomy.get("domain_order") or []:
        write_text(DOMAIN_DIR / f"{domain}.md", render_domain(domain, taxonomy, observed, published, history))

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

    write_text(ROOT / "docs/ranking.md", render_ranking(config, global_board, published, observed, history))
    write_text(ROOT / "docs/history-trends.md", render_history_doc(history, taxonomy))
    write_text(ROOT / "docs/discovery.md", render_discovery(observed, global_board, taxonomy, history))
    write_text(ROOT / "docs/compatibility.md", render_compatibility(compatibility))
    write_text(ROOT / "NOTICE.md", render_notice(pub_items, observed))
    write_search_data(published, observed, global_board, taxonomy, config, metrics, compatibility, history)
    print(f"built {len(pub_items)} published candidates, {len(obs_items)} observed identities, {len(global_board.get('items') or [])} global leaderboard identities")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
