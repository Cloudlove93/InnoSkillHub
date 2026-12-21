#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""build_pptx.py — 课件源数据（deck.json）→ PowerPoint / 预览 / 讲稿 / 学生讲义 / 大纲

零第三方依赖。版式布局在这里，OOXML 与 HTML 渲染在 deck_engine.py。

用法：
    python build_pptx.py deck.json --outdir output --format pptx,html,pdf,md,script,handout
"""

import argparse
import json
import os
import re
import subprocess
import sys

import deck_engine as E
from deck_engine import (EMU, FONT, RATIOS, THEMES, P, inch, op_rect, op_text,
                         op_line, op_dot, op_image, op_table, plain)

LAYOUTS = ("cover", "section", "bullets", "twocol", "table", "formula", "steps",
           "compare", "quiz", "chart", "mindmap", "quote", "errors", "summary",
           "image", "end")

LAYOUT_CN = {
    "cover": "封面", "section": "章节过渡", "bullets": "要点页", "twocol": "图文两栏",
    "table": "表格页", "formula": "公式页", "steps": "步骤流程", "compare": "双栏对比",
    "quiz": "随堂测", "chart": "数据图", "mindmap": "知识结构", "quote": "引文页",
    "errors": "易错辨析", "summary": "小结页", "image": "整页图", "end": "结束页",
}

# 版式默认页时长（分钟），用于缺 minutes 时估算
DEFAULT_MINUTES = {"cover": 1, "section": 0.5, "bullets": 2.5, "twocol": 3.5,
                   "table": 3, "formula": 3, "steps": 3, "compare": 3,
                   "quiz": 4, "chart": 3, "mindmap": 2.5, "quote": 1.5,
                   "errors": 3, "summary": 2, "image": 2, "end": 1}

# 认知层级动词表（四级）。用于教学目标可观测性与高阶目标校验。
VERB_LEVELS = {
    1: ["说出", "列举", "辨认", "复述", "指出", "写出", "默写", "识别", "朗读",
        "描述", "记住", "标出", "匹配"],
    2: ["解释", "说明", "归纳", "比较", "概括", "区分", "举例", "概述", "阐述",
        "转述", "判断", "整理", "分类"],
    3: ["运用", "计算", "求解", "应用", "绘制", "测量", "操作", "验证", "完成",
        "换算", "作图", "演示", "使用"],
    4: ["分析", "评价", "设计", "论证", "推断", "批判", "优化", "建构", "迁移",
        "建模", "创造", "撰写", "提出方案", "质疑"],
}

# 不可观测 / 空泛动词：教研检查最常挑的毛病
VAGUE_VERBS = ["了解", "知道", "掌握", "熟悉", "体会", "感受", "培养", "认识",
               "懂得", "领会", "初步学会", "加深理解"]


class DeckError(Exception):
    pass


# ---------------------------------------------------------------- 读取与校验


def verb_level(text):
    """返回目标动词的认知层级（1-4），无匹配返回 0。取句中出现的最高层级。"""
    best = 0
    for lv, words in VERB_LEVELS.items():
        for w in words:
            if w in text:
                best = max(best, lv)
    return best


def load(path):
    with open(path, encoding="utf-8") as f:
        d = json.load(f)
    meta = d.get("meta") or {}
    errs = []
    for k in ("title", "subject", "grade"):
        if not meta.get(k):
            errs.append("meta 缺少必填字段：%s" % k)
    if meta.get("theme") and meta["theme"] not in THEMES:
        errs.append("meta.theme 只能是 %s 之一" % " / ".join(THEMES))
    if meta.get("ratio") and meta["ratio"] not in RATIOS:
        errs.append("meta.ratio 只能是 16:9 或 4:3")
    slides = d.get("slides") or []
    if len(slides) < 3:
        errs.append("slides 少于 3 页，课件不成型")
    for i, s in enumerate(slides, 1):
        lay = s.get("layout")
        if lay not in LAYOUTS:
            errs.append("第 %d 页 layout 必须是 %s 之一，当前为 %r"
                        % (i, "/".join(LAYOUTS), lay))
            continue
        if not s.get("title"):
            errs.append("第 %d 页缺少 title" % i)
        if lay in ("bullets", "twocol"):
            pts = s.get("points") or []
            if not pts:
                errs.append("第 %d 页（%s）缺少 points" % (i, LAYOUT_CN[lay]))
            elif len(pts) > 5:
                errs.append("第 %d 页要点 %d 条，超过 5 条；请拆页或合并" % (i, len(pts)))
        need = {"table": "rows", "formula": "formula", "steps": "steps",
                "compare": "left/right", "quiz": "quiz", "chart": "chart",
                "mindmap": "branches", "quote": "quote", "summary": "points",
                "errors": "errors", "image": "image"}.get(lay)
        if need == "left/right":
            if not (s.get("left") and s.get("right")):
                errs.append("第 %d 页（双栏对比）缺少 left 或 right" % i)
        elif need == "formula":
            f = s.get("formula") or {}
            if not (f.get("expr") if isinstance(f, dict) else f):
                errs.append("第 %d 页（公式页）缺少 formula.expr" % i)
        elif need == "quiz":
            q = s.get("quiz")
            if isinstance(q, str):
                if not q.strip():
                    errs.append("第 %d 页（随堂测）quiz 为空" % i)
            elif not (q and str(q.get("stem") or "").strip()):
                errs.append("第 %d 页（随堂测）缺少 quiz.stem 题干" % i)
        elif need:
            if not s.get(need):
                errs.append("第 %d 页（%s）缺少 %s" % (i, LAYOUT_CN[lay], need))
    if errs:
        raise DeckError("；".join(errs))
    return d


def total_minutes(deck):
    m = 0.0
    for s in deck["slides"]:
        m += float(s.get("minutes") or DEFAULT_MINUTES.get(s["layout"], 2))
    return m


def check_deck(deck):
    """返回 (errors, issues)。errors 阻断出文件，issues 只提示。"""
    errs, issues = [], []
    meta = deck["meta"]
    max_pts = int(meta.get("max_points", 5))

    for i, s in enumerate(deck["slides"], 1):
        lay = s["layout"]
        if lay in ("bullets", "twocol", "summary"):
            pts = s.get("points") or []
            if len(pts) > max_pts:
                issues.append(("warn", "第 %d 页要点 %d 条，超过 %d 条"
                               % (i, len(pts), max_pts)))
            long_pts = [p for p in pts if len(plain(p)) > 28]
            if long_pts:
                issues.append(("warn", "第 %d 页有 %d 条要点超过 28 字，投影后排看不清"
                               % (i, len(long_pts))))
            total = sum(len(plain(p)) for p in pts)
            if total > 120:
                issues.append(("warn", "第 %d 页正文 %d 字，超过 120 字，建议拆页"
                               % (i, total)))
        if lay == "cover" and len(plain(s["title"])) > 24:
            issues.append(("info", "封面标题 %d 字，投影建议不超过 24 字"
                           % len(plain(s["title"]))))
        if lay == "table" and len(s["rows"]) > 8:
            issues.append(("warn", "第 %d 页表格 %d 行，超过 8 行会挤，建议拆两页"
                           % (i, len(s["rows"]))))
        if lay == "quiz" and not (s.get("quiz") or {}).get("answer"):
            issues.append(("info", "第 %d 页随堂测没有答案，讲评时会找不到依据" % i))
        src = str(s.get("source") or "").strip()
        if src and src not in ("原创", "改编", "援引"):
            errs.append("第 %d 页 source 只能是 原创 / 改编 / 援引，当前为「%s」" % (i, src))
        if src in ("改编", "援引") and not str(s.get("ref") or "").strip():
            errs.append("第 %d 页标了「%s」但没写 ref 出处：援引不写出处就是抄袭" % (i, src))

    # 结构
    kinds = [s["layout"] for s in deck["slides"]]
    if len(deck["slides"]) > 30:
        issues.append(("info", "共 %d 页，单课时课件建议 12～25 页" % len(deck["slides"])))
    if "section" not in kinds and len(deck["slides"]) > 12:
        issues.append(("info", "超过 12 页但没有章节过渡页，建议每 3～4 页插一页过渡"))
    if kinds[-1] != "end":
        issues.append(("warn", "最后一页不是结束页，建议补小结或作业"))

    # 时间轴
    dur = float(meta.get("duration_minutes") or 45)
    total = total_minutes(deck)
    diff = (total - dur) / dur if dur else 0
    if abs(diff) > 0.2:
        errs.append("时间轴合计 %.0f 分钟，与课时 %.0f 分钟相差 %.0f%%，超过 20%%；"
                    "请调整各页 minutes 或课时" % (total, dur, abs(diff) * 100))
    elif abs(diff) > 0.08:
        issues.append(("warn", "时间轴合计 %.0f 分钟，课时 %.0f 分钟，偏差 %.0f%%"
                       % (total, dur, diff * 100)))

    # 教学目标
    objs = meta.get("objectives") or []
    if objs:
        levels = []
        for o in objs:
            txt = o if isinstance(o, str) else str(o.get("text") or "")
            lv = verb_level(txt)
            levels.append(lv)
            vague = [v for v in VAGUE_VERBS if v in txt]
            if vague:
                issues.append(("warn", "目标「%s」用了不可观测动词「%s」，"
                                       "换成可检验的动词（说出/解释/计算/设计）"
                               % (txt[:18], vague[0])))
        if levels and max(levels) < 3:
            issues.append(("warn", "三条以上目标都停在第 1～2 级（记忆/理解），"
                                   "缺少应用及以上层级的目标"))
        if not any(lv >= 3 for lv in levels):
            issues.append(("info", "目标里没有高阶动词，课堂后半段容易变成重复练习"))
    else:
        issues.append(("info", "meta.objectives 为空：没有写学习目标，教案检查会挑"))

    # 互动密度
    inter = sum(1 for s in deck["slides"]
                if s.get("question") or s["layout"] in ("quiz", "compare", "steps"))
    if dur >= 30 and inter * 10 < dur:
        issues.append(("warn", "全课 %d 处互动，按 %d 分钟算平均每 %.0f 分钟才有一次；"
                               "建议每 8～10 分钟安排一次提问或练习"
                       % (inter, dur, dur / max(1, inter))))

    # 讲稿
    no_script = [i for i, s in enumerate(deck["slides"], 1)
                 if not (s.get("script") or s.get("note"))]
    if len(no_script) == len(deck["slides"]):
        issues.append(("info", "全篇没有讲稿内容（script/note），"
                               "输出演讲者备注会是空的"))
    elif len(no_script) > len(deck["slides"]) * 0.6:
        issues.append(("info", "%d 页没有讲稿，讲稿模式会缺内容" % len(no_script)))

    # 易错
    has_err = any(s.get("errors") or s["layout"] == "errors" for s in deck["slides"])
    if not has_err:
        issues.append(("info", "没有易错辨析内容，新授课建议至少一页"))
    return errs, issues


# ---------------------------------------------------------------- 版面公共件


def metrics(W, H):
    mx = int(W * 0.062)
    return dict(mx=mx, top=inch(1.42), bottom=inch(0.5),
                cw=W - 2 * int(W * 0.062), head=inch(0.92))


def canvas_footer(ops, s, th, W, H, ctx):
    """页码与来源，右下角。"""
    txt = "%d / %d" % (ctx["no"], ctx["total"])
    if ctx.get("meta", {}).get("show_source", True):
        src = ctx["meta"].get("source") or ""
        if src:
            txt = "%s　|　%s" % (txt, src)
    ops.append(op_text(W - inch(2.6), H - inch(0.42), inch(2.1), inch(0.3),
                       [P(txt, 10, False, th["muted"], align="r")]))


def header(ops, s, th, W, H, ctx, kicker=None):
    m = metrics(W, H)
    ops.append(op_rect(0, 0, W, m["head"], fill=th["primary_light"]))
    ops.append(op_rect(0, m["head"], W, inch(0.045), fill=th["accent"]))
    ops.append(op_text(m["mx"], inch(0.2), m["cw"] - inch(1.2), inch(0.58),
                       [P(s["title"], 30, True, th["primary"])]))
    tag = kicker if kicker is not None else (s.get("kicker") or "")
    if tag:
        ops.append(op_text(W - m["mx"] - inch(2.4), inch(0.2), inch(2.4), inch(0.3),
                           [P(tag, 12, False, th["muted"], align="r")]))
    mins = s.get("minutes")
    if mins:
        ops.append(op_text(W - m["mx"] - inch(2.4), inch(0.56), inch(2.4), inch(0.28),
                           [P("本页约 %s 分钟" % _fmt_min(mins), 10, False,
                              th["accent"], align="r")]))
    return m


def _fmt_min(v):
    v = float(v)
    return ("%d" % v) if abs(v - int(v)) < 0.01 else ("%.1f" % v)


# ---------------------------------------------------------------- 版式实现


def lay_cover(s, th, W, H, ctx):
    ops = []
    ops.append(op_rect(0, 0, inch(0.3), H, fill=th["primary"]))
    ops.append(op_rect(inch(0.3), 0, W - inch(0.3), inch(0.06), fill=th["accent"]))
    if s.get("tag"):
        ops.append(op_text(inch(1.15), inch(1.45), inch(9.5), inch(0.44),
                           [P(s["tag"], 17, False, th["muted"])]))
    ops.append(op_text(inch(1.15), inch(2.0), W - inch(2.4), inch(1.7),
                       [P(s["title"], 44, True, th["primary"], line_pct=105)]))
    ops.append(op_rect(inch(1.18), inch(3.78), inch(1.35), inch(0.07), fill=th["accent"]))
    if s.get("subtitle"):
        ops.append(op_text(inch(1.15), inch(4.02), W - inch(2.6), inch(0.95),
                           [P(s["subtitle"], 23, False, th["text"])]))
    foot = []
    if s.get("footer"):
        foot.append(s["footer"])
    if ctx["meta"].get("duration_minutes"):
        foot.append("%s 分钟" % _fmt_min(ctx["meta"]["duration_minutes"]))
    if foot:
        ops.append(op_text(inch(1.15), H - inch(1.05), W - inch(2.6), inch(0.4),
                           [P("　·　".join(foot), 13, False, th["muted"])]))
    ops.append(op_rect(W - inch(3.2), H - inch(2.4), inch(3.2), inch(2.4),
                       fill=th["primary_light"]))
    ops.append(op_rect(W - inch(3.2), H - inch(2.4), inch(0.95), inch(0.09),
                       fill=th["accent"]))
    return ops


def lay_section(s, th, W, H, ctx):
    ops = [op_rect(0, 0, W, H, fill=th["primary"])]
    if s.get("no"):
        ops.append(op_text(inch(0.75), inch(1.0), inch(4.6), inch(2.4),
                           [P(s["no"], 130, True, th["primary_soft"])]))
    ops.append(op_rect(0, H - inch(0.95), W, inch(0.09), fill=th["accent"]))
    ops.append(op_text(inch(0.9), inch(3.45), W - inch(1.8), inch(1.0),
                       [P(s["title"], 40, True, "FFFFFF")]))
    if s.get("subtitle"):
        ops.append(op_text(inch(0.9), inch(4.55), W - inch(1.8), inch(0.7),
                           [P(s["subtitle"], 19, False, th["primary_soft"])]))
    if s.get("minutes"):
        ops.append(op_text(inch(0.9), inch(5.3), inch(6), inch(0.34),
                           [P("预计 %s 分钟" % _fmt_min(s["minutes"]), 12, False,
                              th["primary_soft"])]))
    return ops


def lay_end(s, th, W, H, ctx):
    ops = [op_rect(0, 0, W, H, fill=th["primary"]),
           op_rect(0, inch(3.05), W, inch(0.05), fill=th["accent"])]
    ops.append(op_text(0, inch(2.1), W, inch(0.9),
                       [P(s["title"], 46, True, "FFFFFF", align="ctr")]))
    if s.get("subtitle"):
        ops.append(op_text(inch(1.2), inch(3.35), W - inch(2.4), inch(1.3),
                           [P(s["subtitle"], 18, False, th["primary_soft"], align="ctr",
                              line_pct=135)]))
    if s.get("points"):
        ops.append(op_text(inch(1.6), inch(4.75), W - inch(3.2), inch(1.4),
                           [P("· " + plain(p), 15, False, "FFFFFF", line_pct=150)
                            for p in s["points"]]))
    return ops


def lay_bullets(s, th, W, H, ctx):
    m = metrics(W, H)
    ops = []
    header(ops, s, th, W, H, ctx)
    pts = s.get("points") or []
    total = sum(len(plain(p)) for p in pts)
    size = 27 if total <= 70 else (25 if total <= 100 else 23)
    gap = 20 if len(pts) <= 3 else (14 if len(pts) == 4 else 9)
    paras = [P(p, size, False, th["text"], bullet=True,
               space_before=gap if i else 0, line_pct=118)
             for i, p in enumerate(pts)]
    ops.append(op_text(m["mx"] + inch(0.1), m["top"], m["cw"] - inch(0.2),
                       H - m["top"] - m["bottom"] - (inch(0.5) if s.get("note") else 0),
                       paras, anchor="ctr"))
    if s.get("note"):
        ops.append(op_text(m["mx"] + inch(0.1), H - inch(0.78), m["cw"] - inch(0.2),
                           inch(0.44), [P("讲：" + s["note"], 13, False, th["muted"])]))
    canvas_footer(ops, s, th, W, H, ctx)
    return ops


def lay_twocol(s, th, W, H, ctx):
    m = metrics(W, H)
    ops = []
    header(ops, s, th, W, H, ctx)
    left_w = int(m["cw"] * 0.52)
    right_x = m["mx"] + left_w + inch(0.42)
    right_w = W - m["mx"] - right_x
    pts = s.get("points") or []
    ops.append(op_text(m["mx"] + inch(0.06), m["top"], left_w - inch(0.1),
                       H - m["top"] - inch(0.85),
                       [P(p, 22, False, th["text"], bullet=True,
                          space_before=10 if i else 0, line_pct=118)
                        for i, p in enumerate(pts)]))
    box_y, box_h = inch(1.32), H - inch(2.0)
    img = s.get("image")
    if img:
        ops.append(op_image(right_x, box_y, right_w, box_h, img, s.get("image_mode", "contain")))
    else:
        ops.append(op_rect(right_x, box_y, right_w, box_h, fill=th["primary_light"],
                           line=th["muted"], dash=True))
        ops.append(op_text(right_x + inch(0.25), box_y + box_h // 2 - inch(0.45),
                           right_w - inch(0.5), inch(0.9),
                           [P(s.get("figure_hint") or "【此处插入图片 / 示意图 / 实验装置】",
                              15, False, th["muted"], align="ctr", line_pct=130)]))
    if s.get("caption"):
        ops.append(op_text(right_x, box_y + box_h + inch(0.06), right_w, inch(0.3),
                           [P(s["caption"], 11, False, th["muted"], align="ctr")]))
    canvas_footer(ops, s, th, W, H, ctx)
    return ops


def lay_table(s, th, W, H, ctx):
    m = metrics(W, H)
    ops = []
    header(ops, s, th, W, H, ctx)
    rows = s["rows"]
    n = len(rows)
    avail = H - m["top"] - inch(0.95)
    rh = min(inch(0.62), max(inch(0.34), avail // max(1, n)))
    size = 17 if n <= 4 else (15 if n <= 6 else 13)
    y0 = m["top"] + inch(0.05) + max(0, (avail - rh * n) // 3)
    ops.append(op_table(m["mx"], y0, m["cw"], rh * n, rows,
                        s.get("col_pcts"), True, size, th["primary_light"],
                        s.get("fill_alt")))
    if s.get("note"):
        ops.append(op_text(m["mx"], H - inch(0.75), m["cw"], inch(0.4),
                           [P("讲：" + s["note"], 13, False, th["muted"])]))
    canvas_footer(ops, s, th, W, H, ctx)
    return ops


def lay_formula(s, th, W, H, ctx):
    m = metrics(W, H)
    ops = []
    header(ops, s, th, W, H, ctx)
    f = s["formula"]
    if isinstance(f, str):
        f = {"expr": f}
    expr = f.get("expr") or ""
    # 公式主区
    band_y, band_h = m["top"] + inch(0.1), inch(1.55)
    ops.append(op_rect(m["mx"], band_y, m["cw"], band_h, fill=th["primary_light"]))
    ops.append(op_rect(m["mx"], band_y, inch(0.08), band_h, fill=th["accent"]))
    esize = 52 if len(plain(expr)) <= 14 else (44 if len(plain(expr)) <= 22 else 36)
    ops.append(op_text(m["mx"] + inch(0.3), band_y, m["cw"] - inch(0.6), band_h,
                       [P(expr, esize, True, th["primary"], align="ctr")], anchor="ctr"))
    y = band_y + band_h + inch(0.16)
    if f.get("name"):
        ops.append(op_text(m["mx"] + inch(0.1), y, m["cw"], inch(0.36),
                           [P(f["name"], 17, True, th["text"])]))
        y += inch(0.42)
    if f.get("condition"):
        ops.append(op_text(m["mx"] + inch(0.1), y, m["cw"], inch(0.36),
                           [P("适用条件：" + f["condition"], 15, False, th["warn"])]))
        y += inch(0.42)
    legend = f.get("legend") or []
    if legend:
        rows = [["符号", "含义", "单位"]] + [[str(c) for c in r] for r in legend]
        rh = inch(0.36)
        ops.append(op_table(m["mx"] + inch(0.1), y, min(m["cw"] - inch(0.2), inch(9.4)),
                            rh * len(rows), rows, [0.22, 0.5, 0.28], True, 15,
                            th["primary_light"]))
    if s.get("points"):
        ops.append(op_text(m["mx"] + inch(0.1), H - inch(0.9) - inch(0.42 * len(s["points"])),
                           m["cw"] - inch(0.2), inch(0.42 * len(s["points"])),
                           [P(p, 15, False, th["muted"], bullet=True,
                              space_before=5 if i else 0) for i, p in enumerate(s["points"])]))
    canvas_footer(ops, s, th, W, H, ctx)
    return ops


def lay_steps(s, th, W, H, ctx):
    m = metrics(W, H)
    ops = []
    header(ops, s, th, W, H, ctx)
    steps = s["steps"]
    n = max(1, len(steps))
    gap = inch(0.26)
    card_w = int((m["cw"] - gap * (n - 1)) / n)
    card_h = min(inch(2.95), H - m["top"] - inch(1.15))
    # 内容区垂直居中，避免卡片拉满整页显得空
    top = m["top"] + max(0, (H - m["top"] - inch(0.92) - card_h) // 2)
    for i, st in enumerate(steps):
        x = m["mx"] + i * (card_w + gap)
        if isinstance(st, str):
            st = {"t": st}
        fill = th["primary_light"] if i % 2 == 0 else th["accent_light"]
        ops.append(op_rect(x, top, card_w, card_h, fill=fill))
        ops.append(op_rect(x, top, card_w, inch(0.07), fill=th["accent"] if i % 2 else th["primary"]))
        ops.append(op_dot(x + inch(0.42), top + inch(0.62), inch(0.26),
                          fill=th["primary"] if i % 2 == 0 else th["accent"]))
        ops.append(op_text(x + inch(0.16), top + inch(0.44), inch(0.52), inch(0.36),
                           [P(str(i + 1), 15, True, "FFFFFF", align="ctr")]))
        ops.append(op_text(x + inch(0.16), top + inch(1.0), card_w - inch(0.32),
                           inch(0.62),
                           [P(st.get("t") or st.get("title") or "", 18, True, th["primary"],
                              align="ctr", line_pct=118)]))
        body = st.get("d") or st.get("desc") or ""
        if body:
            ops.append(op_text(x + inch(0.18), top + inch(1.72), card_w - inch(0.36),
                               card_h - inch(1.95),
                               [P(body, 14, False, th["text"], line_pct=132)]))
        if i < n - 1:
            ops.append(op_line(x + card_w + inch(0.03), top + card_h // 2,
                               x + card_w + gap - inch(0.03), top + card_h // 2,
                               th["accent"], 19050))
    if s.get("note"):
        ops.append(op_text(m["mx"], H - inch(0.73), m["cw"], inch(0.4),
                           [P("讲：" + s["note"], 13, False, th["muted"])]))
    canvas_footer(ops, s, th, W, H, ctx)
    return ops


def lay_compare(s, th, W, H, ctx):
    m = metrics(W, H)
    ops = []
    header(ops, s, th, W, H, ctx)
    gap = inch(0.9)
    cw = int((m["cw"] - gap) / 2)
    lb, rb = s["left"], s["right"]
    if isinstance(lb, str):
        lb = {"title": lb, "points": []}
    if isinstance(rb, str):
        rb = {"title": rb, "points": []}
    # 卡片高度按要点条数估，避免拉成两个空框
    maxpts = max(len(lb.get("points") or []), len(rb.get("points") or []), 1)
    ch = min(inch(4.4), max(inch(2.5), inch(0.95) + inch(0.5) * maxpts))
    top = m["top"] + max(0, (H - m["top"] - inch(0.85) - ch) // 2)
    for side, x, col, blk in (("left", m["mx"], th["primary"], lb),
                              ("right", m["mx"] + cw + gap, th["accent"], rb)):
        blk = s[side]
        if isinstance(blk, str):
            blk = {"title": blk, "points": []}
        ops.append(op_rect(x, top, cw, ch, fill=th["primary_light"] if side == "left"
                           else th["accent_light"]))
        ops.append(op_rect(x, top, cw, inch(0.62), fill=col))
        ops.append(op_text(x + inch(0.2), top + inch(0.06), cw - inch(0.4), inch(0.5),
                           [P(blk.get("title") or "", 19, True, "FFFFFF")], anchor="ctr"))
        pts = blk.get("points") or []
        ops.append(op_text(x + inch(0.22), top + inch(0.78), cw - inch(0.44),
                           ch - inch(0.95),
                           [P(p, 17, False, th["text"], bullet=True,
                              space_before=9 if i else 0, line_pct=124)
                            for i, p in enumerate(pts)]))
    cx = m["mx"] + cw + gap // 2
    ops.append(op_dot(cx, top + ch // 2, inch(0.34), fill=th["white"], line=th["muted"]))
    ops.append(op_text(cx - inch(0.34), top + ch // 2 - inch(0.16), inch(0.68), inch(0.34),
                       [P(s.get("vs") or "VS", 13, True, th["muted"], align="ctr")]))
    if s.get("note"):
        ops.append(op_text(m["mx"], H - inch(0.68), m["cw"], inch(0.36),
                           [P("讲：" + s["note"], 13, False, th["muted"], align="ctr")]))
    canvas_footer(ops, s, th, W, H, ctx)
    return ops


def lay_quiz(s, th, W, H, ctx):
    m = metrics(W, H)
    ops = []
    header(ops, s, th, W, H, ctx, kicker=s.get("kicker") or "随堂检测")
    q = s["quiz"]
    if isinstance(q, str):
        q = {"stem": q}
    opts = q.get("options") or []
    block = inch(0.95) + inch(0.6) * len(opts)
    y_top = m["top"] + max(0, (H - m["top"] - inch(1.2) - block) // 2)
    ops.append(op_text(m["mx"] + inch(0.1), y_top, m["cw"] - inch(0.2), inch(0.9),
                       [P(q.get("stem") or "", 22, True, th["text"], line_pct=126)]))
    y = y_top + inch(0.95)
    for i, o in enumerate(opts):
        label = "ABCDE"[i] if i < 5 else str(i + 1)
        ops.append(op_dot(m["mx"] + inch(0.28), y + inch(0.26), inch(0.21),
                          fill=th["primary_light"], line=th["primary"]))
        ops.append(op_text(m["mx"] + inch(0.07), y + inch(0.1), inch(0.42), inch(0.32),
                           [P(label, 14, True, th["primary"], align="ctr")]))
        ops.append(op_text(m["mx"] + inch(0.68), y + inch(0.06), m["cw"] - inch(0.9),
                           inch(0.48), [P(str(o), 19, False, th["text"], line_pct=120)]))
        y += inch(0.62)
    show = bool(q.get("answer")) and (s.get("show_answer") or ctx.get("show_answer"))
    if show:
        ops.append(op_rect(m["mx"], H - inch(1.25), m["cw"], inch(0.62), fill=th["accent_light"]))
        txt = "答案：%s" % plain(str(q["answer"]))
        if q.get("analysis"):
            txt += "　|　解析：%s" % plain(str(q["analysis"]))
        ops.append(op_text(m["mx"] + inch(0.2), H - inch(1.25), m["cw"] - inch(0.4),
                           inch(0.62), [P(txt, 14, False, th["warn"])], anchor="ctr"))
    elif q.get("tip") or s.get("note"):
        ops.append(op_text(m["mx"], H - inch(1.0), m["cw"], inch(0.4),
                           [P(q.get("tip") or ("讲：" + s.get("note", "")), 13, False,
                              th["muted"], align="ctr")]))
    canvas_footer(ops, s, th, W, H, ctx)
    return ops


def lay_chart(s, th, W, H, ctx):
    m = metrics(W, H)
    ops = []
    header(ops, s, th, W, H, ctx)
    c = s["chart"]
    ctype = c.get("type", "bar")
    labels = [plain(str(x)) for x in (c.get("labels") or [])]
    series = c.get("series") or []
    unit = c.get("unit") or ""
    # 绘图区
    px0 = m["mx"] + inch(0.95)
    px1 = W - m["mx"] - inch(0.2)
    py0 = m["top"] + inch(0.12)
    py1 = H - inch(1.15)
    pw, ph = px1 - px0, py1 - py0
    vals = [float(v) for se in series for v in (se.get("values") or [])]
    vmax = max(vals) if vals else 1.0
    # 刻度分档：小数值（电流、比率）用小步长，否则线会贴底
    for lim, st in ((1, 0.2), (2, 0.5), (5, 1), (10, 2), (20, 5), (50, 10),
                    (100, 20), (500, 50), (1000, 100)):
        if vmax <= lim:
            step = st
            break
    else:
        step = 200
    top_val = step * max(1, int(round(vmax * 1.05 / step + 0.4999)))
    if top_val <= 0:
        top_val = step
    # 网格
    for g in range(5):
        gy = py1 - int(ph * g / 4)
        ops.append(op_line(px0, gy, px1, gy, th["line"] if g else th["muted"],
                           9525 if g else 12700))
        ops.append(op_text(m["mx"], gy - inch(0.14), inch(0.85), inch(0.28),
                           [P("%g" % (top_val * g / 4.0), 11, False, th["muted"],
                              align="r")]))
    if unit:
        ops.append(op_text(m["mx"], py0 - inch(0.34), inch(0.85), inch(0.28),
                           [P(unit, 11, False, th["muted"], align="r")]))
    ops.append(op_line(px0, py1, px0, py0, th["muted"], 12700))
    n = max(1, len(labels))
    colors = [th["primary"], th["accent"], th["muted"], th["primary_soft"]]

    def xpos():
        """标签可解析为数字时按数值定位（刻度间距真实），否则按序号均分。"""
        nums, ok = [], True
        for lb in labels:
            try:
                nums.append(float(re.sub(r"[^0-9.\-]", "", lb)))
            except ValueError:
                ok = False
                break
        if ok and len(nums) == n and n > 1:
            vm = max(nums) or 1
            return [int(pw * v / (vm * 1.08)) for v in nums]
        return [int(pw * (i + 0.5) / n) for i in range(n)]

    if ctype == "line":
        xs = xpos()
        for si, se in enumerate(series):
            vs = [float(v) for v in (se.get("values") or [])]
            pts = []
            for i, v in enumerate(vs[:len(xs)]):
                cx = px0 + xs[i]
                cy = py1 - int(ph * (v / top_val))
                pts.append((cx, cy))
            for i in range(len(pts) - 1):
                ops.append(op_line(pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1],
                                   colors[si % len(colors)], 25400))
            for (cx, cy) in pts:
                ops.append(op_dot(cx, cy, inch(0.07), fill=colors[si % len(colors)]))
    else:
        gw = pw / float(n)
        bw = int(gw * 0.62 / max(1, len(series)))
        for i, lb in enumerate(labels):
            for si, se in enumerate(series):
                v = float((se.get("values") or [0])[i] if i < len(se.get("values") or [])
                          else 0)
                bh = int(ph * (v / top_val))
                bx = int(px0 + gw * i + gw * 0.19 + si * bw)
                ops.append(op_rect(bx, py1 - bh, bw - inch(0.03), bh,
                                   fill=colors[si % len(colors)]))
                if v:
                    ops.append(op_text(bx - inch(0.12), py1 - bh - inch(0.26),
                                       bw + inch(0.18), inch(0.24),
                                       [P("%g" % v, 11, False, th["muted"], align="ctr")]))
    for i, lb in enumerate(labels):
        if ctype == "line":
            cx = px0 + xpos()[i]
        else:
            cx = px0 + int(pw * (i + 0.5) / n)
        ops.append(op_text(cx - inch(0.6), py1 + inch(0.1), inch(1.2), inch(0.3),
                           [P(lb, 12, False, th["text"], align="ctr")]))
    # 图例
    lx = px0
    for si, se in enumerate(series):
        nm = plain(str(se.get("name") or ""))
        if not nm:
            continue
        ops.append(op_rect(lx, py1 + inch(0.48), inch(0.1), inch(0.1),
                           fill=colors[si % len(colors)]))
        ops.append(op_text(lx + inch(0.15), py1 + inch(0.4), inch(2.0), inch(0.26),
                           [P(nm, 11, False, th["muted"])]))
        lx += inch(0.18) + inch(0.13) * len(nm)
    if s.get("note"):
        ops.append(op_text(W - m["mx"] - inch(3.4), py1 + inch(0.38), inch(3.4), inch(0.3),
                           [P("讲：" + s["note"], 12, False, th["muted"], align="r")]))
    canvas_footer(ops, s, th, W, H, ctx)
    return ops


def lay_mindmap(s, th, W, H, ctx):
    m = metrics(W, H)
    ops = []
    header(ops, s, th, W, H, ctx)
    branches = s["branches"]
    n = max(1, len(branches))
    hub_w, hub_h = inch(2.9), inch(1.5)
    hub_x, hub_y = m["mx"] + inch(0.1), m["top"] + (H - m["top"] - inch(0.8)) // 2 - hub_h // 2
    ops.append(op_rect(hub_x, hub_y, hub_w, hub_h, fill=th["primary"], radius=True))
    hub_txt = s.get("hub") or s["title"]
    ops.append(op_text(hub_x + inch(0.18), hub_y, hub_w - inch(0.36), hub_h,
                       [P(hub_txt, 22, True, "FFFFFF", align="ctr", line_pct=118)],
                       anchor="ctr"))
    bx = hub_x + hub_w + inch(0.75)
    bw = W - m["mx"] - bx
    avail = H - m["top"] - inch(0.85)
    bh = min(inch(0.92), int(avail / n) - inch(0.1))
    gapy = (avail - bh * n) / max(1, n)
    for i, br in enumerate(branches):
        if isinstance(br, str):
            br = {"t": br}
        by = m["top"] + int(gapy * 0.5 + i * (bh + gapy))
        ops.append(op_line(hub_x + hub_w, hub_y + hub_h // 2, bx - inch(0.06), by + bh // 2,
                           th["primary_soft"], 19050))
        ops.append(op_rect(bx, by, bw, bh, fill=th["primary_light"]))
        ops.append(op_rect(bx, by, inch(0.07), bh, fill=th["accent"]))
        ops.append(op_text(bx + inch(0.2), by + inch(0.06), bw - inch(0.35), inch(0.4),
                           [P(br.get("t") or br.get("title") or "", 17, True,
                              th["primary"])]))
        d = br.get("d") or br.get("desc") or ""
        if d:
            ops.append(op_text(bx + inch(0.2), by + inch(0.46), bw - inch(0.35),
                               bh - inch(0.5),
                               [P(d, 13, False, th["text"], line_pct=126)]))
    ops.append(op_dot(hub_x + hub_w, hub_y + hub_h // 2, inch(0.07), fill=th["accent"]))
    canvas_footer(ops, s, th, W, H, ctx)
    return ops


def lay_quote(s, th, W, H, ctx):
    ops = [op_rect(0, 0, W, H, fill=th["primary_light"])]
    q = s["quote"]
    if isinstance(q, str):
        q = {"text": q}
    ops.append(op_rect(inch(0.9), inch(1.6), inch(0.1), H - inch(3.2), fill=th["accent"]))
    ops.append(op_text(inch(1.4), inch(1.45), W - inch(3.4), inch(0.5),
                       [P(s.get("title") or "一句话", 14, False, th["muted"])]))
    txt = plain(str(q.get("text") or ""))
    size = 40 if len(txt) <= 24 else (32 if len(txt) <= 46 else 26)
    ops.append(op_text(inch(1.4), inch(2.0), W - inch(3.2), inch(2.6),
                       [P(txt, size, True, th["primary"], line_pct=135)]))
    if q.get("source"):
        ops.append(op_text(inch(1.4), inch(4.75), W - inch(3.2), inch(0.4),
                           [P("—— " + plain(str(q["source"])), 15, False, th["muted"])]))
    canvas_footer(ops, s, th, W, H, ctx)
    return ops


def lay_errors(s, th, W, H, ctx):
    m = metrics(W, H)
    ops = []
    header(ops, s, th, W, H, ctx, kicker=s.get("kicker") or "易错辨析")
    errs = s["errors"]
    rows = [["常见错误", "为什么错", "正确理解"]]
    for e in errs:
        if isinstance(e, str):
            rows.append(["", e, ""])
        elif isinstance(e, dict):
            rows.append([plain(str(e.get("wrong") or "")),
                         plain(str(e.get("why") or "")),
                         plain(str(e.get("fix") or ""))])
        else:
            rows.append([plain(str(x)) for x in e][:3])
    n = len(rows)
    avail = H - m["top"] - inch(0.7)
    rh = min(inch(0.78), max(inch(0.4), avail // n))
    size = 15 if n <= 4 else 13
    ops.append(op_table(m["mx"], m["top"] + inch(0.05), m["cw"], rh * n, rows,
                        [0.32, 0.36, 0.32], True, size, th["accent_light"]))
    if s.get("note"):
        ops.append(op_text(m["mx"], H - inch(0.72), m["cw"], inch(0.38),
                           [P("讲：" + s["note"], 12, False, th["muted"])]))
    canvas_footer(ops, s, th, W, H, ctx)
    return ops


def lay_summary(s, th, W, H, ctx):
    m = metrics(W, H)
    ops = []
    header(ops, s, th, W, H, ctx, kicker=s.get("kicker") or "课堂小结")
    pts = s.get("points") or []
    top = m["top"] + inch(0.12)
    list_h = H - top - inch(0.9) - (inch(0.95) if s.get("keywords") else 0)
    ops.append(op_text(m["mx"] + inch(0.1), top, m["cw"] - inch(0.2), list_h,
                       [P(p, 22, False, th["text"], bullet=True,
                          space_before=12 if i else 0, line_pct=124)
                        for i, p in enumerate(pts)], anchor="ctr"))
    kws = s.get("keywords") or []
    if kws:
        kw_y = H - inch(1.72)
        ops.append(op_line(m["mx"], kw_y - inch(0.12), W - m["mx"], kw_y - inch(0.12),
                           th["line"], 9525))
        x = m["mx"] + inch(0.1)
        for kw in kws:
            kt = plain(str(kw))
            w = inch(0.4 + 0.16 * len(kt))
            ops.append(op_rect(x, kw_y + inch(0.1), w, inch(0.46), fill=th["primary_light"],
                               radius=True))
            ops.append(op_text(x, kw_y + inch(0.1), w, inch(0.46),
                               [P(kt, 14, True, th["primary"], align="ctr")], anchor="ctr"))
            x += w + inch(0.14)
    if s.get("note"):
        ops.append(op_text(m["mx"], H - inch(0.72), m["cw"], inch(0.38),
                           [P("讲：" + s["note"], 13, False, th["muted"])]))
    canvas_footer(ops, s, th, W, H, ctx)
    return ops


def lay_image(s, th, W, H, ctx):
    m = metrics(W, H)
    ops = []
    header(ops, s, th, W, H, ctx)
    cap = s.get("caption")
    box_h = H - m["top"] - inch(0.7) - (inch(0.42) if cap else 0)
    ops.append(op_image(m["mx"], m["top"], m["cw"], box_h, s["image"],
                        s.get("image_mode", "contain")))
    if cap:
        ops.append(op_text(m["mx"], m["top"] + box_h + inch(0.06), m["cw"], inch(0.34),
                           [P(cap, 12, False, th["muted"], align="ctr")]))
    canvas_footer(ops, s, th, W, H, ctx)
    return ops


BUILDERS = {"cover": lay_cover, "section": lay_section, "bullets": lay_bullets,
            "twocol": lay_twocol, "table": lay_table, "formula": lay_formula,
            "steps": lay_steps, "compare": lay_compare, "quiz": lay_quiz,
            "chart": lay_chart, "mindmap": lay_mindmap, "quote": lay_quote,
            "errors": lay_errors, "summary": lay_summary, "image": lay_image,
            "end": lay_end}


def resolve_images(s, base_dir):
    for k in ("image",):
        v = s.get(k)
        if v and not os.path.isabs(v):
            s[k] = os.path.normpath(os.path.join(base_dir, v))
    return s


def build_ops(deck):
    meta = deck["meta"]
    ratio = meta.get("ratio", "16:9")
    W, H = RATIOS[ratio]
    th = THEMES[meta.get("theme", "edu-blue")]
    slides = deck["slides"]
    out = []
    for i, s in enumerate(slides, 1):
        ctx = dict(no=i, total=len(slides), meta=meta,
                   show_answer=bool(meta.get("show_answer")))
        ops = BUILDERS[s["layout"]](s, th, W, H, ctx)
        out.append(ops)
    return out, th, W, H


# ---------------------------------------------------------------- 讲稿与大纲


def slide_note_text(s, no, total):
    """写进 pptx 演讲者备注的文本：讲稿 + 提问 + 板书 + 设计意图。"""
    L = ["【第 %d/%d 页】%s（%s）" % (no, total, plain(s.get("title", "")),
                                    LAYOUT_CN.get(s.get("layout"), s.get("layout")))]
    if s.get("minutes"):
        L.append("时长：约 %s 分钟" % _fmt_min(s["minutes"]))
    if s.get("script"):
        L.append("")
        L.append("讲稿：")
        for line in str(s["script"]).split("\n"):
            L.append("  " + line.strip())
    elif s.get("note"):
        L.append("")
        L.append("提示：" + s["note"])
    q = s.get("question")
    if q:
        if isinstance(q, str):
            q = {"text": q}
        L.append("")
        L.append("提问：%s" % plain(str(q.get("text") or "")))
        if q.get("level"):
            L.append("认知层级：%s" % q["level"])
        if q.get("expected"):
            L.append("预设回答：%s" % plain(str(q["expected"])))
        if q.get("follow"):
            L.append("追问：%s" % plain(str(q["follow"])))
    quiz = s.get("quiz")
    if isinstance(quiz, dict) and quiz.get("answer"):
        L.append("")
        L.append("答案：%s" % plain(str(quiz["answer"])))
        if quiz.get("analysis"):
            L.append("解析：%s" % plain(str(quiz["analysis"])))
    if s.get("board"):
        L.append("")
        L.append("板书：%s" % plain(str(s["board"])))
    if s.get("intent"):
        L.append("")
        L.append("设计意图：%s" % plain(str(s["intent"])))
    if s.get("errors"):
        L.append("")
        L.append("易错应对：")
        for e in s["errors"]:
            if isinstance(e, dict):
                L.append("  · %s → %s" % (plain(str(e.get("wrong", ""))),
                                          plain(str(e.get("fix", "")))))
    return "\n".join(L)


def build_script_md(deck):
    meta = deck["meta"]
    slides = deck["slides"]
    dur = float(meta.get("duration_minutes") or 45)
    L = ["# %s　授课讲稿" % meta["title"], "",
         "> %s %s　%s　%s　共 %d 页　%.0f 分钟" %
         (meta.get("grade", ""), meta.get("subject", ""), meta.get("lesson_type", ""),
          meta.get("textbook") or "", len(slides), total_minutes(deck)), ""]
    objs = meta.get("objectives") or []
    if objs:
        L.append("## 学习目标")
        L.append("")
        for i, o in enumerate(objs, 1):
            txt = o if isinstance(o, str) else str(o.get("text") or "")
            lv = verb_level(txt)
            L.append("%d. %s　`认知层级 %d`" % (i, plain(txt), lv or 1))
        L.append("")
    if meta.get("key_points"):
        L.append("**教学重点**：%s" % "；".join(plain(str(x)) for x in meta["key_points"]))
        L.append("")
    if meta.get("difficult_points"):
        L.append("**教学难点**：%s" % "；".join(plain(str(x)) for x in meta["difficult_points"]))
        L.append("")
    if meta.get("preparation"):
        L.append("## 课前准备")
        L.append("")
        for x in meta["preparation"]:
            L.append("- %s" % plain(str(x)))
        L.append("")
    # 时间轴
    L.append("## 时间轴")
    L.append("")
    L.append("| 序 | 环节 | 版式 | 分钟 | 累计 |")
    L.append("|---|---|---|---|---|")
    acc = 0.0
    for i, s in enumerate(slides, 1):
        mins = float(s.get("minutes") or DEFAULT_MINUTES.get(s["layout"], 2))
        acc += mins
        L.append("| %d | %s | %s | %s | %s |"
                 % (i, plain(s.get("title", "")), LAYOUT_CN.get(s["layout"], ""),
                    _fmt_min(mins), _fmt_min(acc)))
    L.append("| — | **合计** | — | **%s** | 课时 %s |" % (_fmt_min(acc), _fmt_min(dur)))
    L.append("")
    # 逐页
    L.append("## 逐页讲稿")
    L.append("")
    for i, s in enumerate(slides, 1):
        L.append("### %d. %s（%s · 约 %s 分钟）"
                 % (i, plain(s.get("title", "")), LAYOUT_CN.get(s["layout"], ""),
                    _fmt_min(float(s.get("minutes") or DEFAULT_MINUTES.get(s["layout"], 2)))))
        L.append("")
        if s.get("subtitle"):
            L.append("**副标题**：%s" % plain(s["subtitle"]))
            L.append("")
        if s.get("points"):
            L.append("**页面要点**：")
            for p in s["points"]:
                L.append("- %s" % plain(p))
            L.append("")
        if s.get("script"):
            L.append("**讲稿**：")
            L.append("")
            for line in str(s["script"]).split("\n"):
                if line.strip():
                    L.append("> " + line.strip())
                    L.append(">")
            if L[-1] == ">":
                L.pop()
            L.append("")
        q = s.get("question")
        if q:
            if isinstance(q, str):
                q = {"text": q}
            L.append("**提问**：%s%s" % (plain(str(q.get("text") or "")),
                                      "（%s）" % q["level"] if q.get("level") else ""))
            if q.get("expected"):
                L.append("")
                L.append("- 预设回答：%s" % plain(str(q["expected"])))
            if q.get("follow"):
                L.append("- 追问：%s" % plain(str(q["follow"])))
            L.append("")
        if s.get("board"):
            L.append("**板书**：%s" % plain(str(s["board"])))
            L.append("")
        if s.get("intent"):
            L.append("**设计意图**：%s" % plain(str(s["intent"])))
            L.append("")
        if s.get("errors"):
            L.append("**易错应对**：")
            for e in s["errors"]:
                if isinstance(e, dict):
                    L.append("- %s → %s" % (plain(str(e.get("wrong", ""))),
                                            plain(str(e.get("fix", "")))))
            L.append("")
    if meta.get("homework"):
        L.append("## 作业与预习")
        L.append("")
        L.append("%s" % plain(str(meta["homework"])))
        L.append("")
    if meta.get("reflection"):
        L.append("## 课后反思提示")
        L.append("")
        for x in meta["reflection"]:
            L.append("- %s" % plain(str(x)))
        L.append("")
    return "\n".join(L)


def build_outline_md(deck, issues):
    meta = deck["meta"]
    L = ["# %s 课件大纲" % meta["title"], "",
         "| 项目 | 内容 |", "|---|---|",
         "| 学科 / 年级 | %s %s |" % (meta.get("subject", ""), meta.get("grade", "")),
         "| 课型 | %s |" % meta.get("lesson_type", "新授课"),
         "| 教材位置 | %s |" % (meta.get("textbook") or "—"),
         "| 课时 / 时长 | %s / %s 分钟 |" % (meta.get("period", "1 课时"),
                                          _fmt_min(meta.get("duration_minutes") or 45)),
         "| 主题 | %s（%s） |" % (THEMES[meta.get("theme", "edu-blue")]["name"],
                                meta.get("theme", "edu-blue")),
         "| 画布 | %s |" % meta.get("ratio", "16:9"),
         "| 页数 | %d 页 |" % len(deck["slides"]), ""]
    L.append("## 页面结构")
    L.append("")
    L.append("| 序 | 版式 | 标题 | 要点数 | 字数 | 分钟 |")
    L.append("|---|---|---|---|---|---|")
    for i, s in enumerate(deck["slides"], 1):
        pts = s.get("points") or []
        L.append("| %d | %s | %s | %d | %d | %s |"
                 % (i, LAYOUT_CN[s["layout"]], plain(s["title"]), len(pts),
                    sum(len(plain(p)) for p in pts),
                    _fmt_min(float(s.get("minutes") or
                                   DEFAULT_MINUTES.get(s["layout"], 2)))))
    L.append("")
    L.append("## 逐页内容")
    L.append("")
    for i, s in enumerate(deck["slides"], 1):
        L.append("### 第 %d 页（%s）%s" % (i, LAYOUT_CN[s["layout"]], plain(s["title"])))
        if s.get("subtitle"):
            L.append("- 副标题：%s" % plain(s["subtitle"]))
        for p in (s.get("points") or []):
            L.append("- %s" % plain(p))
        if s.get("rows"):
            L.append("- 表格：%d 行 × %d 列" % (len(s["rows"]),
                                             max(len(r) for r in s["rows"])))
        if s.get("formula"):
            f = s["formula"] if isinstance(s["formula"], dict) else {"expr": s["formula"]}
            L.append("- 公式：%s" % plain(str(f.get("expr", ""))))
        if s.get("steps"):
            L.append("- 步骤：%s" % " → ".join(
                plain(str(x.get("t") if isinstance(x, dict) else x)) for x in s["steps"]))
        if s.get("quiz"):
            q = s["quiz"] if isinstance(s["quiz"], dict) else {"stem": s["quiz"]}
            L.append("- 随堂测：%s（答案：%s）"
                     % (plain(str(q.get("stem", ""))), plain(str(q.get("answer", "—")))))
        if s.get("chart"):
            L.append("- 数据图：%s" % plain(str(s["chart"].get("title") or "")))
        if s.get("note"):
            L.append("- 讲稿提示：%s" % plain(s["note"]))
        if s.get("figure_hint"):
            L.append("- 配图：%s" % plain(s["figure_hint"]))
        if s.get("image"):
            L.append("- 图片：%s" % os.path.basename(s["image"]))
        if s.get("intent"):
            L.append("- 设计意图：%s" % plain(s["intent"]))
        L.append("")
    L.append("## 版面检查")
    L.append("")
    if not issues:
        L.append("- 全部通过：每页要点 ≤ 5 条、单条 ≤ 28 字、页内正文 ≤ 120 字。")
    else:
        for lvl, msg in issues:
            mark = {"warn": "待改", "info": "提示"}.get(lvl, lvl)
            L.append("- [%s] %s" % (mark, msg))
    return "\n".join(L)


def build_handout_pages(deck):
    """讲义只保留学生要写的东西，并把非要点版式文本化（引文、公式、步骤、结构）。"""
    pages = []
    for s in deck["slides"]:
        if s["layout"] in ("cover", "section", "end"):
            continue
        p = {"title": plain(s.get("title", "")), "no": s.get("no") or "",
             "points": [plain(x) for x in (s.get("points") or [])]}
        if s.get("rows"):
            p["rows"] = [[plain(str(c)) for c in r] for r in s["rows"]]
        lines = []
        if s.get("quote"):
            q = s["quote"] if isinstance(s["quote"], dict) else {"text": s["quote"]}
            lines.append("「%s」" % plain(str(q.get("text") or "")))
            if q.get("source"):
                lines.append("—— " + plain(str(q["source"])))
        if s.get("formula"):
            f = s["formula"] if isinstance(s["formula"], dict) else {"expr": s["formula"]}
            if f.get("expr"):
                lines.append(plain(str(f["expr"])))
            if f.get("name"):
                lines.append(plain(str(f["name"])))
            if f.get("condition"):
                lines.append("适用条件：" + plain(str(f["condition"])))
            for row in (f.get("legend") or []):
                lines.append("　".join(plain(str(c)) for c in row))
        if s.get("steps"):
            for i, st in enumerate(s["steps"], 1):
                if isinstance(st, dict):
                    lines.append("%d. %s　%s" % (i, plain(str(st.get("t") or "")),
                                                plain(str(st.get("d") or ""))))
                else:
                    lines.append("%d. %s" % (i, plain(str(st))))
        if s.get("left") and s.get("right"):
            for side in ("left", "right"):
                blk = s[side]
                if isinstance(blk, dict):
                    lines.append("【%s】" % plain(str(blk.get("title") or "")))
                    lines += ["· " + plain(str(x)) for x in (blk.get("points") or [])]
        if s.get("branches"):
            if s.get("hub"):
                lines.append("中心：" + plain(str(s["hub"])))
            for br in s["branches"]:
                if isinstance(br, dict):
                    lines.append("· %s　%s" % (plain(str(br.get("t") or "")),
                                              plain(str(br.get("d") or ""))))
                else:
                    lines.append("· " + plain(str(br)))
        if s.get("chart"):
            c = s["chart"]
            units = "；".join("%s：%s" % (plain(str(se.get("name") or "")),
                                         "、".join(str(v) for v in (se.get("values") or [])))
                             for se in (c.get("series") or []))
            lines.append("数据（纵轴 %s）：%s" % (plain(str(c.get("unit") or "")), units))
        if s.get("errors"):
            rows = [["错误说法", "为什么错", "正确理解"]]
            for e in s["errors"]:
                if isinstance(e, dict):
                    rows.append([plain(str(e.get("wrong") or "")),
                                 plain(str(e.get("why") or "")),
                                 plain(str(e.get("fix") or ""))])
            p["rows"] = rows
        if s.get("image") or s.get("chart"):
            lines.append("（图见课件，这里画出关键一步）")
        if lines:
            p["lines"] = lines
        if s.get("quiz"):
            q = s["quiz"] if isinstance(s["quiz"], dict) else {"stem": s["quiz"]}
            p["quiz"] = {"stem": plain(str(q.get("stem", ""))),
                         "options": [plain(str(o)) for o in (q.get("options") or [])],
                         "answer": ""}          # 讲义不印答案
        pages.append(p)
    return pages


# ---------------------------------------------------------------- PDF


def find_edge():
    for p in [r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
              r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
              os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\Edge\Application\msedge.exe")]:
        if os.path.exists(p):
            return p
    return None


def html_to_pdf(html_path, pdf_path):
    edge = find_edge()
    if not edge:
        return False, "未找到 Microsoft Edge，跳过 PDF"
    url = "file:///" + os.path.abspath(html_path).replace("\\", "/")
    cmd = [edge, "--headless=new", "--disable-gpu", "--no-first-run",
           "--allow-file-access-from-files", "--no-pdf-header-footer",
           "--print-to-pdf=" + os.path.abspath(pdf_path), url]
    try:
        subprocess.run(cmd, check=True, timeout=240,
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    except Exception as e:
        return False, "Edge 打印失败：%s" % e
    ok = os.path.exists(pdf_path) and os.path.getsize(pdf_path) > 1000
    return ok, ("已生成 PDF 预览" if ok else "PDF 为空，可能页面过大")


# ---------------------------------------------------------------- main


def main():
    ap = argparse.ArgumentParser(description="课件源数据 JSON → pptx / 预览 / 讲稿 / 讲义")
    ap.add_argument("config", help="deck.json 路径")
    ap.add_argument("--outdir", default="output", help="输出目录")
    ap.add_argument("--format", default="pptx,md",
                    help="pptx,html,pdf,md,script,handout 任意组合")
    ap.add_argument("--max-points", type=int, default=None, help="每页要点上限")
    ap.add_argument("--show-answer", action="store_true", help="随堂测页显示答案（讲评版）")
    opts = vars(ap.parse_args())

    try:
        deck = load(opts["config"])
    except DeckError as e:
        sys.stderr.write("[校验失败] %s\n" % e)
        sys.stderr.write("未生成任何文件。\n")
        return 2

    if opts["max_points"]:
        deck["meta"]["max_points"] = opts["max_points"]
    if opts["show_answer"]:
        deck["meta"]["show_answer"] = True

    errs, issues = check_deck(deck)
    if errs:
        sys.stderr.write("[校验失败]\n")
        for e in errs:
            sys.stderr.write("  × %s\n" % e)
        sys.stderr.write("未生成任何文件。\n")
        return 2

    base = os.path.dirname(os.path.abspath(opts["config"]))
    for s in deck["slides"]:
        resolve_images(s, base)
        for k in ("image",):
            p = s.get(k)
            if p and not os.path.exists(p):
                sys.stderr.write("[校验失败] 第「%s」页图片不存在：%s\n"
                                 % (s.get("title", ""), p))
                return 2

    meta = deck["meta"]
    ops_slides, th, W, H = build_ops(deck)
    os.makedirs(opts["outdir"], exist_ok=True)
    stem = meta.get("file_stem") or ("%s%s课件" % (meta["grade"], meta["subject"]))
    formats = [f.strip().lower() for f in opts["format"].split(",") if f.strip()]
    made = []

    if "pptx" in formats:
        p = os.path.join(opts["outdir"], stem + ".pptx")
        w = E.PptxWriter(th, W, H)
        for i, ops in enumerate(ops_slides, 1):
            w.add_slide(ops, slide_note_text(deck["slides"][i - 1], i, len(deck["slides"])))
        w.save(p, meta["title"], meta.get("author", "软件大雄"), meta.get("subject", ""))
        made.append(p)

    html_path = None
    if "html" in formats or "pdf" in formats:
        html_path = os.path.join(opts["outdir"], stem + ".html")
        with open(html_path, "w", encoding="utf-8") as f:
            f.write(E.build_html(meta, ops_slides, th))
        made.append(html_path)
    if "pdf" in formats and html_path:
        p = os.path.join(opts["outdir"], stem + ".pdf")
        ok, msg = html_to_pdf(html_path, p)
        print("[pdf] %s" % msg)
        if ok:
            made.append(p)

    if "md" in formats:
        p = os.path.join(opts["outdir"], stem + "大纲.md")
        with open(p, "w", encoding="utf-8") as f:
            f.write(build_outline_md(deck, issues))
        made.append(p)
    if "script" in formats:
        p = os.path.join(opts["outdir"], stem + "授课讲稿.md")
        with open(p, "w", encoding="utf-8") as f:
            f.write(build_script_md(deck))
        made.append(p)
    if "handout" in formats:
        hp = os.path.join(opts["outdir"], stem + "学生讲义.html")
        with open(hp, "w", encoding="utf-8") as f:
            f.write(E.build_handout_html(meta, build_handout_pages(deck), th))
        made.append(hp)
        pp = os.path.join(opts["outdir"], stem + "学生讲义.pdf")
        ok, msg = html_to_pdf(hp, pp)
        print("[handout] %s" % msg)
        if ok:
            made.append(pp)

    dur = float(meta.get("duration_minutes") or 45)
    print("=" * 62)
    print("课件：%s（%s %s　%s）" % (meta["title"], meta.get("grade", ""),
                                  meta.get("subject", ""), meta.get("lesson_type", "")))
    print("版式：%s · %s · %d 页 · 时间轴 %s / %s 分钟"
          % (meta.get("ratio", "16:9"), th["name"], len(deck["slides"]),
             _fmt_min(total_minutes(deck)), _fmt_min(dur)))
    kinds = {}
    for s in deck["slides"]:
        kinds[s["layout"]] = kinds.get(s["layout"], 0) + 1
    print("构成：" + "　".join("%s×%d" % (LAYOUT_CN[k], v) for k, v in kinds.items()))
    if issues:
        print("检查：%d 条待处理" % len(issues))
        for lvl, msg in issues:
            print("  [%s] %s" % (lvl, msg))
    else:
        print("检查：通过")
    print("输出：")
    for p in made:
        print("  %s  (%.1f KB)" % (p, os.path.getsize(p) / 1024))
    print("=" * 62)
    return 0


if __name__ == "__main__":
    sys.exit(main())
