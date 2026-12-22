#!/usr/bin/env python3
"""Rebuild the public InnoSkillHub site from catalog JSON files.

Sources of truth (written by the private crawler/exporter):
  catalog/index.json              published high_quality_candidate entries only
  catalog/observed.json           metadata-only discovery pool (no source)
  catalog/global-leaderboard.json 4-platform platform-board total board
  catalog/domain-leaderboards.json per-domain discovery boards
  catalog/platform-leaderboards.json native per-platform boards + GitHub
  catalog/github-leaderboard.json GitHub repo-level discovery board
  catalog/taxonomy.json           12 domains + granular subcategories
  catalog/ranking-config.json     global, platform, GitHub and published weights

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
    "finance_legal": "#f59e0b",
    "security": "#fb7185",
    "agent_tools": "#818cf8",
    "engineering": "#84cc16",
    "lifestyle": "#e879f9",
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
    "finance_legal": "#fdba74",
    "security": "#fda4af",
    "agent_tools": "#a5b4fc",
    "engineering": "#bef264",
    "lifestyle": "#f0abfc",
    "unsorted": "#94a3b8",
}
AUTHORITY_LABELS = {
    "official_org": "官方组织",
    "verified_publisher": "认证发布者",
    "curated_registry": "精选 / 认证源",
    "known_maintainer": "机构维护者",
    "community": "社区 / 个人",
}
STAR_BAND_LABELS = {
    "1000+": "1k+",
    "100-999": "100–999",
    "20-99": "20–99",
    "<20": "<20",
    "unknown": "未知",
}
PLATFORM_ORDER = ("clawhub", "skillhub", "modelscope", "skills_sh", "github")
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


def authority_text(item: dict) -> str:
    value = str(item.get("authority") or "community")
    return str(item.get("authority_label") or AUTHORITY_LABELS.get(value, value))


def stars_text(value) -> str:
    if value is None:
        return "—"
    try:
        number = float(value)
    except (TypeError, ValueError):
        return "—"
    if number >= 1_000_000:
        return f"{number / 1_000_000:.1f}M"
    if number >= 1_000:
        return f"{number / 1_000:.1f}k".replace(".0k", "k")
    return str(int(number))


def platform_board_count(platform_boards: dict | None, platform: str) -> int:
    boards = (platform_boards or {}).get("platforms") or {}
    return int((boards.get(platform) or {}).get("count") or 0)


def platform_top_limit(observed: dict | None, global_board: dict | None = None) -> int:
    """Return the per-platform board size (500 for the current 4x500 crawl)."""
    scope = (global_board or {}).get("scope") or {}
    value = scope.get("requested_per_platform")
    try:
        if value is not None and int(value) > 0:
            return int(value)
    except (TypeError, ValueError):
        pass
    counts = (observed or {}).get("counts") or {}
    row_counts = counts.get("platform_row_counts") or {}
    if isinstance(row_counts, dict) and row_counts:
        try:
            return max(int(x or 0) for x in row_counts.values())
        except (TypeError, ValueError):
            return 0
    rows = int(counts.get("platform_top_rows") or 0)
    return int(round(rows / 4)) if rows else 0


def platform_top_label(limit: int) -> str:
    return f"Top-{int(limit)}" if limit else "Top-N"


def history_top_limit(history: dict | None) -> int:
    snapshots = (history or {}).get("snapshots") or []
    current = next((item for item in snapshots if item.get("is_current")), snapshots[-1] if snapshots else {})
    row_counts = (current or {}).get("platform_row_counts") or {}
    counts = row_counts.values() if isinstance(row_counts, dict) else row_counts
    return max((int(x or 0) for x in counts), default=0)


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


def write_visual_assets(published: dict, observed: dict, global_board: dict, taxonomy: dict, history: dict | None = None, github_board: dict | None = None, platform_boards: dict | None = None) -> None:
    """Generate README/Pages SVG cards and charts from the catalog data."""
    obs_counts = observed.get("counts") or {}
    platform_limit = platform_top_limit(observed, global_board)
    platform_label = platform_top_label(platform_limit)
    pub_items = published.get("items") or []
    global_items = global_board.get("items") or []
    domains = taxonomy.get("domains") or {}
    domain_order = taxonomy.get("domain_order") or list(domains)
    github_items = (github_board or {}).get("items") or []
    github_counts = (github_board or {}).get("counts") or {}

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
        _svg_text(48, 150, f"4 平台 {platform_label} · {len(domain_order)} 个领域 · GitHub 热榜 · 教育 10 主类", size=16, fill="#dbeafe", opacity=0.88),
        _svg_text(48, 190, "跨平台总榜 · 分平台榜 · 领域分榜 · 来源 / 许可 / 权威可追溯", size=13, fill="#b9d5df", opacity=0.86),
        '<rect x="48" y="208" width="154" height="28" rx="14" fill="#ffffff" opacity="0.09"/>',
        _svg_text(125, 227, f"4 平台 × {platform_label}", size=12, fill="#d7eef1", anchor="middle"),
        '<rect x="212" y="208" width="118" height="28" rx="14" fill="#ffffff" opacity="0.09"/>',
        _svg_text(271, 227, f"{len(domain_order)} 个领域", size=12, fill="#d7eef1", anchor="middle"),
        '<rect x="340" y="208" width="152" height="28" rx="14" fill="#ffffff" opacity="0.09"/>',
        _svg_text(416, 227, "教育 10 主类", size=12, fill="#d7eef1", anchor="middle"),
        '<rect x="500" y="208" width="132" height="28" rx="14" fill="#ffffff" opacity="0.09"/>',
        _svg_text(566, 227, f"GitHub {len(github_items)} 仓库", size=12, fill="#d7eef1", anchor="middle"),
    ]
    hero_stats = [
        ("全平台总榜", f"{obs_counts.get('global_leaderboard_identities', 0)} 个身份", "#5eead4"),
        ("观察池", f"{obs_counts.get('identities', 0)} 个身份", "#93c5fd"),
        ("GitHub 仓库", f"{len(github_items)} 个", "#bef264"),
        ("已发布源码", f"{len(pub_items)} 个候选", "#fde68a"),
    ]
    for idx, (label, value, accent) in enumerate(hero_stats):
        y = 28 + idx * 52
        hero.extend([
            f'<rect x="900" y="{y}" width="250" height="44" rx="13" fill="#ffffff" opacity="0.09" stroke="#ffffff" stroke-opacity="0.14"/>',
            f'<circle cx="920" cy="{y + 22}" r="5" fill="{accent}"/>',
            _svg_text(934, y + 27, label, size=12, fill="#b9d5df"),
            _svg_text(1132, y + 30, value, size=16, fill="#ffffff", weight=700, anchor="end"),
        ])
    _write_svg("hero-banner.svg", "\n".join(hero), 1200, 260, "InnoSkillHub 全领域 Skill 总榜与开源目录")

    # 2) Stat cards
    cards = [
        ("stat-global.svg", str(obs_counts.get("global_leaderboard_identities", 0)), "全平台总榜身份",
         f"4 平台 × {platform_label} = {obs_counts.get('platform_top_rows', 0)} 行", "#2dd4bf"),
        ("stat-observed.svg", str(obs_counts.get("identities", 0)), "观察池身份",
         f"{platform_label} + 定向 {obs_counts.get('targeted_rows', 0)}；仅元数据", "#60a5fa"),
        ("stat-published.svg", str(len(pub_items)), "已发布源码候选",
         "high_quality_candidate；四门禁通过", "#fbbf24"),
        ("stat-domains.svg", str(len(domain_order)), "领域",
         f"教育 {len((domains.get('education') or {}).get('subcategories') or [])} 主类 · 科研 {len((domains.get('research') or {}).get('subcategories') or [])} 子类", "#a78bfa"),
        ("stat-github.svg", str(len(github_items)), "GitHub 技能仓库",
         "宽松许可 · 有效 SKILL.md", "#84cc16"),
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
        _svg_text(1166, 45, "权威 10% · 更新 15%", size=12, fill="#93a4b8", anchor="end"),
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

    # 3b) GitHub repository chart (repo-level stars, authority and freshness)
    gh_svg = [
        '<rect width="1200" height="600" rx="22" fill="#0d1a2b"/>',
        '<circle cx="1100" cy="20" r="190" fill="#84cc16" opacity="0.05"/>',
        _svg_text(34, 45, "GitHub 热榜 Top 10", size=26, fill="#ffffff", weight=700),
        _svg_text(34, 70, "仓库 star 55% · 机构权威 20% · 更新 15% · 技能覆盖 10%", size=12, fill="#93a4b8"),
        _svg_text(1166, 45, "仓库级 star", size=12, fill="#bef264", anchor="end"),
    ]
    if github_items:
        for i, item in enumerate(github_items[:10]):
            y = 98 + i * 48
            rank = int(item.get("github_rank") or (i + 1))
            badge_fill = ["#f6c453", "#cbd5e1", "#d59a72"][rank - 1] if rank <= 3 else "#1a2d43"
            badge = "#101827" if rank <= 3 else "#dbeafe"
            score = float(item.get("github_signal_score") or 0.0)
            bar_w = max(10.0, min(300.0, score * 300.0))
            dom = str(item.get("primary_domain") or "unsorted")
            gh_svg.extend([
                f'<circle cx="32" cy="{y + 18}" r="13" fill="{badge_fill}"/>',
                _svg_text(32, y + 23, str(rank), size=12, fill=badge, weight=700, anchor="middle"),
                _svg_text(56, y + 23, _short(item.get("repo") or "repo", 34), size=13, fill="#f1f5f9", weight=600),
                _svg_text(426, y + 23, _short(item.get("primary_domain_label") or "待分类", 12), size=11, fill=SVG_DOMAIN_FG.get(dom, "#94a3b8")),
                _svg_text(580, y + 23, stars_text(item.get("stars")) + " ★", size=12, fill="#bef264", anchor="end"),
                _svg_text(760, y + 23, _short(authority_text(item), 14), size=11, fill="#cbd5e1", anchor="end"),
                f'<rect x="790" y="{y + 11}" width="300" height="10" rx="5" fill="#17283c"/>',
                f'<rect x="790" y="{y + 11}" width="{bar_w:.1f}" height="10" rx="5" fill="#84cc16" opacity="0.9"/>',
                _svg_text(1140, y + 22, f"{score:.3f}", size=12, fill="#dbeafe", anchor="end"),
            ])
            if i < 9:
                gh_svg.append(f'<line x1="20" y1="{y + 36}" x2="1180" y2="{y + 36}" stroke="#1c2e44" stroke-width="1"/>')
    else:
        gh_svg.append(_svg_text(60, 210, "等待下一轮 GitHub 仓库发现与 SKILL.md 验证", size=18, fill="#dbeafe"))
    _write_svg("github-top.svg", "\n".join(gh_svg), 1200, 600, "GitHub 热榜前 10 名")

    # 4) Domain distribution chart
    obs_domains = (obs_counts.get("domain_counts") or {})
    glob_domains = (obs_counts.get("global_domain_counts") or {})
    max_obs = max([int(obs_domains.get(d, 0)) for d in domain_order] + [1])
    domain_svg = [
        '<rect width="1200" height="600" rx="22" fill="#0d1a2b"/>',
        _svg_text(34, 45, f"{len(domain_order)} 个领域：观察池 vs 全平台总榜", size=26, fill="#ffffff", weight=700),
        _svg_text(34, 70, f"观察池包含 {platform_label} 与教育定向；总榜只看 4 平台 {platform_label}", size=12, fill="#93a4b8"),
        '<circle cx="842" cy="40" r="5" fill="#2dd4bf"/>',
        _svg_text(854, 45, "观察池身份", size=12, fill="#cbd5e1"),
        '<circle cx="956" cy="40" r="5" fill="#fbbf24"/>',
        _svg_text(968, 45, "全平台总榜", size=12, fill="#cbd5e1"),
    ]
    row_gap = 48 if len(domain_order) > 9 else 52
    for i, domain in enumerate(domain_order):
        y = 98 + i * row_gap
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
    chart_h = max(600, 98 + len(domain_order) * row_gap + 58)
    domain_svg.append(_svg_text(34, chart_h - 18, f"unsorted {obs_counts.get('unsorted', 0)} 个（{float(obs_counts.get('unsorted_rate') or 0):.2%}）保持未分类 · 12 个领域均有独立分榜", size=11, fill="#7f91a6"))
    _write_svg("domain-distribution.svg", "\n".join(domain_svg), 1200, chart_h, f"{len(domain_order)} 个领域的观察池与全平台总榜分布")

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
        _svg_text(34, 68, "每个 UTC 日取最新完整快照 · 无历史点不画线", size=12, fill="#93a4b8"),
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


def sync_static_doc_counts(pub_count: int, *, verified_file: int = 0) -> None:
    """Keep the hand-written usage/license docs in sync with catalog counts.

    Only the open-source/third-class counts are rewritten; class 1 and class 2
    remain explicit zeros and must not be overwritten by a generic regex.
    """
    usage = ROOT / "docs/usage.md"
    if usage.is_file():
        text = usage.read_text(encoding="utf-8")
        text = re.sub(r"high_quality_candidate（\d+ 条）", f"high_quality_candidate（{pub_count} 条）", text)
        text = re.sub(r"(第三类 开源溯源\*\*：当前 )\d+( 条)", rf"\g<1>{pub_count}\g<2>", text)
        usage.write_text(text, encoding="utf-8")
    policy = ROOT / "docs/license-policy.md"
    if policy.is_file():
        text = policy.read_text(encoding="utf-8")
        text = re.sub(r"当前 \d+ 条教育候选", f"当前 {pub_count} 条教育候选", text)
        text = re.sub(r"当前 \d+ 条为 `verified_file`", f"当前 {verified_file} 条为 `verified_file`", text)
        policy.write_text(text, encoding="utf-8")


def render_skills_index(published: list[dict]) -> str:
    classes = class_counts(published)
    return "\n".join([
        "# Skills 目录",
        "",
        "三类版权/授权内容严格分开，统一使用 `<class>/<domain>/<subcategory>/<slug>/`：",
        "",
        f"- `inno-spark-only/`：第一类，只展示场景，不公开源码，标注“注册 InnoSpark 使用”（当前 {classes.get('inno-spark-only', 0)}）。",
        f"- `commercial-apply/`：第二类，场景 + 源码，标注“商用需申请”（当前 {classes.get('commercial-apply', 0)}）。",
        f"- `open-source/`：第三类，场景 + 源码 + 来源/许可，标注“按原许可证使用”（当前 {classes.get('open-source', 0)} 条教育候选）。",
        "",
        "具体模板和许可边界见 `docs/templates/`、`docs/license-policy.md`。",
        "",
    ])


def render_open_source_readme(published: list[dict]) -> str:
    open_count = class_counts(published).get("open-source", 0)
    frontmatter = sum(1 for item in published if item.get("license_status") == "frontmatter_declared")
    return "\n".join([
        "# 第三类：开源溯源",
        "",
        "- **展示**：使用场景 + 源码 + 原仓库/路径/commit/作者/许可证",
        "- **标注**：**按原许可证使用**",
        f"- **当前数量**：{open_count} 条 `high_quality_candidate`（全部为教育候选；其中 {frontmatter} 条为 `frontmatter_declared`）",
        "",
        "目录规范：`skills/open-source/<domain>/<subcategory>/<slug>/`，例如教育课件位于 `skills/open-source/education/courseware/<slug>/`。每个条目包含：",
        "",
        "- `README.md`：使用场景、来源、许可证与门禁；",
        "- `provenance.json`：原仓库/来源、路径、固定版本、作者、许可证证据；",
        "- `source/`：仅在许可证允许再分发时公开的源码；",
        "- `licenses/`：原 LICENSE/NOTICE，或明确说明仅有 frontmatter 声明的 `README.md`（不伪造 LICENSE）。",
        "",
        "只有通过 spec / license / security / static 四门禁、`archived=false` 且许可允许再分发的条目才放在本目录。观察池与待核验条目分别在 `catalog/observed.json` 和 `docs/compatibility.md`。",
        "模板：[`docs/templates/open-source.md`](../../docs/templates/open-source.md) · 规则：[`docs/license-policy.md`](../../docs/license-policy.md)",
        "",
    ])


def render_readme(published: dict, observed: dict, global_board: dict, taxonomy: dict, config: dict, metrics: dict, compatibility: dict, history: dict | None = None, github_board: dict | None = None, platform_boards: dict | None = None) -> str:
    pub_items = sorted_published(published.get("items") or [])
    obs_items = observed.get("items") or []
    global_items = global_board.get("items") or []
    github_items = (github_board or {}).get("items") or []
    github_counts = (github_board or {}).get("counts") or {}
    obs_counts = observed.get("counts") or {}
    platform_limit = platform_top_limit(observed, global_board)
    platform_label = platform_top_label(platform_limit)
    classes = class_counts(pub_items)
    domains = taxonomy.get("domains") or {}
    domain_order = taxonomy.get("domain_order") or list(domains)
    groups = taxonomy.get("groups") or []
    group_by_domain = {d: (g.get("label") or g.get("id") or "其他") for g in groups for d in (g.get("domains") or [])}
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
        history_line = "历史趋势需要至少两个每日快照，当前仍在积累。"
    boards = (platform_boards or {}).get("platforms") or {}
    pub_domain_counts = domain_count_map(pub_items)
    platform_rows = []
    for platform in PLATFORM_ORDER:
        board = boards.get(platform) or {}
        metric = "仓库 star + 权威 + 更新 + 技能覆盖" if platform == "github" else (
            "Skills.sh 安装量" if platform == "skills_sh" else
            "ModelScope 公开目录下载量（计算榜）" if platform == "modelscope" else f"平台原生 {platform_label}"
        )
        platform_rows.append((PLATFORM_LABELS.get(platform, platform), int(board.get("count") or 0), metric))

    lines = [
        '<div align="center">',
        '  <img src="docs/assets/hero-banner.svg" alt="InnoSkillHub 全领域 Skill 总榜与开源目录" width="100%">',
        '</div>',
        '',
        '<p align="center">',
        f'  <a href="{pages.rstrip("/")}/search/"><b>在线排行榜</b></a> · '
        '<a href="docs/taxonomy.md">分类体系</a> · '
        '<a href="docs/ranking.md">权重口径</a> · '
        '<a href="docs/discovery.md">发现与自动更新</a> · '
        '<a href="docs/license-policy.md">许可政策</a> · '
        '<a href="catalog/global-leaderboard.json">总榜 JSON</a>',
        '</p>',
        '',
        f"> 数据批次 `{run_id}` · 最近更新 `{generated}` · 已发布状态只到 `high_quality_candidate`。",
        '',
        '<p align="center">',
        f'  <img src="docs/assets/stat-global.svg" width="190" alt="{obs_counts.get("global_leaderboard_identities", 0)} 个全平台总榜身份">',
        f'  <img src="docs/assets/stat-observed.svg" width="190" alt="{obs_counts.get("identities", 0)} 个观察池身份">',
        f'  <img src="docs/assets/stat-github.svg" width="190" alt="{len(github_items)} 个 GitHub 技能仓库">',
        f'  <img src="docs/assets/stat-published.svg" width="190" alt="{len(pub_items)} 个已发布源码候选">',
        f'  <img src="docs/assets/stat-domains.svg" width="190" alt="{len(domain_order)} 个领域，教育 10 主类，科研 9 子类">',
        '</p>',
        '',
        "## 四句话看懂",
        '',
        f"- **全平台总榜**：4 个平台 {platform_label} 里谁同时上榜、名次如何、平台内热度如何；跨平台出现是核心信号，同名不同作者不合并。",
        "- **分平台榜**：ClawHub / SkillHub / ModelScope / Skills.sh 各自保留原生名次，不把不同平台的热度相加。",
        "- **GitHub 热榜 + 领域分榜**：GitHub 按仓库 star、机构权威、更新和技能覆盖排序；12 个领域各自有分榜，教育保留 10 主类，科研细分 9 个子类。",
        f"- **观察池 / 已发布候选**：观察池（{obs_counts.get('identities', 0)} 个身份）只看来源元数据；已发布候选（{len(pub_items)} 条）通过规范 / 许可 / 安全 / 静态四门禁，公开源码并保留来源和许可证。",
        '',
        "## 榜单层级",
        '',
        "| 榜单 | 数量 | 口径 | 数据 |",
        "|---|---:|---|---|",
        f"| **全平台总榜** | **{obs_counts.get('global_leaderboard_identities', 0)}** 个身份 | 4 平台 {platform_label}（{obs_counts.get('platform_top_rows', 0)} 条原始行）跨平台聚合 | [`catalog/global-leaderboard.json`](catalog/global-leaderboard.json) |",
        f"| **分平台榜** | **{sum(int(r[1]) for r in platform_rows[:4])}** 条 | 4 个平台各自 {platform_label}，保留原平台名次 | [`catalog/platform-leaderboards.json`](catalog/platform-leaderboards.json) |",
        f"| **GitHub 热榜** | **{len(github_items)}** 个仓库 | 12 领域；宽松许可；有效 `SKILL.md`；非 archived/fork | [`catalog/github-leaderboard.json`](catalog/github-leaderboard.json) |",
        f"| **领域分榜** | **{len(domain_order)}** 个领域 | 同领域内按跨平台信号排序（`domain_rank`） | [`catalog/domain-leaderboards.json`](catalog/domain-leaderboards.json) |",
        f"| **观察池** | **{obs_counts.get('identities', 0)}** 个身份 | {platform_label} + 教育定向 {obs_counts.get('targeted_rows', 0)} 条；只展示元数据 | [`catalog/observed.json`](catalog/observed.json) |",
        f"| **已发布候选** | **{len(pub_items)}** 条 | 四门禁通过；状态固定 `high_quality_candidate` | [`catalog/index.json`](catalog/index.json) |",
        '',
        "## 全平台总榜 Top 10",
        '',
        '<img src="docs/assets/top-global.svg" alt="全平台总榜 Top 10" width="100%">',
        '',
        f"跨平台分布：2 平台 **{cross.get('2', 0)}** 个、3 平台 **{cross.get('3', 0)}** 个、4 平台 **{cross.get('4', 0)}** 个。总榜权重：跨平台覆盖 30% · 平台名次 25% · 平台内热度 20% · 更新 15% · 权威 10%。仓库 star 单独展示，不进入全平台总榜。",
        '',
        "<details>",
        "<summary>Top 10 链接列表</summary>",
        "",
        "| # | Skill | 领域 / 子类 | 平台覆盖 | 最佳名次 | 权威 | 信号 |",
        "|---:|---|---|---|---:|---|---:|",
    ]
    for item in global_items[:10]:
        name = md(item.get("display_name") or "skill")
        url = primary_source_url(item)
        name_cell = f"[{name}]({html.escape(url)})" if url else name
        best = item.get("best_rank")
        best_text = f"{best}（{PLATFORM_LABELS.get(str(item.get('best_rank_platform')), str(item.get('best_rank_platform')))}）" if best is not None else "—"
        lines.append(
            f"| {item.get('global_rank')} | {name_cell} | {md(item.get('domain_label') or '待分类')} / {md(item.get('subcategory_label') or '—')} | "
            f"{item.get('global_cross_platform_count', 0)}/4 | {md(best_text)} | {md(authority_text(item))} | {item.get('global_signal_score', 0):.3f} |"
        )
    lines.extend([
        "",
        "</details>",
        "",
        "## GitHub 热榜 Top 10",
        "",
        '<img src="docs/assets/github-top.svg" alt="GitHub 热榜 Top 10" width="100%">',
        "",
        f"GitHub 榜跨 {len(domain_order)} 个领域，只收录宽松许可、非 archived/fork、含有效 `SKILL.md` 的活跃仓库。排序权重：仓库 star 55% · 机构权威 20% · 更新 15% · 技能覆盖 10%；star 是仓库级信号，不等于单个 Skill 的安装量。",
        "",
        "| # | 仓库 | 主领域 | 仓库 star | 权威 | 技能数 | 信号 |",
        "|---:|---|---|---:|---|---:|---:|",
    ])
    for item in github_items[:10]:
        repo = str(item.get("repo") or "")
        url = item.get("repo_url") or (f"https://github.com/{repo}" if repo else "")
        name_cell = f"[{md(repo)}]({html.escape(url)})" if url else md(repo)
        lines.append(
            f"| {item.get('github_rank', '—')} | {name_cell} | {md(item.get('primary_domain_label') or '待分类')} | "
            f"{stars_text(item.get('stars'))} | {md(authority_text(item))} | {item.get('sampled_skill_count', 0)} | "
            f"{float(item.get('github_signal_score') or 0):.3f} |"
        )
    if not github_items:
        lines.append("| — | 暂无 GitHub 验证仓库 | — | — | — | — | — |")
    lines.extend([
        "",
        "完整数据：[`catalog/github-leaderboard.json`](catalog/github-leaderboard.json)。",
        "",
        "## 分平台榜",
        "",
        "| 平台 | Top-N | 排序口径 |",
        "|---|---:|---|",
    ])
    for label, count, metric in platform_rows:
        lines.append(f"| **{label}** | {count} | {metric} |")
    lines.extend([
        "",
        f"分平台榜保留每个平台自己的 {platform_label} 名次；在[在线排行榜](" + pages.rstrip("/") + "/search/?view=platform) 顶部切换到“分平台榜”查看各平台明细。",
        "",
        f"## 领域分榜（{len(domain_order)} 个领域）",
        "",
        f'<img src="docs/assets/domain-distribution.svg" alt="{len(domain_order)} 个领域的观察池与全平台总榜分布" width="100%">',
        "",
        "| 场景组 | 领域 | 观察池 | 全平台总榜 | 已发布 | 子类 | 入口 |",
        "|---|---|---:|---:|---:|---:|---|",
    ])
    for domain in domain_order:
        meta = domains.get(domain) or {}
        subcats = meta.get("subcategories") or []
        pub_count = pub_domain_counts.get(domain, 0)
        lines.append(
            f"| {md(group_by_domain.get(domain, '其他'))} | **{md(meta.get('label') or domain)}** | "
            f"{(obs_counts.get('domain_counts') or {}).get(domain, 0)} | {(obs_counts.get('global_domain_counts') or {}).get(domain, 0)} | "
            f"{pub_count or '—'} | {len(subcats)} | [`{domain}.md`](domains/{domain}.md) |"
        )
    lines.extend([
        "",
        f"证据不足的条目保持 `unsorted`：**{obs_counts.get('unsorted', 0)}** 个（{float(obs_counts.get('unsorted_rate') or 0):.2%}），不硬塞。分类依据、领域边界和子类定义见 [`docs/taxonomy.md`](docs/taxonomy.md)。",
        "",
        "## 历史趋势",
        "",
        '<img src="docs/assets/history-summary.svg" alt="历史趋势摘要" width="100%">',
        "",
        history_line,
        "",
        "趋势来自真实每日快照的排名变化，`NEW` / `▲` / `▼` 都对应真实快照；没有历史点时不画曲线、不插值。资料：[`catalog/history.json`](catalog/history.json)、[`docs/history-trends.md`](docs/history-trends.md)。",
        "",
        "## 教育专区：10 个主类",
        "",
        '<img src="docs/assets/education-categories.svg" alt="教育 10 主类的已发布候选分布" width="100%">',
        "",
        "教育主类按主导交付物唯一归类：课件→`courseware`、教案→`lesson_design`、试卷/作业→`assessment`、批改→`grading`，其余 6 类依次覆盖辅导、讲义、学情图表、家校教务、教研和教学平台。教育科研归 `research_teaching`；通用科研单独在 `research` 领域。",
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
        "## 科研：独立领域，9 个子类",
        "",
        "| 子类 | 中文 | 主要放什么 |",
        "|---|---|---|",
    ])
    for sub in (domains.get("research") or {}).get("subcategories") or []:
        sid = sub.get("id")
        lines.append(f"| `{sid}` | {md(sub.get('label'))} | {md(RESEARCH_SUBCATEGORY_HINTS.get(sid, '其他科研工作流'))} |")
    lines.extend([
        "",
        "入口：[`domains/research.md`](domains/research.md)。教育科研见 [`categories/research_teaching.md`](categories/research_teaching.md)。",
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
        f"第三类当前 {classes.get('open-source', 0)} 条，其中 {classes.get('open-source', 0) - len(frontmatter_items)} 条有独立 LICENSE 文件，{len(frontmatter_items)} 条是 `frontmatter_declared`（{frontmatter_note}）。第一类、第二类当前均为 0，等待明确授权内容。规则与模板：[`docs/license-policy.md`](docs/license-policy.md)、[`docs/templates/`](docs/templates/)、[`NOTICE.md`](NOTICE.md)。",
        "",
        "## 仓库里有什么",
        "",
        "| 文件 / 目录 | 用途 |",
        "|---|---|",
        f"| [`catalog/index.json`](catalog/index.json) | {len(pub_items)} 个已过四门禁的 `high_quality_candidate` |",
        f"| [`catalog/observed.json`](catalog/observed.json) | {obs_counts.get('identities', 0)} 个观察身份（无源码） |",
        f"| [`catalog/global-leaderboard.json`](catalog/global-leaderboard.json) | 全平台总榜（4×{platform_label}，含历史趋势） |",
        "| [`catalog/platform-leaderboards.json`](catalog/platform-leaderboards.json) | 4 平台原生分榜 + GitHub 入口 |",
        "| [`catalog/github-leaderboard.json`](catalog/github-leaderboard.json) | GitHub 热榜（仓库 star、权威、更新、技能覆盖） |",
        "| [`catalog/domain-leaderboards.json`](catalog/domain-leaderboards.json) | 12 个领域 + unsorted 的领域分榜 |",
        "| [`catalog/history.json`](catalog/history.json) | 真实每日快照、趋势计数与下榜记录 |",
        "| [`catalog/taxonomy.json`](catalog/taxonomy.json) | 12 个领域、教育 10 主类、科研 9 子类 |",
        "| [`catalog/ranking-config.json`](catalog/ranking-config.json) | 总榜、分平台、GitHub 与候选权重 |",
        "| [`docs/taxonomy.md`](docs/taxonomy.md) | 分类体系与领域边界 |",
        "| [`docs/search/index.html`](docs/search/index.html) | 在线排行榜：总榜 / 分平台 / 领域 / 观察 / 候选 |",
        "| [`scripts/build_display.py`](scripts/build_display.py) | 重建 README、领域页、图表和页面数据 |",
        "",
        "## 自动更新",
        "",
        f"- 私有爬虫 `InnoAgent-SkillHarvest` 自动运行 4×{platform_limit} + 教育定向 {obs_counts.get('targeted_rows', 0)}、GitHub 仓库发现与 `SKILL.md` 验证、回源、四门禁和分类；`source_registry` 自动记录新源、健康度、ETag 和增量状态。",
        "- 本仓库 `scripts/build_display.py` 重建展示、SVG 图表和页面数据；`scripts/validate_catalog.py` 在 push 前校验。",
        "- 仓库 star 与平台安装/下载量分开存储、分开展示；跨平台指标不简单相加，同名不同作者不合并。",
        "- ModelScope 使用公开目录分区扫描后本地计算下载量排序（非官方榜）；Skills.sh 使用公开 all-time 接口。",
        "- 本阶段不做 LLM rubric、最终质量评分或 Bench，也不执行候选代码。",
        "",
        "更多说明：[`docs/ranking.md`](docs/ranking.md) · [`docs/taxonomy.md`](docs/taxonomy.md) · [`docs/discovery.md`](docs/discovery.md) · [`docs/history-trends.md`](docs/history-trends.md) · [`docs/license-policy.md`](docs/license-policy.md) · [`docs/design-research.md`](docs/design-research.md) · [`docs/compatibility.md`](docs/compatibility.md)",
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
    platform_limit = platform_top_limit(observed)
    platform_label = platform_top_label(platform_limit)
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
        "> 这是**领域分榜**：同一领域内使用统一的跨平台信号排序（`domain_rank`）。观察池只展示来源元数据；已发布源码候选单独列出。",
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
        "| 分榜 # | Skill | 子类 | 平台 / 名次 | 跨平台 | 权威 | 仓库 star | 信号 | 趋势 | 来源 |",
        "|---:|---|---|---|---:|---|---:|---:|---|---|",
    ])
    for item in obs_items:
        name = md(item.get("display_name") or "skill")
        url = primary_source_url(item)
        name_cell = f"[{name}]({html.escape(url)})" if url else name
        score = f"{item.get('global_signal_score'):.3f}" if item.get("global_signal_score") is not None else "—"
        rank = f"#{item.get('domain_rank')}" if item.get("domain_rank") is not None else "—"
        trend = trend_mark(item, domain=True)
        lines.append(
            f"| {rank} | {name_cell} | {md(item.get('subcategory_label') or '待分类')} | {md(platform_score_text(item, 3))} | "
            f"{item.get('cross_platform_count', 0)}/4 | {md(authority_text(item))} | {stars_text(item.get('repo_stars'))} | "
            f"{score} | {trend} | {md(source_short(item))} |"
        )
    if not obs_items:
        lines.append("| — | 暂无观察条目 | — | — | — | — | — | — | — | — |")
    lines.extend([
        "",
        f"> 趋势为真实每日快照之间的 `domain_rank` 变化（`NEW` / `▲n` / `▼n` / `–`）；定向发现、未进入全平台 {platform_label} 的条目不强行计算排名。",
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
        "**状态**：`high_quality_candidate`（抓取/筛选候选；不是质量评分、不是 Bench、不是 verified/recommended）<br>",
        f"**领域**：{md(item.get('domain_label') or '教育')} / {md(item.get('subcategory_label') or item.get('primary_category_label') or '')}<br>",
        f"**收录类别**：{meta.get('label', item.get('class'))} · **{meta.get('badge', '')}**<br>",
        f"**受众**：{md('/'.join(item.get('audience') or ['unknown']))}<br>",
        f"**输出格式**：{md(', '.join(item.get('output_format') or ['other']))} · **可编辑性**：{md(item.get('editability') or 'unknown')}<br>",
        f"**许可**：{md(license_status_pill(item))}<br>",
        f"**规范**：{md(item.get('spec_status') or 'unknown')} · **安全**：{md(item.get('security_status') or 'unknown')} · **静态质量**：{md(item.get('static_quality_status') or 'unknown')}<br>",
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


def render_ranking(config: dict, global_board: dict, published: dict, observed: dict, history: dict | None = None,
                   github_board: dict | None = None, platform_boards: dict | None = None) -> str:
    gw = (config.get("global_leaderboard") or {}).get("weights") or {}
    pw = (config.get("published_candidate_board") or {}).get("weights") or {}
    ghw = (config.get("github_leaderboard") or {}).get("weights") or {}
    gdefs = (config.get("global_leaderboard") or {}).get("definitions") or {}
    pdefs = (config.get("published_candidate_board") or {}).get("definitions") or {}
    ghdefs = (config.get("github_leaderboard") or {}).get("definitions") or {}
    global_items = global_board.get("items") or []
    github_items = (github_board or {}).get("items") or []
    pub_items = sorted_published(published.get("items") or [])
    obs_counts = observed.get("counts") or {}
    platform_limit = platform_top_limit(observed, global_board)
    platform_label = platform_top_label(platform_limit)
    history = history or {}
    snapshots = history.get("snapshots") or []
    hcounts = history.get("counts") or {}
    boards = (platform_boards or {}).get("platforms") or {}
    dcounts = obs_counts.get("domain_counts") or {}
    lines = [
        "# 榜单、权重与跨平台口径",
        "",
        "所有榜单用于发现、比较和导航；状态只到 `high_quality_candidate`，本阶段不做最终质量评分或 Bench。权重在 [`catalog/ranking-config.json`](../catalog/ranking-config.json)，修改后运行 `python3 scripts/build_display.py` 重建。",
        "",
        "## 1. 全平台总榜（全领域）",
        "",
        f"范围：4 平台 {platform_label}（{obs_counts.get('platform_top_rows', 0)} 条原始行）→ **{obs_counts.get('global_leaderboard_identities', 0)}** 个严格身份。不按领域、教育或教师身份加减分。",
        "",
        "| 分量 | 权重 | 含义 |",
        "|---|---:|---|",
    ]
    for key, weight in gw.items():
        lines.append(f"| {md(key)} | {float(weight):.0%} | {md(gdefs.get(key, ''))} |")
    lines.extend([
        "",
        f"当前跨平台分布：2 平台 **{(obs_counts.get('global_cross_platform_counts') or {}).get('2', 0)}**、3 平台 **{(obs_counts.get('global_cross_platform_counts') or {}).get('3', 0)}**、4 平台 **{(obs_counts.get('global_cross_platform_counts') or {}).get('4', 0)}**。",
        "",
        "**仓库 star 的处理：** 仓库 star 是仓库级信号，不能当作单个 Skill 的平台热度，因此不进入全平台总榜；它单独展示，并在 GitHub 热榜和已发布教育候选榜中计权。",
        "",
        "### 跨平台身份匹配",
        "",
        "1. 同 GitHub `repo` + 同 `repo_path` / skill slug；",
        "2. 同 GitHub `repo` + 同 Skill 名称（允许平台 slug 改名）；",
        "3. 同发布者 + 同平台 skill slug（包括 SkillHub `clawhub_*` 镜像账号）；",
        "4. 同平台原生 ID；",
        "5. ModelScope 的 `source_developer` / `raw_identity` 和 Skills.sh 的 repo / upstream source 用于回源匹配；",
        "6. **绝不按名称单独合并**；同名不同作者保留为不同身份。",
        "",
        "## 2. 分平台榜",
        "",
        f"每个平台保留自己的 {platform_label} 排序，不把不同平台的下载量、安装量或仓库 star 相加。",
        "",
        "| 平台 | 条数 | 口径 |",
        "|---|---:|---|",
    ])
    for platform in PLATFORM_ORDER:
        label = PLATFORM_LABELS.get(platform, platform)
        count = int((boards.get(platform) or {}).get("count") or 0)
        if platform == "github":
            metric = "仓库 star + 机构权威 + 更新 + 技能覆盖（仓库级）"
        elif platform == "modelscope":
            metric = "公开目录扫描后按下载量计算（非官方下载榜）"
        elif platform == "skills_sh":
            metric = "公开 all-time 安装量"
        else:
            metric = f"平台原生下载量 {platform_label}"
        lines.append(f"| **{label}** | {count} | {metric} |")
    lines.extend([
        "",
        "数据：[`catalog/platform-leaderboards.json`](../catalog/platform-leaderboards.json) · 交互视图：[在线排行榜](https://cloudlove93.github.io/InnoSkillHub/search/?view=platform)。",
        "",
        "## 3. 领域分榜",
        "",
        f"共 **{len(dcounts) - 1 if 'unsorted' in dcounts else len(dcounts)}** 个领域，每个领域都在本领域内按同一套跨平台信号排序（`domain_rank`），不改变全平台总榜。",
        "",
        "- 教育保留 10 个主类（按主导交付物唯一分类）；教育科研在 `research_teaching`。",
        "- 通用科研独立为 `research` 领域，并细分 9 个子类。",
        "- 证据不足的条目保持 `unsorted`，不硬塞；没有 `general` 领域。",
        "- 领域与子类定义见 [`docs/taxonomy.md`](taxonomy.md)。",
        "",
        "## 4. GitHub 热榜",
        "",
        "跨 12 个领域筛选活跃 GitHub 仓库；只有非 archived、非 fork、仓库许可证或每个抽样 Skill 的独立许可证为 MIT / Apache / BSD / ISC / CC0 等宽松许可、且至少一个 `SKILL.md` frontmatter 有效的仓库进入主榜。",
        "",
        "| 分量 | 权重 | 含义 |",
        "|---|---:|---|",
    ])
    for key, weight in ghw.items():
        lines.append(f"| {md(key)} | {float(weight):.0%} | {md(ghdefs.get(key, ''))} |")
    lines.extend([
        "",
        "**star 口径：** GitHub 榜中的 star 始终是仓库级 star（`star_scope: repository`），不是单个 Skill 的热度；权威分为官方组织、精选/认证源、机构维护者和社区/个人四档。",
        "",
        "## 5. 已发布教育候选榜",
        "",
        f"范围：{len(pub_items)} 个通过 spec / license / security / static 四门禁、且许可允许再分发的 `high_quality_candidate`。该榜不参与全平台总榜。",
        "",
        "| 分量 | 权重 | 含义 |",
        "|---|---:|---|",
    ])
    for key, weight in pw.items():
        lines.append(f"| {md(key)} | {float(weight):.0%} | {md(pdefs.get(key, ''))} |")
    lines.extend([
        "",
        "计算规则：缺失分量不参与，按剩余权重归一化。`repo_stars` 与平台 `skill_installs/downloads` 分列，不混用。",
        "",
        "优先级与教师专项：P0/P1/P2 继承 taxonomy 的主类默认优先级，实际数量受四门禁供给与主类保底约束，不为了配额删除 P2 类别。未带 `also_general` 的条目标为教师/教育专项；通用工具仍可保留，但在教育交付物分量中明显降权。",
        "",
        "## 当前全平台总榜 Top 15",
        "",
        "| # | Skill | 领域 | 跨平台 | 权威 | 信号 |",
        "|---:|---|---|---:|---|---:|",
    ])
    for item in global_items[:15]:
        name = md(item.get("display_name") or "skill")
        url = primary_source_url(item)
        name_cell = f"[{name}]({html.escape(url)})" if url else name
        lines.append(
            f"| {item.get('global_rank')} | {name_cell} | {md(item.get('domain_label') or '待分类')} / {md(item.get('subcategory_label') or '—')} | "
            f"{item.get('global_cross_platform_count', 0)}/4 | {md(authority_text(item))} | {item.get('global_signal_score', 0):.3f} |"
        )
    lines.extend([
        "",
        "## 当前 GitHub 热榜 Top 10",
        "",
        "| # | 仓库 | 主领域 | 仓库 star | 权威 | 信号 |",
        "|---:|---|---|---:|---|---:|",
    ])
    for item in github_items[:10]:
        repo = str(item.get("repo") or "")
        name_cell = f"[{md(repo)}]({html.escape(item.get('repo_url') or ('https://github.com/' + repo))})" if repo else "—"
        lines.append(
            f"| {item.get('github_rank', '—')} | {name_cell} | {md(item.get('primary_domain_label') or '待分类')} | "
            f"{stars_text(item.get('stars'))} | {md(authority_text(item))} | {float(item.get('github_signal_score') or 0):.3f} |"
        )
    if not github_items:
        lines.append("| — | 暂无 | — | — | — | — |")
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
        "## 数据口径",
        "",
        "- **ModelScope**：没有官方下载量榜；按公开目录分区扫描后本地按下载量计算，少量无分类项未覆盖，非官方榜。",
        f"- **Skills.sh**：使用公开 all-time 接口获取 {platform_label}；安装量与下载量分平台记录，不跨平台相加。",
        "- **历史趋势**：只使用真实每日快照；当前共有 " + str(len(snapshots)) + " 个快照，" + (f"新上榜 {hcounts.get('new', '—')}、上升 {hcounts.get('up', '—')}、下降 {hcounts.get('down', '—')}。" if len(snapshots) > 1 else "后续周期继续累计。"),
        "- **阶段边界**：本阶段不做 LLM rubric、最终质量评分或 Bench，不执行候选代码；自动发现与抓取详见 [`docs/discovery.md`](discovery.md)。",
        "",
    ])
    return "\n".join(lines)
def render_discovery(observed: dict, global_board: dict, taxonomy: dict, history: dict | None = None,
                     github_board: dict | None = None, platform_boards: dict | None = None) -> str:
    counts = observed.get("counts") or {}
    platform_limit = platform_top_limit(observed, global_board)
    platform_label = platform_top_label(platform_limit)
    global_items = global_board.get("items") or []
    domains = taxonomy.get("domains") or {}
    domain_order = taxonomy.get("domain_order") or list(domains)
    github_counts = (github_board or {}).get("counts") or {}
    history = history or {}
    snapshots = history.get("snapshots") or []
    hcounts = history.get("counts") or {}
    boards = (platform_boards or {}).get("platforms") or {}
    lines = [
        "# 发现池、分平台榜与全平台总榜",
        "",
        "本页解释 `catalog/observed.json`、`catalog/global-leaderboard.json`、`catalog/platform-leaderboards.json` 和 `catalog/github-leaderboard.json`。",
        "",
        "## 当前范围",
        "",
        f"- 4 平台 {platform_label}：{counts.get('platform_top_rows', 0)} 条原始行（ClawHub / SkillHub / ModelScope / Skills.sh 各 {platform_limit}）",
        f"- 教育定向检索：{counts.get('targeted_rows', 0)} 条",
        f"- 合并观察池：{counts.get('identities', 0)} 个身份（仅定向发现 {counts.get('targeted_only_identities', 0)} 个）",
        f"- 全平台总榜：{counts.get('global_leaderboard_identities', 0)} 个身份",
        f"- GitHub 热榜：{github_counts.get('repositories', len((github_board or {}).get('items') or []))} 个仓库、{github_counts.get('sampled_skills', 0)} 个已分类 Skill",
        f"- 证据不足保持 `unsorted`：{counts.get('unsorted', 0)} 个（{float(counts.get('unsorted_rate') or 0):.2%}）",
        "",
        "## 数据层级",
        "",
        "| 层级 | 文件 | 状态 | 源码 | 门禁 |",
        "|---|---|---|---|---|",
        "| 平台观察池 | `catalog/observed.json` | `observed` | 否 | 未跑（`not_evaluated`） |",
        "| 全平台总榜 | `catalog/global-leaderboard.json` | 观察排序 | 否 | 未跑 |",
        f"| 分平台榜 | `catalog/platform-leaderboards.json` | 各平台原生 {platform_label} | 否 | 未跑 |",
        "| GitHub 热榜 | `catalog/github-leaderboard.json` | 仓库级发现榜 | 否 | 仓库/逐 Skill 许可 + SKILL.md 已验证 |",
        "| 已发布候选 | `catalog/index.json` | `high_quality_candidate` | 仅许可允许的开源源 | spec / license / security / static 四门禁 |",
        "",
        "## 自动发现与定期获取",
        "",
        "- `source_registry` 记录种子、自动发现和人工白名单源的 kind / adapter / tier / cadence / ETag / cursor / last_run / health / discovered_from。",
        "- `source_discovery` 按 taxonomy 能力词自动跑 GitHub repo search、topic / org 监听、awesome 2-hop、registry 搜索；有 Token 时开启 `filename:SKILL.md` code search，无 Token 时记录阻塞并继续 repo search。",
        "- 新源先验证：非 archived / 非 fork、宽松仓库许可、有效 `SKILL.md`、最近更新时间、star / 机构权威门槛；通过才写入 registry。",
        "- `scheduler` 覆盖 `discover_sources` 24h、`crawl_new` 6h、`crawl_incremental` 24h、`refresh_top` / `revalidate` 周、`full_backfill` 月。未变化使用 ETag / HEAD / cursor 跳过；连续失败、无产出或 archived 自动降级/禁用。",
        "- 自动发现只加入候选源；不会绕过许可、安全或静态门禁，也不执行候选代码或调用 LLM 评分。",
        "",
        "## 平台覆盖",
        "",
        "| 平台 | 本榜数量 | 口径 |",
        "|---|---:|---|",
    ]
    for platform in PLATFORM_ORDER:
        label = PLATFORM_LABELS.get(platform, platform)
        count = int((boards.get(platform) or {}).get("count") or 0)
        if platform == "github":
            metric = "仓库 star / 权威 / 更新 / 技能覆盖"
        elif platform == "modelscope":
            metric = "公开目录扫描后本地计算下载量"
        elif platform == "skills_sh":
            metric = "公开 all-time 安装量"
        else:
            metric = f"平台原生 {platform_label}"
        lines.append(f"| **{label}** | {count} | {metric} |")
    lines.extend([
        "",
        f"## {len(domain_order)} 个领域覆盖（观察池）",
        "",
        "| 领域 | 观察身份 | 全平台总榜 | 子类数 | 页面 |",
        "|---|---:|---:|---:|---|",
    ])
    for domain in domain_order:
        meta = domains.get(domain) or {}
        lines.append(
            f"| {md(meta.get('label') or domain)} | {(counts.get('domain_counts') or {}).get(domain, 0)} | "
            f"{(counts.get('global_domain_counts') or {}).get(domain, 0)} | {len(meta.get('subcategories') or [])} | "
            f"[`domains/{domain}.md`](../domains/{domain}.md) |"
        )
    lines.extend([
        "",
        "## 全平台总榜（前 80）",
        "",
        "| # | Skill | 领域 / 子类 | 出现平台 | 最佳名次 | 权威 | 信号 |",
        "|---:|---|---|---|---:|---|---:|",
    ])
    for item in global_items[:80]:
        name = md(item.get("display_name") or "skill")
        url = primary_source_url(item)
        name_cell = f"[{name}]({html.escape(url)})" if url else name
        best = item.get("best_rank")
        best_text = str(best) if best is not None else "—"
        lines.append(
            f"| {item.get('global_rank')} | {name_cell} | {md(item.get('domain_label') or '待分类')} / {md(item.get('subcategory_label') or '—')} | "
            f"{item.get('global_cross_platform_count', 0)}/4 · {md(platform_score_text(item, 3))} | {best_text} | "
            f"{md(authority_text(item))} | {item.get('global_signal_score', 0):.3f} |"
        )
    if len(global_items) > 80:
        lines.append(f"\n> 这里列出前 80 条；完整 {len(global_items)} 条见 [`catalog/global-leaderboard.json`](../catalog/global-leaderboard.json)。")
    lines.extend([
        "",
        "## 历史快照",
        "",
        ("当前共有 **" + str(len(snapshots)) + "** 个真实每日快照；上一快照新上榜 **" + str(hcounts.get('new') if hcounts.get('new') is not None else '—') + "**、下榜 **" + str(hcounts.get('removed') if hcounts.get('removed') is not None else '—') + "**。"
         if snapshots else "当前只有一期快照，历史趋势待后续周期累计。"),
        "",
        "| 日期 | 快照 run | 平台行 | 身份数 | 当前 |",
        "|---|---|---:|---:|---|",
    ])
    for snap in snapshots:
        lines.append(f"| {md(snap.get('day'))} | `{md(snap.get('run_id'))}` | {snap.get('platform_rows', 0)} | {snap.get('identities', 0)} | {'是' if snap.get('is_current') else '否'} |")
    if not snapshots:
        lines.append("| — | — | — | — | — |")
    lines.extend([
        "",
        "历史策略：每个 UTC 日取最新完整快照，平台行数一致才比较；没有历史点不插值、不按同名合并。",
        "",
        "## 数据口径",
        "",
        "- ModelScope 为公开目录扫描后本地计算下载量排序，不是官方下载榜。",
        "- 仓库 star 与平台安装/下载量分开存储；star 是仓库级信号，不当作单个 Skill 热度。",
        "- 跨平台身份只按 repo + path/slug、repo + 同名、同发布者 + slug、平台原生 ID 合并；绝不按名称单独合并。",
        "",
    ])
    return "\n".join(lines)


def render_taxonomy(taxonomy: dict, observed: dict) -> str:
    domains = taxonomy.get("domains") or {}
    domain_order = taxonomy.get("domain_order") or list(domains)
    counts = observed.get("counts") or {}
    obs_domains = counts.get("domain_counts") or {}
    glob_domains = counts.get("global_domain_counts") or {}
    sub_counts = counts.get("subcategory_counts") or {}
    groups = taxonomy.get("groups") or []
    lines = [
        f"# 分类体系（{len(domain_order)} 个领域）",
        "",
        "本分类用于 InnoSkillHub 的发现、分榜和导航。每个 Skill 只归属一个主领域；主领域看**主导交付物或主要使用场景**，跨领域能力只打 `also_general` 标签，不设 `general` 领域或通用 lane。",
        "",
        "## 设计规则",
        "",
        "- **教育 10 主类**：课件、教案、测评、批改、辅导、讲义、学情图表、家校教务、教研、教学平台集成；按主导交付物唯一归类，不设 `general` 子类。",
        "- **通用科研独立**：文献、论文阅读、实验设计、科研写作、引用管理、审稿、科研数据、科研项目、其他；教育科研留在教育 `research_teaching`。",
        "- **新增专业领域**：金融与法务、工程与制造、生活与健康各自独立，不再塞进商业/办公或一个笼统的通用桶。",
        "- **拿不准不硬塞**：证据不足保持 `unsorted`；页面和 JSON 都保留该状态。",
        "- **主榜不使用仓库 star**：平台榜看跨平台、名次、平台热度和更新；GitHub 榜单独使用仓库级 star、机构权威、更新和技能覆盖。",
        "",
        "## 领域分组",
        "",
        "| 场景组 | 领域 | 观察池 | 全平台总榜 | 子类数 |",
        "|---|---|---:|---:|---:|",
    ]
    for group in groups:
        for domain in group.get("domains") or []:
            meta = domains.get(domain) or {}
            lines.append(
                f"| {md(group.get('label') or '')} | **{md(meta.get('label') or domain)}** (`{domain}`) | "
                f"{obs_domains.get(domain, 0)} | {glob_domains.get(domain, 0)} | {len(meta.get('subcategories') or [])} |"
            )
    lines.extend([
        "",
        "## 各领域与子类",
        "",
    ])
    for domain in domain_order:
        meta = domains.get(domain) or {}
        lines.extend([
            f"### {meta.get('label') or domain} (`{domain}`)",
            "",
            meta.get("description") or "",
            "",
            "| 子类 | 中文 | 观察池 |",
            "|---|---|---:|",
        ])
        domain_sub = (sub_counts.get(domain) or {})
        for sub in meta.get("subcategories") or []:
            sid = sub.get("id")
            lines.append(f"| `{sid}` | {md(sub.get('label') or sid)} | {domain_sub.get(sid, 0)} |")
        lines.append("")
    lines.append(f"待分类：**{counts.get('unsorted', 0)}** 个（{float(counts.get('unsorted_rate') or 0):.2%}）。")
    return "\n".join(lines) + "\n"
def render_history_doc(history: dict, taxonomy: dict) -> str:
    history = history or {}
    snapshots = history.get("snapshots") or []
    counts = history.get("counts") or {}
    platform_limit = history_top_limit(history)
    platform_label = platform_top_label(platform_limit)
    lines = [
        "# 历史趋势与领域分榜",
        "",
        "本页解释 `catalog/history.json`、条目中的 `history` / `rank_change` / `domain_rank` 字段，以及搜索页的趋势列和领域分榜。所有趋势都来自真实快照。",
        "",
        "## 快照策略",
        "",
        "- 每个 UTC 日只取最新完整 4 平台快照；平台行数必须与当前快照一致；当前日固定使用当前 run；不会把同日多次刷新混成多个趋势点。",
        f"- 只选择与当前快照平台行数相同的历史快照（当前为 4 平台 × {platform_label}）。",
        "- 没有历史点时保持缺席，不插值、不生成假 sparkline。",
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
        "- `is_new`：上一快照不在榜（相对上一快照新上榜）。",
        "- `previous_coverage` / `coverage_change`：跨平台出现数变化。",
        "- `domain_rank` / `domain_previous_rank` / `domain_rank_change` / `domain_is_new` / `domain_trend`：领域分榜的同类字段；仅在实际领域中计算，`unsorted` 不强行分榜。",
        "- `appeared_in_snapshots`、`first_seen_day`：当前身份在本次窗口内出现过的快照数与最早日期。",
        "- `platform_rank_changes`：各平台上次/本次榜单名次与变化（详情抽屉显示）。",
        "",
        "## 领域分榜",
        "",
        "搜索页的“领域分榜”和 `domains/<domain>.md` 使用 `domain_rank`：",
        "",
        "- 领域内使用与全平台总榜**相同的抓取信号口径**，只是在当前领域内排序；不另外编造领域权重。",
        "- 教育领域保留 10 个主类，教育科研在 `research_teaching`；通用科研在独立 `research` 分榜的 9 个子类中。",
        f"- 领域分榜包含观察池中的 {platform_label} 与教育定向条目；只有进入全平台 {platform_label} 的条目才有历史趋势，定向-only 条目显示 `—`。",
        "",
        "## 相关文件",
        "",
        "- 全平台总榜：`catalog/global-leaderboard.json`，`global_rank` 与 `global_signal_score`。",
        "- 领域分榜：`catalog/domain-leaderboards.json` 与 `domains/<domain>.md`，`domain_rank`。",
        "- 已发布教育候选：`catalog/index.json` / `catalog/leaderboard.json`，状态只到 `high_quality_candidate`。",
        "",
        f"> {md(history.get('caveat') or '历史只来自真实快照，不插值、不按同名合并。')}",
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
    row_counts = counts.get("platform_row_counts") or {}
    per_platform = max((int(v or 0) for v in row_counts.values()), default=0) if isinstance(row_counts, dict) else 0
    platform_label = platform_top_label(per_platform)
    lines.extend([
        "",
        "## 观察池元数据",
        "",
        f"`catalog/observed.json` 包含 {counts.get('identities', 0)} 个平台观察身份（{counts.get('platform_top_rows', 0)} 条 {platform_label} + {counts.get('targeted_rows', 0)} 条教育定向），只保存名称、描述摘要、排名/指标、来源链接和分类，不复制第三方源码。名称、描述和商标归原作者/平台所有，仅用于发现与导航。",
        "",
    ])
    return "\n".join(lines)


def search_published_projection(item: dict) -> dict:
    keys = (
        "id", "display_name", "slug", "class", "class_label", "candidate_status",
        "domain", "domain_label", "subcategory", "subcategory_label", "primary_category", "primary_category_label",
        "audience", "subject", "grade", "output_format", "editability", "tags", "scene", "description",
        "source_platform", "platform_id", "repo", "repo_path", "commit", "source_url", "author",
        "source_tier", "authority", "priority", "teacher_specific", "repo_stars", "repo_stars_scope",
        "freshness_days", "freshness_limit_days",
        "license", "license_status", "license_basis", "license_note", "spec_status", "security_status",
        "static_quality_status", "gates", "platform_metrics", "skill_downloads", "skill_installs",
        "crawl_rank", "path", "has_source", "collected_at", "published_signal_score",
        "published_signal_components", "published_weights_used", "ranking",
        "observed_id", "history", "trend", "rank_change", "global_rank", "is_new", "domain_trend",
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
        "authority", "authority_label", "authority_score", "authority_basis", "is_official", "is_verified",
        "repo_stars", "repo_stars_repo", "repo_stars_scope", "star_band",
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
                      metrics: dict, compatibility: dict, history: dict | None = None,
                      github_board: dict | None = None, platform_boards: dict | None = None) -> dict:
    history = history or {}
    github_board = github_board or {}
    platform_boards = platform_boards or {}
    history_payload = {
        k: history.get(k) for k in (
            "current_snapshot_id", "previous_snapshot_id", "previous_day", "has_history",
            "policy", "caveat", "snapshots", "counts", "domain_counts",
        ) if k in history
    }
    boards = platform_boards.get("platforms") or {}
    platform_limit = platform_top_limit(observed, global_board)
    platform_label = platform_top_label(platform_limit)
    platform_summary = {
        p: {
            "label": PLATFORM_LABELS.get(p, p),
            "count": int((boards.get(p) or {}).get("count") or 0),
            "metric": (boards.get(p) or {}).get("metric")
            or ((metrics.get("platforms") or {}).get(p) or {}).get("metric")
            or ("仓库 star / 权威 / 更新 / 技能覆盖" if p == "github" else f"平台原生 {platform_label}"),
        }
        for p in PLATFORM_ORDER
    }
    github_items = github_board.get("items") or []
    return {
        "schema_version": 3,
        "site": "InnoSkillHub",
        "generated_at": published.get("generated_at") or observed.get("generated_at"),
        "repo_url": published.get("repo_url") or "https://github.com/Cloudlove93/InnoSkillHub",
        "pages_url": published.get("pages_url") or "https://cloudlove93.github.io/InnoSkillHub/",
        "note": "榜单用于发现与导航；已发布状态只到 high_quality_candidate。",
        "platform_labels": PLATFORM_LABELS,
        "taxonomy": taxonomy,
        "ranking_config": config,
        "metrics": {
            "published": metrics.get("published"),
            "observed_pool": metrics.get("observed_pool"),
            "global_leaderboard": metrics.get("global_leaderboard"),
            "history": metrics.get("history"),
            "platforms": metrics.get("platforms"),
            "github": metrics.get("github"),
        },
        "platform_summary": platform_summary,
        "github_summary": {
            "repositories": len(github_items),
            "sampled_skills": (github_board.get("counts") or {}).get("sampled_skills", 0),
            "authority_counts": (github_board.get("counts") or {}).get("authority_counts") or {},
            "star_band_counts": (github_board.get("counts") or {}).get("star_band_counts") or {},
            "top_repo": (github_items[0].get("repo") if github_items else None),
        },
        "published": [search_published_projection(x) for x in sorted_published(published.get("items") or [])],
        "observed": [search_observed_projection(x) for x in (observed.get("items") or [])],
        "global_leaderboard": {
            "scope": global_board.get("scope"),
            "counts": global_board.get("counts"),
            "top_ids": [x.get("id") for x in (global_board.get("items") or [])],
        },
        "history": history_payload,
        "data_files": {
            "search": "data/index.json",
            "details": "data/details/",
            "platforms": "data/platforms.json",
            "github": "data/github.json",
            "history": "catalog/history.json",
        },
        "compatibility": compatibility.get("items") or [],
    }


def _compact_platform_item(row: dict) -> dict:
    desc = str(row.get("description") or "")
    if len(desc) > 240:
        desc = desc[:239] + "…"
    keys = (
        "observed_id", "platform", "platform_rank", "platform_rank_metric", "platform_id", "owner",
        "source_developer", "display_name", "domain", "subcategory", "domain_label", "subcategory_label",
        "downloads", "installs", "platform_stars", "repo_stars", "repo_stars_scope", "star_band",
        "last_update", "freshness_age_days", "global_rank", "global_signal_score",
        "global_cross_platform_count", "authority", "authority_label", "authority_score",
        "is_official", "is_verified", "repo", "repo_path", "source_url", "license_hint", "version",
    )
    out = {k: row.get(k) for k in keys if k in row}
    out["description"] = desc
    return out


def _compact_github_item(row: dict) -> dict:
    desc = str(row.get("description") or "")
    if len(desc) > 420:
        desc = desc[:419] + "…"
    keys = (
        "github_rank", "repo", "repo_url", "head", "owner", "owner_type", "stars", "star_scope",
        "forks", "pushed_at", "freshness_age_days", "freshness_limit_days", "license_spdx",
        "license_status", "license_scope", "tier", "authority", "authority_label", "authority_score", "authority_basis",
        "is_official", "is_verified", "skill_count", "sampled_skill_count", "domain_counts",
        "primary_domain", "primary_domain_label", "github_signal_score", "github_signal_components",
    )
    out = {k: row.get(k) for k in keys if k in row}
    out["description"] = desc
    skills = []
    for s in row.get("sample_skills") or []:
        sd = str(s.get("description") or "")
        if len(sd) > 260:
            sd = sd[:259] + "…"
        skills.append({
            "name": s.get("name"), "repo_path": s.get("repo_path"), "domain": s.get("domain"),
            "subcategory": s.get("subcategory"), "domain_label": s.get("domain_label"),
            "subcategory_label": s.get("subcategory_label"), "description": sd,
            "header_license": s.get("header_license"), "source_url": s.get("source_url"),
            "classification_confidence": s.get("classification_confidence"),
            "classification_method": s.get("classification_method"),
        })
    out["sample_skills"] = skills
    return out


def write_search_data(published: dict, observed: dict, global_board: dict, taxonomy: dict, config: dict,
                      metrics: dict, compatibility: dict, history: dict,
                      github_board: dict | None = None, platform_boards: dict | None = None) -> None:
    """Write compact search payload, lazy per-domain details, and platform/GitHub boards."""
    platform_limit = platform_top_limit(observed, global_board)
    platform_label = platform_top_label(platform_limit)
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

    # Lazy platform boards: native platform boards, plus a GitHub board.
    boards = (platform_boards or {}).get("platforms") or {}
    platform_payload = {}
    for platform in PLATFORM_ORDER:
        board = boards.get(platform) or {}
        if platform == "github":
            continue
        platform_payload[platform] = {
            "platform": platform,
            "label": PLATFORM_LABELS.get(platform, platform),
            "count": int(board.get("count") or len(board.get("items") or [])),
            "items": [_compact_platform_item(row) for row in (board.get("items") or [])],
        }
    write_json_compact(DATA_DIR / "platforms.json", {
        "schema_version": 1,
        "generated_at": (platform_boards or {}).get("generated_at") or published.get("generated_at"),
        "as_of": (platform_boards or {}).get("as_of") or observed.get("as_of"),
        "note": f"分平台榜保留各平台自己的 {platform_label} 名次；不跨平台相加。",
        "platforms": platform_payload,
    })

    github_payload = {
        "schema_version": 1,
        "generated_at": (github_board or {}).get("generated_at") or published.get("generated_at"),
        "as_of": (github_board or {}).get("as_of") or observed.get("as_of"),
        "note": (github_board or {}).get("note") or "GitHub 热榜（仓库级 star + 机构权威 + 更新 + 技能覆盖）。",
        "scope": (github_board or {}).get("scope") or {},
        "counts": (github_board or {}).get("counts") or {},
        "items": [_compact_github_item(row) for row in ((github_board or {}).get("items") or [])],
    }
    write_json_compact(DATA_DIR / "github.json", github_payload)

    write_json_compact(DATA_DIR / "index.json", search_projection(
        published, observed, global_board, taxonomy, config, metrics, compatibility, history,
        github_board, platform_boards,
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
    platform_boards = load_json(CATALOG / "platform-leaderboards.json", {}) or {}
    github_board = load_json(CATALOG / "github-leaderboard.json", {}) or {}
    pb_platforms = dict(platform_boards.get("platforms") or {})
    if "github" not in pb_platforms and github_board.get("items"):
        pb_platforms["github"] = {
            "platform": "github", "label": "GitHub",
            "count": len(github_board.get("items") or []), "items": github_board.get("items") or [],
        }
    platform_boards["platforms"] = pb_platforms
    domain_order = list(taxonomy.get("domain_order") or [])

    if not published.get("items"):
        print("catalog/index.json missing published items; run the exporter first", file=sys.stderr)
        return 1
    if not observed.get("items") or not global_board.get("items") or not taxonomy.get("domains"):
        print("observed/global/taxonomy artifacts missing; run the exporter first", file=sys.stderr)
        return 1

    published, observed, global_board = ensure_structure(published, observed, global_board, taxonomy, config)
    platform_label = platform_top_label(platform_top_limit(observed, global_board))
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
            "items": obs_domain,
            "published_items": pub_domain,
        }
    domains["unsorted"] = {
        "domain": None,
        "label": "待分类",
        "count": sum(1 for x in obs_items if not x.get("domain")),
        "items": [x for x in obs_items if not x.get("domain")],
    }
    domain_boards = {
        "schema_version": 2,
        "generated_at": published.get("generated_at") or observed.get("generated_at"),
        "as_of": observed.get("as_of"),
        "note": f"按领域过滤的观察榜；全平台总榜在前，定向/搜索发现仅在无 {platform_label} 排名时列后。",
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
        "note": "已发布教育候选榜：四门禁 + 候选信号排序；不参与全平台总榜。",
        "weights": (config.get("published_candidate_board") or {}).get("weights") or {},
        "items": [
            {k: item.get(k) for k in (
                "id", "display_name", "slug", "class", "candidate_status", "domain", "domain_label",
                "subcategory", "subcategory_label", "primary_category",
                "source_tier", "authority", "priority", "teacher_specific", "repo", "repo_path", "commit", "source_url",
                "license", "license_status", "repo_stars", "freshness_days", "platform_metrics",
                "published_signal_score", "published_signal_components", "published_weights_used",
                "ranking", "path", "has_source",
            ) if k in item}
            for item in sorted_published(pub_items)
        ],
    })

    # Render human-readable pages.
    write_visual_assets(published, observed, global_board, taxonomy, history, github_board, platform_boards)
    write_text(ROOT / "README.md", render_readme(published, observed, global_board, taxonomy, config, metrics, compatibility, history, github_board, platform_boards))
    write_text(SKILLS / "README.md", render_skills_index(pub_items))
    write_text(SKILLS / "open-source" / "README.md", render_open_source_readme(pub_items))
    sync_static_doc_counts(
        len(pub_items),
        verified_file=sum(1 for item in pub_items if item.get("license_status") == "verified_file"),
    )
    domain_lines = [f"# {len(domain_order)} 个领域", ""]
    group_labels = {d: (g.get("label") or g.get("id")) for g in (taxonomy.get("groups") or []) for d in (g.get("domains") or [])}
    for d in domain_order:
        meta = (taxonomy.get("domains") or {}).get(d, {})
        domain_lines.append(f"- **{group_labels.get(d, '其他')}** · [{(meta.get('label') or d)}]({d}.md) — 观察 {(observed.get('counts') or {}).get('domain_counts', {}).get(d, 0)} · 子类 {len(meta.get('subcategories') or [])} 个")
    domain_lines.extend(["", "证据不足保持 `unsorted`，不设 `general` 领域；跨领域能力只写 `also_general` 标签。", ""])
    write_text(DOMAIN_DIR / "README.md", "\n".join(domain_lines))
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

    write_text(ROOT / "docs/ranking.md", render_ranking(config, global_board, published, observed, history, github_board, platform_boards))
    write_text(ROOT / "docs/history-trends.md", render_history_doc(history, taxonomy))
    write_text(ROOT / "docs/discovery.md", render_discovery(observed, global_board, taxonomy, history, github_board, platform_boards))
    write_text(ROOT / "docs/taxonomy.md", render_taxonomy(taxonomy, observed))
    write_text(ROOT / "docs/compatibility.md", render_compatibility(compatibility))
    write_text(ROOT / "NOTICE.md", render_notice(pub_items, observed))
    write_search_data(published, observed, global_board, taxonomy, config, metrics, compatibility, history, github_board, platform_boards)
    print(f"built {len(pub_items)} published candidates, {len(obs_items)} observed identities, {len(global_board.get('items') or [])} global leaderboard identities, {len(github_board.get('items') or [])} GitHub repos, {len(domain_order)} domains")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
