#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""导出试卷、参考答案与评分标准、双向细目表。导出前先跑 paper_check，有 ERROR 拒绝导出。

用法
    python export_paper.py <paper.json> --blueprint <blueprint.json> --out <目录>
                           [--format auto|office|text] [--force]

格式
    office  试卷/答案 .docx（需 python-docx），细目表 .xlsx（需 openpyxl）
    text    .md + .csv（零依赖）
    auto    默认；有库出 office 格式，缺库的产物降级为 text 并提示

退出码
    0  成功
    1  核对有 ERROR，未导出（加 --force 可强制导出）
    2  输入文件不存在或 JSON 无法解析
    3  office 模式缺依赖
"""
import argparse
import csv
import importlib
import sys
from collections import defaultdict
from pathlib import Path

from paper_check import check_paper, iter_questions
from zujuan_common import (
    DIFFICULTY_ORDER,
    InputError,
    as_number,
    is_choice,
    is_subjective,
    load_json,
    normalize_difficulty,
)

PIP_NAME = {"docx": "python-docx", "openpyxl": "openpyxl"}
PAPER_NAME = "试卷"
ANSWER_NAME = "参考答案与评分标准"
TABLE_NAME = "双向细目表"
TABLE_HEADER = ["题号", "大题", "题型", "知识点", "难度", "分值"]


def _has_module(name: str) -> bool:
    try:
        importlib.import_module(name)
        return True
    except ImportError:
        return False


def _fmt(score) -> str:
    return f"{as_number(score):g}"


# ---------------------------------------------------------------- 内容块
def paper_blocks(paper: dict) -> list:
    """试卷内容块：[(kind, text)]，kind ∈ h1 / h2 / p。不含任何答案。"""
    blocks = [("h1", paper.get("title", "试卷"))]
    meta = []
    if paper.get("subject"):
        meta.append(f"学科：{paper['subject']}")
    if paper.get("duration_min"):
        meta.append(f"考试时间：{_fmt(paper['duration_min'])} 分钟")
    meta.append(f"满分：{_fmt(paper.get('total_score', 0))} 分")
    blocks.append(("p", "　　".join(meta)))
    blocks.append(("p", "姓名：__________　　班级：__________　　得分：__________"))
    for sec in paper["sections"]:
        qs = sec["questions"]
        sec_score = sum(as_number(q["score"]) for q in qs)
        blocks.append(("h2", f"{sec.get('name', '')}（共 {len(qs)} 题，共 {sec_score:g} 分）"))
        if sec.get("instructions"):
            blocks.append(("p", sec["instructions"]))
        for q in qs:
            blocks.append(("p", f"{q['no']}. {q['stem']}（{_fmt(q['score'])} 分）"))
            options = q.get("options")
            if isinstance(options, dict):
                for k, v in options.items():
                    blocks.append(("p", f"　　{k}. {v}"))
            if is_subjective(q.get("type") or sec.get("type", "")):
                blocks.append(("p", "\n\n\n"))
    return blocks


def answer_blocks(paper: dict) -> list:
    blocks = [("h1", f"{paper.get('title', '试卷')}　{ANSWER_NAME}")]
    for sec in paper["sections"]:
        blocks.append(("h2", sec.get("name", "")))
        for q in sec["questions"]:
            ans = str(q.get("answer", "")).strip()
            head = f"{q['no']}. 答案：{ans}" if ans else f"{q['no']}."
            blocks.append(("p", f"{head}（{_fmt(q['score'])} 分）"))
            for r in q.get("rubric") or []:
                blocks.append(("p", f"　　· {r['point']}（{_fmt(r['score'])} 分）"))
            if q.get("analysis"):
                blocks.append(("p", f"　　解析：{q['analysis']}"))
    return blocks


def blueprint_rows(paper: dict) -> list:
    rows = []
    for q in sorted(iter_questions(paper), key=lambda x: x["no"]):
        rows.append([q["no"], q["_section"], q["_type"], q["kp"],
                     normalize_difficulty(q["difficulty"]), as_number(q["score"])])
    return rows


def summary_rows(rows: list) -> list:
    total = sum(r[5] for r in rows) or 1
    diff = defaultdict(float)
    kp = defaultdict(float)
    for r in rows:
        diff[r[4]] += r[5]
        kp[r[3]] += r[5]
    out = [["难度", "分值", "占比"]]
    for d in DIFFICULTY_ORDER:
        out.append([d, diff.get(d, 0), f"{diff.get(d, 0) / total:.0%}"])
    out.append([])
    out.append(["知识点", "分值", "占比"])
    for name, s in kp.items():
        out.append([name, s, f"{s / total:.0%}"])
    return out


# ---------------------------------------------------------------- 写文件
def write_md(blocks: list, path: Path) -> None:
    lines = []
    for kind, text in blocks:
        if kind == "h1":
            lines.append(f"# {text}\n")
        elif kind == "h2":
            lines.append(f"\n## {text}\n")
        else:
            lines.append(f"{text}\n")
    path.write_text("\n".join(lines), encoding="utf-8")


def write_docx(blocks: list, path: Path) -> None:
    docx = importlib.import_module("docx")
    doc = docx.Document()
    for kind, text in blocks:
        if kind == "h1":
            doc.add_heading(text, level=0)
        elif kind == "h2":
            doc.add_heading(text, level=1)
        else:
            doc.add_paragraph(text)
    doc.save(str(path))


def write_csv(rows: list, summary: list, path: Path) -> None:
    with path.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(TABLE_HEADER)
        w.writerows([[r[0], r[1], r[2], r[3], r[4], f"{r[5]:g}"] for r in rows])
        f.write("\n")
        w.writerows(summary)


def write_xlsx(rows: list, summary: list, path: Path) -> None:
    openpyxl = importlib.import_module("openpyxl")
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "逐题登记"
    ws.append(TABLE_HEADER)
    for r in rows:
        ws.append(r)
    ws2 = wb.create_sheet("汇总")
    for r in summary:
        ws2.append(r)
    wb.save(str(path))


# ---------------------------------------------------------------- 主流程
def export(paper: dict, out_dir: Path, fmt: str) -> tuple:
    """返回 (生成的文件列表, 降级提示列表)。"""
    out_dir.mkdir(parents=True, exist_ok=True)
    use_docx = fmt == "office" or (fmt == "auto" and _has_module("docx"))
    use_xlsx = fmt == "office" or (fmt == "auto" and _has_module("openpyxl"))
    notes = []
    if fmt == "auto" and not use_docx:
        notes.append(f"{PAPER_NAME}、{ANSWER_NAME} 已降级为 .md（未安装 python-docx；pip install python-docx 后可得 .docx）")
    if fmt == "auto" and not use_xlsx:
        notes.append(f"{TABLE_NAME} 已降级为 .csv（未安装 openpyxl；pip install openpyxl 后可得 .xlsx）")

    files = []
    for name, blocks in ((PAPER_NAME, paper_blocks(paper)), (ANSWER_NAME, answer_blocks(paper))):
        if use_docx:
            p = out_dir / f"{name}.docx"
            write_docx(blocks, p)
        else:
            p = out_dir / f"{name}.md"
            write_md(blocks, p)
        files.append(p)

    rows = blueprint_rows(paper)
    summary = summary_rows(rows)
    if use_xlsx:
        p = out_dir / f"{TABLE_NAME}.xlsx"
        write_xlsx(rows, summary, p)
    else:
        p = out_dir / f"{TABLE_NAME}.csv"
        write_csv(rows, summary, p)
    files.append(p)
    return files, notes


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="导出试卷 / 参考答案与评分标准 / 双向细目表")
    ap.add_argument("paper", help="试卷 JSON（paper.json）")
    ap.add_argument("--blueprint", required=True, help="细目表 JSON")
    ap.add_argument("--out", required=True, help="输出目录")
    ap.add_argument("--format", choices=["auto", "office", "text"], default="auto")
    ap.add_argument("--force", action="store_true", help="核对有 ERROR 时仍强制导出")
    args = ap.parse_args(argv)

    try:
        paper = load_json(args.paper)
        bp = load_json(args.blueprint)
    except InputError as e:
        print(f"error: {e}", file=sys.stderr)
        return 2

    issues, _ = check_paper(paper, bp)
    if issues["ERROR"]:
        if not args.force:
            print("核对未通过，已停止导出。请先修复以下 ERROR（或加 --force 强制导出）：", file=sys.stderr)
            for e in issues["ERROR"]:
                print(f"  - {e}", file=sys.stderr)
            return 1
        print(f"警告：核对有 {len(issues['ERROR'])} 个 ERROR，因 --force 仍继续导出", file=sys.stderr)
        if any(e.startswith("[E8]") for e in issues["ERROR"]):
            print("error: 存在字段缺失（E8），无法生成文件", file=sys.stderr)
            return 1

    if args.format == "office":
        missing = [m for m in ("docx", "openpyxl") if not _has_module(m)]
        if missing:
            pkgs = " ".join(PIP_NAME[m] for m in missing)
            print(f"office 模式缺少依赖：{pkgs}\n请先执行：pip install {pkgs}\n或改用 --format auto / text", file=sys.stderr)
            return 3

    files, notes = export(paper, Path(args.out), args.format)
    for n in notes:
        print(f"提示：{n}")
    if issues["WARN"]:
        print(f"提示：核对有 {len(issues['WARN'])} 条 WARN，建议用 paper_check.py 查看并确认")
    print("已生成：")
    for f in files:
        print(f"  {f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
