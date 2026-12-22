# -*- coding: utf-8 -*-
"""zujuan 脚本共用：难度归一化、题型归类、JSON 读取。"""
import json
from pathlib import Path

DIFFICULTY_ORDER = ["基础", "中档", "较难"]
DIFFICULTY_ALIASES = {
    "基础": ["基础", "易", "容易", "识记", "理解", "easy", "basic"],
    "中档": ["中档", "中等", "应用", "分析", "medium", "intermediate"],
    "较难": ["较难", "难", "高", "综合", "评价", "创造", "hard", "advanced"],
}
NEGATIONS = ("不", "非", "无", "没")

SUBJECTIVE_KEYWORDS = ("简答", "论述", "解答", "计算", "案例", "证明", "作文", "分析题", "材料")
CHOICE_KEYWORDS = ("选择", "单选", "多选")


class InputError(Exception):
    """输入文件不存在或无法解析。"""


def normalize_difficulty(raw) -> str:
    """把各种难度表述归一化为 基础/中档/较难；无法识别时原样返回。"""
    r = str(raw).strip()
    for std, aliases in DIFFICULTY_ALIASES.items():
        if r in aliases:
            return std
    if any(n in r for n in NEGATIONS):
        return r
    for std, aliases in DIFFICULTY_ALIASES.items():
        if any(a in r for a in aliases):
            return std
    return r


def is_choice(type_name) -> bool:
    return any(k in str(type_name) for k in CHOICE_KEYWORDS)


def is_subjective(type_name) -> bool:
    return any(k in str(type_name) for k in SUBJECTIVE_KEYWORDS)


def load_json(path) -> dict:
    p = Path(path)
    if not p.is_file():
        raise InputError(f"文件不存在：{p}")
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        raise InputError(f"JSON 解析失败：{p}（第 {e.lineno} 行第 {e.colno} 列：{e.msg}）") from e
    except UnicodeDecodeError as e:
        raise InputError(f"文件不是 UTF-8 编码：{p}") from e
    if not isinstance(data, dict):
        raise InputError(f"根节点必须是 JSON 对象：{p}")
    return data


def as_number(value):
    """转成数值；失败返回 None（不接受布尔值）。"""
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return float(value)
    try:
        return float(str(value).strip())
    except (TypeError, ValueError):
        return None


def print_issues(title: str, issues: dict, verdict_ok: str, verdict_bad: str) -> None:
    print(f"\n=== {title} ===")
    for level in ("ERROR", "WARN", "INFO"):
        mark = {"ERROR": "x", "WARN": "!", "INFO": "-"}[level]
        for msg in issues[level]:
            print(f"  [{mark}] {level:<5} {msg}")
    n_err, n_warn = len(issues["ERROR"]), len(issues["WARN"])
    verdict = verdict_bad if n_err else verdict_ok
    print(f"  结论 -> {verdict}｜ERROR {n_err} / WARN {n_warn}")


if __name__ == "__main__":
    import argparse

    ap = argparse.ArgumentParser(description="查看难度写法会被归一化成什么（基础/中档/较难）")
    ap.add_argument("difficulty", nargs="+", help="如：容易 中等 难 不难")
    for d in ap.parse_args().difficulty:
        std = normalize_difficulty(d)
        print(f"{d} -> {std if std in DIFFICULTY_ORDER else '无法识别'}")
