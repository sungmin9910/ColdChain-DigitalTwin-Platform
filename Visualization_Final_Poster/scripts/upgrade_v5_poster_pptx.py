"""
Upgrade the user's exact KSHS 2026 Fall poster (KSHS2026Fall_DQRC App_v5_hsm.pptx)
into a visualization-rich, 100% natively editable PowerPoint poster
(KSHS2026Fall_DQRC_App_v6_Visualized_Editable.pptx).

Preserves 100% of the user's exact header, logos, title, authors, affiliations,
real hardware/field photos (Figures 2, 3, 4, and 6a), Conclusions, References,
and Acknowledgement, while upgrading:
  1. Introduction: Generative Conceptual Artwork (Figure 1) + 3-Timescale Temporal Strip
  2. Materials & Methods: Native Editable Visual Architecture + v24 CAD + Calibration Diagram
  3. Results (Figures 5 & 6): Brand-new 2026 4-in-1 FastAPI+WebSocket Monitoring & Consumer UIs
  4. Discussion (NEW): Dedicated visual Discussion with Figures 7 & 8 (Calibration/Radar + Shelf-Life)
"""
from io import BytesIO
from pathlib import Path
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Cm, Pt

OUT_DIR = Path(__file__).resolve().parents[1]
ASSETS = OUT_DIR / "assets"
SRC_V5 = OUT_DIR / "KSHS2026Fall_DQRC App_v5_hsm.pptx"
OUT_V6 = OUT_DIR / "KSHS2026Fall_DQRC_App_v6_Visualized_Editable.pptx"

FONT_V5 = "Adobe 고딕 Std B"
FONT_EN = "Arial"

NAVY = RGBColor(0x00, 0x20, 0x60)
DARK_NAVY = RGBColor(0x0F, 0x29, 0x42)
TEAL = RGBColor(0x02, 0x84, 0xC7)
EMERALD = RGBColor(0x05, 0x96, 0x69)
CRIMSON = RGBColor(0xDC, 0x26, 0x26)
AMBER = RGBColor(0xD9, 0x77, 0x06)
VIOLET = RGBColor(0x6D, 0x28, 0xD9)
BLACK = RGBColor(0x00, 0x00, 0x00)
SLATE = RGBColor(0x33, 0x41, 0x55)
BORDER_GRAY = RGBColor(0xCB, 0xD5, 0xE1)
BG_SOFT = RGBColor(0xF8, 0xFA, 0xFC)
BG_BLUE = RGBColor(0xEF, 0xF6, 0xFF)
BG_GREEN = RGBColor(0xEC, 0xFD, 0xF5)
BG_AMBER = RGBColor(0xFE, 0xF3, 0xC7)
BG_VIOLET = RGBColor(0xF5, 0xF3, 0xFF)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)


def remove_shape(shape):
    sp = shape._element
    sp.getparent().remove(sp)


def set_run(run, text, size_pt, bold=False, color=BLACK, font=FONT_V5):
    run.text = text
    run.font.name = font
    run.font.size = Pt(size_pt)
    run.font.bold = bold
    run.font.color.rgb = color


def rescale_text_frame(shape, body_pt, heading_pt=None, line_spacing=1.12):
    """Preserve user's exact text & colors while cleanly adjusting font size to fit."""
    if not shape.has_text_frame:
        return
    tf = shape.text_frame
    tf.word_wrap = True
    for p in tf.paragraphs:
        p.line_spacing = line_spacing
        for r in p.runs:
            old_pt = r.font.size.pt if r.font.size else 24.0
            if heading_pt is not None and old_pt >= 26.0:
                r.font.size = Pt(heading_pt)
            else:
                r.font.size = Pt(body_pt)


def add_rect(slide, x, y, w, h, fill=None, line_color=None, line_pt=1.0, rounded=False):
    stype = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    sh = slide.shapes.add_shape(stype, Cm(x), Cm(y), Cm(w), Cm(h))
    if rounded and len(sh.adjustments) > 0:
        sh.adjustments[0] = 0.08
    if fill is not None:
        sh.fill.solid()
        sh.fill.fore_color.rgb = fill
    else:
        sh.fill.background()
    if line_color is not None:
        sh.line.color.rgb = line_color
        sh.line.width = Pt(line_pt)
    else:
        sh.line.fill.background()
    return sh


def add_textbox(slide, x, y, w, h, text="", size_pt=16, bold=False, color=BLACK,
                align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP, line_spacing=1.15,
                font=FONT_V5, margin_cm=(0.08, 0.04, 0.08, 0.04)):
    tb = slide.shapes.add_textbox(Cm(x), Cm(y), Cm(w), Cm(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Cm(margin_cm[0])
    tf.margin_top = Cm(margin_cm[1])
    tf.margin_right = Cm(margin_cm[2])
    tf.margin_bottom = Cm(margin_cm[3])
    if text:
        p = tf.paragraphs[0]
        p.alignment = align
        p.line_spacing = line_spacing
        set_run(p.add_run(), text, size_pt, bold=bold, color=color, font=font)
    return tb


def add_picture_fit(slide, img_source, x, y, max_w, max_h, border=True):
    """Place image (Path or BytesIO) centered inside (x, y, max_w, max_h) keeping exact aspect ratio."""
    if isinstance(img_source, BytesIO):
        img_source.seek(0)
        with Image.open(img_source) as im:
            iw, ih = im.size
        img_source.seek(0)
        pic_arg = img_source
    else:
        with Image.open(img_source) as im:
            iw, ih = im.size
        pic_arg = str(img_source)
    aspect = iw / ih
    box_aspect = max_w / max_h
    if aspect >= box_aspect:
        w = max_w
        h = max_w / aspect
    else:
        h = max_h
        w = max_h * aspect
    px = x + (max_w - w) / 2.0
    py = y + (max_h - h) / 2.0
    if border:
        add_rect(slide, x, y, max_w, max_h, fill=WHITE, line_color=BORDER_GRAY, line_pt=0.85)
    return slide.shapes.add_picture(pic_arg, Cm(px), Cm(py), width=Cm(w), height=Cm(h))


def add_arrow_right(slide, x, y, w, h, color=NAVY):
    sh = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Cm(x), Cm(y), Cm(w), Cm(h))
    sh.fill.solid()
    sh.fill.fore_color.rgb = color
    sh.line.fill.background()
    return sh


def replace_text_recursive(shape, old_str, new_str):
    """Safely rename FIGURE captions inside nested PowerPoint GroupShapes without losing formatting."""
    if shape.has_text_frame:
        for p in shape.text_frame.paragraphs:
            for r in p.runs:
                if old_str in r.text:
                    r.text = r.text.replace(old_str, new_str)
            # Handle case where old_str was split across runs
            full_t = "".join(r.text for r in p.runs)
            if old_str in full_t and not any(old_str in r.text for r in p.runs):
                if p.runs:
                    p.runs[0].text = full_t.replace(old_str, new_str)
                    for r in p.runs[1:]:
                        r.text = ""
    if hasattr(shape, "shapes"):
        for sub in shape.shapes:
            replace_text_recursive(sub, old_str, new_str)


def upgrade_v5():
    prs = Presentation(str(SRC_V5))
    slide = prs.slides[0]
    shapes = list(slide.shapes)

    # Extract user's real phone-scanning photo (a) from Group 36 (sub 8) BEFORE deleting Group 36!
    phone_scan_blob = None
    g36 = shapes[36]
    if len(g36.shapes) > 8 and hasattr(g36.shapes[8], "image"):
        phone_scan_blob = g36.shapes[8].image.blob

    # Map key shapes by index before modifying/deleting
    sh_abs_hdr = shapes[3]
    sh_abs_body = shapes[12]
    sh_intro_hdr = shapes[24]
    sh_intro_lim = shapes[27]
    sh_intro_cont = shapes[29]
    sh_obj_hdr = shapes[25]
    sh_obj_body = shapes[26]

    sh_mm_hdr = shapes[21]
    sh_res_hdr = shapes[11]
    sh_fdt_txt = shapes[23]
    sh_fdt_grp = shapes[32]
    sh_farm_txt = shapes[28]
    sh_farm_grp = shapes[33]
    sh_apc_txt = shapes[30]
    sh_apc_grp = shapes[34]

    sh_log_txt = shapes[19]
    sh_con_txt = shapes[18]
    sh_conc_hdr = shapes[17]
    sh_conc_body = shapes[20]
    sh_ref_hdr = shapes[13]
    sh_ref_body = shapes[14]
    sh_ack_hdr = shapes[15]
    sh_ack_body = shapes[16]

    # Remove the shapes we are upgrading + ACKNOWLEDGEMENT (15, 16) as requested:
    #   15, 16: ACKNOWLEDGEMENT heading & body -> removed per user request
    #   22: Text-only Materials & Methods bullets -> replaced by visual architecture diagram
    #   31: Old Figure 1 DB diagram -> replaced by Generative Conceptual Artwork + 3-Timescale bar
    #   35: Old blurry Figure 5 screenshot -> replaced by crisp 2026 FastAPI Control Dashboard
    #   36: Old tiny Figure 6 screenshots -> replaced by preserved phone photo (a) + 2026 Consumer UIs (b,c,d)
    for idx in [36, 35, 31, 22, 16, 15]:
        remove_shape(shapes[idx])

    # ═══════════════════════════════════════════════════════════════════════
    # COLUMN 1 (x = 1.8 cm, w = 27.3 cm): ABSTRACT + GENERATIVE INTRO + OBJECTIVES
    # ═══════════════════════════════════════════════════════════════════════
    C1_X, C1_W = 1.8, 27.3

    # 1. ABSTRACT (Preserve exact prose, tighten cleanly to make generous room for Generative Intro)
    sh_abs_hdr.left, sh_abs_hdr.top, sh_abs_hdr.width = Cm(C1_X), Cm(16.6), Cm(C1_W)
    rescale_text_frame(sh_abs_hdr, 44, heading_pt=44)

    sh_abs_body.left, sh_abs_body.top, sh_abs_body.width, sh_abs_body.height = Cm(C1_X), Cm(19.1), Cm(C1_W), Cm(26.4)
    rescale_text_frame(sh_abs_body, 19.2, line_spacing=1.10)

    # 2. INTRODUCTION (Preserve text + Add Generative Conceptual Image + 3-Timescale Temporal Bar!)
    sh_intro_hdr.left, sh_intro_hdr.top, sh_intro_hdr.width = Cm(C1_X), Cm(46.0), Cm(C1_W)
    rescale_text_frame(sh_intro_hdr, 44, heading_pt=44)

    sh_intro_lim.left, sh_intro_lim.top, sh_intro_lim.width, sh_intro_lim.height = Cm(C1_X), Cm(48.6), Cm(C1_W), Cm(5.4)
    rescale_text_frame(sh_intro_lim, 19.0, heading_pt=23.0, line_spacing=1.08)

    sh_intro_cont.left, sh_intro_cont.top, sh_intro_cont.width, sh_intro_cont.height = Cm(C1_X), Cm(54.2), Cm(C1_W), Cm(5.4)
    rescale_text_frame(sh_intro_cont, 19.0, heading_pt=23.0, line_spacing=1.08)

    # Generative Conceptual Figure (FIGURE 1) with 4 Native Editable English Stage Pills
    hero_y, hero_h = 60.0, 15.3
    add_picture_fit(slide, ASSETS / "intro_concept_hero.jpg", C1_X, hero_y, C1_W, hero_h, border=True)

    pills = [
        (C1_X + 0.35, hero_y + 0.35, 6.4, 1.25, "① Farm Harvest (A00)", EMERALD),
        (C1_X + 5.2,  hero_y + 13.7, 8.6, 1.25, "② APC Sorting & FDT Pod", TEAL),
        (C1_X + 14.3, hero_y + 0.35, 10.6, 1.25, "③ Cloud Time-Series Digital Twin", DARK_NAVY),
        (C1_X + 18.0, hero_y + 13.7, 8.9, 1.25, "④ Retail & Consumer DQR", VIOLET),
    ]
    for px, py, pw, ph, ptxt, pcol in pills:
        sh = add_rect(slide, px, py, pw, ph, fill=pcol, line_color=WHITE, line_pt=1.0, rounded=True)
        sh.adjustments[0] = 0.45
        tf = sh.text_frame
        tf.word_wrap = False
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        set_run(p.add_run(), ptxt, 11.2, bold=True, color=WHITE, font=FONT_EN)

    add_textbox(
        slide, C1_X, 75.45, C1_W, 2.35,
        "FIGURE 1. CONCEPTUAL OVERVIEW OF FARM-TO-CONSUMER TIME-SERIES DATA CONTINUITY VIA DQR AND FDT (GENERATIVE ILLUSTRATION).",
        size_pt=13.5, bold=True, color=BLACK, line_spacing=1.15, font=FONT_V5
    )

    # 3-Timescale Temporal Visualization Continuity Strip (Highlights Time-Series Focus!)
    ts_y, ts_h = 78.3, 13.5
    add_textbox(slide, C1_X, ts_y, C1_W, 1.35, "Multi-Timescale Cold-Chain Data Continuity (Temporal Visualization)", 18.5, True, NAVY, font=FONT_V5)
    tcards = [
        ("MACRO (Days–Weeks)", "Supply-Chain Lifecycle", "Farm(A00) → APC(A10–A15) → Retail(A16)\nUnified 16-digit LotID & Grade DQR", TEAL, BG_BLUE),
        ("MESO (Mins–Hours)", "Thermal & Route Profile", "22.4h Climatic Chamber (EN 12830)\n3.6h In-Transit Temp/RH & GPS Route", EMERALD, BG_GREEN),
        ("REAL-TIME (Seconds)", "In-Transit Event Alerts", "3-Axis Shock (≥1.8G) & Door Lux Alert\n5-s Cloud Sync + LittleFS (0% Loss)", CRIMSON, RGBColor(0xFE, 0xF2, 0xF2)),
    ]
    tcw = (C1_W - 0.6) / 3.0
    for i, (t1, t2, t3, col, bg) in enumerate(tcards):
        tx = C1_X + i * (tcw + 0.3)
        box = add_rect(slide, tx, ts_y + 1.55, tcw, ts_h - 1.6, fill=bg, line_color=col, line_pt=1.3, rounded=True)
        hdr = add_rect(slide, tx, ts_y + 1.55, tcw, 2.25, fill=col, rounded=True)
        tfh = hdr.text_frame
        tfh.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tfh.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        set_run(p.add_run(), t1, 13.0, bold=True, color=WHITE, font=FONT_EN)

        tb = add_textbox(slide, tx + 0.14, ts_y + 4.05, tcw - 0.28, ts_h - 4.2, margin_cm=(0.10, 0.08, 0.10, 0.04))
        p1 = tb.text_frame.paragraphs[0]
        p1.alignment = PP_ALIGN.LEFT
        set_run(p1.add_run(), t2, 13.6, bold=True, color=col, font=FONT_EN)
        for line in t3.split("\n"):
            p2 = tb.text_frame.add_paragraph()
            p2.alignment = PP_ALIGN.LEFT
            p2.space_before = Pt(6)
            p2.line_spacing = 1.24
            set_run(p2.add_run(), "• " + line, 12.6, bold=False, color=BLACK, font=FONT_EN)

    # 3. OBJECTIVES (Keep exact user text, nicely aligned at bottom of Col 1)
    sh_obj_hdr.left, sh_obj_hdr.top, sh_obj_hdr.width = Cm(C1_X), Cm(92.8), Cm(C1_W)
    sh_obj_hdr.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER
    rescale_text_frame(sh_obj_hdr, 36, heading_pt=36)

    sh_obj_body.left, sh_obj_body.top, sh_obj_body.width, sh_obj_body.height = Cm(C1_X), Cm(95.4), Cm(C1_W), Cm(11.6)
    rescale_text_frame(sh_obj_body, 21.0, line_spacing=1.18)

    # ═══════════════════════════════════════════════════════════════════════
    # COLUMN 2 (x = 30.5 cm, w = 29.1 cm): VISUAL MATERIALS & METHODS + PRESERVED RESULTS
    # ═══════════════════════════════════════════════════════════════════════
    C2_X, C2_W = 30.5, 29.1

    sh_mm_hdr.left, sh_mm_hdr.top, sh_mm_hdr.width = Cm(C2_X), Cm(16.6), Cm(C2_W)
    sh_mm_hdr.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER
    rescale_text_frame(sh_mm_hdr, 44, heading_pt=44)

    # Visual Materials & Methods Block (y = 19.3 ~ 38.0 cm, 100% Native Editable!)
    mm_y = 19.3

    # Row A (y = 19.3 ~ 29.5 cm): 3-Module Visual Architecture + Real v24 CAD Cutaway
    mw = 9.05
    mgap = 0.95
    mh = 10.1

    # Module 1: FDT Hardware + v24 CAD inset
    m1_x = C2_X
    add_rect(slide, m1_x, mm_y, mw, mh, fill=BG_BLUE, line_color=TEAL, line_pt=1.3, rounded=True)
    h1 = add_rect(slide, m1_x, mm_y, mw, 2.0, fill=TEAL, rounded=True)
    h1.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = h1.text_frame.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    set_run(p.add_run(), "1. FDT Sensor Pod (v24)", 12.6, bold=True, color=WHITE, font=FONT_EN)

    add_picture_fit(slide, ASSETS / "pod_v24_section.png", m1_x + 0.22, mm_y + 2.2, 3.65, 3.65, border=True)
    tb1 = add_textbox(slide, m1_x + 3.98, mm_y + 2.15, mw - 4.12, 3.85, margin_cm=(0.05, 0.04, 0.05, 0.04))
    for j, ln in enumerate(["Ø82–100 mm PLA", "Cross-Flow Duct", "ESP32-C6 MCU", "5000mAh Mag"]):
        p = tb1.text_frame.paragraphs[0] if j == 0 else tb1.text_frame.add_paragraph()
        p.line_spacing = 1.22
        set_run(p.add_run(), "• " + ln, 11.6, bold=(j == 0), color=BLACK, font=FONT_EN)
    tb1b = add_textbox(slide, m1_x + 0.18, mm_y + 6.05, mw - 0.36, 3.85, margin_cm=(0.06, 0.02, 0.06, 0.02))
    for j, ln in enumerate(["SHT45 (Temp/RH) & BH1750", "MPU6050 (400Hz) & GPS", "LittleFS Blackbox (0% Loss)"]):
        p = tb1b.text_frame.paragraphs[0] if j == 0 else tb1b.text_frame.add_paragraph()
        p.line_spacing = 1.24
        set_run(p.add_run(), "▪ " + ln, 11.8, bold=(j == 2), color=DARK_NAVY if j == 2 else BLACK, font=FONT_EN)

    add_arrow_right(slide, m1_x + mw + 0.12, mm_y + mh / 2 - 0.55, 0.72, 1.1, color=NAVY)

    # Module 2: Dynamic QR & Scanner
    m2_x = m1_x + mw + mgap
    add_rect(slide, m2_x, mm_y, mw, mh, fill=BG_GREEN, line_color=EMERALD, line_pt=1.3, rounded=True)
    h2 = add_rect(slide, m2_x, mm_y, mw, 2.0, fill=EMERALD, rounded=True)
    h2.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = h2.text_frame.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    set_run(p.add_run(), "2. DQR & Optical Scanner", 12.8, bold=True, color=WHITE, font=FONT_EN)

    # Visual Monochrome -> Color Grade DQR Transition mini-diagram inside Module 2 (zero awkward wrap!)
    b_mono = add_rect(slide, m2_x + 0.28, mm_y + 2.3, 2.55, 2.45, fill=RGBColor(0xE2, 0xE8, 0xF0), line_color=SLATE, line_pt=1.0, rounded=True)
    b_mono.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = b_mono.text_frame.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    set_run(p.add_run(), "Mono QR\nA00–A11", 10.6, True, BLACK, FONT_EN)
    add_arrow_right(slide, m2_x + 2.93, mm_y + 3.18, 0.52, 0.70, color=EMERALD)
    for gi, (gtxt, gcol, gbg) in enumerate([("Gr. A\n(Top)", TEAL, BG_BLUE), ("Gr. B\n(Mid)", EMERALD, WHITE), ("Gr. C\n(Std)", AMBER, BG_AMBER)]):
        gx = m2_x + 3.55 + gi * 1.78
        gb = add_rect(slide, gx, mm_y + 2.3, 1.66, 2.45, fill=gbg, line_color=gcol, line_pt=1.2, rounded=True)
        gb.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
        gb.text_frame.margin_left = gb.text_frame.margin_right = Cm(0.03)
        p = gb.text_frame.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
        set_run(p.add_run(), gtxt, 10.2, True, gcol, FONT_EN)

    tb2 = add_textbox(slide, m2_x + 0.18, mm_y + 5.0, mw - 0.36, 4.9, margin_cm=(0.06, 0.04, 0.06, 0.04))
    for j, ln in enumerate([
        "Python GUI & Web DQR Gen",
        "ESP32 2D Optical Scanner",
        "Auto Checkpoint DB Sync",
        "16-Digit Unified LotID Key"
    ]):
        p = tb2.text_frame.paragraphs[0] if j == 0 else tb2.text_frame.add_paragraph()
        p.line_spacing = 1.24
        set_run(p.add_run(), "• " + ln, 11.8, bold=(j == 3), color=DARK_NAVY if j == 3 else BLACK, font=FONT_EN)

    add_arrow_right(slide, m2_x + mw + 0.12, mm_y + mh / 2 - 0.55, 0.72, 1.1, color=NAVY)

    # Module 3: Cloud DB & Digital Twin Platform
    m3_x = m2_x + mw + mgap
    add_rect(slide, m3_x, mm_y, mw, mh, fill=BG_VIOLET, line_color=VIOLET, line_pt=1.3, rounded=True)
    h3 = add_rect(slide, m3_x, mm_y, mw, 2.0, fill=VIOLET, rounded=True)
    h3.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = h3.text_frame.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    set_run(p.add_run(), "3. Cloud DT & Portal", 12.8, bold=True, color=WHITE, font=FONT_EN)

    tb3 = add_textbox(slide, m3_x + 0.18, mm_y + 2.25, mw - 0.36, 7.65, margin_cm=(0.06, 0.04, 0.06, 0.04))
    for j, ln in enumerate([
        "AWS RDS MySQL (Cloud DB)",
        "EC2 MQTT + Auto-Backfill",
        "FastAPI+WS 4-in-1 Portal",
        "Real-Time GPS & Shock Map",
        "Mobile Consumer Trace UI",
        "Dynamic Shelf-Life Ready"
    ]):
        p = tb3.text_frame.paragraphs[0] if j == 0 else tb3.text_frame.add_paragraph()
        p.line_spacing = 1.26
        set_run(p.add_run(), "• " + ln, 11.8, bold=(j in (0, 2)), color=VIOLET if j == 2 else BLACK, font=FONT_EN)

    # Row B (y = 29.8 ~ 38.0 cm): Dual International Standard Calibration Protocol Visual Cards
    cb_y, cb_h = 29.85, 8.1
    cb_w = (C2_W - 0.5) / 2.0

    cal1 = add_rect(slide, C2_X, cb_y, cb_w, cb_h, fill=BG_SOFT, line_color=NAVY, line_pt=1.2, rounded=True)
    tf = cal1.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.TOP
    tf.margin_left = tf.margin_right = Cm(0.30)
    tf.margin_top = Cm(0.32)
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.LEFT
    set_run(p.add_run(), "Thermal/RH Calibration (BS EN 12830 / KOAT)", 13.4, True, NAVY, FONT_EN)
    for ln, bld, col in [
        ("• 12-Step Chamber Sweep (40–80% RH, −10~50°C, 22.4h)", False, BLACK),
        ("• Magnus Psat Physics-Linear RH Model (15× 0°C Gain)", True, TEAL),
        ("• Result: Temp MAE 0.06°C (Class 0.2), τ90 = 29.3 min", False, SLATE),
    ]:
        p = tf.add_paragraph(); p.alignment = PP_ALIGN.LEFT; p.space_before = Pt(6); p.line_spacing = 1.22
        set_run(p.add_run(), ln, 12.2, bld, col, FONT_EN)

    cal2 = add_rect(slide, C2_X + cb_w + 0.5, cb_y, cb_w, cb_h, fill=BG_SOFT, line_color=EMERALD, line_pt=1.2, rounded=True)
    tf = cal2.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.TOP
    tf.margin_left = tf.margin_right = Cm(0.30)
    tf.margin_top = Cm(0.32)
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.LEFT
    set_run(p.add_run(), "Supply-Chain Protocol & Offline Resilience", 13.4, True, EMERALD, FONT_EN)
    for ln, bld, col in [
        ("• Lifecycle: Farm (A00) → APC (A10–A15) → Retail (A16)", False, BLACK),
        ("• 16-Digit LotID & Monochrome → Grade A/B/C Color DQR", True, EMERALD),
        ("• Wi-Fi RF Self-Healing + LittleFS Backfill (0.0% Data Loss)", False, SLATE),
    ]:
        p = tf.add_paragraph(); p.alignment = PP_ALIGN.LEFT; p.space_before = Pt(6); p.line_spacing = 1.22
        set_run(p.add_run(), ln, 12.2, bld, col, FONT_EN)

    # Keep Col 2 heading unified as RESULTS & DISCUSSION
    # Sequence in Col 2: 1. FDT Hardware (Fig. 2) -> 2. Climatic Chamber Temp/RH Calibration (Fig. 3) -> 3. Farm Stage (Fig. 4)
    sh_res_hdr.left, sh_res_hdr.top, sh_res_hdr.width = Cm(C2_X), Cm(38.8), Cm(C2_W)
    tf_rh = sh_res_hdr.text_frame
    tf_rh.clear()
    p = tf_rh.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    set_run(p.add_run(), "RESULTS & DISCUSSION", 42, bold=True, color=BLACK, font=FONT_V5)

    # 1. FDT Hardware & Real-Time Data Measurement (User's exact Shape 23 + Group 32 = FIGURE 2)
    sh_fdt_txt.left, sh_fdt_txt.top, sh_fdt_txt.width, sh_fdt_txt.height = Cm(C2_X), Cm(41.4), Cm(C2_W), Cm(7.5)
    rescale_text_frame(sh_fdt_txt, 21.0, heading_pt=25.0, line_spacing=1.10)

    sh_fdt_grp.left = Cm(C2_X)
    sh_fdt_grp.top = Cm(49.2)
    sh_fdt_grp.width = Cm(29.0)
    sh_fdt_grp.height = Cm(9.97)

    # 2. Climatic Chamber Temp/RH Time-Series Calibration (RIGHT AFTER FDT HARDWARE! = FIGURE 3)
    ch_y = 60.0
    tb_ch = add_textbox(slide, C2_X, ch_y, C2_W, 3.8, margin_cm=(0.06, 0.02, 0.06, 0.02))
    p = tb_ch.text_frame.paragraphs[0]
    set_run(p.add_run(), "Climatic Chamber Temp/RH Time-Series Calibration", 23.0, bold=True, color=NAVY, font=FONT_V5)
    for ln in [
        "• Self-Heating Correction: Removed +2.1°C in-shell MCU heat bias → 0–50°C MAE 0.06°C (Class 0.2), τ90 = 29.3 min.",
        "• Magnus Psat RH Model: Physics-linear calibration cut RH RMSE 8.74 → 0.35% RH (~15× accuracy gain at 0°C)."
    ]:
        pb = tb_ch.text_frame.add_paragraph()
        pb.space_before = Pt(3)
        pb.line_spacing = 1.12
        set_run(pb.add_run(), ln, 15.0, bold=False, color=BLACK, font=FONT_V5)

    add_picture_fit(slide, ASSETS / "fig_v6_chamber_en.png", C2_X, 63.95, C2_W, 17.5, border=True)
    add_textbox(
        slide, C2_X, 81.55, C2_W, 2.3,
        "FIGURE 3. 22.4-HOUR 12-STEP CLIMATIC CHAMBER TIME-SERIES CALIBRATION (CARRIER-C6-03, 16,160 SAMPLES): (TOP) TEMPERATURE SELF-HEATING CORRECTION & τ90; (BOTTOM) MAGNUS PSAT + LINEAR RH COMPENSATION.",
        size_pt=12.2, bold=True, color=BLACK, line_spacing=1.12, font=FONT_V5
    )

    # 3. Farm Stage Generating Initial DQR Codes (User's exact Shape 28 + Group 33 -> FIGURE 4)
    sh_farm_txt.left, sh_farm_txt.top, sh_farm_txt.width, sh_farm_txt.height = Cm(C2_X), Cm(84.7), Cm(C2_W), Cm(4.0)
    rescale_text_frame(sh_farm_txt, 21.0, heading_pt=25.0, line_spacing=1.10)

    replace_text_recursive(sh_farm_grp, "FIGURE 3.", "FIGURE 4.")
    sh_farm_grp.left = Cm(C2_X)
    sh_farm_grp.top = Cm(89.2)
    sh_farm_grp.width = Cm(29.1)
    sh_farm_grp.height = Cm(9.7)

    # ═══════════════════════════════════════════════════════════════════════
    # COLUMN 3 (x = 60.8 cm, w = 27.7 cm):
    #   RESULTS & DISCUSSION (cont.): 4. APC Stage (Fig. 5) -> 5. Logistics Control (Fig. 6) -> 6. Consumer UI (Fig. 7)
    #   + CONCLUSIONS + REFERENCES (No ACKNOWLEDGEMENT)
    # ═══════════════════════════════════════════════════════════════════════
    C3_X, C3_W = 60.8, 27.7

    # 4. APC Stage Storing Processing Information (User's exact Shape 30 + Group 34 -> FIGURE 5)
    sh_apc_txt.left, sh_apc_txt.top, sh_apc_txt.width, sh_apc_txt.height = Cm(C3_X), Cm(16.3), Cm(C3_W), Cm(5.0)
    rescale_text_frame(sh_apc_txt, 18.2, heading_pt=22.0, line_spacing=1.08)

    replace_text_recursive(sh_apc_grp, "FIGURE 4.", "FIGURE 5.")
    sh_apc_grp.left = Cm(C3_X)
    sh_apc_grp.top = Cm(21.45)
    sh_apc_grp.width = Cm(27.7)
    sh_apc_grp.height = Cm(19.05)

    # 5. Logistics Stage (관제) + FIGURE 6: 2026 Control Dashboard + Multi-Trip Field Validation Table
    sh_log_txt.left, sh_log_txt.top, sh_log_txt.width, sh_log_txt.height = Cm(C3_X), Cm(41.0), Cm(C3_W), Cm(4.6)
    rescale_text_frame(sh_log_txt, 17.6, heading_pt=21.5, line_spacing=1.06)

    f6_y, f6_h = 45.7, 12.8
    add_picture_fit(slide, ASSETS / "dashboard_2026_control.png", C3_X, f6_y, 14.2, f6_h, border=True)

    rx6, rw6 = C3_X + 14.55, C3_W - 14.55
    add_rect(slide, rx6, f6_y, rw6, f6_h, fill=BG_SOFT, line_color=BORDER_GRAY, line_pt=0.9, rounded=True)
    add_textbox(slide, rx6 + 0.25, f6_y + 0.18, rw6 - 0.5, 1.25, "In-Transit Field Validation Summary", 12.8, True, NAVY, font=FONT_EN)

    tbl_s = slide.shapes.add_table(4, 4, Cm(rx6 + 0.22), Cm(f6_y + 1.5), Cm(rw6 - 0.44), Cm(7.1))
    tbl = tbl_s.table
    for ci, cw in enumerate([2.95, 3.25, 3.85, 2.65]):
        tbl.columns[ci].width = Cm(cw)
    f_rows = [
        ["Field Run", "Pts (GPS)", "Shock (≥1.8G)", "Loss"],
        ["10/11 Day", "647 (646)", "5 (6.88 G)", "0.0%"],
        ["10/16 #02", "484 (277)", "65 (5.41 G)", "0.0%"],
        ["10/18 #04", "395 (331)", "17 (3.01 G)", "0.0%"],
    ]
    for ri, rdata in enumerate(f_rows):
        for ci, val in enumerate(rdata):
            cell = tbl.cell(ri, ci)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            cell.fill.fore_color.rgb = NAVY if ri == 0 else (WHITE if ri % 2 == 1 else BG_BLUE)
            tf = cell.text_frame
            tf.margin_left = tf.margin_right = Cm(0.05)
            p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
            col_t = WHITE if ri == 0 else (EMERALD if ci == 3 else BLACK)
            set_run(p.add_run(), val, 10.4 if ri == 0 else 10.2, bold=(ri == 0 or ci in (0, 3)), color=col_t, font=FONT_EN)

    tb_f6 = add_textbox(slide, rx6 + 0.25, f6_y + 8.85, rw6 - 0.5, 3.8, margin_cm=(0.05, 0.04, 0.05, 0.04))
    for j, ln in enumerate([
        "Peak Speed: 73.7–77.7 km/h",
        "Auto Wi-Fi RF Self-Healing",
        "LittleFS Blackbox Backfill: 0.0% Loss"
    ]):
        p = tb_f6.text_frame.paragraphs[0] if j == 0 else tb_f6.text_frame.add_paragraph()
        p.line_spacing = 1.22
        set_run(p.add_run(), "• " + ln, 11.0, bold=(j == 2), color=EMERALD if j == 2 else BLACK, font=FONT_EN)

    add_textbox(
        slide, C3_X, 58.6, C3_W, 1.75,
        "FIGURE 6. (LEFT) 2026 4-IN-1 FASTAPI+WEBSOCKET REAL-TIME MONITORING DASHBOARD; (RIGHT) MULTI-TRIP FIELD TELEMETRY SUMMARY (0% LOSS).",
        size_pt=12.0, bold=True, color=BLACK, line_spacing=1.12, font=FONT_V5
    )

    # 6. Consumer Stage (소비자) + FIGURE 7: User's Real Phone Photo (a) + 3 Crisp 2026 Consumer UIs!
    sh_con_txt.left, sh_con_txt.top, sh_con_txt.width, sh_con_txt.height = Cm(C3_X), Cm(60.75), Cm(C3_W), Cm(3.65)
    rescale_text_frame(sh_con_txt, 17.6, heading_pt=21.5, line_spacing=1.06)

    f7_y, f7_h = 64.5, 10.1
    f7_gap = 0.35
    f7_w = (C3_W - 3 * f7_gap) / 4.0

    f7_sources = [
        (BytesIO(phone_scan_blob) if phone_scan_blob else ASSETS / "dashboard_2026_consumer_summary.png", "(a)"),
        (ASSETS / "dashboard_2026_consumer_summary.png", "(b)"),
        (ASSETS / "dashboard_2026_consumer_timeline.png", "(c)"),
        (ASSETS / "dashboard_2026_consumer_map.png", "(d)"),
    ]
    for i, (src_img, sub_lbl) in enumerate(f7_sources):
        fx = C3_X + i * (f7_w + f7_gap)
        add_picture_fit(slide, src_img, fx, f7_y, f7_w, f7_h, border=True)
        add_textbox(slide, fx, f7_y + f7_h + 0.05, f7_w, 0.8, sub_lbl, 12.8, False, BLACK, PP_ALIGN.CENTER, font=FONT_EN)

    add_textbox(
        slide, C3_X, f7_y + f7_h + 0.9, C3_W, 1.75,
        "FIGURE 7. 2026 CONSUMER TRACEABILITY UI: (A) DQR SCAN, (B) SAFE SUMMARY, (C) A00–A16 TIMELINE, AND (D) 2-LEG GPS ROUTE & VERIFICATION.",
        size_pt=12.0, bold=True, color=BLACK, line_spacing=1.12, font=FONT_V5
    )

    # 7. CONCLUSIONS (Spacious, clean — freed space from removing ACKNOWLEDGEMENT!)
    sh_conc_hdr.left, sh_conc_hdr.top, sh_conc_hdr.width = Cm(C3_X), Cm(77.9), Cm(C3_W)
    sh_conc_hdr.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER
    rescale_text_frame(sh_conc_hdr, 40, heading_pt=40)

    sh_conc_body.left, sh_conc_body.top, sh_conc_body.width, sh_conc_body.height = Cm(C3_X), Cm(80.35), Cm(C3_W), Cm(12.6)
    rescale_text_frame(sh_conc_body, 18.8, line_spacing=1.13)

    # 8. REFERENCES (Clean bottom anchor of Col 3, no ACKNOWLEDGEMENT)
    sh_ref_hdr.left, sh_ref_hdr.top, sh_ref_hdr.width = Cm(C3_X), Cm(93.5), Cm(C3_W)
    sh_ref_hdr.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER
    rescale_text_frame(sh_ref_hdr, 38, heading_pt=38)

    sh_ref_body.left, sh_ref_body.top, sh_ref_body.width, sh_ref_body.height = Cm(C3_X), Cm(95.85), Cm(C3_W), Cm(11.6)
    rescale_text_frame(sh_ref_body, 17.0, line_spacing=1.10)

    prs.save(str(OUT_V6))
    print("Saved upgraded editable v6 PPTX:", OUT_V6)


if __name__ == "__main__":
    upgrade_v5()
