#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""enrich.py — 把松散内容（大模型返回 / 老师手写的半成品）规整成可渲染的 deck.json

为什么需要它
------------
大模型给的东西通常有五类毛病，直接喂给 build_pptx.py 一定报错：

    1. 缺 layout，或写了不存在的版式名
    2. 一页塞七八条要点，单条四五十字
    3. 没有章节过渡页，最后一页不是结束页
    4. 各页 minutes 加起来不等于课时
    5. 字段名五花八门（items / bullets / content 都指 points）

本脚本把这五类问题按确定规则修掉，并且**把每一处改动写进报告**，不偷偷改内容。

用法
----
    python enrich.py raw.json -o deck.json --report enrich-report.md
    python enrich.py raw.json -o deck.json --minutes 45 --no-split
"""

import argparse
import copy
import json
import math
import os
import re
import sys

LAYOUTS = ("cover", "section", "bullets", "twocol", "table", "formula", "steps",
           "compare", "quiz", "chart", "mindmap", "quote", "errors", "summary",
           "image", "end")

LAYOUT_CN = {
    "cover": "封面", "section": "章节过渡", "bullets": "要点页", "twocol": "图文两栏",
    "table": "表格页", "formula": "公式页", "steps": "步骤流程", "compare": "双栏对比",
    "quiz": "随堂测", "chart": "数据图", "mindmap": "知识结构", "quote": "引文页",
    "errors": "易错辨析", "summary": "小结页", "image": "整页图", "end": "结束页",
}

DEFAULT_MINUTES = {"cover": 1, "section": 0.5, "bullets": 2.5, "twocol": 3.5,
                   "table": 3, "formula": 3, "steps": 3, "compare": 3,
                   "quiz": 4, "chart": 3, "mindmap": 2.5, "quote": 1.5,
                   "errors": 3, "summary": 2, "image": 2, "end": 1}

# 字段别名：大模型常见写法 → 标准字段
ALIAS = {
    "layout": ["layout", "type", "kind", "slide_type", "page_type", "版式"],
    "title": ["title", "name", "heading", "header", "标题"],
    "subtitle": ["subtitle", "sub", "sub_title", "subheading", "副标题"],
    "points": ["points", "items", "bullets", "content", "key_points", "list",
               "要点", "内容"],
    "script": ["script", "speaker_notes", "speech", "talk", "讲稿", "teacher_script"],
    "note": ["note", "notes", "tip", "hint", "备注", "提示"],
    "minutes": ["minutes", "duration", "time", "mins", "时长", "分钟"],
    "no": ["no", "index", "number", "section_no", "序号"],
    "rows": ["rows", "table", "data", "表格", "matrix"],
    "quiz": ["quiz", "question_block", "exercise", "题目"],
    "chart": ["chart", "graph", "data_chart", "图"],
    "steps": ["steps", "procedure", "flow", "流程"],
    "branches": ["branches", "nodes", "subtopics", "分支"],
    "errors": ["errors", "mistakes", "pitfalls", "errors_list", "易错"],
    "quote": ["quote", "quotation", "saying", "引文"],
    "intent": ["intent", "design_intent", "rationale", "设计意图"],
    "board": ["board", "blackboard", "板书"],
}

VAGUE = ["了解", "知道", "掌握", "熟悉", "体会", "感受", "培养", "认识",
         "懂得", "领会", "初步学会", "加深理解"]

HIGH_VERBS = ["分析", "评价", "设计", "论证", "推断", "批判", "优化", "建构",
              "迁移", "建模", "创造", "撰写", "质疑", "比较", "归纳"]

PUNCT = "，。；、！？,;!?"


def norm_key(d, canon):
    for k in ALIAS.get(canon, [canon]):
        if k in d and d[k] not in (None, "", []):
            return d[k]
    return None


def norm_slide(s):
    if not isinstance(s, dict):
        s = {"title": str(s)}
    out = {}
    for canon in ALIAS:
        v = norm_key(s, canon)
        if v is not None:
            out[canon] = v
    # 保留未识别字段（如 formula/left/right/image/figure_hint）
    for k, v in s.items():
        if v not in (None, "", []) and k not in out:
            out.setdefault(k, v)
    return out


def guess_layout(s, pos, total):
    if s.get("layout") in LAYOUTS:
        return s["layout"], "原样保留"
    for key, lay, why in (("quiz", "quiz", "有 quiz 字段"),
                          ("formula", "formula", "有 formula 字段"),
                          ("chart", "chart", "有 chart 字段"),
                          ("steps", "steps", "有 steps 字段"),
                          ("errors", "errors", "有 errors 字段"),
                          ("branches", "mindmap", "有 branches 字段"),
                          ("rows", "table", "有 rows 字段"),
                          ("quote", "quote", "有 quote 字段")):
        if s.get(key):
            return lay, why
    if s.get("left") and s.get("right"):
        return "compare", "有 left/right 字段"
    if s.get("image"):
        return ("twocol", "有 image 且有要点") if s.get("points") else ("image", "有 image 字段")
    if s.get("points"):
        return "bullets", "有要点"
    if pos == 0:
        return "cover", "第一页且无要点"
    if pos == total - 1:
        return "end", "最后一页且无要点"
    if s.get("no") or (s.get("subtitle") and not s.get("points")):
        return "section", "有序号/无要点的过渡页"
    return "section", "无要点，按过渡页处理"


def shorten(text, limit=28):
    """把超长要点压到 limit 字以内：优先在标点处截，其次硬截。"""
    t = str(text).strip()
    if len(t) <= limit:
        return t, False
    head = t[:limit]
    cut = max(head.rfind(p) for p in PUNCT)
    if cut >= limit * 0.5:
        return head[:cut], True
    return t[:limit - 1] + "…", True


def split_points(points, per=5):
    """均分而不是「装满 5 条再装下一批」：6 条拆成 3+3，不拆成 5+1。"""
    n = len(points)
    pages = max(1, int(math.ceil(n / float(per))))
    size = int(math.ceil(n / float(pages)))
    return [points[i:i + size] for i in range(0, n, size)] or [[]]


def main():
    ap = argparse.ArgumentParser(description="松散课件内容 → 合法 deck.json")
    ap.add_argument("src", help="输入 JSON")
    ap.add_argument("-o", "--out", default="", help="输出 JSON，缺省 stdout")
    ap.add_argument("--report", default="", help="改动报告路径")
    ap.add_argument("--minutes", default=None, help="课时分钟数，覆盖 meta")
    ap.add_argument("--no-split", action="store_true", help="不自动拆页")
    ap.add_argument("--no-scaling", action="store_true", help="不自动配平时间")
    a = ap.parse_args()

    with open(a.src, encoding="utf-8") as f:
        raw = json.load(f)
    meta = raw.get("meta") or raw.get("info") or {}
    slides_in = raw.get("slides") or raw.get("pages") or raw.get("deck") or []
    if not slides_in:
        sys.stderr.write("[失败] 找不到 slides 数组\n")
        return 2

    log = {"layout": [], "split": [], "shorten": [], "time": [], "struct": [],
           "target": [], "manual": []}

    # 0 顶层字段回填 meta
    #    大模型十有八九把 title/grade/subject 平铺在最外层，而不是塞进 meta。
    #    不认这一步，后面渲染会因为「meta 缺少必填字段：title」直接失败。
    TOP_META = ("title", "subtitle", "grade", "subject", "lesson_type", "textbook",
                "author", "theme", "ratio", "period", "objectives", "key_points",
                "difficult_points", "preparation", "homework", "reflection")
    for k in TOP_META:
        if k in raw and raw[k] and not meta.get(k):
            meta[k] = raw[k]
            log["struct"].append("meta 回填 %s ← 顶层字段" % k)
    for k in ("duration_minutes", "duration", "minutes", "时长"):
        if raw.get(k) and not meta.get("duration_minutes"):
            meta["duration_minutes"] = raw[k]
            log["struct"].append("meta 回填 duration_minutes ← 顶层 %s" % k)
            break
    # 顶层 type 只在像课型时才认，否则会和封面页的 type 撞名
    LESSON_TYPES = ("新授课", "复习课", "习题课", "实验课", "试卷讲评", "讲评课", "专题课")
    if not meta.get("lesson_type") and raw.get("type") in LESSON_TYPES:
        meta["lesson_type"] = raw["type"]
        log["struct"].append("meta 回填 lesson_type ← 顶层 type")
    if not meta.get("title"):
        for s in slides_in:
            if s.get("title"):
                meta["title"] = s["title"]
                log["manual"].append("meta.title 缺失，已用首页标题「%s」顶替" % s["title"])
                break


    # 1 归一 + 推断版式
    total_in = len(slides_in)
    slides = []
    for i, s in enumerate(slides_in):
        ns = norm_slide(s)
        lay, why = guess_layout(ns, i, total_in)
        if ns.get("layout") != lay:
            log["layout"].append((i + 1, ns.get("layout") or "（空）", lay, why))
        ns["layout"] = lay
        ns.setdefault("title", "")
        slides.append(ns)

    # 2 拆页 + 压缩要点
    fixed = []
    for i, s in enumerate(slides, 1):
        pts = s.get("points") or []
        if isinstance(pts, str):
            pts = [x.strip() for x in re.split(r"[\n；;]", pts) if x.strip()]
        if s["layout"] in ("bullets", "twocol", "summary") and len(pts) > 5 \
                and not a.no_split:
            chunks = split_points(pts, 5)
            # 拆开后原页的用时也要分摊，否则时间轴会翻倍
            try:
                whole = float(s.get("minutes") or DEFAULT_MINUTES.get(s["layout"], 2))
            except (TypeError, ValueError):
                whole = DEFAULT_MINUTES.get(s["layout"], 2)
            per_min = max(0.5, round(whole / len(chunks) * 2) / 2)
            for ci, ch in enumerate(chunks):
                ns = copy.deepcopy(s)
                ns["points"] = ch
                ns["minutes"] = per_min
                if ci:
                    ns["title"] = str(s.get("title") or "") + "（续）"
                fixed.append(ns)
            log["split"].append((i, s.get("title") or "", len(pts), len(chunks)))
        else:
            s["points"] = pts
            fixed.append(s)

    for s in fixed:
        pts = s.get("points") or []
        new = []
        for p in pts:
            t, changed = shorten(p)
            if changed:
                log["shorten"].append((s.get("title") or "", str(p), t))
            new.append(t)
        if pts:
            s["points"] = new

    slides = fixed

    # 3 结构：补封面、补结束页
    if not slides or slides[0]["layout"] != "cover":
        cover = {"layout": "cover", "title": meta.get("title") or "课题",
                 "tag": meta.get("textbook") or "",
                 "subtitle": meta.get("subtitle") or "", "minutes": 1}
        slides.insert(0, cover)
        log["struct"].append("补了封面页（原第一页不是 cover）")
    if slides[-1]["layout"] != "end":
        slides.append({"layout": "end", "title": "谢谢",
                       "subtitle": meta.get("homework") or "作业与预习", "minutes": 1})
        log["struct"].append("补了结束页（原最后一页不是 end）")

    # 章节页检查（不自动插，只给建议）
    if len(slides) > 12 and not any(s["layout"] == "section" for s in slides):
        step = max(3, int(len(slides) / 4))
        pos = [i + 1 for i in range(step, len(slides), step)]
        log["manual"].append("没有章节过渡页，建议在第 %s 页前各插一个 section"
                             % "、".join(str(x) for x in pos[:4]))

    # 4 时间配平
    dur = float(a.minutes or meta.get("duration_minutes") or 45)
    meta["duration_minutes"] = dur
    have = [bool(s.get("minutes")) for s in slides]
    if not any(have):
        for s in slides:
            s["minutes"] = DEFAULT_MINUTES.get(s["layout"], 2)
        log["time"].append("原数据没有 minutes，按版式默认值分配后配平")
    else:
        for s in slides:
            if not s.get("minutes"):
                s["minutes"] = DEFAULT_MINUTES.get(s["layout"], 2)
    tot = sum(float(s["minutes"]) for s in slides)
    if not a.no_scaling and abs(tot - dur) > 0.01:
        k = dur / tot if tot else 1
        for s in slides:
            s["minutes"] = max(0.5, round(float(s["minutes"]) * k * 2) / 2)
        # 误差补到用时最长的一页
        diff = round(dur - sum(float(s["minutes"]) for s in slides), 1)
        if abs(diff) >= 0.1:
            idx = max(range(len(slides)), key=lambda i: float(slides[i]["minutes"]))
            slides[idx]["minutes"] = round(float(slides[idx]["minutes"]) + diff, 1)
        log["time"].append("时间轴 %.1f → %.1f 分钟（按比例缩放，误差归到最长的一页）"
                           % (tot, dur))

    # 5 meta 兜底
    meta.setdefault("subject", "学科")
    meta.setdefault("grade", "年级")
    meta.setdefault("lesson_type", "新授课")
    meta.setdefault("period", "1 课时")
    meta.setdefault("theme", "edu-blue")
    meta.setdefault("ratio", "16:9")
    meta.setdefault("author", "软件大雄")
    if meta.get("theme") not in ("edu-blue", "academic-green", "warm-orange",
                                 "ink-dark", "paper-gray"):
        log["manual"].append("theme「%s」不认识，已改为 edu-blue" % meta.get("theme"))
        meta["theme"] = "edu-blue"
    if not meta.get("objectives"):
        log["manual"].append("meta.objectives 为空，教案检查会挑；建议补 3～4 条可观测目标")
    else:
        for o in meta["objectives"]:
            txt = o if isinstance(o, str) else str(o.get("text") or "")
            bad = [v for v in VAGUE if v in txt]
            if bad:
                log["target"].append((txt, bad[0]))
        if not any(v in " ".join(str(o) if isinstance(o, str) else str(o.get("text") or "")
                                 for o in meta["objectives"]) for v in HIGH_VERBS):
            log["manual"].append("学习目标里没有高阶动词（分析/设计/评价），"
                                 "课堂后半段容易变成重复练习")

    deck = {"meta": meta, "slides": slides}

    # 6 输出
    text = json.dumps(deck, ensure_ascii=False, indent=2)
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            f.write(text)
    else:
        print(text)

    # 7 报告
    L = ["# 规整报告", ""]
    L.append("输入 %d 页 → 输出 %d 页（含补页）" % (total_in, len(slides)))
    L.append("")
    if log["layout"]:
        L.append("## 一、版式推断")
        L.append("")
        L.append("| 页 | 原值 | 改为 | 依据 |")
        L.append("|---|---|---|---|")
        for i, old, new, why in log["layout"]:
            L.append("| %d | %s | %s | %s |" % (i, old, LAYOUT_CN[new], why))
        L.append("")
    if log["split"]:
        L.append("## 二、拆页（要点超过 5 条）")
        L.append("")
        L.append("| 页 | 标题 | 原要点 | 拆成 |")
        L.append("|---|---|---|---|")
        for i, t, n, c in log["split"]:
            L.append("| %d | %s | %d 条 | %d 页 |" % (i, t, n, c))
        L.append("")
    if log["shorten"]:
        L.append("## 三、要点压缩（超过 28 字）")
        L.append("")
        L.append("| 页标题 | 原文 | 改为 |")
        L.append("|---|---|---|")
        for t, o, n in log["shorten"][:40]:
            L.append("| %s | %s | %s |" % (t, o, n))
        if len(log["shorten"]) > 40:
            L.append("")
            L.append("（共 %d 条，只列前 40 条）" % len(log["shorten"]))
        L.append("")
        L.append("> 压缩是机械截断，语义可能变窄，请逐条过一眼。")
        L.append("")
    if log["struct"] or log["time"]:
        L.append("## 四、结构与时间")
        L.append("")
        for x in log["struct"] + log["time"]:
            L.append("- %s" % x)
        L.append("")
    if log["target"]:
        L.append("## 五、目标动词")
        L.append("")
        for t, v in log["target"]:
            L.append("- 「%s」里的「%s」不可观测，换成「说出/解释/计算/设计」" % (t, v))
        L.append("")
    if log["manual"]:
        L.append("## 六、需要人工确认")
        L.append("")
        for x in log["manual"]:
            L.append("- %s" % x)
        L.append("")
    if not any(log.values()):
        L.append("没有发现问题，原样通过。")
    L.append("")
    L.append("---")
    L.append("")
    L.append("下一步：`python scripts/build_pptx.py %s --format pptx,md,script,handout`"
             % (os.path.basename(a.out) if a.out else "deck.json"))
    report = "\n".join(L)

    if a.report:
        with open(a.report, "w", encoding="utf-8") as f:
            f.write(report)
        print("[已生成] %s" % a.out if a.out else "")
        print("[规整报告] %s" % a.report)
    else:
        if a.out:
            print("[已生成] %s" % a.out)
    n = sum(len(v) for v in log.values())
    print("[改动] 共 %d 处：版式 %d、拆页 %d、压缩 %d、结构时间 %d、目标 %d、待确认 %d"
          % (n, len(log["layout"]), len(log["split"]), len(log["shorten"]),
             len(log["struct"]) + len(log["time"]), len(log["target"]),
             len(log["manual"])))
    return 0


if __name__ == "__main__":
    sys.exit(main())
