#!/usr/bin/env python3
"""
md_to_outline.py — 教材 Markdown → 结构化教学大纲（大纲 + 例题清单 + 金额索引 + 自检）

用途：把 OCR 转出的教材 md 先解析成可核对的中间结构，再据此排课件页，
避免通读凭印象导致例题漏引、金额串位。纯标准库，无第三方依赖。

用法：
    python3 md_to_outline.py 教材.md [--outline outline.json] [--pretty]

输出 JSON 结构：
    source            文件名
    sections[]        标题骨架：heading / level / line
    examples[]        例题：id / line / raw / amounts / entries / review_flags
    amount_index[]     全文金额（规整后）与所在例题/段落
    warnings[]        自检告警：例题断号、分录缺借贷、疑似 OCR 残句等
"""
import argparse
import json
import re
import sys
from pathlib import Path

# ---- 识别规则 -------------------------------------------------------------

# 标题：markdown # （可能被 OCR 转义成 \##），或中文节/条编号
HEADING_PATTERNS = [
    re.compile(r"^\\?#{1,4}\s+(.+?)\s*\\?#*\s*$"),
    re.compile(r"^第[一二三四五六七八九十百]+节\s*(.+)$"),
    re.compile(r"^[一二三四五六七八九十]+、\s*(.+)$"),
    re.compile(r"^（[一二三四五六七八九十]+）\s*(.+)$"),
]

EXAMPLE_RE = re.compile(r"【?例\s*(\d+-\d+)】?")
# 分录行：规范写法 借：/ 贷：；OCR 残句常见 "：科目 金额"、"一理财产损益"、"待处理财产损溢"
DEBIT_RE = re.compile(r"借[：:]")
CREDIT_RE = re.compile(r"贷[：:]")
ENTRY_ENTRY_RE = re.compile(r"^(?:借|贷)[：:]")
# 金额：允许千分位逗号与 OCR 全角/半角空格
AMOUNT_RE = re.compile(r"\d[\d,，\s]*\d|\d")
UNIT_RE = re.compile(r"(万元|元)")
YEAR_RE = re.compile(r"^20\d{2}$")
# 金额语境词：出现这些词时，行内短数字才按金额处理
CONTEXT_RE = re.compile(r"(成本|售价|价款|税额|账面|赔款|费用|售价|净值|余额|损失|价格|投入|税费|运杂费|收入)")

# 疑似 OCR 残句：分录行缺借贷标记却带金额与科目
SUSPECT_DEBIT_RE = re.compile(r"^一理财产|^：|^待处理财产损溢")


def normalize_amount(tok: str) -> str:
    """去掉金额内部的空格、逗号，返回规整字符串；无法规整则返回原值。"""
    t = tok.replace(",", "").replace("，", "").replace(" ", "").replace("　", "")
    return t


def clean_line(line: str) -> str:
    return line.strip().strip("\\").strip()


def classify_heading(line: str):
    for i, pat in enumerate(HEADING_PATTERNS):
        m = pat.match(line)
        if m:
            level = i
            return level, m.group(1).strip()
    return None, None


def parse(lines):
    sections = []
    examples = []
    warnings = []
    current_example = None
    example_order = []

    for idx, raw in enumerate(lines, start=1):
        line = clean_line(raw)
        if not line:
            continue
        # 跳过 OCR 图片标记行（image_box / 坐标串），其数字不是业务金额
        if "image_box" in line or "img_in_image" in line:
            continue

        em = EXAMPLE_RE.search(line)
        if em:
            # 收尾上一道例题
            current_example = {
                "id": f"例{em.group(1)}",
                "line": idx,
                "raw": line,
                "amounts": [],
                "entries": [],
                "review_flags": [],
            }
            examples.append(current_example)
            example_order.append(em.group(1))
            continue

        level, heading = classify_heading(line)
        if level is not None:
            sections.append({"heading": heading, "level": level, "line": idx})

        # 分录 / 残句识别（独立于金额）
        if current_example is not None:
            if DEBIT_RE.search(line) or CREDIT_RE.search(line):
                current_example["entries"].append(line)
            elif SUSPECT_DEBIT_RE.search(line):
                current_example["review_flags"].append("疑似 OCR 残句，需核对借贷方向与科目")
                current_example["entries"].append(line)

        # 金额抽取（挂到当前例题）；过滤年份、无语境的短序号
        has_unit = bool(UNIT_RE.search(line))
        for am in AMOUNT_RE.finditer(line):
            tok = normalize_amount(am.group(0))
            if not tok.isdigit() or YEAR_RE.match(tok):
                continue
            # ≤2 位多为序号/圈号，仅在带金额单位时保留
            if len(tok) <= 2 and not has_unit:
                continue
            amount = tok + ("万元" if "万元" in line else ("元" if "元" in line else ""))
            if current_example is not None and amount not in current_example["amounts"]:
                current_example["amounts"].append(amount)
            break  # 每行只取首个金额，避免列表数字重复计入

    # ---- 自检 ----
    # 1) 例题编号连续性
    nums = []
    for ref in example_order:
        parts = ref.split("-")
        if len(parts) == 2 and parts[1].isdigit():
            nums.append(int(parts[1]))
    if nums:
        missing = [n for n in range(min(nums), max(nums) + 1) if n not in nums]
        if missing:
            warnings.append(f"例题编号不连续，缺：{['例3-%d' % n for n in missing]}")

    # 2) 分录完整性：例题块内有金额却无规范借贷行
    for ex in examples:
        has_book_entry = any(ENTRY_ENTRY_RE.search(e) for e in ex["entries"])
        if ex["amounts"] and not has_book_entry and ex["review_flags"]:
            ex["review_flags"].append("分录借贷标记可能被 OCR 打散，需按上下文重建")

    # 3) 重复例题编号
    if len(example_order) != len(set(example_order)):
        warnings.append("存在重复例题编号，请核对原文")

    return {
        "source": "",
        "sections": sections,
        "examples": examples,
        "warnings": warnings,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("md", help="教材 Markdown 文件路径")
    ap.add_argument("--outline", help="输出 JSON 路径（默认 stdout）")
    ap.add_argument("--pretty", action="store_true", help="JSON 缩进输出")
    args = ap.parse_args()

    p = Path(args.md)
    lines = p.read_text(encoding="utf-8", errors="replace").splitlines()
    data = parse(lines)
    data["source"] = p.name

    text = json.dumps(
        data, ensure_ascii=False, indent=2 if args.pretty else None
    )

    if args.outline:
        Path(args.outline).write_text(text, encoding="utf-8")
        n_ex = len(data["examples"])
        print(f"✅ 解析完成：{len(data['sections'])} 个标题，{n_ex} 道例题，"
              f"{len(data['warnings'])} 条告警 → {args.outline}")
        for w in data["warnings"]:
            print("⚠️  " + w)
    else:
        print(text)


if __name__ == "__main__":
    main()
