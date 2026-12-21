#!/usr/bin/env python3
"""Fail-closed validation for the public InnoSkillHub catalog.

Validates:
* the 12-domain / granular research taxonomy (no ``general`` domain),
* published ``high_quality_candidate`` entries and their source/license files,
* metadata-only observed pool, native per-platform boards and GitHub board,
* 4-platform global leaderboard with authority/star fields kept separate,
* ranking weights (global board has no education/teacher bias),
* required generated pages/templates and security hygiene (no tokens, no
  internal absolute paths, no symlinks).
"""
from __future__ import annotations

import json
import re
import sys
from collections import Counter
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent.parent
CATALOG = ROOT / "catalog"
DOMAIN_ORDER = (
    "education", "research", "office", "software", "data_ai",
    "creative", "business", "finance_legal", "security", "agent_tools",
    "engineering", "lifestyle",
)
EDUCATION_SUBCATEGORIES = {
    "courseware", "lesson_design", "assessment", "grading", "tutoring",
    "document", "data_visual", "communication_admin", "research_teaching", "tools_integration",
}
RESEARCH_SUBCATEGORIES = {
    "literature_review", "paper_reading", "experiment_design", "scientific_writing",
    "citation_management", "peer_review", "research_data", "research_projects", "other",
}
PLATFORMS = {"clawhub", "skillhub", "modelscope", "skills_sh"}
PLATFORM_BOARDS = {"clawhub", "skillhub", "modelscope", "skills_sh", "github"}
AUTHORITIES = {"official_org", "verified_publisher", "curated_registry", "known_maintainer", "community"}
STAR_BANDS = {"1000+", "100-999", "20-99", "<20", "unknown"}
CLASSES = {"inno-spark-only", "commercial-apply", "open-source"}
LICENSE_STATUSES = {"verified_file", "frontmatter_declared"}
CANDIDATE_STATUS = "high_quality_candidate"
MATCH_BASES = {
    "single_entry", "same_platform_id", "repo_path", "repo_skill_slug", "repo_skill_name",
    "raw_identity", "registry_mirror_owner", "publisher_platform_slug",
}
REQUIRED_PUBLISHED = {
    "id", "display_name", "slug", "class", "candidate_status", "domain", "subcategory",
    "primary_category", "scene", "source_url", "license", "license_status", "spec_status",
    "security_status", "static_quality_status", "gates", "path", "has_source",
    "published_signal_components",
}
REQUIRED_OBSERVED = {
    "id", "status", "display_name", "domain", "subcategory", "classification_status",
    "source_platforms", "cross_platform_count", "platform_entries", "gate_status", "has_source",
}
ABS_PATH_RE = re.compile(r"(?:^|\s)/(?:inspire|home|root|tmp)/")
# Detect credential-shaped strings without flagging ordinary hyphenated skill
# slugs (for example a forensic skill named
# ``acquiring-disk-image-with-dd-and-dcfldd`` contains ``sk-image-...`` as a
# substring).  Require a token boundary and either the classic alphanumeric
# `sk-` shape or an explicit project/service-account prefix.
TOKEN_RE = re.compile(
    r"(?<![A-Za-z0-9_-])(?:"
    r"gh[pousr]_[A-Za-z0-9]{20,}|"
    r"github_pat_[A-Za-z0-9_]{20,}|"
    r"sk-(?:proj-|svcacct-|admin-)[A-Za-z0-9_-]{16,}|"
    r"sk-[A-Za-z0-9]{20,}|"
    r"AKIA[0-9A-Z]{16}"
    r")(?![A-Za-z0-9_-])"
)
MD_LINK_RE = re.compile(r"\[[^\]]*\]\(([^)]+)\)")


def load_json(path: Path, errors: list[str], label: str):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        errors.append(f"{label}: cannot read JSON ({exc})")
        return None


def close_enough(left: float, right: float, tol: float = 1e-6) -> bool:
    return abs(float(left) - float(right)) <= tol


def check_weights(weights: dict, label: str, errors: list[str]) -> None:
    if not isinstance(weights, dict) or not weights:
        errors.append(f"{label}: missing weights")
        return
    try:
        total = sum(float(v) for v in weights.values())
    except (TypeError, ValueError):
        errors.append(f"{label}: non-numeric weight")
        return
    if not close_enough(total, 1.0, 1e-4):
        errors.append(f"{label}: weights sum to {total:.6f}, expected 1.0")


def check_taxonomy(taxonomy: dict, errors: list[str]) -> None:
    if taxonomy.get("domain_order") != list(DOMAIN_ORDER):
        errors.append(f"taxonomy: expected domain_order {list(DOMAIN_ORDER)}, got {taxonomy.get('domain_order')}")
    domains = taxonomy.get("domains") or {}
    if set(domains) != set(DOMAIN_ORDER):
        errors.append(f"taxonomy: domains mismatch: {sorted(domains)}")
    if "general" in domains:
        errors.append("taxonomy: forbidden general domain present")
    if (taxonomy.get("general") or {}).get("is_domain") is not False:
        errors.append("taxonomy: general.is_domain must be false")
    edu = domains.get("education") or {}
    edu_sub = {x.get("id") for x in (edu.get("subcategories") or []) if isinstance(x, dict)}
    if edu_sub != EDUCATION_SUBCATEGORIES:
        errors.append(f"taxonomy: education subcategories mismatch: {sorted(edu_sub)}")
    if "general" in edu_sub:
        errors.append("taxonomy: education must not have a general subcategory")
    research = domains.get("research") or {}
    research_sub = {x.get("id") for x in (research.get("subcategories") or []) if isinstance(x, dict)}
    if not RESEARCH_SUBCATEGORIES.issubset(research_sub):
        errors.append(f"taxonomy: research missing subcategories: {sorted(RESEARCH_SUBCATEGORIES - research_sub)}")
    if (taxonomy.get("education") or {}).get("has_general_subcategory") is not False:
        errors.append("taxonomy: education.has_general_subcategory must be false")
    if (taxonomy.get("education") or {}).get("research_subcategory") != "research_teaching":
        errors.append("taxonomy: education research_subcategory must be research_teaching")
    for domain in DOMAIN_ORDER:
        meta = domains.get(domain) or {}
        if not meta.get("label") or not meta.get("description"):
            errors.append(f"taxonomy: {domain} missing label/description")
        subs = meta.get("subcategories") or []
        if not subs or any(not isinstance(s, dict) or not s.get("id") or not s.get("label") for s in subs):
            errors.append(f"taxonomy: {domain} has malformed subcategories")
    groups = taxonomy.get("groups") or []
    grouped = [d for g in groups for d in (g.get("domains") or [])]
    if set(grouped) != set(DOMAIN_ORDER) or len(grouped) != len(DOMAIN_ORDER):
        errors.append("taxonomy: groups must cover every domain exactly once")


def check_published(catalog: dict, taxonomy: dict, errors: list[str]) -> tuple[Counter, int]:
    items = catalog.get("items") or []
    if not items:
        errors.append("catalog/index.json has no published items")
    domains = taxonomy.get("domains") or {}
    ids, paths, slugs = set(), set(), set()
    class_counts = Counter()
    for item in items:
        iid = item.get("id")
        missing = sorted(k for k in REQUIRED_PUBLISHED if k not in item)
        if missing:
            errors.append(f"{iid or '?'}: missing published fields {missing}")
        if iid in ids:
            errors.append(f"duplicate published id: {iid}")
        ids.add(iid)
        candidate_status = item.get("candidate_status")
        if candidate_status != CANDIDATE_STATUS:
            errors.append(f"{iid}: candidate_status is {candidate_status!r}, expected {CANDIDATE_STATUS!r}")
        klass = item.get("class")
        class_counts[klass] += 1
        if klass not in CLASSES:
            errors.append(f"{iid}: invalid class {klass!r}")
        domain = item.get("domain")
        sub = item.get("subcategory")
        if domain not in domains:
            errors.append(f"{iid}: invalid domain {domain!r}")
        else:
            valid_subs = {s.get("id") for s in (domains.get(domain) or {}).get("subcategories") or []}
            if sub not in valid_subs:
                errors.append(f"{iid}: subcategory {sub!r} not in {domain}")
        if item.get("primary_category") not in EDUCATION_SUBCATEGORIES and domain == "education":
            errors.append(f"{iid}: invalid education primary_category {item.get('primary_category')!r}")
        path = str(item.get("path") or "")
        if path in paths:
            errors.append(f"duplicate published path: {path}")
        paths.add(path)
        expected_prefix = f"skills/{klass}/{domain}/{sub}/"
        if not path.startswith(expected_prefix) or ".." in Path(path).parts:
            errors.append(f"{iid}: unsafe or misplaced path {path!r}; expected prefix {expected_prefix!r}")
        slug_key = (klass, domain, sub, str(item.get("slug") or ""))
        if slug_key in slugs:
            errors.append(f"{iid}: duplicate class/domain/subcategory/slug")
        slugs.add(slug_key)
        skill_dir = ROOT / path
        if not (skill_dir / "README.md").is_file():
            errors.append(f"{iid}: missing skill README")
        if not (skill_dir / "provenance.json").is_file():
            errors.append(f"{iid}: missing provenance.json")
        source_dir = skill_dir / "source"
        if item.get("has_source"):
            if not source_dir.is_dir() or not any(p.is_file() for p in source_dir.rglob("*")):
                errors.append(f"{iid}: has_source but source/ is empty")
            if not (skill_dir / "licenses").is_dir():
                errors.append(f"{iid}: missing licenses/ directory")
            if not item.get("license"):
                errors.append(f"{iid}: published source has no license")
            if item.get("license_status") not in LICENSE_STATUSES:
                errors.append(f"{iid}: published source license_status {item.get('license_status')!r} not in {sorted(LICENSE_STATUSES)}")
            if item.get("license_status") == "frontmatter_declared":
                basis = str(item.get("license_basis") or "").casefold()
                if "frontmatter" not in basis or "standalone" not in basis:
                    errors.append(f"{iid}: frontmatter_declared lacks explicit no-standalone-file basis")
                lic_readme = skill_dir / "licenses" / "README.md"
                if not lic_readme.is_file():
                    errors.append(f"{iid}: frontmatter_declared missing licenses/README.md")
                elif "frontmatter" not in lic_readme.read_text(encoding="utf-8", errors="ignore").casefold():
                    errors.append(f"{iid}: licenses/README.md does not document frontmatter evidence")
        else:
            if source_dir.exists() and any(source_dir.rglob("*")):
                errors.append(f"{iid}: has_source=false but source/ contains files")
        if klass in ("inno-spark-only", "commercial-apply") and item.get("has_source"):
            errors.append(f"{iid}: {klass} must not have source in this first release without explicit authorization")
    if catalog.get("candidate_status") != CANDIDATE_STATUS:
        errors.append("catalog/index.json candidate_status must be high_quality_candidate")
    return class_counts, len(ids)


def check_observed(observed: dict, taxonomy: dict, errors: list[str]) -> None:
    items = observed.get("items") or []
    if not items:
        errors.append("catalog/observed.json has no items")
    domains = taxonomy.get("domains") or {}
    ids = set()
    top_entry_count = 0
    for item in items:
        iid = item.get("id")
        missing = sorted(k for k in REQUIRED_OBSERVED if k not in item)
        if missing:
            errors.append(f"{iid or '?'}: missing observed fields {missing}")
        if iid in ids:
            errors.append(f"duplicate observed id: {iid}")
        ids.add(iid)
        if item.get("status") != "observed":
            errors.append(f"{iid}: observed status must be 'observed'")
        if item.get("gate_status") != "not_evaluated":
            errors.append(f"{iid}: observed gate_status must be 'not_evaluated'")
        if item.get("has_source") is not False:
            errors.append(f"{iid}: observed item must have has_source=false")
        if "path" in item and item.get("path"):
            errors.append(f"{iid}: observed item must not have a published source path")
        classification_status = item.get("classification_status")
        domain = item.get("domain")
        sub = item.get("subcategory")
        if classification_status == "unsorted":
            if domain is not None or sub is not None:
                errors.append(f"{iid}: unsorted observed item must have null domain/subcategory")
        elif classification_status == "classified":
            if domain not in domains:
                errors.append(f"{iid}: invalid observed domain {domain!r}")
            else:
                valid_subs = {s.get("id") for s in (domains.get(domain) or {}).get("subcategories") or []}
                if sub not in valid_subs:
                    errors.append(f"{iid}: invalid observed subcategory {sub!r} for {domain}")
        else:
            errors.append(f"{iid}: invalid classification_status {classification_status!r}")
        entries = item.get("platform_entries") or []
        if not entries:
            errors.append(f"{iid}: missing platform_entries")
        platforms = set()
        for entry in entries:
            platform = entry.get("platform")
            if platform not in PLATFORMS:
                errors.append(f"{iid}: invalid platform {platform!r}")
            platforms.add(platform)
            url = str(entry.get("source_url") or "")
            if url and not url.startswith(("https://", "http://")):
                errors.append(f"{iid}: non-http source_url {url!r}")
            if entry.get("raw_rank") is not None and ({"platform_top", "platform_top100"} & set(entry.get("sample_scopes") or [])):
                top_entry_count += 1
        if sorted(platforms) != sorted(item.get("source_platforms") or []):
            errors.append(f"{iid}: source_platforms mismatch")
        if len(platforms) != item.get("cross_platform_count"):
            errors.append(f"{iid}: cross_platform_count mismatch")
        if item.get("match_basis") not in MATCH_BASES:
            errors.append(f"{iid}: unexpected match_basis {item.get('match_basis')!r}")
        if item.get("authority") not in AUTHORITIES:
            errors.append(f"{iid}: invalid authority {item.get('authority')!r}")
        if item.get("star_band") not in STAR_BANDS:
            errors.append(f"{iid}: invalid star_band {item.get('star_band')!r}")
        if item.get("repo_stars") is not None and item.get("repo_stars_scope") != "repository":
            errors.append(f"{iid}: repo_stars must be repository-scoped")
    counts = observed.get("counts") or {}
    if counts.get("platform_top_rows") != 400 or top_entry_count != 400:
        # Allow future 4x500 runs, but require raw row count consistency.
        if counts.get("platform_top_rows") not in (400, 2000) or top_entry_count != counts.get("platform_top_rows"):
            errors.append(f"observed: expected 400 (4x100) or 2000 (4x500) platform-board entries, got counts={counts.get('platform_top_rows')} entries={top_entry_count}")
    if counts.get("targeted_rows") != 100:
        errors.append(f"observed: targeted_rows must be 100 for this pilot, got {counts.get('targeted_rows')}")
    if counts.get("raw_rows") != (counts.get("platform_top_rows") or 0) + (counts.get("targeted_rows") or 0):
        errors.append("observed: raw_rows does not equal top + targeted rows")
    if counts.get("identities") != len(items):
        errors.append("observed: identities count mismatch")
    if counts.get("unsorted") != sum(1 for x in items if x.get("classification_status") == "unsorted"):
        errors.append("observed: unsorted count mismatch")


def check_global_board(board: dict, observed: dict, config: dict, errors: list[str]) -> None:
    items = board.get("items") or []
    if not items:
        errors.append("global leaderboard has no items")
        return
    obs_counts = observed.get("counts") or {}
    if len(items) != obs_counts.get("global_leaderboard_identities"):
        errors.append("global leaderboard identity count does not match observed counts")
    ranks = [x.get("global_rank") for x in items]
    if ranks != list(range(1, len(items) + 1)):
        errors.append("global leaderboard ranks are not sequential")
    scores = [float(x.get("global_signal_score") or 0.0) for x in items]
    if any(scores[i] < scores[i + 1] - 1e-9 for i in range(len(scores) - 1)):
        errors.append("global leaderboard is not sorted descending")
    for item in items:
        if item.get("match_basis") not in MATCH_BASES:
            errors.append(f"global {item.get('id')}: invalid match_basis {item.get('match_basis')!r}")
        if item.get("previous_rank") is not None and item.get("global_rank") is not None and item.get("rank_change") is not None:
            if int(item.get("rank_change")) != int(item["previous_rank"]) - int(item["global_rank"]):
                errors.append(f"global {item.get('id')}: rank_change does not equal previous_rank - global_rank")
        if item.get("trend") not in (None, "up", "down", "flat", "new", "no_history"):
            errors.append(f"global {item.get('id')}: invalid trend {item.get('trend')!r}")
        if "history" in item:
            history = item.get("history")
            if not isinstance(history, list):
                errors.append(f"global {item.get('id')}: history must be a list")
            elif history and not any(isinstance(x, dict) and x.get("present") for x in history):
                errors.append(f"global {item.get('id')}: history has no present point")
        if "name_only" in str(item.get("match_basis") or ""):
            errors.append(f"global {item.get('id')}: name-only merge forbidden")
        if not 1 <= int(item.get("global_cross_platform_count") or 0) <= 4:
            errors.append(f"global {item.get('id')}: invalid cross-platform count")
        comps = item.get("global_signal_components") or {}
        if not comps:
            errors.append(f"global {item.get('id')}: missing signal components")
        if "education_fit" in comps or "education_fit" in (item.get("weights_used") or {}):
            errors.append(f"global {item.get('id')}: education_fit must not affect the global leaderboard")
        if "repo_stars" in comps or "repo_stars" in (item.get("weights_used") or {}):
            errors.append(f"global {item.get('id')}: repo_stars must not affect the global leaderboard")
        if item.get("authority") not in AUTHORITIES:
            errors.append(f"global {item.get('id')}: invalid authority {item.get('authority')!r}")
        if item.get("star_band") not in STAR_BANDS:
            errors.append(f"global {item.get('id')}: invalid star_band {item.get('star_band')!r}")
        if item.get("repo_stars") is not None and item.get("repo_stars_scope") != "repository":
            errors.append(f"global {item.get('id')}: repo_stars must be repository-scoped")
    gw = (config.get("global_leaderboard") or {}).get("weights") or {}
    if "education_fit" in gw or "teacher_fit" in gw:
        errors.append("ranking config: global leaderboard weights must not include education_fit/teacher_fit")
    check_weights(gw, "ranking-config global_leaderboard", errors)
    pw = (config.get("published_candidate_board") or {}).get("weights") or {}
    check_weights(pw, "ranking-config published_candidate_board", errors)
    ghw = (config.get("github_leaderboard") or {}).get("weights") or {}
    check_weights(ghw, "ranking-config github_leaderboard", errors)
    if config.get("is_quality_score") is not False:
        errors.append("ranking config: is_quality_score must be false")


def check_domain_boards(boards: dict, observed: dict, errors: list[str]) -> None:
    domains = boards.get("domains") or {}
    expected = set(DOMAIN_ORDER) | {"unsorted"}
    if set(domains) != expected:
        errors.append(f"domain-leaderboards mismatch: {sorted(domains)}")
    counts = (observed.get("counts") or {}).get("domain_counts") or {}
    for key in expected:
        got = (domains.get(key) or {}).get("count")
        want = counts.get(key, 0)
        if got != want:
            errors.append(f"domain-leaderboards {key}: count {got} != observed {want}")


def check_platform_boards(boards: dict, observed: dict, github: dict, errors: list[str]) -> None:
    platforms = boards.get("platforms") or {}
    if set(platforms) != PLATFORM_BOARDS:
        errors.append(f"platform-leaderboards mismatch: {sorted(platforms)}")
        return
    for platform in PLATFORMS:
        board = platforms.get(platform) or {}
        items = board.get("items") or []
        if board.get("count") != len(items):
            errors.append(f"platform-leaderboards {platform}: count mismatch")
        top_rows = int((observed.get("counts") or {}).get("platform_top_rows") or 0)
        row_counts = (observed.get("counts") or {}).get("platform_row_counts") or {}
        expected_count = row_counts.get(platform)
        if expected_count is None and top_rows in (400, 2000):
            expected_count = top_rows // 4
        if expected_count is not None and len(items) != int(expected_count):
            errors.append(
                f"platform-leaderboards {platform}: items {len(items)} != expected {int(expected_count)}"
            )
        ranks = [x.get("platform_rank") for x in items]
        if ranks != sorted(ranks):
            errors.append(f"platform-leaderboards {platform}: not sorted by native rank")
        if len(set(ranks)) != len(ranks):
            errors.append(f"platform-leaderboards {platform}: duplicate native ranks")
    gb = platforms.get("github") or {}
    if gb.get("count") not in (None, len(github.get("items") or [])):
        errors.append("platform-leaderboards github: count does not match github leaderboard")


def check_github_board(board: dict, errors: list[str]) -> None:
    items = board.get("items") or []
    if not items:
        errors.append("github leaderboard has no items")
        return
    ranks = [x.get("github_rank") for x in items]
    if ranks != list(range(1, len(items) + 1)):
        errors.append("github leaderboard ranks are not sequential")
    scores = [float(x.get("github_signal_score") or 0.0) for x in items]
    if any(scores[i] < scores[i + 1] - 1e-9 for i in range(len(scores) - 1)):
        errors.append("github leaderboard is not sorted by signal score")
    for item in items:
        repo = item.get("repo")
        if not repo or "/" not in repo:
            errors.append(f"github {repo!r}: invalid repository")
        if item.get("star_scope") != "repository":
            errors.append(f"github {repo}: star_scope must be repository")
        if item.get("archived") is not False:
            errors.append(f"github {repo}: archived must be false")
        if not re.fullmatch(r"[0-9a-f]{40}", str(item.get("head") or "")):
            errors.append(f"github {repo}: missing immutable commit head")
        if item.get("license_status") != "verified_repo_license" or not item.get("license_spdx"):
            errors.append(f"github {repo}: license must be verified")
        if item.get("license_scope") not in (None, "repository", "per_skill"):
            errors.append(f"github {repo}: invalid license_scope {item.get('license_scope')!r}")
        if item.get("authority") not in AUTHORITIES:
            errors.append(f"github {repo}: invalid authority {item.get('authority')!r}")
        if not item.get("sample_skills"):
            errors.append(f"github {repo}: no sampled SKILL.md")
    for item in items:
        for skill in item.get("sample_skills") or []:
            if skill.get("domain") not in DOMAIN_ORDER:
                errors.append(f"github skill {skill.get('name')!r}: unclassified domain")


def check_metrics(metrics: dict, published: dict, observed: dict, global_board: dict, errors: list[str], github: dict | None = None) -> None:
    for key in ("external_model_tokens", "candidate_code_executions", "llm_rubric_calls", "judge_calls", "bench_runs"):
        if metrics.get(key) != 0:
            errors.append(f"metrics: {key} must be 0, got {metrics.get(key)!r}")
    pub = metrics.get("published") or {}
    if pub.get("candidate_status") != CANDIDATE_STATUS:
        errors.append("metrics: published candidate_status mismatch")
    if pub.get("identities") != len(published.get("items") or []):
        errors.append("metrics: published identities mismatch")
    obs = metrics.get("observed_pool") or {}
    if obs.get("identities") != len(observed.get("items") or []):
        errors.append("metrics: observed identities mismatch")
    if obs.get("has_source") is not False or obs.get("gate_status") != "not_evaluated":
        errors.append("metrics: observed pool must be metadata-only and not_evaluated")
    glob = metrics.get("global_leaderboard") or {}
    if glob.get("identities") != len(global_board.get("items") or []):
        errors.append("metrics: global leaderboard identities mismatch")
    if obs.get("domain_count") != len(DOMAIN_ORDER):
        errors.append(f"metrics: observed domain_count {obs.get('domain_count')} != {len(DOMAIN_ORDER)}")
    if github is not None:
        gh_metrics = metrics.get("github") or {}
        if gh_metrics.get("repositories") != len(github.get("items") or []):
            errors.append("metrics: github repositories mismatch")


def check_history(history: dict, published: dict, observed: dict, global_board: dict, errors: list[str]) -> None:
    if not isinstance(history, dict) or not history:
        errors.append("catalog/history.json is empty or malformed")
        return
    snapshots = history.get("snapshots") or []
    if not snapshots:
        errors.append("history: no snapshots")
        return
    days = [s.get("day") for s in snapshots]
    if len(days) != len(set(days)):
        errors.append("history: more than one snapshot for the same UTC day")
    current = [s for s in snapshots if s.get("is_current")]
    if len(current) != 1:
        errors.append("history: exactly one current snapshot required")
    if current and current[0].get("run_id") != published.get("run_id"):
        errors.append("history: current snapshot does not match published run_id")
    counts = history.get("counts") or {}
    if counts.get("current_identities") != len(global_board.get("items") or []):
        errors.append("history: current_identities does not match global leaderboard")
    if len(snapshots) > 1 and not history.get("previous_snapshot_id"):
        errors.append("history: previous_snapshot_id missing with multiple snapshots")
    for snap in snapshots:
        if not snap.get("day") or not snap.get("run_id") or snap.get("platform_rows", 0) <= 0:
            errors.append(f"history: malformed snapshot {snap.get('run_id')!r}")
        if snap.get("identities", 0) <= 0:
            errors.append(f"history: snapshot {snap.get('run_id')!r} has no identities")
    for item in global_board.get("items") or []:
        if counts.get("current_identities") and item.get("in_global_leaderboard") and not item.get("history"):
            errors.append(f"global {item.get('id')}: missing history series")
            break


def check_required_files(taxonomy: dict, errors: list[str]) -> None:
    required = [
        "README.md", "NOTICE.md", "LICENSE",
        "docs/assets/hero-banner.svg", "docs/assets/stat-global.svg",
        "docs/assets/stat-observed.svg", "docs/assets/stat-published.svg",
        "docs/assets/stat-domains.svg", "docs/assets/top-global.svg", "docs/assets/history-summary.svg",
        "docs/assets/domain-distribution.svg", "docs/assets/education-categories.svg",
        "docs/assets/github-top.svg", "docs/assets/stat-github.svg", "docs/assets/favicon.svg",
        "catalog/index.json", "catalog/observed.json", "catalog/global-leaderboard.json",
        "catalog/history.json", "catalog/domain-leaderboards.json", "catalog/taxonomy.json",
        "catalog/platform-leaderboards.json", "catalog/github-leaderboard.json",
        "catalog/ranking-config.json", "catalog/compatibility.json", "catalog/metrics.json",
        "catalog/leaderboard.json",
        "docs/data/index.json", "docs/data/platforms.json", "docs/data/github.json",
        "docs/ranking.md", "docs/discovery.md", "docs/taxonomy.md", "docs/design-research.md",
        "docs/history-trends.md", "docs/compatibility.md",
        "docs/license-policy.md", "docs/usage.md",
        "docs/templates/inno-spark-only.md", "docs/templates/commercial-apply.md",
        "docs/templates/open-source.md",
        "domains/README.md", "categories/README.md",
        "skills/inno-spark-only/README.md", "skills/commercial-apply/README.md",
        "skills/open-source/README.md",
    ]
    for name in required:
        if not (ROOT / name).is_file():
            errors.append(f"missing generated/doc file: {name}")
    for domain in taxonomy.get("domain_order") or []:
        if not (ROOT / "domains" / f"{domain}.md").is_file():
            errors.append(f"missing domain page: domains/{domain}.md")
    edu = (taxonomy.get("domains") or {}).get("education") or {}
    for sub in edu.get("subcategories") or []:
        if isinstance(sub, dict) and not (ROOT / "categories" / f"{sub.get('id')}.md").is_file():
            errors.append(f"missing education category page: categories/{sub.get('id')}.md")
    for domain in list(taxonomy.get("domain_order") or []) + ["unsorted"]:
        detail = ROOT / "docs" / "data" / "details" / f"{domain}.json"
        if not detail.is_file():
            errors.append(f"missing lazy detail file: docs/data/details/{domain}.json")
        else:
            try:
                json.loads(detail.read_text(encoding="utf-8"))
            except ValueError as exc:
                errors.append(f"invalid detail JSON docs/data/details/{domain}.json: {exc}")


def check_security_and_links(errors: list[str]) -> None:
    for path in ROOT.rglob("*"):
        if ".git" in path.parts:
            continue
        if path.is_symlink():
            errors.append(f"symlink not allowed: {path.relative_to(ROOT)}")
        elif path.is_file() and path.stat().st_size > 50_000_000:
            errors.append(f"oversized file: {path.relative_to(ROOT)}")

    scan_dirs = [ROOT / "catalog", ROOT / "docs", ROOT / "scripts", ROOT / ".github"]
    scan_files = [ROOT / "README.md", ROOT / "NOTICE.md", ROOT / "LICENSE"]
    scan_dirs.append(ROOT / "domains")
    scan_dirs.append(ROOT / "categories")
    candidates = [p for d in scan_dirs if d.exists() for p in d.rglob("*") if p.is_file()]
    candidates.extend(p for p in scan_files if p.is_file())
    for path in candidates:
        if path.suffix not in (".json", ".md", ".py", ".yml", ".yaml", ".html", ".js", ".css", ".txt", ""):
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        if ABS_PATH_RE.search(text):
            errors.append(f"absolute runtime path in {path.relative_to(ROOT)}")
        if TOKEN_RE.search(text):
            errors.append(f"token-like string in {path.relative_to(ROOT)}")
        stale_paths = ("skills/open-source/" + "courseware/", "skills/open-source/" + "lesson_design/")
        if any(stale in text for stale in stale_paths):
            errors.append(f"stale pre-v2 education path in {path.relative_to(ROOT)}")

    # SVG assets are generated locally; never allow scripts or event handlers.
    for path in (ROOT / "docs" / "assets").glob("*.svg") if (ROOT / "docs" / "assets").exists() else []:
        text = path.read_text(encoding="utf-8", errors="ignore")
        if re.search(r"<script\b|javascript:|onload\s*=|onerror\s*=", text, re.I):
            errors.append(f"unsafe SVG content in {path.relative_to(ROOT)}")

    # Check relative Markdown links in generated human pages. External links,
    # anchors and links inside code are ignored.
    md_files = [ROOT / "README.md", ROOT / "NOTICE.md"]
    md_files += [p for p in (ROOT / "domains").glob("*.md")] if (ROOT / "domains").exists() else []
    md_files += [p for p in (ROOT / "categories").glob("*.md")] if (ROOT / "categories").exists() else []
    md_files += [p for p in (ROOT / "docs").glob("*.md")] if (ROOT / "docs").exists() else []
    for path in md_files:
        if not path.is_file():
            continue
        text = path.read_text(encoding="utf-8", errors="ignore")
        text = re.sub(r"```.*?```", "", text, flags=re.S)
        targets = [m.group(1).strip().strip("<>") for m in MD_LINK_RE.finditer(text)]
        targets += [m.group(1).strip() for m in re.finditer(r'<img\b[^>]*\bsrc=["\']([^"\']+)["\']', text, re.I)]
        for target in targets:
            if not target or target.startswith(("#", "http://", "https://", "mailto:", "data:", "/")):
                continue
            target = unquote(target.split("#", 1)[0])
            if not target:
                continue
            resolved = (path.parent / target).resolve()
            try:
                resolved.relative_to(ROOT.resolve())
            except ValueError:
                errors.append(f"link escapes repo: {path.relative_to(ROOT)} -> {target}")
                continue
            if not resolved.exists():
                errors.append(f"broken relative link: {path.relative_to(ROOT)} -> {target}")


def main() -> int:
    errors: list[str] = []
    taxonomy = load_json(CATALOG / "taxonomy.json", errors, "catalog/taxonomy.json")
    published = load_json(CATALOG / "index.json", errors, "catalog/index.json")
    observed = load_json(CATALOG / "observed.json", errors, "catalog/observed.json")
    global_board = load_json(CATALOG / "global-leaderboard.json", errors, "catalog/global-leaderboard.json")
    history = load_json(CATALOG / "history.json", errors, "catalog/history.json")
    domain_boards = load_json(CATALOG / "domain-leaderboards.json", errors, "catalog/domain-leaderboards.json")
    platform_boards = load_json(CATALOG / "platform-leaderboards.json", errors, "catalog/platform-leaderboards.json")
    github_board = load_json(CATALOG / "github-leaderboard.json", errors, "catalog/github-leaderboard.json")
    config = load_json(CATALOG / "ranking-config.json", errors, "catalog/ranking-config.json")
    metrics = load_json(CATALOG / "metrics.json", errors, "catalog/metrics.json")
    if errors or not all([taxonomy, published, observed, global_board, history, domain_boards, platform_boards, github_board, config, metrics]):
        print("VALIDATION FAILED", file=sys.stderr)
        for error in errors[:100]:
            print("-", error, file=sys.stderr)
        return 1

    check_taxonomy(taxonomy, errors)
    class_counts, pub_count = check_published(published, taxonomy, errors)
    check_observed(observed, taxonomy, errors)
    check_global_board(global_board, observed, config, errors)
    check_history(history, published, observed, global_board, errors)
    check_domain_boards(domain_boards, observed, errors)
    check_platform_boards(platform_boards, observed, github_board, errors)
    check_github_board(github_board, errors)
    check_metrics(metrics, published, observed, global_board, errors, github_board)
    check_required_files(taxonomy, errors)
    check_security_and_links(errors)

    if errors:
        print("VALIDATION FAILED", file=sys.stderr)
        for error in errors[:200]:
            print("-", error, file=sys.stderr)
        return 1

    obs_counts = observed.get("counts") or {}
    glob_counts = global_board.get("counts") or {}
    ccounts = global_board.get("counts") or {}
    print(
        "VALIDATION OK: "
        f"{pub_count} published {CANDIDATE_STATUS}, "
        f"{obs_counts.get('identities')} observed identities "
        f"({obs_counts.get('platform_top_rows')} top + {obs_counts.get('targeted_rows')} targeted), "
        f"{glob_counts.get('identities')} global leaderboard identities, "
        f"cross-platform {glob_counts.get('cross_platform_counts')}, "
        f"classes {dict(class_counts)}"
    )
    print(f"OK: {len(DOMAIN_ORDER)} domains, education 10 subcategories, research {len(RESEARCH_SUBCATEGORIES)} subcategories, no general domain, GitHub {len((github_board.get('items') or []))} repos")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
