#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""双向细目表（Test Blueprint）校验 —— 结构、分值合计、难度分布、知识点覆盖、题量时长匹配。

用法
    python blueprint_check.py <blueprint.json> [--json] [--purpose diagnostic|summative|selection]

退出码
    0  无 ERROR（可通过校验）
    1  有 ERROR（必须修复）
    2  文件不存在或 JSON 无法解析
"""
import argparse
import json
import sys
from collections import defaultdict

from zujuan_common import (
    DIFFICULTY_ORDER,
    InputError,
    as_number,
    load_json,
    normalize_difficulty,
    print_issues,
)

DEFAULT_RATIOS = {
    "diagnostic": {"基础": 0.70, "中档": 0.25, "较难": 0.05},
    "summative": {"基础": 0.60, "中档": 0.30, "较难": 0.10},
    "selection": {"基础": 0.40, "中档": 0.40, "较难": 0.20},
}
PURPOSE_LABEL = {"diagnostic": "诊断性", "summative": "终结性", "selection": "选拔性"}

# 时长（分钟，闭区间）→ 题量经验区间
DURATION_QUESTION_RANGES = [
    (0, 30, 5, 15),
    (31, 60, 12, 25),
    (61, 89, 18, 35),
    (90, 120, 22, 45),
    (121, 180, 30, 60),
]


def validate_structure(bp: dict) -> list:
    """结构校验：返回 ERROR 列表；为空才继续做数值校验。"""
    errs = []
    total = as_number(bp.get("total_score"))
    if total is None or total <= 0:
        errs.append("total_score 必须是正数")
    purpose = str(bp.get("purpose", "summative")).lower()
    if purpose not in DEFAULT_RATIOS:
        errs.append(f"purpose「{bp.get('purpose')}」无法识别，可选 diagnostic / summative / selection")
    if "duration_min" in bp:
        d = as_number(bp.get("duration_min"))
        if d is None or d < 0:
            errs.append("duration_min 必须是非负数")
    ratio = bp.get("expected_ratio")
    if ratio is not None:
        if not isinstance(ratio, dict) or set(ratio) != set(DIFFICULTY_ORDER):
            errs.append("expected_ratio 必须恰好包含 基础 / 中档 / 较难 三个键")
        else:
            vals = [as_number(v) for v in ratio.values()]
            if any(v is None or v < 0 for v in vals):
                errs.append("expected_ratio 的值必须是非负数")
            elif abs(sum(vals) - 1) > 0.01:
                errs.append(f"expected_ratio 合计为 {sum(vals):.2f}，应为 1")
    kps = bp.get("knowledge_points")
    if not isinstance(kps, list):
        errs.append("knowledge_points 必须是列表")
        return errs
    for i, kp in enumerate(kps, 1):
        if not isinstance(kp, dict):
            errs.append(f"knowledge_points 第 {i} 项必须是对象")
            continue
        name = kp.get("name") or f"第 {i} 个知识点"
        if not kp.get("name"):
            errs.append(f"{name} 缺少 name")
        cells = kp.get("cells")
        if not isinstance(cells, list):
            errs.append(f"知识点「{name}」的 cells 必须是列表")
            continue
        for j, cell in enumerate(cells, 1):
            where = f"知识点「{name}」第 {j} 格"
            if not isinstance(cell, dict):
                errs.append(f"{where} 必须是对象")
                continue
            if not str(cell.get("type", "")).strip():
                errs.append(f"{where} 缺少 type")
            c = cell.get("count")
            if isinstance(c, bool) or not isinstance(c, int) or c < 0:
                errs.append(f"{where} 的 count 必须是非负整数（当前：{c!r}）")
            s = as_number(cell.get("score_each"))
            if s is None or s < 0:
                errs.append(f"{where} 的 score_each 必须是非负数（当前：{cell.get('score_each')!r}）")
    return errs


def expand_cells(bp: dict) -> list:
    rows = []
    for kp in bp["knowledge_points"]:
        for cell in kp["cells"]:
            count = cell["count"]
            score_each = float(cell["score_each"])
            rows.append({
                "kp": kp["name"],
                "type": cell["type"],
                "difficulty": normalize_difficulty(cell.get("difficulty", "")),
                "raw_difficulty": cell.get("difficulty", ""),
                "count": count,
                "score_each": score_each,
                "subtotal": count * score_each,
            })
    return rows


def check(bp: dict, custom_ratio=None):
    issues = {"ERROR": [], "WARN": [], "INFO": []}
    E, W, I = issues["ERROR"], issues["WARN"], issues["INFO"]

    E.extend(validate_structure(bp))
    if E:
        return issues, {}

    rows = expand_cells(bp)
    if not rows:
        E.append("细目表为空：knowledge_points 下没有任何 cells")
        return issues, {}

    total_declared = float(bp["total_score"])
    purpose = str(bp.get("purpose", "summative")).lower()
    duration = as_number(bp.get("duration_min")) or 0
    expected_ratio = custom_ratio or bp.get("expected_ratio") or DEFAULT_RATIOS[purpose]

    # ---- 1. 分值合计 ----
    score_sum = sum(r["subtotal"] for r in rows)
    total_questions = sum(r["count"] for r in rows)
    I.append(f"单元格合计分值 {score_sum:g} / 卷面总分 {total_declared:g}｜总题数 {total_questions}")
    if abs(score_sum - total_declared) > 0.01:
        E.append(f"分值合计 {score_sum:g} ≠ 卷面总分 {total_declared:g}（差 {score_sum - total_declared:+g} 分）")

    # ---- 2. 难度分布 ----
    diff_score = defaultdict(float)
    diff_count = defaultdict(int)
    unknown_diff = set()
    for r in rows:
        if r["difficulty"] in DIFFICULTY_ORDER:
            diff_score[r["difficulty"]] += r["subtotal"]
            diff_count[r["difficulty"]] += r["count"]
        else:
            unknown_diff.add(str(r["raw_difficulty"]))
    if unknown_diff:
        W.append(f"未识别的难度层级：{', '.join(sorted(unknown_diff))}（无法参与难度配比校验）")

    I.append(f"难度分值分布：基础 {diff_score['基础']:g} / 中档 {diff_score['中档']:g} / 较难 {diff_score['较难']:g}")
    I.append(f"难度题数分布：基础 {diff_count['基础']} / 中档 {diff_count['中档']} / 较难 {diff_count['较难']}")

    if score_sum > 0 and sum(diff_score.values()) > 0:
        actual = {d: diff_score[d] / score_sum for d in DIFFICULTY_ORDER}
        I.append(f"实际占比：基础 {actual['基础']:.0%} / 中档 {actual['中档']:.0%} / 较难 {actual['较难']:.0%}")
        I.append(
            f"预期占比：基础 {expected_ratio['基础']:.0%} / 中档 {expected_ratio['中档']:.0%} / "
            f"较难 {expected_ratio['较难']:.0%}（用途：{PURPOSE_LABEL[purpose]}）"
        )
        for d in DIFFICULTY_ORDER:
            exp = float(expected_ratio[d])
            dev = actual[d] - exp
            if abs(dev) > 0.15:
                E.append(f"难度「{d}」占比 {actual[d]:.0%}，偏离预期 {exp:.0%} 超过 15%（{dev:+.0%}）")
            elif abs(dev) > 0.10:
                W.append(f"难度「{d}」占比 {actual[d]:.0%}，偏离预期 {exp:.0%} 超过 10%（{dev:+.0%}）")
        if actual["较难"] > 0.25:
            W.append(f"较难题占比 {actual['较难']:.0%} 超过 25% 上限，可能出偏怪题")

    # ---- 3. 知识点覆盖 ----
    all_kps = {kp["name"] for kp in bp["knowledge_points"]}
    covered = {r["kp"] for r in rows if r["count"] > 0}
    uncovered = all_kps - covered
    if uncovered:
        E.append(f"知识点无任何题目覆盖：{', '.join(sorted(uncovered))}")
    else:
        I.append(f"知识点覆盖 {len(covered)}/{len(all_kps)}")

    # ---- 4. 题型分值一致性 ----
    type_scores = defaultdict(set)
    for r in rows:
        if r["count"] > 0 and r["score_each"] > 0:
            type_scores[r["type"]].add(r["score_each"])
    for t, scores in type_scores.items():
        if len(scores) > 1:
            W.append(f"题型「{t}」内单题分值不统一：{sorted(scores)}（通常同题型分值一致便于阅卷）")

    # ---- 5. 题量与时长匹配 ----
    if duration > 0 and total_questions > 0:
        rng = next(((lo, hi) for d_lo, d_hi, lo, hi in DURATION_QUESTION_RANGES if d_lo <= duration <= d_hi), None)
        if rng is None:
            I.append(f"时长 {duration:g} 分钟超出经验区间表（>180 分钟），题量请人工核实")
        elif not rng[0] <= total_questions <= rng[1]:
            W.append(f"时长 {duration:g} 分钟、题量 {total_questions}，经验区间 {rng[0]}-{rng[1]} 题，需核实是否合理")
        I.append(f"每题平均 {duration / total_questions:.1f} 分钟（经验值：客观题 1-2 分钟/题，主观题 3-8 分钟/题）")

    # ---- 6. 单一知识点过度集中 ----
    kp_score = defaultdict(float)
    for r in rows:
        kp_score[r["kp"]] += r["subtotal"]
    if score_sum > 0:
        for kp, s in kp_score.items():
            if s / score_sum > 0.40:
                W.append(f"知识点「{kp}」占分值 {s / score_sum:.0%}，过度集中（建议单知识点 ≤ 40%）")

    meta = {
        "total_score": total_declared,
        "score_sum": round(score_sum, 2),
        "total_questions": total_questions,
        "purpose": purpose,
        "duration_min": duration,
        "difficulty_distribution": dict(diff_score),
    }
    return issues, meta


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="双向细目表校验器")
    ap.add_argument("blueprint", help="细目表 JSON 文件路径")
    ap.add_argument("--json", action="store_true", help="输出 JSON")
    ap.add_argument("--purpose", choices=list(DEFAULT_RATIOS), help="覆盖用途（影响难度配比预期）")
    args = ap.parse_args(argv)

    try:
        bp = load_json(args.blueprint)
    except InputError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2

    custom_ratio = None
    if args.purpose:
        custom_ratio = DEFAULT_RATIOS[args.purpose]
        bp = {**bp, "purpose": args.purpose}

    issues, meta = check(bp, custom_ratio)

    if args.json:
        print(json.dumps({"meta": meta, **issues}, ensure_ascii=False, indent=2))
    else:
        print_issues(f"校验细目表 @ {bp.get('total_score', '?')}分", issues, "校验通过", "不可命题，先修 ERROR")
    return 1 if issues["ERROR"] else 0


if __name__ == "__main__":
    sys.exit(main())
