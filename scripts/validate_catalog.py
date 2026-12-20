#!/usr/bin/env python3
"""Fail-closed validation for the public InnoSkillHub catalog."""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CATEGORIES = {
    "courseware", "lesson_design", "assessment", "grading", "tutoring",
    "document", "data_visual", "communication_admin", "research_teaching", "tools_integration",
}
CLASSES = {"inno-spark-only", "commercial-apply", "open-source"}
REQUIRED = {
    "id", "display_name", "slug", "class", "primary_category", "scene", "source_url",
    "license", "license_status", "spec_status", "security_status", "static_quality_status",
    "gates", "path", "has_source",
}
ABS_PATH_RE = re.compile(r"(?:^|\s)/" + "(?:inspire|home|root|tmp)/")
TOKEN_RE = re.compile(r"ghp_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}")


def main() -> int:
    errors = []
    catalog = json.loads((ROOT / "catalog/index.json").read_text(encoding="utf-8"))
    items = catalog.get("items") or []
    if not items:
        errors.append("catalog/index.json has no items")
    ids, paths, slugs = set(), set(), set()
    for item in items:
        iid = item.get("id")
        missing = sorted(k for k in REQUIRED if k not in item)
        if missing:
            errors.append(f"{iid or '?'}: missing {missing}")
        if iid in ids:
            errors.append(f"duplicate id: {iid}")
        ids.add(iid)
        path = str(item.get("path") or "")
        if path in paths:
            errors.append(f"duplicate path: {path}")
        paths.add(path)
        if item.get("primary_category") not in CATEGORIES:
            errors.append(f"{iid}: invalid category {item.get('primary_category')}")
        if item.get("class") not in CLASSES:
            errors.append(f"{iid}: invalid class {item.get('class')}")
        if (item.get("class"), item.get("primary_category"), item.get("slug")) in slugs:
            errors.append(f"{iid}: duplicate class/category/slug")
        slugs.add((item.get("class"), item.get("primary_category"), item.get("slug")))
        if not path.startswith(f"skills/{item.get('class')}/{item.get('primary_category')}/") or ".." in Path(path).parts:
            errors.append(f"{iid}: unsafe or misplaced path {path}")
        skill_dir = ROOT / path
        if not (skill_dir / "README.md").is_file():
            errors.append(f"{iid}: missing skill README")
        if not (skill_dir / "provenance.json").is_file():
            errors.append(f"{iid}: missing provenance.json")
        source_dir = skill_dir / "source"
        if item.get("has_source"):
            if not source_dir.is_dir() or not any(p.is_file() for p in source_dir.rglob("*")):
                errors.append(f"{iid}: has_source but source/ is empty")
            if not item.get("license"):
                errors.append(f"{iid}: open-source item has no license")
            if not (skill_dir / "licenses").is_dir():
                errors.append(f"{iid}: missing licenses/ directory")
        elif source_dir.exists():
            errors.append(f"{iid}: has_source=false but source/ exists")
    for path in (ROOT / "skills").rglob("*"):
        if path.is_symlink():
            errors.append(f"symlink not allowed: {path}")
        elif path.is_file() and path.stat().st_size > 50_000_000:
            errors.append(f"oversized file: {path}")
    for name in ("README.md", "NOTICE.md", "catalog/leaderboard.json", "catalog/ranking-config.json", "docs/data/index.json", "docs/compatibility.md", "docs/ranking.md", "categories/README.md"):
        if not (ROOT / name).is_file():
            errors.append(f"missing generated file: {name}")
    for base in (ROOT / "catalog", ROOT / "docs", ROOT / "scripts", ROOT / ".github"):
        if not base.exists():
            continue
        for path in base.rglob("*"):
            if not path.is_file() or path.suffix not in (".json", ".md", ".py", ".yml", ".yaml", ".html", ".js", ".css"):
                continue
            text = path.read_text(encoding="utf-8", errors="ignore")
            if ABS_PATH_RE.search(text):
                errors.append(f"absolute runtime path in {path}")
            if TOKEN_RE.search(text):
                errors.append(f"token-like string in {path}")
    if errors:
        print("VALIDATION FAILED", file=sys.stderr)
        for error in errors[:100]:
            print("-", error, file=sys.stderr)
        return 1
    print(f"VALIDATION OK: {len(items)} items, {len(paths)} skill paths")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
