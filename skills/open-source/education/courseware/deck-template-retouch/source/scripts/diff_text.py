#!/usr/bin/env python3
"""
diff_text.py — 套版改造前后两份 slides XML 逐页比对，核验文本零丢失。

剥离标签、图片与备注后，按页比较纯文本与词项集合；词项缺失/新增视为硬差异，
纯排版重排（词项集合不变）放行。

用法：
    python3 diff_text.py --before source.xml --after current.xml
退出码：0 无硬差异；1 存在缺字/多字。纯标准库。
"""
import argparse
import re
import sys
from pathlib import Path

SLIDE_RE = re.compile(r'<slide\b[^>]*id="(p\w+)".*?</slide>', re.S)
WORD_RE = re.compile(r"[一-鿿0-9A-Za-z·→%（）]+")


def strip_tags(xml: str) -> str:
    xml = re.sub(r"<img[^>]*/?>", "", xml)
    xml = re.sub(r"<note>.*?</note>", "", xml, flags=re.S)
    return re.sub(r"<[^>]+>", "", xml)


def slide_texts(xml: str):
    return {m.group(1): strip_tags(m.group(0)).strip()
            for m in SLIDE_RE.finditer(xml)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--before", required=True)
    ap.add_argument("--after", required=True)
    args = ap.parse_args()

    before = slide_texts(Path(args.before).read_text(encoding="utf-8", errors="replace"))
    after = slide_texts(Path(args.after).read_text(encoding="utf-8", errors="replace"))

    hard, rearranged = [], []
    for sid in sorted(set(before) | set(after)):
        b, a = before.get(sid, ""), after.get(sid, "")
        if b == a:
            continue
        wb, wa = set(WORD_RE.findall(b)), set(WORD_RE.findall(a))
        missing, added = sorted(wb - wa), sorted(wa - wb)
        if missing or added:
            hard.append((sid, missing, added))
        else:
            rearranged.append(sid)

    if rearranged:
        print(f"ℹ️  纯排版重排（词项零丢失）：{', '.join(rearranged)}")
    if hard:
        print(f"❌ {len(hard)} 页存在文本硬差异：")
        for sid, missing, added in hard:
            print(f"  {sid} 缺={missing} 增={added}")
        sys.exit(1)

    if not rearranged:
        print("✅ 两份 XML 逐页文本完全一致")
    else:
        print("✅ 无文本丢失/新增，仅版式调整")
    sys.exit(0)


if __name__ == "__main__":
    main()
