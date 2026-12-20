#!/usr/bin/env python3
"""
verify_deck.py — 课件成稿保真校验（例题覆盖 + 金额一致性 + 文本零丢失比对）

两个子命令：

1) coverage  回读的 slides XML 对照教材大纲，核对例题编号与关键金额是否齐全
    python3 verify_deck.py coverage --deck current.xml --outline outline.json
    # 也可直接传教材 md，脚本先调用内置解析：
    python3 verify_deck.py coverage --deck current.xml --md 教材.md

2) diff-text  改造前后两份 slides XML 逐页比对纯文本与词项集合，定位缺字/多字页
    python3 verify_deck.py diff-text --before source.xml --after current.xml

退出码：0 全部通过；1 存在缺失/差异。纯标准库。
"""
import argparse
import json
import re
import sys
from pathlib import Path

SLIDE_RE = re.compile(r'<slide\b[^>]*id="(p\w+)".*?</slide>', re.S)
EXAMPLE_RE = re.compile(r"例\s*(\d+-\d+)")
NUM_RE = re.compile(r"\d[\d,，\s]*\d|\d")


def read(p: str) -> str:
    return Path(p).read_text(encoding="utf-8", errors="replace")


def norm_num(tok: str) -> str:
    return tok.replace(",", "").replace("，", "").replace(" ", "").replace("　", "")


def strip_tags(xml: str) -> str:
    xml = re.sub(r"<img[^>]*/?>", "", xml)
    xml = re.sub(r"<note>.*?</note>", "", xml, flags=re.S)
    return re.sub(r"<[^>]+>", "", xml)


def slide_texts(xml: str):
    out = {}
    for m in SLIDE_RE.finditer(xml):
        out[m.group(1)] = strip_tags(m.group(0)).strip()
    return out


def load_outline(args):
    if args.outline:
        return json.loads(read(args.outline))
    if args.md:
        sys.path.insert(0, str(Path(__file__).parent))
        import md_to_outline
        lines = read(args.md).splitlines()
        data = md_to_outline.parse(lines)
        data["source"] = Path(args.md).name
        return data
    raise SystemExit("需要 --outline 或 --md")


def cmd_coverage(args):
    deck_xml = read(args.deck)
    outline = load_outline(args)
    # 压缩所有空白（含标签残留的换行），避免跨标签数字被切碎
    deck_text = re.sub(r"\s+", "", strip_tags(deck_xml))
    deck_nums = {norm_num(n) for n in NUM_RE.findall(deck_text)}

    problems, amount_warn = [], []
    # 例题编号覆盖（硬校验）
    for ex in outline["examples"]:
        ref = ex["id"].replace("例", "")
        if ref not in deck_text:
            problems.append(f"缺例题：{ex['id']}（行 {ex['line']}）")

    # 关键金额：候选清单 ≥3 位数字；前导 0 的图片坐标噪声剔除（提示级，不阻断）
    checked = 0
    for ex in outline["examples"]:
        for amt in ex["amounts"]:
            num = norm_num(re.sub(r"[万元]+$", "", amt))
            if len(num) >= 3 and num.isdigit() and not num.startswith("0"):
                checked += 1
                if num not in deck_nums:
                    amount_warn.append(f"{ex['id']} 候选 {amt}")

    n_slides = len(SLIDE_RE.findall(deck_xml))
    print(f"页面数：{n_slides}；例题数：{len(outline['examples'])}；金额候选：{checked}")
    if amount_warn:
        print("⚠️  金额待人工复核（可能为 OCR 误抽，也可能漏排）：")
        for w in amount_warn:
            print("  - " + w)
    if problems:
        print("❌ 例题编号未覆盖：")
        for p in problems:
            print("  - " + p)
        return 1
    print("✅ 例题编号全部覆盖；金额候选已列出供复核")
    return 0


def words(text: str):
    return set(re.findall(r"[一-鿿0-9A-Za-z·→%（）]+", text))


def cmd_diff(args):
    before = slide_texts(read(args.before))
    after = slide_texts(read(args.after))
    diffs = []
    all_ids = sorted(set(before) | set(after))
    for sid in all_ids:
        b, a = before.get(sid, ""), after.get(sid, "")
        if b == a:
            continue
        wb, wa = words(b), words(a)
        missing, added = sorted(wb - wa), sorted(wa - wb)
        diffs.append({"slide": sid, "missing": missing, "added": added})

    if not diffs:
        print("✅ 两份 XML 逐页文本完全一致，无缺字/多字")
        return 0

    print(f"⚠️  {len(diffs)} 页文本不同：")
    for d in diffs:
        flag = "纯排版重排" if not d["missing"] and not d["added"] else "需核对"
        print(f"  [{flag}] {d['slide']} 缺={d['missing']} 增={d['added']}")
    # 只有出现词项缺失/新增才算硬差异；纯重排（词项集合相同）不算丢失
    hard = [d for d in diffs if d["missing"] or d["added"]]
    return 1 if hard else 0


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)

    c1 = sub.add_parser("coverage", help="核对例题编号与金额覆盖")
    c1.add_argument("--deck", required=True, help="回读的 slides XML")
    c1.add_argument("--outline", help="md_to_outline 产出的 JSON")
    c1.add_argument("--md", help="教材 md（无 outline 时直接解析）")
    c1.set_defaults(func=cmd_coverage)

    c2 = sub.add_parser("diff-text", help="改造前后文本零丢失比对")
    c2.add_argument("--before", required=True)
    c2.add_argument("--after", required=True)
    c2.set_defaults(func=cmd_diff)

    args = ap.parse_args()
    sys.exit(args.func(args))


if __name__ == "__main__":
    main()
