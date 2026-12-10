#!/usr/bin/env python3
"""
Native Editable Academic & Award PPTX Generator (`build_pptx.py`)

Compiles a structured JSON deck specification (or single slide_spec.json) into a
16:9 widescreen (13.333 x 7.5 in) native PowerPoint presentation where all headings,
summary bands, cards, tables, and conclusions remain 100% editable.

Supported templates:
  - innovation-2col-bridge
  - innovation-arch-platform
  - showcase-3card
  - benchmark-table
  - hub-spoke-5case
"""

import argparse
import json
import sys
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml import parse_xml
from pptx.oxml.ns import nsdecls, qn
from pptx.util import Inches, Pt


FONT_CN = "Microsoft YaHei"
COLOR_RED = RGBColor(0xB9, 0x1C, 0x1C)
COLOR_NAVY = RGBColor(0x0F, 0x3A, 0x7D)
COLOR_BLUE = RGBColor(0x15, 0x65, 0xC0)
COLOR_TABLE_HEAD = RGBColor(0x44, 0x72, 0xC4)
COLOR_FRAME = RGBColor(0x5B, 0x8E, 0xC9)
COLOR_SUMMARY_BG = RGBColor(0xF3, 0xF5, 0xF8)
COLOR_CARD_BG = RGBColor(0xF8, 0xFA, 0xFC)
COLOR_CARD_BORDER = RGBColor(0xCB, 0xD5, 0xE1)
COLOR_INK = RGBColor(0x1E, 0x29, 0x3B)
COLOR_MUTED = RGBColor(0x47, 0x55, 0x69)
COLOR_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
COLOR_LIGHT_BLUE = RGBColor(0xEE, 0xF5, 0xFC)


def hex_rgb(hex_str: str) -> RGBColor:
    s = hex_str.lstrip("#")
    return RGBColor(int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))


def _apply_cjk_font(run, font_name: str = FONT_CN):
    rPr = run._r.get_or_add_rPr()
    for tag in ("a:latin", "a:ea", "a:cs"):
        el = rPr.find(qn(tag))
        if el is not None:
            rPr.remove(el)
    rPr.append(parse_xml(f'<a:latin {nsdecls("a")} typeface="Segoe UI"/>'))
    rPr.append(parse_xml(f'<a:ea {nsdecls("a")} typeface="{font_name}"/>'))
    rPr.append(parse_xml(f'<a:cs {nsdecls("a")} typeface="{font_name}"/>'))


def _strip_shadow(shape):
    shape.shadow.inherit = False
    spPr = shape._element.spPr
    for tag in ("a:effectLst", "a:effectDag"):
        el = spPr.find(qn(tag))
        if el is not None:
            spPr.remove(el)
    spPr.append(parse_xml(f"<a:effectLst {nsdecls('a')}/>"))


def set_text_runs(tf, runs: list[dict], font_size: float = 13.5, align=PP_ALIGN.LEFT):
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = align
    for item in runs:
        r = p.add_run()
        r.text = item.get("text", "")
        r.font.name = FONT_CN
        r.font.size = Pt(item.get("size", font_size))
        r.font.bold = item.get("bold", False)
        r.font.color.rgb = hex_rgb(item.get("color", "1E293B"))
        _apply_cjk_font(r, FONT_CN)


def add_box(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    fill_color: RGBColor | None = COLOR_WHITE,
    border_color: RGBColor | None = None,
    border_pt: float = 1.25,
    rounded: bool = False,
):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    sh = slide.shapes.add_shape(shape_type, Inches(left), Inches(top), Inches(width), Inches(height))
    if fill_color is None:
        sh.fill.background()
    else:
        sh.fill.solid()
        sh.fill.fore_color.rgb = fill_color
    if border_color is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = border_color
        sh.line.width = Pt(border_pt)
    if rounded and len(sh.adjustments) > 0:
        sh.adjustments[0] = 0.08
    _strip_shadow(sh)
    return sh


def add_label(
    slide,
    left: float,
    top: float,
    width: float,
    height: float,
    text: str,
    size: float = 12,
    bold: bool = False,
    color: RGBColor = COLOR_INK,
    align=PP_ALIGN.LEFT,
):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = text
    r.font.name = FONT_CN
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.color.rgb = color
    _apply_cjk_font(r, FONT_CN)
    return tb


def add_image_fit(slide, img_path: Path, left: float, top: float, width: float, height: float):
    from PIL import Image

    with Image.open(img_path) as im:
        iw, ih = im.size
    box_ratio = width / height
    img_ratio = iw / ih
    if img_ratio > box_ratio:
        draw_w = width
        draw_h = width / img_ratio
        dx = left
        dy = top + (height - draw_h) / 2
    else:
        draw_h = height
        draw_w = height * img_ratio
        dx = left + (width - draw_w) / 2
        dy = top
    slide.shapes.add_picture(str(img_path), Inches(dx), Inches(dy), width=Inches(draw_w), height=Inches(draw_h))


def add_chrome(slide, spec: dict):
    """Add unified top section bar, red accent ticks, title, and footer."""
    # Red accent bars on left & right edges
    add_box(slide, 0.0, 0.22, 0.08, 0.34, fill_color=COLOR_RED)
    add_box(slide, 13.253, 0.22, 0.08, 0.34, fill_color=COLOR_RED)

    add_label(
        slide, 0.35, 0.16, 7.5, 0.48,
        spec.get("section_title", "1. 研究内容"),
        size=24, bold=True, color=COLOR_RED,
    )
    inst = spec.get("institution", "")
    if inst:
        add_label(slide, 9.6, 0.22, 3.4, 0.38, inst, size=14, bold=True, color=COLOR_NAVY, align=PP_ALIGN.RIGHT)

    # Top divider line
    add_box(slide, 0.35, 0.72, 12.63, 0.015, fill_color=RGBColor(0x94, 0xA3, 0xB8))

    # Main slide title
    add_label(
        slide, 0.35, 0.80, 12.63, 0.48,
        spec.get("slide_title", ""),
        size=20, bold=True, color=COLOR_NAVY,
    )

    # Footer divider + motto
    add_box(slide, 0.35, 7.05, 12.63, 0.012, fill_color=RGBColor(0xCB, 0xD5, 0xE1))
    motto = spec.get("footer_motto", "")
    if motto:
        add_label(slide, 0.38, 7.10, 6.0, 0.30, motto, size=10.5, bold=False, color=COLOR_MUTED)


def add_summary_band(slide, spec: dict, top: float = 1.34, height: float = 0.76):
    runs = spec.get("summary_runs")
    if not runs:
        return
    sh = add_box(slide, 0.35, top, 12.63, height, fill_color=COLOR_SUMMARY_BG)
    sh.text_frame.margin_left = Inches(0.16)
    sh.text_frame.margin_right = Inches(0.16)
    set_text_runs(sh.text_frame, runs, font_size=13.5, align=PP_ALIGN.LEFT)


def add_conclusion_banner(slide, spec: dict, top: float = 6.22, height: float = 0.72):
    runs = spec.get("conclusion_runs")
    if not runs:
        return
    tb = slide.shapes.add_textbox(Inches(0.55), Inches(top), Inches(12.23), Inches(height))
    set_text_runs(tb.text_frame, runs, font_size=16, align=PP_ALIGN.CENTER)


def render_innovation_2col_bridge(slide, spec: dict, repo_root: Path):
    add_chrome(slide, spec)
    add_summary_band(slide, spec)

    body_top = 2.22
    body_h = 3.86

    # Left Hardware System Column
    left_spec = spec.get("left_column", {})
    add_box(slide, 0.35, body_top, 5.55, body_h, fill_color=COLOR_CARD_BG, border_color=COLOR_FRAME, border_pt=1.5)
    head_l = add_box(slide, 0.35, body_top, 5.55, 0.38, fill_color=COLOR_BLUE)
    set_text_runs(head_l.text_frame, [{"text": left_spec.get("header", "硬件系统"), "bold": True, "color": "FFFFFF"}], 13, PP_ALIGN.CENTER)

    blocks = left_spec.get("blocks", [])
    n_blk = max(len(blocks), 1)
    blk_h = (body_h - 0.56 - 0.14 * (n_blk - 1)) / n_blk
    for i, blk in enumerate(blocks):
        by = body_top + 0.46 + i * (blk_h + 0.14)
        add_box(slide, 0.50, by, 5.25, blk_h, fill_color=COLOR_WHITE, border_color=COLOR_CARD_BORDER, border_pt=1.0, rounded=True)
        add_label(slide, 0.58, by + 0.04, 5.08, 0.26, blk.get("title", ""), size=12, bold=True, color=COLOR_NAVY, align=PP_ALIGN.CENTER)
        lines = "\n".join(blk.get("lines", []))
        add_label(slide, 0.62, by + 0.30, 5.00, blk_h - 0.34, lines, size=10.5, color=COLOR_INK)

    # Center Bridge Badge
    bridge = add_box(slide, 6.08, body_top + 1.12, 1.18, 1.56, fill_color=COLOR_LIGHT_BLUE, border_color=COLOR_BLUE, border_pt=1.5, rounded=True)
    set_text_runs(
        bridge.text_frame,
        [{"text": spec.get("bridge_text", "标准交互\n虚实同步\n统一调度"), "bold": True, "color": "0F3A7D"}],
        font_size=12,
        align=PP_ALIGN.CENTER,
    )
    add_label(slide, 6.08, body_top + 0.58, 1.18, 0.40, "⇄", size=22, bold=True, color=COLOR_BLUE, align=PP_ALIGN.CENTER)
    add_label(slide, 6.08, body_top + 2.82, 1.18, 0.40, "⇄", size=22, bold=True, color=COLOR_RED, align=PP_ALIGN.CENTER)

    # Right Dual Software Systems
    for idx, key in enumerate(["right_top", "right_bottom"]):
        rspec = spec.get(key, {})
        ry = body_top + idx * (body_h / 2 + 0.08)
        rh = body_h / 2 - 0.08
        add_box(slide, 7.42, ry, 5.56, rh, fill_color=COLOR_CARD_BG, border_color=COLOR_FRAME, border_pt=1.5)
        rh_bar = add_box(slide, 7.42, ry, 5.56, 0.34, fill_color=COLOR_BLUE)
        set_text_runs(rh_bar.text_frame, [{"text": rspec.get("header", "软件系统"), "bold": True, "color": "FFFFFF"}], 12.5, PP_ALIGN.CENTER)

        flow = rspec.get("flow", [])
        cards = rspec.get("cards", [])
        # Put flow on top for right_top, bottom for right_bottom
        flow_y = ry + 0.42 if idx == 0 else ry + rh - 0.54
        cards_y = ry + 1.00 if idx == 0 else ry + 0.42

        if flow:
            fw = (5.26 - 0.14 * (len(flow) - 1)) / len(flow)
            for j, step in enumerate(flow):
                fx = 7.57 + j * (fw + 0.14)
                chip = add_box(slide, fx, flow_y, fw, 0.44, fill_color=COLOR_LIGHT_BLUE, border_color=COLOR_FRAME, border_pt=1.0, rounded=True)
                set_text_runs(chip.text_frame, [{"text": step, "bold": True, "color": "0F3A7D"}], 10.5, PP_ALIGN.CENTER)

        if cards:
            cw = (5.26 - 0.16 * (len(cards) - 1)) / len(cards)
            for j, card in enumerate(cards):
                cx = 7.57 + j * (cw + 0.16)
                add_box(slide, cx, cards_y, cw, 0.78, fill_color=COLOR_WHITE, border_color=COLOR_CARD_BORDER, border_pt=1.0, rounded=True)
                add_label(slide, cx + 0.08, cards_y + 0.06, cw - 0.16, 0.26, card.get("title", ""), size=11.5, bold=True, color=COLOR_NAVY, align=PP_ALIGN.CENTER)
                add_label(slide, cx + 0.08, cards_y + 0.34, cw - 0.16, 0.40, card.get("desc", ""), size=10, color=COLOR_MUTED, align=PP_ALIGN.CENTER)

    add_conclusion_banner(slide, spec)


def render_innovation_arch_platform(slide, spec: dict, repo_root: Path):
    add_chrome(slide, spec)
    add_summary_band(slide, spec)

    body_top = 2.38
    body_h = 3.70

    # Left panel: Architecture diagram slot
    lpanel = spec.get("left_panel", {})
    add_box(slide, 0.35, body_top, 6.15, body_h, fill_color=COLOR_WHITE, border_color=COLOR_FRAME, border_pt=1.6)
    lbadge = add_box(slide, 2.25, body_top - 0.19, 2.35, 0.38, fill_color=COLOR_WHITE, border_color=COLOR_FRAME, border_pt=1.5, rounded=True)
    set_text_runs(lbadge.text_frame, [{"text": lpanel.get("badge", "总体架构"), "bold": True, "color": "0F3A7D"}], 13, PP_ALIGN.CENTER)

    img_rel = lpanel.get("image_path", "")
    img_abs = (repo_root / img_rel) if img_rel else None
    if img_abs and img_abs.is_file():
        add_image_fit(slide, img_abs, 0.48, body_top + 0.26, 5.89, body_h - 0.36)
    else:
        layers = lpanel.get("fallback_layers", [])
        n_l = max(len(layers), 1)
        lh = (body_h - 0.46 - 0.08 * (n_l - 1)) / n_l
        palette = [COLOR_NAVY, COLOR_BLUE, RGBColor(0x0D, 0x87, 0x9E), RGBColor(0x17, 0x66, 0x3D), RGBColor(0x4A, 0x2B, 0x8A)]
        for i, text in enumerate(layers):
            ly = body_top + 0.30 + i * (lh + 0.08)
            add_box(slide, 0.52, ly, 5.80, lh, fill_color=COLOR_CARD_BG, border_color=COLOR_CARD_BORDER, border_pt=1.0, rounded=True)
            add_box(slide, 0.52, ly, 0.14, lh, fill_color=palette[i % len(palette)])
            add_label(slide, 0.74, ly + 0.06, 5.50, lh - 0.10, text, size=11, bold=True, color=COLOR_INK)

    # Right panel: Visual platform showcase
    rpanel = spec.get("right_panel", {})
    add_box(slide, 6.72, body_top, 6.26, body_h, fill_color=COLOR_CARD_BG, border_color=COLOR_FRAME, border_pt=1.6)
    rbadge = add_box(slide, 8.45, body_top - 0.19, 2.80, 0.38, fill_color=COLOR_WHITE, border_color=COLOR_FRAME, border_pt=1.5, rounded=True)
    set_text_runs(rbadge.text_frame, [{"text": rpanel.get("badge", "图形化操作平台"), "bold": True, "color": "0F3A7D"}], 13, PP_ALIGN.CENTER)

    add_label(slide, 6.90, body_top + 0.28, 5.90, 0.38, rpanel.get("platform_title", ""), size=16, bold=True, color=COLOR_NAVY, align=PP_ALIGN.CENTER)

    r_img_rel = rpanel.get("image_path", "")
    r_img_abs = (repo_root / r_img_rel) if r_img_rel else None
    if r_img_abs and r_img_abs.is_file():
        add_image_fit(slide, r_img_abs, 8.55, body_top + 0.72, 2.60, 1.35)

    for row_idx, key in enumerate(["top_nodes", "bottom_nodes"]):
        nodes = rpanel.get(key, [])
        if not nodes:
            continue
        ny = body_top + (2.14 if row_idx == 0 else 2.90)
        nw = (5.76 - 0.18 * (len(nodes) - 1)) / len(nodes)
        for j, name in enumerate(nodes):
            nx = 6.97 + j * (nw + 0.18)
            fill = COLOR_BLUE if row_idx == 0 else COLOR_WHITE
            txt_c = "FFFFFF" if row_idx == 0 else "0F3A7D"
            sh = add_box(slide, nx, ny, nw, 0.56, fill_color=fill, border_color=COLOR_FRAME, border_pt=1.2, rounded=True)
            set_text_runs(sh.text_frame, [{"text": name, "bold": True, "color": txt_c}], 12, PP_ALIGN.CENTER)

    add_conclusion_banner(slide, spec)


def render_showcase_3card(slide, spec: dict, repo_root: Path):
    add_chrome(slide, spec)
    add_summary_band(slide, spec)

    cards = spec.get("cards", [])[:3]
    n = max(len(cards), 1)
    gap = 0.22
    cw = (12.63 - gap * (n - 1)) / n
    top = 2.42
    ch = 3.62

    for i, card in enumerate(cards):
        cx = 0.35 + i * (cw + gap)
        add_box(slide, cx, top, cw, ch, fill_color=COLOR_WHITE, border_color=COLOR_FRAME, border_pt=1.6)
        badge = add_box(slide, cx + 0.45, top - 0.19, cw - 0.90, 0.38, fill_color=COLOR_WHITE, border_color=COLOR_FRAME, border_pt=1.5, rounded=True)
        set_text_runs(badge.text_frame, [{"text": card.get("badge", f"成果 {i+1}"), "bold": True, "color": "0F3A7D"}], 12.5, PP_ALIGN.CENTER)

        img_rel = card.get("image_path", "")
        img_abs = (repo_root / img_rel) if img_rel else None
        if img_abs and img_abs.is_file():
            add_image_fit(slide, img_abs, cx + 0.18, top + 0.32, cw - 0.36, 2.38)
        else:
            ph = add_box(slide, cx + 0.22, top + 0.36, cw - 0.44, 2.30, fill_color=COLOR_LIGHT_BLUE, border_color=COLOR_CARD_BORDER, border_pt=1.0, rounded=True)
            set_text_runs(ph.text_frame, [{"text": "[ 实景图 / 系统截图 / 实验图槽位 ]", "bold": True, "color": "475569"}], 11.5, PP_ALIGN.CENTER)

        add_label(slide, cx + 0.18, top + 2.82, cw - 0.36, 0.68, card.get("caption", ""), size=11.5, bold=False, color=COLOR_INK, align=PP_ALIGN.CENTER)

    add_conclusion_banner(slide, spec)


def render_benchmark_table(slide, spec: dict, repo_root: Path):
    add_chrome(slide, spec)

    columns = spec.get("columns", ["序号", "指标名称", "国外案例", "国内案例", "本项目", "先进程度"])
    rows = spec.get("rows", [])
    n_rows = len(rows) + 1
    n_cols = len(columns)

    table_shape = slide.shapes.add_table(n_rows, n_cols, Inches(0.35), Inches(1.48), Inches(12.63), Inches(5.18))
    table = table_shape.table

    # Proportional column widths for standard 6-col benchmark table
    if n_cols == 6:
        widths = [0.75, 2.05, 2.65, 2.45, 3.23, 1.50]
        for idx, w in enumerate(widths):
            table.columns[idx].width = Inches(w)

    # Header row
    for c_idx, col_name in enumerate(columns):
        cell = table.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = COLOR_TABLE_HEAD
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = str(col_name)
        r.font.name = FONT_CN
        r.font.size = Pt(14)
        r.font.bold = True
        r.font.color.rgb = COLOR_WHITE

    # Body rows
    for r_idx, row_vals in enumerate(rows, start=1):
        bg = COLOR_WHITE if r_idx % 2 == 1 else COLOR_SUMMARY_BG
        for c_idx, val in enumerate(row_vals[:n_cols]):
            cell = table.cell(r_idx, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER if c_idx in (0, 1, n_cols - 1) else PP_ALIGN.LEFT
            r = p.add_run()
            r.text = str(val)
            r.font.name = FONT_CN
            r.font.size = Pt(12.5)
            if c_idx == n_cols - 1:
                r.font.bold = True
                r.font.color.rgb = COLOR_RED
                r.font.size = Pt(14)
            elif c_idx == n_cols - 2:
                r.font.bold = True
                r.font.color.rgb = COLOR_NAVY
            else:
                r.font.color.rgb = COLOR_INK


def render_hub_spoke_5case(slide, spec: dict, repo_root: Path):
    add_chrome(slide, spec)

    cases = spec.get("cases", [])
    # Positions for 5 surrounding case cards: TL, TR, ML, BL, BR
    coords = [
        (0.35, 1.42, 5.55, 2.02),
        (7.43, 1.42, 5.55, 2.02),
        (0.35, 3.60, 4.15, 1.56),
        (0.35, 5.30, 5.55, 1.55),
        (7.43, 3.60, 5.55, 3.25),
    ]

    for idx, case in enumerate(cases[:5]):
        x, y, w, h = coords[idx]
        add_box(slide, x, y, w, h, fill_color=COLOR_CARD_BG, border_color=COLOR_FRAME, border_pt=1.4, rounded=True)
        title = f"{case.get('id', idx+1)}  {case.get('title', '')}"
        add_label(slide, x + 0.14, y + 0.08, w - 0.28, 0.34, title, size=13, bold=True, color=COLOR_BLUE)
        bullets = "\n".join(f"◆ {b}" for b in case.get("bullets", []))
        add_label(slide, x + 0.18, y + 0.44, w - 0.36, h - 0.52, bullets, size=11, color=COLOR_INK)

    # Central Hub Oval
    hub = spec.get("hub", {})
    oval = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(4.55), Inches(2.55), Inches(4.22), Inches(2.86))
    oval.fill.solid()
    oval.fill.fore_color.rgb = COLOR_WHITE
    oval.line.color.rgb = COLOR_BLUE
    oval.line.width = Pt(2.5)

    add_label(slide, 4.80, 2.74, 3.72, 0.72, hub.get("title", "核心技术平台"), size=15, bold=True, color=COLOR_NAVY, align=PP_ALIGN.CENTER)

    hub_img = hub.get("image_path", "")
    hub_img_abs = (repo_root / hub_img) if hub_img else None
    if hub_img_abs and hub_img_abs.is_file():
        add_image_fit(slide, hub_img_abs, 5.45, 3.45, 2.42, 1.15)

    tags = "  ·  ".join(hub.get("tags", []))
    if tags:
        add_label(slide, 4.82, 4.66, 3.68, 0.54, tags, size=10.5, bold=True, color=COLOR_BLUE, align=PP_ALIGN.CENTER)


RENDERERS = {
    "innovation-2col-bridge": render_innovation_2col_bridge,
    "innovation-arch-platform": render_innovation_arch_platform,
    "showcase-3card": render_showcase_3card,
    "benchmark-table": render_benchmark_table,
    "hub-spoke-5case": render_hub_spoke_5case,
}


def build_deck(spec_path: Path, out_path: Path, repo_root: Path) -> None:
    data = json.loads(spec_path.read_text(encoding="utf-8"))
    slides_data = data["slides"] if isinstance(data, dict) and "slides" in data else [data]

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    for idx, s_spec in enumerate(slides_data, start=1):
        tpl = s_spec.get("template")
        if tpl not in RENDERERS:
            raise ValueError(f"Slide {idx}: unknown template '{tpl}'. Supported: {sorted(RENDERERS)}")
        slide = prs.slides.add_slide(blank_layout)
        RENDERERS[tpl](slide, s_spec, repo_root)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(out_path))
    print(f"Built native PPTX ({len(slides_data)} slides): {out_path.resolve()} ({out_path.stat().st_size:,} bytes)")


def main() -> int:
    parser = argparse.ArgumentParser(description="Compile structured Slide JSON into native editable 16:9 PPTX.")
    parser.add_argument("input_json", help="Path to deck JSON or single slide_spec.json.")
    parser.add_argument("--out", "-o", required=True, help="Output .pptx file path.")
    args = parser.parse_args()

    repo_root = Path(__file__).resolve().parent.parent
    build_deck(Path(args.input_json), Path(args.out), repo_root)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
