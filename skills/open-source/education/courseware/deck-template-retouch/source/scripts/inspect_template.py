#!/usr/bin/env python3
"""
inspect_template.py — 解析 pptx 模板，抽取品牌资产：主色频次、字体频次、图片清单。

用于套版前先识别模板的品牌色、字体与可复用素材（校徽、背景照），避免凭印象取色。
纯标准库；输入可为 .pptx 文件或已解压的 pptx 目录。

用法：
    python3 inspect_template.py 模板.pptx [--json]
    python3 inspect_template.py 已解压目录/ [--json]
"""
import argparse
import json
import re
import sys
import zipfile
from collections import Counter
from pathlib import Path

COLOR_RE = re.compile(r'srgbClr val="([0-9A-Fa-f]{6})"')
FONT_RE = re.compile(r'typeface="([^"]+)"')
MEDIA_PREFIX = "ppt/media/"


def load_xml_texts(source: Path):
    """返回 {xml 路径: 文本}；支持 zip 或目录。"""
    texts = {}
    if source.is_file() and source.suffix.lower() == ".pptx":
        with zipfile.ZipFile(source) as z:
            for name in z.namelist():
                if name.endswith(".xml"):
                    texts[name] = z.read(name).decode("utf-8", errors="replace")
    else:
        for f in source.rglob("*.xml"):
            texts[str(f.relative_to(source))] = f.read_text(encoding="utf-8", errors="replace")
    return texts


def list_media(source: Path):
    media = []
    if source.is_file() and source.suffix.lower() == ".pptx":
        with zipfile.ZipFile(source) as z:
            for info in z.infolist():
                if info.filename.startswith(MEDIA_PREFIX):
                    media.append({"name": Path(info.filename).name, "bytes": info.file_size})
    else:
        mdir = source / "ppt" / "media"
        if mdir.exists():
            for f in sorted(mdir.iterdir()):
                if f.is_file():
                    media.append({"name": f.name, "bytes": f.stat().st_size})
    return media


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("source", help="pptx 文件或解压目录")
    ap.add_argument("--json", action="store_true", help="JSON 输出")
    args = ap.parse_args()

    src = Path(args.source)
    if not src.exists():
        sys.exit(f"路径不存在：{src}")

    texts = load_xml_texts(src)
    colors, fonts = Counter(), Counter()
    for xml in texts.values():
        colors.update(c.upper() for c in COLOR_RE.findall(xml))
        fonts.update(f for f in FONT_RE.findall(xml) if f)

    result = {
        "top_colors": [{"hex": c, "count": n} for c, n in colors.most_common(12)],
        "fonts": [{"name": f, "count": n} for f, n in fonts.most_common(12)],
        "media": list_media(src),
    }

    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print("主色（频次降序）：")
        for c in result["top_colors"]:
            print(f"  #{c['hex']}  ×{c['count']}")
        print("\n字体（频次降序）：")
        for f in result["fonts"]:
            print(f"  {f['name']}  ×{f['count']}")
        print("\n媒体素材：")
        for m in result["media"]:
            print(f"  {m['name']}  ({m['bytes']} bytes)")
        print("\n提示：主色取频次最高且用于强调/表头/横幅的品牌色；校徽与背景照从 media 中按版式角色挑出。")


if __name__ == "__main__":
    main()
