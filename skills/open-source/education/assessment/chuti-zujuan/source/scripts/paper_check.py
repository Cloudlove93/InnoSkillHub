#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""试卷核对 —— 逐题比对 paper.json 与双向细目表，并检查答案、给分点与命题常见缺陷。

用法
    python paper_check.py <paper.json> --blueprint <blueprint.json> [--json]

退出码
    0  无 ERROR
    1  有 ERROR（必须修复）
    2  文件不存在或 JSON 无法解析
"""
import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from difflib import SequenceMatcher

from zujuan_common import (
    DIFFICULTY_ORDER,
    InputError,
    as_number,
    is_choice,
    is_subjective,
    load_json,
    normalize_difficulty,
    print_issues,
)

BANNED_OPTION_PHRASES = ("以上都对", "以上都不对", "以上都是", "以上都不是", "以上均正确", "以上均不正确")
LETTER_SHARE_LIMIT = 0.40
LETTER_SHARE_MIN_QUESTIONS = 5
RUN_LIMIT = 4
SIMILARITY_LIMIT = 0.9


def _squash(text) -> str:
    return re.sub(r"\s+", "", str(text))


def iter_questions(paper: dict) -> list:
    """展平为题目列表；每题补上 section 名与题型。结构错误抛 ValueError。"""
    sections = paper.get("sections")
    if not isinstance(sections, list) or not sections:
        raise ValueError("sections 必须是非空列表")
    out = []
    for i, sec in enumerate(sections, 1):
        if not isinstance(sec, dict):
            raise ValueError(f"sections 第 {i} 项必须是对象")
        qs = sec.get("questions")
        if not isinstance(qs, list):
            raise ValueError(f"大题「{sec.get('name', i)}」的 questions 必须是列表")
        for q in qs:
            if not isinstance(q, dict):
                raise ValueError(f"大题「{sec.get('name', i)}」中有题目不是对象")
            item = dict(q)
            item["_section"] = sec.get("name", f"第 {i} 大题")
            item["_type"] = q.get("type") or sec.get("type", "")
            out.append(item)
    return out


def blueprint_cells(bp: dict) -> dict:
    """(知识点, 题型, 难度) → {"count": n, "scores": {分值}}"""
    cells = defaultdict(lambda: {"count": 0, "scores": set()})
    for kp in bp.get("knowledge_points", []):
        for cell in kp.get("cells", []):
            key = (kp.get("name"), cell.get("type"), normalize_difficulty(cell.get("difficulty", "")))
            count = cell.get("count", 0)
            cells[key]["count"] += count if isinstance(count, int) else 0
            s = as_number(cell.get("score_each"))
            if s is not None:
                cells[key]["scores"].add(s)
    return cells


def _label(q) -> str:
    return f"第 {q.get('no', '?')} 题"


def check_paper(paper: dict, bp: dict):
    issues = {"ERROR": [], "WARN": [], "INFO": []}
    E, W, I = issues["ERROR"], issues["WARN"], issues["INFO"]

    try:
        questions = iter_questions(paper)
    except ValueError as e:
        E.append(f"[E8] {e}")
        return issues, {}

    # ---- E8 字段完整性 ----
    valid = []
    for q in questions:
        problems = []
        if isinstance(q.get("no"), bool) or not isinstance(q.get("no"), int):
            problems.append("no 必须是整数")
        if not str(q.get("kp", "")).strip():
            problems.append("缺少 kp")
        if not str(q.get("difficulty", "")).strip():
            problems.append("缺少 difficulty")
        if not str(q.get("stem", "")).strip():
            problems.append("缺少 stem")
        if not str(q.get("_type", "")).strip():
            problems.append("缺少题型 type")
        score = as_number(q.get("score"))
        if score is None or score <= 0:
            problems.append(f"score 必须是正数（当前：{q.get('score')!r}）")
        if problems:
            E.append(f"[E8] {_label(q)}（{q['_section']}）：{'；'.join(problems)}")
        else:
            q["_score"] = score
            q["_diff"] = normalize_difficulty(q["difficulty"])
            valid.append(q)

    # ---- E6 题号 ----
    nos = [q["no"] for q in questions if isinstance(q.get("no"), int) and not isinstance(q.get("no"), bool)]
    dup = sorted(n for n, c in Counter(nos).items() if c > 1)
    if dup:
        E.append(f"[E6] 题号重复：{dup}")
    expected_nos = list(range(1, len(questions) + 1))
    if sorted(set(nos)) != expected_nos and not dup:
        missing = sorted(set(expected_nos) - set(nos))
        extra = sorted(set(nos) - set(expected_nos))
        E.append(f"[E6] 题号应从 1 连续到 {len(questions)}；缺 {missing or '无'}，多出 {extra or '无'}")

    # ---- E1 总分 ----
    total_declared = as_number(paper.get("total_score"))
    score_sum = sum(q["_score"] for q in valid)
    if total_declared is None:
        E.append("[E1] 试卷缺少 total_score")
    elif abs(score_sum - total_declared) > 0.01:
        E.append(f"[E1] 各题分值合计 {score_sum:g} ≠ 试卷总分 {total_declared:g}")
    bp_total = as_number(bp.get("total_score"))
    if total_declared is not None and bp_total is not None and abs(bp_total - total_declared) > 0.01:
        E.append(f"[E1] 试卷总分 {total_declared:g} ≠ 细目表总分 {bp_total:g}")

    # ---- E7 / E2 / E3 与细目表比对 ----
    cells = blueprint_cells(bp)
    bp_kps = {kp.get("name") for kp in bp.get("knowledge_points", [])}
    actual = Counter()
    for q in valid:
        if q["kp"] not in bp_kps:
            E.append(f"[E7] {_label(q)} 的知识点「{q['kp']}」不在细目表中")
            continue
        key = (q["kp"], q["_type"], q["_diff"])
        actual[key] += 1
        if key in cells and cells[key]["scores"] and q["_score"] not in cells[key]["scores"]:
            want = "/".join(f"{s:g}" for s in sorted(cells[key]["scores"]))
            E.append(f"[E3] {_label(q)} 分值 {q['_score']:g}，细目表该格单题分值为 {want}")
    for key in sorted(set(cells) | set(actual), key=lambda k: tuple(map(str, k))):
        want, got = cells[key]["count"] if key in cells else 0, actual.get(key, 0)
        if want != got:
            kp, typ, diff = key
            E.append(f"[E2] 「{kp} × {typ} × {diff}」细目表 {want} 题，试卷 {got} 题")

    # ---- E4 / E5 答案与给分点 ----
    for q in valid:
        if is_subjective(q["_type"]):
            rubric = q.get("rubric")
            if not isinstance(rubric, list) or not rubric:
                E.append(f"[E5] {_label(q)}（{q['_type']}）缺少 rubric 给分点")
                continue
            pts = [as_number(r.get("score")) if isinstance(r, dict) else None for r in rubric]
            if any(p is None for p in pts) or any(not str(r.get("point", "")).strip() for r in rubric):
                E.append(f"[E5] {_label(q)} 的 rubric 每条须有 point 与数值 score")
            elif abs(sum(pts) - q["_score"]) > 0.01:
                E.append(f"[E5] {_label(q)} 给分点合计 {sum(pts):g} ≠ 题目分值 {q['_score']:g}")
            continue
        answer = str(q.get("answer", "")).strip()
        if not answer:
            E.append(f"[E4] {_label(q)}（{q['_type']}）缺少 answer")
            continue
        if is_choice(q["_type"]):
            options = q.get("options")
            if not isinstance(options, dict) or not options:
                E.append(f"[E4] {_label(q)} 是选择题但缺少 options")
                continue
            letters = [c for c in answer.replace(",", "").replace("，", "").replace(" ", "")]
            bad = [c for c in letters if c not in options]
            if bad:
                E.append(f"[E4] {_label(q)} 答案「{answer}」不在选项 {sorted(options)} 中")

    # ---- W4 / W5 选项 ----
    for q in valid:
        options = q.get("options")
        if not isinstance(options, dict):
            continue
        values = [_squash(v) for v in options.values()]
        dups = sorted(v for v, c in Counter(values).items() if c > 1 and v)
        if dups:
            W.append(f"[W4] {_label(q)} 选项内容重复：{dups}")
        banned = [str(v) for v in options.values() if any(p in str(v) for p in BANNED_OPTION_PHRASES)]
        if banned:
            W.append(f"[W5] {_label(q)} 含不建议的选项「{banned[0]}」（命题规范禁用）")

    # ---- W1 / W2 选择题答案分布 ----
    choice_answers = [
        (q["no"], str(q.get("answer", "")).strip())
        for q in sorted(valid, key=lambda x: x["no"])
        if is_choice(q["_type"]) and len(str(q.get("answer", "")).strip()) == 1
    ]
    letters = [a for _, a in choice_answers]
    if letters:
        dist = Counter(letters)
        I.append("选择题答案分布：" + " / ".join(f"{k} {v}" for k, v in sorted(dist.items())))
        if len(letters) >= LETTER_SHARE_MIN_QUESTIONS:
            top, n = dist.most_common(1)[0]
            if n / len(letters) > LETTER_SHARE_LIMIT:
                W.append(f"[W1] 选择题答案「{top}」占 {n}/{len(letters)}（{n / len(letters):.0%}），超过 40%，正确项位置扎堆")
        run_start, run_len = 0, 1
        for i in range(1, len(letters) + 1):
            if i < len(letters) and letters[i] == letters[i - 1]:
                run_len += 1
                continue
            if run_len >= RUN_LIMIT:
                first, last = choice_answers[run_start][0], choice_answers[i - 1][0]
                W.append(f"[W2] 第 {first}–{last} 题连续 {run_len} 题答案都是「{letters[run_start]}」")
            run_start, run_len = i, 1

    # ---- W3 题干重复 ----
    stems = [(q["no"], _squash(q["stem"])) for q in valid]
    for i in range(len(stems)):
        for j in range(i + 1, len(stems)):
            a, b = stems[i][1], stems[j][1]
            if a == b or SequenceMatcher(None, a, b).ratio() >= SIMILARITY_LIMIT:
                W.append(f"[W3] 第 {stems[i][0]} 题与第 {stems[j][0]} 题题干重复或高度相似")

    # ---- INFO ----
    diff_score = defaultdict(float)
    for q in valid:
        diff_score[q["_diff"]] += q["_score"]
    I.insert(0, f"总题数 {len(questions)}｜各题分值合计 {score_sum:g}")
    I.insert(1, "难度分值：" + " / ".join(f"{d} {diff_score.get(d, 0):g}" for d in DIFFICULTY_ORDER))

    meta = {
        "total_questions": len(questions),
        "score_sum": round(score_sum, 2),
        "difficulty_distribution": {d: diff_score.get(d, 0) for d in DIFFICULTY_ORDER},
    }
    return issues, meta


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="试卷与细目表一致性核对")
    ap.add_argument("paper", help="试卷 JSON（paper.json）")
    ap.add_argument("--blueprint", required=True, help="细目表 JSON")
    ap.add_argument("--json", action="store_true", help="输出 JSON")
    args = ap.parse_args(argv)

    try:
        paper = load_json(args.paper)
        bp = load_json(args.blueprint)
    except InputError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2

    issues, meta = check_paper(paper, bp)
    if args.json:
        print(json.dumps({"meta": meta, **issues}, ensure_ascii=False, indent=2))
    else:
        print_issues(f"核对试卷「{paper.get('title', '未命名')}」", issues, "核对通过，可导出", "不可导出，先修 ERROR")
    return 1 if issues["ERROR"] else 0


if __name__ == "__main__":
    sys.exit(main())
