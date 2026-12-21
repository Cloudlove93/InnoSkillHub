#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""audit.py — 课件教研自检

按教研组听课与磨课的口径给一份课件打分，输出可直接贴进教研记录的 Markdown。
不渲染、不改文件，只诊断。

八个维度（合计 100）
    结构完整 18 ｜ 可读性 20 ｜ 时间控制 14 ｜ 认知层级 16
    互动设计 12 ｜ 讲稿完整 10 ｜ 素材规范 6 ｜ 差异化 4

用法
----
    python audit.py deck.json -o 教研自检报告.md
"""

import argparse
import json
import os
import sys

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
VAGUE = ["了解", "知道", "掌握", "熟悉", "体会", "感受", "培养", "认识",
         "懂得", "领会", "初步学会", "加深理解"]

PRACTICE_LAYOUTS = ("quiz", "steps", "compare")
TEACH_LAYOUTS = ("bullets", "twocol", "table", "formula", "chart", "mindmap",
                 "quote", "image")


def plain(t):
    return str(t).replace("_{", "").replace("^{", "").replace("}", "")


def vlevel(t):
    best = 0
    for lv, ws in VERB_LEVELS.items():
        for w in ws:
            if w in t:
                best = max(best, lv)
    return best


def mins(s):
    try:
        return float(s.get("minutes") or DEFAULT_MINUTES.get(s.get("layout"), 2))
    except (TypeError, ValueError):
        return DEFAULT_MINUTES.get(s.get("layout"), 2)


def main():
    ap = argparse.ArgumentParser(description="课件教研自检")
    ap.add_argument("deck", help="deck.json")
    ap.add_argument("-o", "--out", default="", help="报告输出路径")
    a = ap.parse_args()

    with open(a.deck, encoding="utf-8") as f:
        deck = json.load(f)
    meta = deck.get("meta") or {}
    slides = deck.get("slides") or []
    if not slides:
        sys.stderr.write("[失败] 没有 slides\n")
        return 2

    dur = float(meta.get("duration_minutes") or 45)
    total = sum(mins(s) for s in slides)
    kinds = [s.get("layout") for s in slides]
    issues = []          # (维度, 分, 建议)

    # ---------------- 1 结构完整 18
    sc = 0
    if kinds and kinds[0] == "cover":
        sc += 3
    else:
        issues.append("结构", 3, "首页不是封面，投影开场缺课题信息")
    objs = meta.get("objectives") or []
    if len(objs) >= 3:
        sc += 4
    elif objs:
        sc += 2
        issues.append("结构", 2, "学习目标少于 3 条，一节课通常 3～4 条")
    else:
        issues.append("结构", 4, "没有写学习目标，教研检查会直接挑这一条")
    if "section" in kinds:
        sc += 3
    elif len(slides) <= 12:
        sc += 3
    else:
        issues.append("结构", 3, "超过 12 页没有章节过渡，学生容易迷路")
    if "summary" in kinds or "mindmap" in kinds:
        sc += 3
    else:
        issues.append("结构", 3, "没有小结页，下课前学生不知道学了什么")
    if kinds[-1] == "end":
        sc += 2
    else:
        issues.append("结构", 2, "最后一页不是结束页")
    if "quiz" in kinds or "errors" in kinds:
        sc += 3
    else:
        issues.append("结构", 3, "既无随堂测也无疑错辨析，课堂没有验收环节")
    s1 = min(18, sc)

    # ---------------- 2 可读性 20
    over_pts, over_len, over_txt = [], [], []
    for i, s in enumerate(slides, 1):
        pts = s.get("points") or []
        if s.get("layout") in ("bullets", "twocol", "summary"):
            if len(pts) > 5:
                over_pts.append(i)
            if any(len(plain(p)) > 28 for p in pts):
                over_len.append(i)
            if sum(len(plain(p)) for p in pts) > 120:
                over_txt.append(i)
    s2 = 20 - 2 * len(over_pts) - len(over_len) - 2 * len(over_txt)
    s2 = max(0, s2)
    if over_pts:
        issues.append("可读性", 2 * len(over_pts),
                      "第 %s 页要点超过 5 条，拆页" % "、".join(map(str, over_pts)))
    if over_len:
        issues.append("可读性", len(over_len),
                      "第 %s 页有单条要点超过 28 字，投影后排看不清"
                      % "、".join(map(str, over_len)))
    if over_txt:
        issues.append("可读性", 2 * len(over_txt),
                      "第 %s 页正文超过 120 字，改短句或拆页"
                      % "、".join(map(str, over_txt)))

    # ---------------- 3 时间控制 14
    has_min = sum(1 for s in slides if s.get("minutes"))
    diff = abs(total - dur) / dur if dur else 1
    if has_min >= len(slides) * 0.8 and diff <= 0.02:
        s3 = 14
    elif diff <= 0.02:
        s3 = 12
        issues.append("时间", 2, "%d 页没有标注用时，讲课时容易前松后紧" % (len(slides) - has_min))
    elif diff <= 0.08:
        s3 = 10
        issues.append("时间", 4, "时间轴合计 %.0f 分钟，与课时 %.0f 分钟差 %.0f%%"
                      % (total, dur, diff * 100))
    elif diff <= 0.2:
        s3 = 6
        issues.append("时间", 8, "时间轴偏差 %.0f%%，按现有分配一定拖堂或提前下课"
                      % (diff * 100))
    else:
        s3 = 3
        issues.append("时间", 11, "时间轴合计 %.0f 分钟，课时 %.0f 分钟，偏差太大"
                      % (total, dur))

    # ---------------- 4 认知层级 16
    lv = [vlevel(plain(o if isinstance(o, str) else o.get("text") or "")) for o in objs]
    top_lv = max(lv) if lv else 0
    if top_lv >= 4:
        sc4 = 6
    elif top_lv >= 3:
        sc4 = 4
        issues.append("认知层级", 2, "目标最高只到应用层，缺分析/设计类目标")
    else:
        sc4 = 2
        issues.append("认知层级", 4, "目标都停在记忆/理解层，学生只会背不会用")
    vague = [o for o in objs
             if any(v in plain(o if isinstance(o, str) else o.get("text") or "")
                    for v in VAGUE)]
    if not vague:
        sc4 += 3
    else:
        issues.append("认知层级", 3, "%d 条目标用了不可观测动词（了解/掌握/体会等）"
                      % len(vague))
    hi_q = 0
    for s in slides:
        q = s.get("question")
        if isinstance(q, dict) and str(q.get("level") or "") in ("分析", "评价", "创造"):
            hi_q += 1
        if s.get("layout") == "quiz" and str((s.get("quiz") or {}).get("level") or "") in \
                ("分析", "评价"):
            hi_q += 1
    if hi_q >= 2:
        sc4 += 4
    elif hi_q == 1:
        sc4 += 2
        issues.append("认知层级", 2, "只有 1 处高阶提问，追问层次偏浅")
    else:
        issues.append("认知层级", 4, "没有分析/评价层级的提问，课堂停留在复述")
    if any(k in kinds for k in ("quiz", "steps")):
        sc4 += 3
    else:
        issues.append("认知层级", 3, "没有练习或操作页，学生没有动手的机会")
    s4 = min(16, sc4)

    # ---------------- 5 互动设计 12
    inter = sum(1 for s in slides
                if s.get("question") or s.get("layout") in PRACTICE_LAYOUTS)
    if inter == 0:
        s5 = 2
        issues.append("互动", 10, "全课没有提问与练习，是纯讲授")
    else:
        gap = dur / inter
        if gap <= 8:
            s5 = 12
        elif gap <= 12:
            s5 = 9
            issues.append("互动", 3, "平均每 %.0f 分钟才一次互动，建议压到 8 分钟以内" % gap)
        elif gap <= 16:
            s5 = 6
            issues.append("互动", 6, "平均每 %.0f 分钟一次互动，学生注意力接不上" % gap)
        else:
            s5 = 3
            issues.append("互动", 9, "平均每 %.0f 分钟才一次互动，实际上等于满堂讲" % gap)

    # ---------------- 6 讲稿完整 10（过渡页不需要讲稿，不计入）
    body = [s for s in slides if s.get("layout") != "section"] or slides
    with_script = sum(1 for s in body if s.get("script"))
    with_note = sum(1 for s in body if s.get("note") and not s.get("script"))
    cov = (with_script + 0.5 * with_note) / len(body)
    s6 = round(min(10, cov * 10))
    if cov < 0.6:
        issues.append("讲稿", 10 - int(s6), "只有 %.0f%% 的页有讲稿或提示，新教师拿去上不了"
                      % (cov * 100))

    # ---------------- 7 素材规范 6
    cites = [s for s in slides if s.get("source") in ("援引", "改编")]
    bad_cite = [s for s in cites if not s.get("ref")]
    if not cites:
        s7 = 6
    elif bad_cite:
        s7 = 2
        issues.append("素材规范", 4, "%d 页标了援引/改编但没写出处" % len(bad_cite))
    else:
        s7 = 6

    # ---------------- 8 差异化 4
    s8 = 0
    if meta.get("difficult_points"):
        s8 += 2
    else:
        issues.append("差异化", 2, "没写教学难点，分层与支架就没有落点")
    if "errors" in kinds:
        s8 += 2
    else:
        issues.append("差异化", 2, "没有易错辨析，学困生最需要的部分缺位")

    total_score = s1 + s2 + s3 + s4 + s5 + s6 + s7 + s8
    grade = "A" if total_score >= 85 else ("B" if total_score >= 70 else
                                           ("C" if total_score >= 55 else "D"))
    verdict = {"A": "可直接上公开课", "B": "日常课可用，公开课还要打磨",
               "C": "结构可用，内容需要补", "D": "建议重做"}[grade]

    # ---------------- 报告
    teach_m = sum(mins(s) for s in slides if s.get("layout") in TEACH_LAYOUTS)
    prac_m = sum(mins(s) for s in slides if s.get("layout") in PRACTICE_LAYOUTS)
    wrap_m = sum(mins(s) for s in slides if s.get("layout") in ("summary", "end"))
    L = ["# 课件教研自检报告", "",
         "**%s**　%s %s　%s　%d 页　%.0f 分钟" %
         (plain(meta.get("title", "")), meta.get("grade", ""), meta.get("subject", ""),
          meta.get("lesson_type", ""), len(slides), total), "",
         "| 总分 | 等级 | 结论 |", "|---|---|---|",
         "| **%d / 100** | **%s** | %s |" % (total_score, grade, verdict), ""]

    L.append("## 一、分项得分")
    L.append("")
    L.append("| 维度 | 得分 | 满分 | 主要依据 |")
    L.append("|---|---|---|---|")
    rows = [("结构完整", s1, 18, "封面/目标/章节/小结/结束/验收"),
            ("可读性", s2, 20, "要点条数、单条字数、页内总字数"),
            ("时间控制", s3, 14, "时间轴合计与课时的一致性"),
            ("认知层级", s4, 16, "目标动词层级、高阶提问、动手环节"),
            ("互动设计", s5, 12, "平均每几分钟一次互动"),
            ("讲稿完整", s6, 10, "有讲稿或提示的页占比"),
            ("素材规范", s7, 6, "引用是否标出处"),
            ("差异化", s8, 4, "难点与易错是否落位")]
    for name, v, full, why in rows:
        L.append("| %s | %d | %d | %s |" % (name, v, full, why))
    L.append("")

    L.append("## 二、课堂时间结构")
    L.append("")
    L.append("| 类型 | 分钟 | 占比 | 参考区间 |")
    L.append("|---|---|---|---|")
    for name, v, ref in (("讲（讲解/演示）", teach_m, "40%～55%"),
                         ("练（练习/操作/讨论）", prac_m, "25%～40%"),
                         ("收（小结/作业）", wrap_m, "8%～15%")):
        L.append("| %s | %.1f | %.0f%% | %s |"
                 % (name, v, v / total * 100 if total else 0, ref))
    L.append("")

    L.append("## 三、认知层级")
    L.append("")
    if objs:
        L.append("| 学习目标 | 层级 |")
        L.append("|---|---|")
        for o in objs:
            t = plain(o if isinstance(o, str) else o.get("text") or "")
            L.append("| %s | %s |" % (t, ("L%d" % vlevel(t)) if vlevel(t) else "未识别"))
        L.append("")
    L.append("- 高阶提问：%d 处；互动总数：%d 处" % (hi_q, inter))
    L.append("")

    L.append("## 四、逐页密度")
    L.append("")
    L.append("| 页 | 版式 | 标题 | 要点 | 字数 | 分钟 |")
    L.append("|---|---|---|---|---|---|")
    for i, s in enumerate(slides, 1):
        pts = s.get("points") or []
        flag = ""
        if len(pts) > 5:
            flag = " ⚠条数"
        if any(len(plain(p)) > 28 for p in pts):
            flag += " ⚠超长"
        if sum(len(plain(p)) for p in pts) > 120:
            flag += " ⚠过密"
        L.append("| %d | %s | %s | %d | %d | %.1f |%s"
                 % (i, LAYOUT_CN.get(s.get("layout"), ""), plain(s.get("title", "")),
                    len(pts), sum(len(plain(p)) for p in pts), mins(s), flag))
    L.append("")

    L.append("## 五、最该先改的三件事")
    L.append("")
    issues.sort(key=lambda x: -x[1])
    if not issues:
        L.append("没有明显问题。可以进班试上，重点看时间是否真的够。")
    else:
        for k, (dim, loss, tip) in enumerate(issues[:3], 1):
            L.append("%d. **%s（-%.1f 分）**：%s" % (k, dim, loss, tip))
        rest = issues[3:]
        if rest:
            L.append("")
            L.append("其余待改：")
            for dim, loss, tip in rest[:8]:
                L.append("- %s：%s" % (dim, tip))
    L.append("")
    L.append("---")
    L.append("")
    L.append("> 评分口径：结构 18 + 可读 20 + 时间 14 + 认知 16 + 互动 12 + 讲稿 10 "
             "+ 素材 6 + 差异化 4。A≥85，B≥70，C≥55，D<55。")
    report = "\n".join(L)

    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            f.write(report)
        print("[已生成] %s" % a.out)
    else:
        print(report)
    print("总分 %d / 100　等级 %s　（%s）" % (total_score, grade, verdict))
    print("待改 %d 项，影响最大的：%s" %
          (len(issues), issues[0][2] if issues else "无"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
