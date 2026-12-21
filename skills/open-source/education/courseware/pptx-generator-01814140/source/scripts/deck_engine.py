#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""deck_engine.py — 课件渲染引擎（零第三方依赖）

设计要点
--------
版式只负责产出 **ops**（与输出格式无关的绘制指令），引擎把同一份 ops 落到两种载体：

    ops = [("rect", {...}), ("text", {...}), ("image", {...}), ...]

    PptxWriter  →  .pptx（形状、文本框、原生表格、图片、演讲者备注）
    build_html  →  逐页 HTML（课前试放 / 打印 PDF 预览）

好处：新增一种版式只需写一次布局，pptx 与预览永远一致，不会出现「PPT 里好看、预览里错位」。

坐标单位统一为 EMU（1 英寸 = 914400 EMU），字号统一为 pt。
"""

import os
import re
import shutil
import zipfile
from datetime import datetime

EMU = 914400
FONT = "微软雅黑"
PT_PER_INCH = 72

# 16:9 与 4:3 标准画布（EMU）
RATIOS = {"16:9": (12192000, 6858000), "4:3": (9144000, 6858000)}

THEMES = {
    "edu-blue": {
        "name": "教育蓝",
        "primary": "1F4E9C", "primary_light": "E8EEF9", "primary_soft": "C9D8F0",
        "accent": "E8A33D", "accent_light": "FBF1DF",
        "text": "1A1A1A", "muted": "6B7280", "line": "C8CDD6",
        "ok": "1E7A4B", "warn": "B4551F", "white": "FFFFFF",
    },
    "academic-green": {
        "name": "学术绿",
        "primary": "1E6F5C", "primary_light": "E6F2EE", "primary_soft": "C2DED6",
        "accent": "D9822B", "accent_light": "FAEEDF",
        "text": "1A1A1A", "muted": "6B7280", "line": "C8D5D1",
        "ok": "1E6F5C", "warn": "B4551F", "white": "FFFFFF",
    },
    "warm-orange": {
        "name": "暖橙",
        "primary": "B4551F", "primary_light": "FBEEE6", "primary_soft": "EBCBB6",
        "accent": "1F4E9C", "accent_light": "E8EEF9",
        "text": "1A1A1A", "muted": "6B7280", "line": "DCCFC6",
        "ok": "1E7A4B", "warn": "9C2B2B", "white": "FFFFFF",
    },
    "ink-dark": {
        "name": "墨黑",
        "primary": "2B2B2B", "primary_light": "F1F1F1", "primary_soft": "D2D2D2",
        "accent": "C9A227", "accent_light": "F7F1DC",
        "text": "1A1A1A", "muted": "6B7280", "line": "C9C9C9",
        "ok": "1E7A4B", "warn": "9C2B2B", "white": "FFFFFF",
    },
    "paper-gray": {
        "name": "素纸灰",
        "primary": "374151", "primary_light": "F3F4F6", "primary_soft": "D6DAE0",
        "accent": "0F766E", "accent_light": "E3F1EF",
        "text": "1A1A1A", "muted": "6B7280", "line": "CBD0D6",
        "ok": "0F766E", "warn": "9C2B2B", "white": "FFFFFF",
    },
}

ALIGN_MAP = {"l": "l", "left": "l", "ctr": "ctr", "center": "ctr",
             "r": "r", "right": "r", "just": "just"}


def inch(v):
    return int(round(v * EMU))


def esc(s):
    return (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


# ---------------------------------------------------------------- ops 构造


def op_rect(x, y, w, h, fill=None, line=None, dash=False, radius=None, alpha=None):
    return ("rect", dict(x=int(x), y=int(y), w=int(w), h=int(h), fill=fill,
                         line=line, dash=dash, radius=radius, alpha=alpha))


def op_text(x, y, w, h, paras, anchor="t", align=None, wrap=True):
    """paras: [{"text","size","bold","color","bullet","space_before","line_pct","align","italic","baseline"}]

    text 内可用 `_{下标}` 与 `^{上标}` 标记，引擎会拆成多个 run，公式排版用。
    """
    return ("text", dict(x=int(x), y=int(y), w=int(w), h=int(h), paras=paras,
                         anchor=anchor, align=align, wrap=wrap))


def P(text, size=24, bold=False, color="1A1A1A", bullet=False, space_before=0,
      line_pct=110, align=None, italic=False):
    return dict(text=text, size=size, bold=bold, color=color, bullet=bullet,
                space_before=space_before, line_pct=line_pct, align=align,
                italic=italic)


def op_line(x1, y1, x2, y2, color="C8CDD6", w=12700, dash=False):
    return ("line", dict(x1=int(x1), y1=int(y1), x2=int(x2), y2=int(y2),
                         color=color, w=int(w), dash=dash))


def op_dot(cx, cy, r, fill=None, line=None):
    return ("dot", dict(cx=int(cx), cy=int(cy), r=int(r), fill=fill, line=line))


def op_image(x, y, w, h, path, mode="contain"):
    return ("image", dict(x=int(x), y=int(y), w=int(w), h=int(h),
                          path=path, mode=mode))


def op_table(x, y, w, h, rows, col_pcts=None, header=True, size=16,
             fill_head=None, fill_alt=None, align=None):
    return ("table", dict(x=int(x), y=int(y), w=int(w), h=int(h), rows=rows,
                          col_pcts=col_pcts, header=header, size=size,
                          fill_head=fill_head, fill_alt=fill_alt, align=align))


# ---------------------------------------------------------------- 行内标记


_TOKEN = re.compile(r"([_^])\{([^}]*)\}")


def split_runs(text):
    """把 `a^{2}+b^{2}=c^{2}` 拆成 [("n","a"),("sup","2"),...]。"""
    out, pos = [], 0
    for m in _TOKEN.finditer(text):
        if m.start() > pos:
            out.append(("n", text[pos:m.start()]))
        out.append(("sup" if m.group(1) == "^" else "sub", m.group(2)))
        pos = m.end()
    if pos < len(text):
        out.append(("n", text[pos:]))
    return out or [("n", text)]


def plain(text):
    """去掉上下标标记，用于字数统计与 HTML 转义后的纯文本。"""
    return _TOKEN.sub(r"\2", str(text))


# ---------------------------------------------------------------- pptx 写出

NS = ('xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
      'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" '
      'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"')

SPTREE_HEAD = ('<p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
               '<p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/>'
               '<a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>')

IMAGE_EXT = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
             ".gif": "image/gif", ".bmp": "image/bmp"}


def color_el(hexval, alpha=None):
    h = str(hexval or "000000").lstrip("#")
    if alpha is None:
        return '<a:srgbClr val="%s"/>' % h
    return '<a:srgbClr val="%s"><a:alpha val="%d"/></a:srgbClr>' % (h, int(alpha * 100000))


def run_xml(text, size, bold, color, italic=False, baseline=0, font=FONT):
    b = ' baseline="%d"' % int(baseline) if baseline else ""
    return ('<a:r><a:rPr lang="zh-CN" altLang="en-US" sz="%d" b="%d" i="%d"%s dirty="0">'
            '<a:solidFill>%s</a:solidFill><a:latin typeface="%s"/><a:ea typeface="%s"/>'
            '</a:rPr><a:t>%s</a:t></a:r>'
            % (int(size * 100), 1 if bold else 0, 1 if italic else 0, b,
               color_el(color), font, font, esc(text)))


class PptxWriter(object):
    def __init__(self, theme, w, h):
        self.th = theme
        self.W, self.H = w, h
        self.slides = []      # [(shapes_xml, images)]  images: [(path)]
        self.notes = []       # [str or None]
        self._media_map = {}  # abs_path -> media name
        self._media_seq = 0

    # ---------- 形状 ----------
    def _rect(self, sid, o):
        fill = ""
        if o.get("fill"):
            fill = "<a:solidFill>%s</a:solidFill>" % color_el(o["fill"], o.get("alpha"))
        else:
            fill = "<a:noFill/>"
        ln = ""
        if o.get("line"):
            dash = '<a:prstDash val="dash"/>' if o.get("dash") else ""
            ln = ('<a:ln w="12700">%s%s</a:ln>'
                  % ("<a:solidFill>%s</a:solidFill>" % color_el(o["line"]), dash))
        geom = "roundRect" if o.get("radius") else "rect"
        return ('<p:sp><p:nvSpPr><p:cNvPr id="%d" name="Rect%d"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>'
                '<p:spPr><a:xfrm><a:off x="%d" y="%d"/><a:ext cx="%d" cy="%d"/></a:xfrm>'
                '<a:prstGeom prst="%s"><a:avLst/></a:prstGeom>%s%s</p:spPr>'
                '<p:txBody><a:bodyPr/><a:lstStyle/><a:p/></p:txBody></p:sp>'
                % (sid, sid, o["x"], o["y"], max(1, o["w"]), max(1, o["h"]), geom, fill, ln))

    def _text(self, sid, o):
        paras = []
        for p in o["paras"]:
            algn = ALIGN_MAP.get(p.get("align") or o.get("align") or "l", "l")
            marL = inch(0.32) if p.get("bullet") else 0
            ppr = ['<a:pPr algn="%s" marL="%d" indent="%d">'
                   % (algn, marL, -marL if p.get("bullet") else 0)]
            ppr.append('<a:lnSpc><a:spcPct val="%d"/></a:lnSpc>' % int(p.get("line_pct", 110) * 1000))
            if p.get("space_before"):
                ppr.append('<a:spcBef><a:spcPts val="%d"/></a:spcBef>'
                           % int(p["space_before"] * 100))
            if p.get("bullet"):
                ppr.append('<a:buClr><a:srgbClr val="%s"/></a:buClr>' % self.th["accent"])
                ppr.append('<a:buSzPct val="88000"/><a:buFont typeface="Arial"/>'
                           '<a:buChar char="&#9642;"/>')
            else:
                ppr.append("<a:buNone/>")
            ppr.append("</a:pPr>")
            runs = []
            for kind, seg in split_runs(p["text"]):
                if kind == "sup":
                    runs.append(run_xml(seg, p["size"] * 0.68, p.get("bold"), p["color"],
                                        p.get("italic"), baseline=30000))
                elif kind == "sub":
                    runs.append(run_xml(seg, p["size"] * 0.68, p.get("bold"), p["color"],
                                        p.get("italic"), baseline=-25000))
                else:
                    runs.append(run_xml(seg, p["size"], p.get("bold"), p["color"],
                                        p.get("italic")))
            paras.append("<a:p>%s%s</a:p>" % ("".join(ppr), "".join(runs) or
                                              '<a:endParaRPr lang="zh-CN"/>'))
        return ('<p:sp><p:nvSpPr><p:cNvPr id="%d" name="Text%d"/><p:cNvSpPr txBox="1"/>'
                '<p:nvPr/></p:nvSpPr>'
                '<p:spPr><a:xfrm><a:off x="%d" y="%d"/><a:ext cx="%d" cy="%d"/></a:xfrm>'
                '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/></p:spPr>'
                '<p:txBody><a:bodyPr wrap="%s" lIns="0" tIns="0" rIns="0" bIns="0" '
                'anchor="%s"><a:normAutofit/></a:bodyPr><a:lstStyle/>%s</p:txBody></p:sp>'
                % (sid, sid, o["x"], o["y"], max(1, o["w"]), max(1, o["h"]),
                   "square" if o.get("wrap", True) else "none",
                   o.get("anchor", "t"), "".join(paras)))

    def _line(self, sid, o):
        x1, y1, x2, y2 = o["x1"], o["y1"], o["x2"], o["y2"]
        x, y = min(x1, x2), min(y1, y2)
        cx, cy = abs(x2 - x1), abs(y2 - y1)
        flip = ""
        if (x2 < x1 and y2 > y1) or (x2 > x1 and y2 < y1):
            flip = ' flipV="1"'
        dash = '<a:prstDash val="dash"/>' if o.get("dash") else ""
        return ('<p:cxnSp><p:nvCxnSpPr><p:cNvPr id="%d" name="Line%d"/><p:cNvCxnSpPr/>'
                '<p:nvPr/></p:nvCxnSpPr><p:spPr><a:xfrm%s><a:off x="%d" y="%d"/>'
                '<a:ext cx="%d" cy="%d"/></a:xfrm><a:prstGeom prst="line"><a:avLst/></a:prstGeom>'
                '<a:ln w="%d" cap="flat">%s%s</a:ln></p:spPr></p:cxnSp>'
                % (sid, sid, flip, x, y, max(1, cx), max(1, cy), o["w"],
                   "<a:solidFill>%s</a:solidFill>" % color_el(o["color"]), dash))

    def _dot(self, sid, o):
        r = o["r"]
        fill = ("<a:solidFill>%s</a:solidFill>" % color_el(o["fill"])) if o.get("fill") \
            else "<a:noFill/>"
        ln = ""
        if o.get("line"):
            ln = ('<a:ln w="12700"><a:solidFill>%s</a:solidFill></a:ln>'
                  % color_el(o["line"]))
        return ('<p:sp><p:nvSpPr><p:cNvPr id="%d" name="Dot%d"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>'
                '<p:spPr><a:xfrm><a:off x="%d" y="%d"/><a:ext cx="%d" cy="%d"/></a:xfrm>'
                '<a:prstGeom prst="ellipse"><a:avLst/></a:prstGeom>%s%s</p:spPr>'
                '<p:txBody><a:bodyPr/><a:lstStyle/><a:p/></p:txBody></p:sp>'
                % (sid, sid, o["cx"] - r, o["cy"] - r, 2 * r, 2 * r, fill, ln))

    def _table(self, sid, o):
        rows = o["rows"]
        if not rows:
            return ""
        ncol = max(len(r) for r in rows)
        pcts = o.get("col_pcts") or [1.0 / ncol] * ncol
        if len(pcts) != ncol:
            pcts = [1.0 / ncol] * ncol
        grid = "".join('<a:gridCol w="%d"/>' % max(1, int(o["w"] * p)) for p in pcts)
        head_fill = o.get("fill_head") or self.th["primary_light"]
        alt_fill = o.get("fill_alt") or self.th["white"]
        size = o.get("size", 16)
        trs = []
        nrow = len(rows)
        rh = max(inch(0.34), int(o["h"] / max(1, nrow)))
        for ri, row in enumerate(rows):
            is_head = o.get("header", True) and ri == 0
            fill = head_fill if is_head else (alt_fill if ri % 2 else self.th["white"])
            tcs = []
            for ci in range(ncol):
                val = row[ci] if ci < len(row) else ""
                txt = str(val)
                algn = "ctr" if (is_head or (o.get("align") or "") == "ctr") else "l"
                body = ""
                for k, seg in split_runs(txt):
                    if k == "n":
                        body += run_xml(seg, size, is_head, self.th["primary"] if is_head
                                        else self.th["text"])
                    else:
                        body += run_xml(seg, size * 0.68, is_head,
                                        self.th["primary"] if is_head else self.th["text"],
                                        baseline=30000 if k == "sup" else -25000)
                border = ('<a:lnL w="6350"><a:solidFill>%s</a:solidFill></a:lnL>'
                          '<a:lnR w="6350"><a:solidFill>%s</a:solidFill></a:lnR>'
                          '<a:lnT w="6350"><a:solidFill>%s</a:solidFill></a:lnT>'
                          '<a:lnB w="6350"><a:solidFill>%s</a:solidFill></a:lnB>'
                          % ((color_el(self.th["line"]),) * 4))
                tcs.append('<a:tc><a:txBody><a:bodyPr/><a:lstStyle/>'
                           '<a:p><a:pPr algn="%s"/><a:r><a:rPr lang="zh-CN" sz="%d" b="%d">'
                           '<a:solidFill>%s</a:solidFill><a:latin typeface="%s"/>'
                           '<a:ea typeface="%s"/></a:rPr><a:t>%s</a:t></a:r></a:p>'
                           '</a:txBody><a:tcPr marL="%d" marR="%d" marT="%d" marB="%d" '
                           'anchor="ctr">%s<a:solidFill>%s</a:solidFill></a:tcPr></a:tc>'
                           % (algn, int(size * 100), 1 if is_head else 0,
                              color_el(self.th["primary"] if is_head else self.th["text"]),
                              FONT, FONT, esc(plain(txt)),
                              inch(0.1), inch(0.1), inch(0.04), inch(0.04),
                              border, color_el(fill)))
            trs.append('<a:tr h="%d">%s</a:tr>' % (rh, "".join(tcs)))
        return ('<p:graphicFrame><p:nvGraphicFramePr><p:cNvPr id="%d" name="Table%d"/>'
                '<p:cNvGraphicFramePr><a:graphicFrameLocks noGrp="1"/></p:cNvGraphicFramePr>'
                '<p:nvPr/></p:nvGraphicFramePr>'
                '<p:xfrm><a:off x="%d" y="%d"/><a:ext cx="%d" cy="%d"/></p:xfrm>'
                '<a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/table">'
                '<a:tbl><a:tblPr firstRow="1" bandRow="0"/><a:tblGrid>%s</a:tblGrid>%s</a:tbl>'
                '</a:graphicData></a:graphic></p:graphicFrame>'
                % (sid, sid, o["x"], o["y"], o["w"], o["h"], grid, "".join(trs)))

    def _image(self, sid, o, rid):
        return ('<p:pic><p:nvPicPr><p:cNvPr id="%d" name="Picture%d"/>'
                '<p:cNvPicPr><a:picLocks noChangeAspect="1"/></p:cNvPicPr><p:nvPr/></p:nvPicPr>'
                '<p:blipFill><a:blip r:embed="%s"/><a:stretch><a:fillRect/></a:stretch></p:blipFill>'
                '<p:spPr><a:xfrm><a:off x="%d" y="%d"/><a:ext cx="%d" cy="%d"/></a:xfrm>'
                '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr></p:pic>'
                % (sid, sid, rid, o["x"], o["y"], max(1, o["w"]), max(1, o["h"])))

    def _media(self, path):
        ap = os.path.abspath(path)
        if ap in self._media_map:
            return self._media_map[ap]
        self._media_seq += 1
        name = "image%d%s" % (self._media_seq, os.path.splitext(ap)[1].lower() or ".png")
        self._media_map[ap] = name
        return name

    # ---------- 一页 ----------
    def add_slide(self, ops, note=None):
        shapes, images, sid = [], [], 2
        for kind, o in ops:
            if kind == "rect":
                shapes.append(self._rect(sid, o))
            elif kind == "text":
                shapes.append(self._text(sid, o))
            elif kind == "line":
                shapes.append(self._line(sid, o))
            elif kind == "dot":
                shapes.append(self._dot(sid, o))
            elif kind == "table":
                shapes.append(self._table(sid, o))
            elif kind == "image":
                rid = "rId%d" % (2 + len(images))
                shapes.append(self._image(sid, o, rid))
                images.append(o["path"])
            else:
                continue
            sid += 1
        self.slides.append(("".join(shapes), images))
        self.notes.append(note)

    # ---------- 打包 ----------
    def save(self, path, title, author="pptx-generator", subject=""):
        n = len(self.slides)
        has_notes = any(x for x in self.notes)
        # 先登记所有图片，[Content_Types].xml 才能声明 png/jpeg
        for _, imgs in self.slides:
            for p in imgs:
                self._media(os.path.abspath(p))
        exts = sorted(set(os.path.splitext(p)[1].lower() for nm in self._media_map.values()
                          for p in [nm]) - {""})
        defaults = "".join('<Default Extension="%s" ContentType="%s"/>'
                           % (e.lstrip("."), IMAGE_EXT.get(e, "image/png"))
                           for e in exts)
        overrides = "".join(
            '<Override PartName="/ppt/slides/slide%d.xml" ContentType="application/'
            'vnd.openxmlformats-officedocument.presentationml.slide+xml"/>' % i
            for i in range(1, n + 1))
        if has_notes:
            overrides += ('<Override PartName="/ppt/notesMasters/notesMaster1.xml" '
                          'ContentType="application/vnd.openxmlformats-officedocument.'
                          'presentationml.notesMaster+xml"/>')
            for i in range(1, n + 1):
                if self.notes[i - 1]:
                    overrides += ('<Override PartName="/ppt/notesSlides/notesSlide%d.xml" '
                                  'ContentType="application/vnd.openxmlformats-officedocument.'
                                  'presentationml.notesSlide+xml"/>' % i)
        core = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/'
                'metadata/core-properties" xmlns:dc="http://purl.org/dc/elements/1.1/" '
                'xmlns:dcterms="http://purl.org/dc/terms/" '
                'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">'
                "<dc:title>%s</dc:title><dc:creator>%s</dc:creator>"
                '<dcterms:created xsi:type="dcterms:W3CDTF">%s</dcterms:created>'
                "</cp:coreProperties>"
                % (esc(title), esc(author), datetime.now().strftime("%Y-%m-%dT%H:%M:%SZ")))
        app = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
               '<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/'
               'extended-properties" xmlns:vt="http://schemas.openxmlformats.org/'
               'officeDocument/2006/docPropsVTypes">'
               "<Application>pptx-generator</Application><Slides>%d</Slides>"
               "<PresentationFormat>宽屏</PresentationFormat></Properties>" % n)

        with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr("[Content_Types].xml", CONTENT_TYPES % (defaults, overrides))
            z.writestr("_rels/.rels", ROOT_RELS)
            z.writestr("docProps/core.xml", core)
            z.writestr("docProps/app.xml", app)
            z.writestr("ppt/presentation.xml", presentation_xml(n, self.W, self.H, has_notes))
            z.writestr("ppt/_rels/presentation.xml.rels",
                       presentation_rels(n, has_notes))
            z.writestr("ppt/presProps.xml", PRES_PROPS)
            z.writestr("ppt/viewProps.xml", VIEW_PROPS)
            z.writestr("ppt/tableStyles.xml", TABLE_STYLES)
            z.writestr("ppt/theme/theme1.xml", theme_xml(self.th))
            z.writestr("ppt/slideMasters/slideMaster1.xml", MASTER)
            z.writestr("ppt/slideMasters/_rels/slideMaster1.xml.rels", MASTER_RELS)
            z.writestr("ppt/slideLayouts/slideLayout1.xml", LAYOUT)
            z.writestr("ppt/slideLayouts/_rels/slideLayout1.xml.rels", LAYOUT_RELS)
            if has_notes:
                z.writestr("ppt/notesMasters/notesMaster1.xml", NOTES_MASTER)
                z.writestr("ppt/notesMasters/_rels/notesMaster1.xml.rels",
                           NOTES_MASTER_RELS)
            for i, (body, images) in enumerate(self.slides, 1):
                z.writestr("ppt/slides/slide%d.xml" % i, slide_xml(body))
                rels = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
                        '<Relationships xmlns="http://schemas.openxmlformats.org/package/'
                        '2006/relationships">',
                        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/'
                        'officeDocument/2006/relationships/slideLayout" '
                        'Target="../slideLayouts/slideLayout1.xml"/>']
                for k, p in enumerate(images):
                    nm = self._media(os.path.abspath(p))
                    rels.append('<Relationship Id="rId%d" Type="http://schemas.openxmlformats'
                                '.org/officeDocument/2006/relationships/image" '
                                'Target="../media/%s"/>' % (2 + k, nm))
                note = self.notes[i - 1]
                if note:
                    rels.append('<Relationship Id="rId%d" Type="http://schemas.openxmlformats'
                                '.org/officeDocument/2006/relationships/notesSlide" '
                                'Target="../notesSlides/notesSlide%d.xml"/>'
                                % (2 + len(images), i))
                rels.append("</Relationships>")
                z.writestr("ppt/slides/_rels/slide%d.xml.rels" % i, "".join(rels))
                if note:
                    z.writestr("ppt/notesSlides/notesSlide%d.xml" % i, notes_slide_xml(note))
                    z.writestr("ppt/notesSlides/_rels/notesSlide%d.xml.rels" % i,
                               NOTES_SLIDE_RELS % i)
            for ap, nm in self._media_map.items():
                z.write(ap, "ppt/media/" + nm)


def slide_xml(body):
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            "<p:sld %s><p:cSld><p:spTree>%s%s</p:spTree></p:cSld>"
            "<p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sld>"
            % (NS, SPTREE_HEAD, body))


def notes_slide_xml(text):
    paras = []
    for line in str(text).split("\n"):
        segs = []
        for kind, seg in split_runs(line):
            sz = 1200 if kind == "n" else 900
            base = "" if kind == "n" else (' baseline="%d"'
                                           % (30000 if kind == "sup" else -25000))
            segs.append('<a:r><a:rPr lang="zh-CN" sz="%d"%s dirty="0"/>'
                        '<a:t>%s</a:t></a:r>' % (sz, base, esc(seg)))
        paras.append('<a:p><a:pPr><a:buNone/></a:pPr>%s</a:p>'
                     % ("".join(segs) or '<a:endParaRPr lang="zh-CN"/>'))
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            '<p:notes %s><p:cSld><p:spTree>%s'
            '<p:sp><p:nvSpPr><p:cNvPr id="2" name="Slide Image Placeholder 1"/>'
            '<p:cNvSpPr><a:spLocks noGrp="1" noRot="1" noChangeAspect="1"/></p:cNvSpPr>'
            '<p:nvPr><p:ph type="sldImg"/></p:nvPr></p:nvSpPr><p:spPr/></p:sp>'
            '<p:sp><p:nvSpPr><p:cNvPr id="3" name="Notes Placeholder 2"/>'
            '<p:cNvSpPr><a:spLocks noGrp="1"/></p:cNvSpPr>'
            '<p:nvPr><p:ph type="body" idx="1"/></p:nvPr></p:nvSpPr>'
            '<p:spPr/><p:txBody><a:bodyPr/><a:lstStyle/>%s</p:txBody></p:sp>'
            '</p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:notes>'
            % (NS, SPTREE_HEAD, "".join(paras)))


# ---------------------------------------------------------------- 固定部件

CONTENT_TYPES = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
<Default Extension="xml" ContentType="application/xml"/>
%s<Override PartName="/ppt/presentation.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml"/>
<Override PartName="/ppt/slideMasters/slideMaster1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideMaster+xml"/>
<Override PartName="/ppt/slideLayouts/slideLayout1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideLayout+xml"/>
<Override PartName="/ppt/theme/theme1.xml" ContentType="application/vnd.openxmlformats-officedocument.theme+xml"/>
<Override PartName="/ppt/presProps.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.presProps+xml"/>
<Override PartName="/ppt/viewProps.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.viewProps+xml"/>
<Override PartName="/ppt/tableStyles.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.tableStyles+xml"/>
%s<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>
<Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/>
</Types>"""

ROOT_RELS = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="ppt/presentation.xml"/>
<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/>
<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/extended-properties" Target="docProps/app.xml"/>
</Relationships>"""

CLRMAP = ('bg1="lt1" tx1="dk1" bg2="lt2" tx2="dk2" accent1="accent1" accent2="accent2" '
          'accent3="accent3" accent4="accent4" accent5="accent5" accent6="accent6" '
          'hlink="hlink" folHlink="folHlink"')

MASTER = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<p:sldMaster %s><p:cSld><p:bg><p:bgPr><a:solidFill><a:srgbClr val="FFFFFF"/></a:solidFill>
<a:effectLst/></p:bgPr></p:bg><p:spTree>%s</p:spTree></p:cSld>
<p:clrMap %s/>
<p:sldLayoutIdLst><p:sldLayoutId id="2147483649" r:id="rId1"/></p:sldLayoutIdLst>
<p:txStyles><p:titleStyle><a:lvl1pPr><a:defRPr sz="3200" b="1"><a:latin typeface="%%s"/>
<a:ea typeface="%%s"/></a:defRPr></a:lvl1pPr></p:titleStyle>
<p:bodyStyle><a:lvl1pPr><a:defRPr sz="2400"><a:latin typeface="%%s"/><a:ea typeface="%%s"/>
</a:defRPr></a:lvl1pPr></p:bodyStyle>
<p:otherStyle><a:lvl1pPr><a:defRPr sz="1800"><a:latin typeface="%%s"/><a:ea typeface="%%s"/>
</a:defRPr></a:lvl1pPr></p:otherStyle></p:txStyles></p:sldMaster>""" % (
    NS, SPTREE_HEAD, CLRMAP) % (FONT, FONT, FONT, FONT, FONT, FONT)

MASTER_RELS = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout" Target="../slideLayouts/slideLayout1.xml"/>
<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/theme" Target="../theme/theme1.xml"/>
</Relationships>"""

LAYOUT = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<p:sldLayout %s type="blank" preserve="1"><p:cSld name="Blank"><p:spTree>%s</p:spTree></p:cSld>
<p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sldLayout>""" % (NS, SPTREE_HEAD)

LAYOUT_RELS = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideMaster" Target="../slideMasters/slideMaster1.xml"/>
</Relationships>"""

NOTES_MASTER = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<p:notesMaster %s><p:cSld><p:bg><p:bgPr><a:solidFill><a:srgbClr val="FFFFFF"/></a:solidFill>
<a:effectLst/></p:bgPr></p:bg><p:spTree>%s
<p:sp><p:nvSpPr><p:cNvPr id="2" name="Slide Image Placeholder"/><p:cNvSpPr>
<a:spLocks noGrp="1" noRot="1" noChangeAspect="1"/></p:cNvSpPr>
<p:nvPr><p:ph type="sldImg" idx="2"/></p:nvPr></p:nvSpPr>
<p:spPr><a:xfrm><a:off x="381000" y="685800"/><a:ext cx="6096000" cy="3429000"/></a:xfrm>
<a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/>
<a:ln w="12700"><a:solidFill><a:srgbClr val="A0A0A0"/></a:solidFill></a:ln></p:spPr></p:sp>
<p:sp><p:nvSpPr><p:cNvPr id="3" name="Notes Placeholder"/><p:cNvSpPr>
<a:spLocks noGrp="1"/></p:cNvSpPr><p:nvPr><p:ph type="body" sz="quarter" idx="3"/></p:nvPr>
</p:nvSpPr><p:spPr><a:xfrm><a:off x="685800" y="4343400"/><a:ext cx="5486400" cy="4114800"/>
</a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr>
<p:txBody><a:bodyPr vert="horz" lIns="91440" tIns="45720" rIns="91440" bIns="45720"/>
<a:lstStyle/><a:p><a:endParaRPr lang="zh-CN"/></a:p></p:txBody></p:sp>
</p:spTree></p:cSld><p:clrMap %s/>
<p:notesStyle><a:lvl1pPr marL="0" indent="0"><a:defRPr sz="1200">
<a:latin typeface="%%s"/><a:ea typeface="%%s"/></a:defRPr></a:lvl1pPr></p:notesStyle>
</p:notesMaster>""" % (NS, SPTREE_HEAD, CLRMAP) % (FONT, FONT)

NOTES_MASTER_RELS = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/theme" Target="../theme/theme1.xml"/>
</Relationships>"""

NOTES_SLIDE_RELS = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/notesMaster" Target="../notesMasters/notesMaster1.xml"/>
<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide" Target="../slides/slide%d.xml"/>
</Relationships>"""

PRES_PROPS = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<p:presentationPr %s/>""" % NS

VIEW_PROPS = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<p:viewPr %s><p:normalViewPr><p:restoredLeft sz="15620"/><p:restoredTop sz="94660"/>
</p:normalViewPr><p:gridSpacing cx="76200" cy="76200"/></p:viewPr>""" % NS

TABLE_STYLES = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<a:tblStyleLst xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" def="{5C22544A-7EE6-4342-B048-85BDC9FD1C3A}"/>"""


def theme_xml(th):
    return """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<a:theme xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" name="%(name)s">
<a:themeElements>
<a:clrScheme name="%(name)s">
<a:dk1><a:srgbClr val="000000"/></a:dk1><a:lt1><a:srgbClr val="FFFFFF"/></a:lt1>
<a:dk2><a:srgbClr val="%(text)s"/></a:dk2><a:lt2><a:srgbClr val="%(primary_light)s"/></a:lt2>
<a:accent1><a:srgbClr val="%(primary)s"/></a:accent1>
<a:accent2><a:srgbClr val="%(accent)s"/></a:accent2>
<a:accent3><a:srgbClr val="6B7280"/></a:accent3>
<a:accent4><a:srgbClr val="9CA3AF"/></a:accent4>
<a:accent5><a:srgbClr val="D1D5DB"/></a:accent5>
<a:accent6><a:srgbClr val="374151"/></a:accent6>
<a:hlink><a:srgbClr val="0563C1"/></a:hlink><a:folHlink><a:srgbClr val="954F72"/></a:folHlink>
</a:clrScheme>
<a:fontScheme name="%(name)s">
<a:majorFont><a:latin typeface="%(font)s"/><a:ea typeface="%(font)s"/><a:cs typeface=""/>
</a:majorFont>
<a:minorFont><a:latin typeface="%(font)s"/><a:ea typeface="%(font)s"/><a:cs typeface=""/>
</a:minorFont>
</a:fontScheme>
<a:fmtScheme name="%(name)s">
<a:fillStyleLst><a:solidFill><a:schemeClr val="phClr"/></a:solidFill>
<a:solidFill><a:schemeClr val="phClr"/></a:solidFill>
<a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:fillStyleLst>
<a:lnStyleLst><a:ln w="6350"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln>
<a:ln w="12700"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln>
<a:ln w="19050"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln></a:lnStyleLst>
<a:effectStyleLst><a:effectStyle><a:effectLst/></a:effectStyle>
<a:effectStyle><a:effectLst/></a:effectStyle>
<a:effectStyle><a:effectLst/></a:effectStyle></a:effectStyleLst>
<a:bgFillStyleLst><a:solidFill><a:schemeClr val="phClr"/></a:solidFill>
<a:solidFill><a:schemeClr val="phClr"/></a:solidFill>
<a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:bgFillStyleLst>
</a:fmtScheme></a:themeElements></a:theme>""" % dict(th, font=FONT)


def presentation_xml(n, W, H, has_notes):
    ids = "".join('<p:sldId id="%d" r:id="rId%d"/>' % (255 + i, i + 1)
                  for i in range(1, n + 1))
    notes = ('<p:notesMasterIdLst><p:notesMasterId r:id="rId%d"/></p:notesMasterIdLst>'
             % (n + 2)) if has_notes else ""
    return """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<p:presentation %s saveSubsetFonts="1">
<p:sldMasterIdLst><p:sldMasterId id="2147483648" r:id="rId%d"/></p:sldMasterIdLst>
%s<p:sldIdLst>%s</p:sldIdLst>
<p:sldSz cx="%d" cy="%d"/><p:notesSz cx="6858000" cy="9144000"/>
<p:defaultTextStyle><a:defPPr><a:defRPr lang="zh-CN"/></a:defPPr></p:defaultTextStyle>
</p:presentation>""" % (NS, n + 1, notes, ids, W, H)


def presentation_rels(n, has_notes):
    L = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
         '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">']
    for i in range(1, n + 1):
        L.append('<Relationship Id="rId%d" Type="http://schemas.openxmlformats.org/'
                 'officeDocument/2006/relationships/slide" Target="slides/slide%d.xml"/>'
                 % (i, i))
    r = n + 1
    L.append('<Relationship Id="rId%d" Type="http://schemas.openxmlformats.org/'
             'officeDocument/2006/relationships/slideMaster" '
             'Target="slideMasters/slideMaster1.xml"/>' % r)
    if has_notes:
        L.append('<Relationship Id="rId%d" Type="http://schemas.openxmlformats.org/'
                 'officeDocument/2006/relationships/notesMaster" '
                 'Target="notesMasters/notesMaster1.xml"/>' % (r + 1))
    L.append('<Relationship Id="rId%d" Type="http://schemas.openxmlformats.org/'
             'officeDocument/2006/relationships/presProps" Target="presProps.xml"/>' % (r + 2))
    L.append('<Relationship Id="rId%d" Type="http://schemas.openxmlformats.org/'
             'officeDocument/2006/relationships/viewProps" Target="viewProps.xml"/>' % (r + 3))
    L.append('<Relationship Id="rId%d" Type="http://schemas.openxmlformats.org/'
             'officeDocument/2006/relationships/theme" Target="theme/theme1.xml"/>' % (r + 4))
    L.append('<Relationship Id="rId%d" Type="http://schemas.openxmlformats.org/'
             'officeDocument/2006/relationships/tableStyles" Target="tableStyles.xml"/>'
             % (r + 5))
    L.append("</Relationships>")
    return "".join(L)


# ---------------------------------------------------------------- HTML 预览


def build_html(deck_meta, ops_slides, theme):
    ratio = deck_meta.get("ratio", "16:9")
    W, H = RATIOS[ratio]
    sw = 1280
    sh = 720 if ratio == "16:9" else 960
    k = sw / float(W)             # EMU → px
    pt2px = sw / (W / float(12700))   # pt → px（W/12700 = 画布 pt 宽）

    def X(v):
        return "%.2fpx" % (v * k)

    def F(v):
        return "%.2fpx" % (v * pt2px)

    def color(c, alpha=None):
        if not c:
            return "transparent"
        if alpha is None:
            return "#" + str(c).lstrip("#")
        return "rgba(%d,%d,%d,%.3f)" % (int(c[0:2], 16), int(c[2:4], 16),
                                        int(c[4:6], 16), alpha)

    def inner(text):
        out = []
        for kind, seg in split_runs(text):
            if kind == "sup":
                out.append("<sup>%s</sup>" % esc(seg))
            elif kind == "sub":
                out.append("<sub>%s</sub>" % esc(seg))
            else:
                out.append(esc(seg))
        return "".join(out)

    css = """
*{box-sizing:border-box;margin:0;padding:0}
body{background:#e9edf2;font-family:"微软雅黑","Microsoft YaHei",sans-serif;
     -webkit-print-color-adjust:exact;print-color-adjust:exact}
.deck{width:%(sw)dpx;margin:0 auto}
.slide{position:relative;width:%(sw)dpx;height:%(sh)dpx;background:#fff;overflow:hidden;
       margin:14px auto;box-shadow:0 2px 12px rgba(0,0,0,.14);page-break-after:always}
.slide:last-child{page-break-after:auto}
.p{position:absolute;white-space:pre-wrap;word-break:break-word}
@page{size:%(sw)dpx %(sh)dpx;margin:0}
@media print{body{background:#fff}.slide{margin:0;box-shadow:none}}
""" % dict(sw=sw, sh=sh)
    out = ['<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">',
           "<title>%s 课件预览</title><style>%s</style></head><body><div class=\"deck\">"
           % (esc(deck_meta.get("title", "课件")), css)]

    for ops in ops_slides:
        out.append('<div class="slide">')
        for kind, o in ops:
            if kind == "rect":
                st = ["left:%s" % X(o["x"]), "top:%s" % X(o["y"]),
                      "width:%s" % X(o["w"]), "height:%s" % X(o["h"])]
                if o.get("fill"):
                    st.append("background:%s" % color(o["fill"], o.get("alpha")))
                if o.get("line"):
                    st.append("border:2px %s %s" % ("dashed" if o.get("dash") else "solid",
                                                    color(o["line"])))
                if o.get("radius"):
                    st.append("border-radius:%s" % X(inch(0.14)))
                out.append('<div style="position:absolute;%s"></div>' % ";".join(st))
            elif kind == "text":
                anchor_map = {"t": "flex-start", "ctr": "center", "b": "flex-end"}
                st = ["left:%s" % X(o["x"]), "top:%s" % X(o["y"]),
                      "width:%s" % X(o["w"]), "height:%s" % X(o["h"]),
                      "display:flex", "flex-direction:column",
                      "justify-content:%s" % anchor_map.get(o.get("anchor", "t"), "flex-start")]
                ps = []
                for p in o["paras"]:
                    pst = ["font-size:%s" % F(p.get("size", 24)),
                           "color:%s" % color(p.get("color", "1A1A1A")),
                           "line-height:%.2f" % (p.get("line_pct", 110) / 100.0),
                           "font-weight:%d" % (700 if p.get("bold") else 400)]
                    if p.get("italic"):
                        pst.append("font-style:italic")
                    if p.get("bullet"):
                        pst.append("padding-left:0.32in")
                        pst.append("text-indent:-0.32in")
                    if p.get("space_before"):
                        pst.append("margin-top:%s" % F(p["space_before"]))
                    al = ALIGN_MAP.get(p.get("align") or o.get("align") or "l", "l")
                    pst.append("text-align:%s" % {"l": "left", "ctr": "center",
                                                  "r": "right", "just": "justify"}[al])
                    bullet = ('<span style="color:%s">&#9642; </span>'
                              % color(theme["accent"])) if p.get("bullet") else ""
                    ps.append('<p style="%s">%s%s</p>' % (";".join(pst), bullet,
                                                          inner(p["text"])))
                out.append('<div class="p" style="%s">%s</div>'
                           % (";".join(st), "".join(ps)))
            elif kind == "line":
                x1, y1, x2, y2 = o["x1"], o["y1"], o["x2"], o["y2"]
                dx, dy = (x2 - x1) * k, (y2 - y1) * k
                length = (dx * dx + dy * dy) ** 0.5
                import math
                ang = math.degrees(math.atan2(dy, dx))
                out.append('<div style="position:absolute;left:%s;top:%s;width:%.2fpx;'
                           'height:%.2fpx;background:%s;transform:rotate(%.3fdeg);'
                           'transform-origin:0 0;%s"></div>'
                           % (X(x1), X(y1), length, o["w"] * k, color(o["color"]), ang,
                              "background:repeating-linear-gradient(90deg,%s 0 6px,"
                              "transparent 6px 11px)" % color(o["color"])
                              if o.get("dash") else ""))
            elif kind == "dot":
                r = o["r"] * k
                st = ["left:%.2fpx" % ((o["cx"] - o["r"]) * k),
                      "top:%.2fpx" % ((o["cy"] - o["r"]) * k),
                      "width:%.2fpx" % (2 * r), "height:%.2fpx" % (2 * r),
                      "border-radius:50%"]
                st.append("background:%s" % (color(o["fill"]) if o.get("fill") else "transparent"))
                if o.get("line"):
                    st.append("border:2px solid %s" % color(o["line"]))
                out.append('<div style="position:absolute;%s"></div>' % ";".join(st))
            elif kind == "image":
                src = "file:///" + os.path.abspath(o["path"]).replace("\\", "/")
                fit = "contain" if o.get("mode", "contain") == "contain" else "cover"
                out.append('<img src="%s" style="position:absolute;left:%s;top:%s;'
                           'width:%s;height:%s;object-fit:%s">'
                           % (esc(src), X(o["x"]), X(o["y"]), X(o["w"]), X(o["h"]), fit))
            elif kind == "table":
                rows = o["rows"]
                ncol = max(len(r) for r in rows)
                pcts = o.get("col_pcts") or [1.0 / ncol] * ncol
                if len(pcts) != ncol:
                    pcts = [1.0 / ncol] * ncol
                st = ["position:absolute", "left:%s" % X(o["x"]), "top:%s" % X(o["y"]),
                      "width:%s" % X(o["w"]), "border-collapse:collapse",
                      "table-layout:fixed", "font-size:%s" % F(o.get("size", 16))]
                if o.get("h"):
                    st.append("height:%s" % X(o["h"]))
                cg = "".join('<col style="width:%.2f%%">' % (p * 100) for p in pcts)
                body = []
                for ri, row in enumerate(rows):
                    is_head = o.get("header", True) and ri == 0
                    bg = (o.get("fill_head") or theme["primary_light"]) if is_head else \
                        (theme["white"] if ri % 2 else (o.get("fill_alt") or theme["white"]))
                    tds = []
                    for ci in range(ncol):
                        v = row[ci] if ci < len(row) else ""
                        al = "center" if (is_head or (o.get("align") or "") == "ctr") else "left"
                        tds.append('<td style="padding:%s %s;text-align:%s;vertical-align:middle;'
                                   'border:1px solid %s;background:%s;color:%s;'
                                   'font-weight:%d">%s</td>'
                                   % (F(3), F(6), al, color(theme["line"]), color(bg),
                                      color(theme["primary"] if is_head else theme["text"]),
                                      700 if is_head else 400, inner(str(v))))
                    body.append("<tr>%s</tr>" % "".join(tds))
                out.append('<table style="%s"><colgroup>%s</colgroup>%s</table>'
                           % (";".join(st), cg, "".join(body)))
        out.append("</div>")
    out.append("</div></body></html>")
    return "".join(out)


# ---------------------------------------------------------------- 讲义（A4）


def build_handout_html(deck_meta, pages, theme):
    """pages: [{"title","points","note","quiz","rows","no","layout"}]

    学生讲义：A4 竖版，要点在左、右侧留白供学生记笔记；quiz 页不含答案。
    """
    css = """
*{box-sizing:border-box;margin:0;padding:0}
body{font-family:"微软雅黑","Microsoft YaHei",sans-serif;color:#1a1a1a;background:#fff;
     font-size:10.5pt;line-height:1.6}
.page{width:210mm;min-height:297mm;padding:16mm 15mm 14mm;margin:0 auto;position:relative;
      page-break-after:always}
.page:last-child{page-break-after:auto}
.hd{border-bottom:2px solid #%(pri)s;padding-bottom:3mm;margin-bottom:6mm}
.hd h1{font-size:17pt;color:#%(pri)s;letter-spacing:.5pt}
.hd .sub{font-size:9pt;color:#6B7280;margin-top:1.5mm}
.meta{display:flex;gap:8mm;font-size:9pt;color:#374151;margin:4mm 0 6mm;
      border:1px solid #D6DAE0;padding:3mm 4mm;background:#F7F8FA}
.meta span{flex:1}
.row{display:flex;gap:6mm;margin-bottom:5mm;break-inside:avoid}
.num{width:9mm;flex:0 0 9mm;font-weight:700;color:#%(acc)s;font-size:12pt}
.main{flex:1;min-width:0}
.main h3{font-size:11.5pt;color:#%(pri)s;margin-bottom:2mm;padding-left:2mm;
         border-left:3px solid #%(acc)s}
.main ul{list-style:none;margin:0}
.main li{position:relative;padding-left:5mm;margin:1.2mm 0;font-size:10.5pt}
.main li:before{content:"\\25AA";position:absolute;left:0;color:#%(acc)s}
.ln{font-size:10pt;color:#374151;margin:1mm 0;line-height:1.55}
.body{display:flex;gap:6mm}
.flow{flex:1;min-width:0}
.side{width:34mm;flex:0 0 34mm;border-left:1px dashed #B9BFC8;padding-left:3mm;
      display:flex;flex-direction:column;break-inside:avoid}
.side .t{font-size:8pt;color:#9AA0A6;margin-bottom:2mm}
.side .ruled{flex:1;min-height:185mm;
      background:repeating-linear-gradient(to bottom,
        transparent 0,transparent 8mm,#E5E7EB 8mm,#E5E7EB 8.25mm)}
.quiz{border:1px solid #D6DAE0;padding:3mm 4mm;margin:3mm 0;break-inside:avoid}
.quiz .q{font-size:10.5pt;margin-bottom:2mm}
.quiz .opt{margin-left:4mm;color:#374151}
.quiz .ans{font-size:9pt;color:#9AA0A6;margin-top:2mm;display:none}
.tbl{width:100%%;border-collapse:collapse;font-size:9.5pt;margin:2mm 0}
.tbl th,.tbl td{border:1px solid #C8CDD6;padding:1.5mm 2mm;text-align:left}
.tbl th{background:#EEF1F5;color:#%(pri)s}
.ft{position:absolute;bottom:8mm;left:15mm;right:15mm;font-size:8pt;color:#9AA0A6;
    border-top:1px solid #E5E7EB;padding-top:2mm;display:flex;justify-content:space-between}
@page{size:A4;margin:0}
@media print{body{background:#fff}}
""" % dict(pri=theme["primary"], acc=theme["accent"])

    def inner(text):
        out = []
        for kind, seg in split_runs(text):
            if kind == "sup":
                out.append("<sup>%s</sup>" % esc(seg))
            elif kind == "sub":
                out.append("<sub>%s</sub>" % esc(seg))
            else:
                out.append(esc(seg))
        return "".join(out)

    meta = deck_meta
    out = ['<!DOCTYPE html><html lang="zh-CN"><head><meta charset="utf-8">',
           "<title>%s 学生讲义</title><style>%s</style></head><body>"
           % (esc(meta.get("title", "")), css)]

    # 分页：按毫米估算体量。A4 可用高度 ≈ 297-16-14-页眉22-页脚14 ≈ 231mm
    def weight(p):
        h = 10.0                                       # 标题 + 段间距
        h += 5.6 * len(p.get("points") or [])
        h += 4.6 * len(p.get("rows") or [])
        h += 4.2 * len(p.get("lines") or [])
        if p.get("quiz"):
            h += 18.0 + 4.4 * len((p["quiz"] or {}).get("options") or [])
        return h

    CAP = 226.0                                        # 单页容量，留 5mm 余量
    chunk, chunks, acc = [], [], 0.0
    for p in pages:
        w = weight(p)
        if chunk and (acc + w > CAP or len(chunk) >= 7):
            chunks.append(chunk)
            chunk, acc = [], 0.0
        chunk.append(p)
        acc += w
    if chunk:
        chunks.append(chunk)
    total = len(chunks)
    for pi, ch in enumerate(chunks, 1):
        out.append('<div class="page">')
        out.append('<div class="hd"><h1>%s</h1><div class="sub">%s　%s　%s</div></div>'
                   % (esc(meta.get("title", "")),
                      esc(meta.get("subject", "")), esc(meta.get("grade", "")),
                      esc(meta.get("lesson_type", ""))))
        if pi == 1:
            out.append('<div class="meta"><span><b>姓名</b>　＿＿＿＿＿＿</span>'
                       '<span><b>班级</b>　＿＿＿＿＿＿</span>'
                       '<span><b>日期</b>　＿＿＿＿＿＿</span></div>')
        out.append('<div class="body"><div class="flow">')
        for p in ch:
            out.append('<div class="row">')
            out.append('<div class="num">%s</div>' % esc(p.get("no") or ""))
            out.append('<div class="main">')
            out.append("<h3>%s</h3>" % esc(p.get("title", "")))
            if p.get("rows"):
                body = "".join("<tr>%s</tr>" % "".join("<td>%s</td>" % inner(str(c))
                                                       for c in r) for r in p["rows"])
                out.append('<table class="tbl">%s</table>' % body)
            if p.get("points"):
                out.append("<ul>%s</ul>"
                           % "".join("<li>%s</li>" % inner(x) for x in p["points"]))
            if p.get("lines"):
                out.append("".join('<div class="ln">%s</div>' % inner(x)
                                   for x in p["lines"]))
            if p.get("quiz"):
                q = p["quiz"]
                opts = "".join('<div class="opt">%s</div>' % inner(str(o))
                               for o in (q.get("options") or []))
                out.append('<div class="quiz"><div class="q">%s</div>%s'
                           '<div class="ans">答案：%s</div></div>'
                           % (inner(str(q.get("stem", ""))), opts,
                              inner(str(q.get("answer", "")))))
            out.append("</div></div>")
        out.append('</div><div class="side"><div class="t">我的笔记</div>'
                   '<div class="ruled"></div></div></div>')
        out.append('<div class="ft"><span>%s　学生讲义</span><span>第 %d / %d 页</span></div>'
                   % (esc(meta.get("title", "")), pi, total))
        out.append("</div>")
    out.append("</body></html>")
    return "".join(out)
