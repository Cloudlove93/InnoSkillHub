#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""包内自检：跑通四个脚本 + 校验拦截规则。

用法：
    python scripts/selftest.py
    python scripts/selftest.py --keep      # 保留临时产物便于排查

设计原则：只用标准库，不依赖 pytest。任何一条不通过都以非 0 退出，
方便打包前 / 解压后一键确认「这个包是完整可用的」。
"""
from __future__ import print_function

import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PY = sys.executable
BUILD = os.path.join(HERE, "build_pptx.py")
BRIEF = os.path.join(HERE, "llm_brief.py")
ENRICH = os.path.join(HERE, "enrich.py")
AUDIT = os.path.join(HERE, "audit.py")
DECK = os.path.join(ROOT, "assets", "example-physics8-ohm-deck.json")
CARD = os.path.join(ROOT, "assets", "example-research-card.json")

ok = []
bad = []


def run(args, cwd=ROOT):
    p = subprocess.Popen([PY] + args, cwd=cwd, stdout=subprocess.PIPE,
                         stderr=subprocess.STDOUT)
    out = p.communicate()[0].decode("utf-8", "ignore")
    return p.returncode, out


def case(name, args, expect=0, must=None, must_not=None):
    code, out = run(args)
    why = []
    if code != expect:
        why.append("退出码 %s，期望 %s" % (code, expect))
    if must:
        for s in must:
            if s not in out:
                why.append("输出缺少「%s」" % s)
    if must_not:
        for s in must_not:
            if s in out:
                why.append("输出不该出现「%s」" % s)
    if why:
        bad.append((name, "；".join(why), out[-900:]))
    else:
        ok.append(name)
    return code, out


def load_deck():
    with open(DECK, "rb") as f:
        return json.loads(f.read().decode("utf-8"))


def dump(deck, path):
    with open(path, "wb") as f:
        f.write(json.dumps(deck, ensure_ascii=False, indent=1).encode("utf-8"))


def mutate(fn, name, tmp):
    d = load_deck()
    fn(d)
    p = os.path.join(tmp, name)
    dump(d, p)
    return p


def find_slide(deck, layout):
    for s in deck["slides"]:
        if s.get("layout") == layout:
            return s
    return None


def main():
    keep = "--keep" in sys.argv
    tmp = tempfile.mkdtemp(prefix="pptx-selftest-")
    out = os.path.join(tmp, "out")
    print("临时目录：%s" % tmp)
    print("=" * 62)

    # ---------- 1. 正常路径 ----------
    case("正常：全格式输出", [BUILD, DECK, "--outdir", out,
                              "--format", "pptx,html,pdf,md,script,handout"],
         must=["检查：通过"])
    for fn in os.listdir(out) if os.path.isdir(out) else []:
        ext = os.path.splitext(fn)[1].lower()
        if ext in (".pptx", ".html", ".pdf", ".md"):
            ok.append("产物存在：%s" % ext)

    # ---------- 2. 变体：单格式 / 4:3 / 无讲稿 ----------
    case("变体：仅 pptx", [BUILD, DECK, "--outdir", os.path.join(tmp, "b1"),
                          "--format", "pptx"], must=["检查：通过"])
    case("变体：仅大纲 md", [BUILD, DECK, "--outdir", os.path.join(tmp, "b2"),
                            "--format", "md"], must=["检查：通过"])
    def _43(d):
        d["meta"]["ratio"] = "4:3"
    case("变体：4:3 画布", [BUILD, mutate(_43, "r43.json", tmp),
                           "--outdir", os.path.join(tmp, "b3"), "--format", "pptx"],
         must=["4:3"], must_not=["[校验失败]"])

    # ---------- 3. 失败路径 ----------
    def _time(d):
        d["meta"]["duration_minutes"] = 20
    case("拦截：时间轴偏差 >20%", [BUILD, mutate(_time, "t.json", tmp),
                              "--outdir", os.path.join(tmp, "f1")],
         expect=2, must=["时间"])

    def _layout(d):
        d["slides"][3]["layout"] = "no_such_layout"
    case("拦截：版式名不存在", [BUILD, mutate(_layout, "l.json", tmp),
                          "--outdir", os.path.join(tmp, "f2")],
         expect=2, must=["layout 必须是"])

    def _quiz(d):
        s = find_slide(d, "quiz")
        s.pop("quiz")
        s["points"] = ["缺题干"]
    case("拦截：随堂测缺题干", [BUILD, mutate(_quiz, "q.json", tmp),
                          "--outdir", os.path.join(tmp, "f3")],
         expect=2, must=["quiz"])

    def _table(d):
        s = find_slide(d, "table")
        s["rows"] = []
    case("拦截：表格无数据", [BUILD, mutate(_table, "tb.json", tmp),
                         "--outdir", os.path.join(tmp, "f4")],
         expect=2, must=["表格"])

    def _cmp(d):
        s = find_slide(d, "compare")
        s.pop("right", None)
    case("拦截：对比页缺右栏", [BUILD, mutate(_cmp, "c.json", tmp),
                          "--outdir", os.path.join(tmp, "f5")],
         expect=2, must=["对比"])

    def _fml(d):
        s = find_slide(d, "formula")
        f = s.get("formula")
        if isinstance(f, dict):
            f.pop("expr", None)
        else:
            s["formula"] = {}
    case("拦截：公式页缺表达式", [BUILD, mutate(_fml, "fm.json", tmp),
                           "--outdir", os.path.join(tmp, "f6")],
         expect=2, must=["formula"])

    def _img(d):
        s = find_slide(d, "image") or d["slides"][5]
        s["layout"] = "image"
        s["image"] = "assets/不存在.png"
    case("拦截：图片路径不存在", [BUILD, mutate(_img, "im.json", tmp),
                           "--outdir", os.path.join(tmp, "f7")],
         expect=2, must=["图片"])

    def _cite(d):
        s = d["slides"][4]
        s["source"] = "援引"
    case("拦截：援引未写出处", [BUILD, mutate(_cite, "ct.json", tmp),
                          "--outdir", os.path.join(tmp, "f8")],
         expect=2, must=["ref"])

    def _badsrc(d):
        d["slides"][4]["source"] = "网上找的"
    case("拦截：来源不是三档之一", [BUILD, mutate(_badsrc, "bs.json", tmp),
                             "--outdir", os.path.join(tmp, "f9")],
         expect=2, must=["原创"])

    def _many(d):
        s = find_slide(d, "bullets")
        s["points"] = ["第%d条测试要点"%i for i in range(1, 10)] + s.get("points", [])[:0]
    case("拦截：单页要点过多", [BUILD, mutate(_many, "mn.json", tmp),
                          "--outdir", os.path.join(tmp, "f10")],
         expect=2, must=["要点"])

    def _short(d):
        d["slides"] = d["slides"][:2]
    case("拦截：页数过少", [BUILD, mutate(_short, "sh.json", tmp),
                        "--outdir", os.path.join(tmp, "f11")],
         expect=2, must=["页"])

    # ---------- 4. 规整器 ----------
    messy = os.path.join(tmp, "messy.json")
    with open(messy, "wb") as f:
        f.write(json.dumps({
            "title": "测试课件", "grade": "八年级", "subject": "物理",
            "duration": 40,
            "slides": [
                {"type": "cover", "title": "测试课件", "subtitle": "自检用"},
                {"kind": "bullets", "title": "三个要点", "items": [
                    "第一条要点内容比较长需要被压缩到二十八字以内否则会告警",
                    "第二条", "第三条", "第四条", "第五条", "第六条"]},
                {"layout": "quiz", "title": "随堂测",
                 "quiz": {"stem": "1+1=?", "options": ["A. 1", "B. 2"],
                          "answer": "B"}},
                {"type": "end", "title": "下课"},
            ]}, ensure_ascii=False).encode("utf-8"))
    fixed = os.path.join(tmp, "fixed.json")
    case("规整：松散 JSON → deck", [ENRICH, messy, "-o", fixed],
         must=["[已生成]"])
    case("规整后可直接渲染", [BUILD, fixed, "--outdir", os.path.join(tmp, "e1"),
                        "--format", "pptx"], must=["输出："])

    # ---------- 5. 自检与提示词 ----------
    case("教研自检：出报告", [AUDIT, DECK, "-o", os.path.join(tmp, "audit.md")],
         must=["总分"])
    for task in ("outline", "research", "quiz", "handout"):
        case("提示词：%s" % task,
             [BRIEF, "--task", task, "--grade", "八年级", "--subject", "物理",
              "--topic", "欧姆定律", "--out", os.path.join(tmp, "b-%s.md" % task)],
             must=["提示词"])
    case("提示词：detail（需大纲）",
         [BRIEF, "--task", "detail", "--grade", "八年级", "--subject", "物理",
          "--topic", "欧姆定律", "--outline", json.dumps(
              {"title": "欧姆定律", "slides": [
                  {"layout": "bullets", "title": "三个基本量"}]}, ensure_ascii=False),
          "--out", os.path.join(tmp, "b-detail.md")], must=["提示词"])
    case("提示词：audit（需课件）",
         [BRIEF, "--task", "audit", "--deck", DECK,
          "--out", os.path.join(tmp, "b-audit.md")], must=["提示词"])

    # ---------- 6. 研究卡 ----------
    if os.path.exists(CARD):
        ok.append("研究卡示例存在")

    # ---------- 汇总 ----------
    print("=" * 62)
    for n, why, tail in bad:
        print("[失败] %s\n   %s" % (n, why))
        print("   ---- 输出尾部 ----")
        print("\n".join("   " + x for x in tail.strip().splitlines()[-12:]))
        print()
    total = len(ok) + len(bad)
    print("共 %d 项，%d 通过，%d 失败" % (total, len(ok), len(bad)))
    if not bad:
        print("结论：包完整可用。")
    if keep:
        print("产物保留在：%s" % tmp)
    else:
        shutil.rmtree(tmp, ignore_errors=True)
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
