"""
Build a 100% natively editable 90x110 cm academic poster (.pptx) directly based on
the user's existing KSHS PowerPoint template (KSHS/KSHS2025fall_DQR_final_251021.pptx).

Preserves the exact slide dimensions (90x110 cm), header frame, navy bars,
Jeonbuk National University logo, KSHS logo, and 3-column academic poster rhythm,
while replacing body content with editable native shapes, tables, textboxes,
the generative Introduction artwork, CAD renders, and 300-DPI real-data figures.
"""
from pathlib import Path
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Cm, Pt

ROOT = Path(__file__).resolve().parents[2]
TEMPLATE_PPTX = ROOT / "KSHS" / "KSHS2025fall_DQR_final_251021.pptx"
OUT_DIR = ROOT / "Visualization_Final_Poster"
ASSETS = OUT_DIR / "assets"
OUT_PPTX = OUT_DIR / "ColdChain_DigitalTwin_Poster_Editable.pptx"

FONT_MAIN = "Noto Sans KR"

# Colors matching user's KSHS template (#000080 navy + crisp scientific accents)
NAVY = RGBColor(0x00, 0x00, 0x80)        # Exact user template navy bar color
DARK_NAVY = RGBColor(0x0F, 0x29, 0x42)
TEAL = RGBColor(0x02, 0x84, 0xC7)
EMERALD = RGBColor(0x05, 0x96, 0x69)
CRIMSON = RGBColor(0xDC, 0x26, 0x26)
AMBER = RGBColor(0xD9, 0x77, 0x06)
VIOLET = RGBColor(0x6D, 0x28, 0xD9)
INK = RGBColor(0x11, 0x18, 0x27)
SLATE = RGBColor(0x33, 0x41, 0x55)
BORDER_GRAY = RGBColor(0xCB, 0xD5, 0xE1)
BG_SOFT = RGBColor(0xF8, 0xFA, 0xFC)
BG_BLUE = RGBColor(0xEF, 0xF6, 0xFF)
BG_GREEN = RGBColor(0xEC, 0xFD, 0xF5)
BG_AMBER = RGBColor(0xFE, 0xF3, 0xC7)
BG_VIOLET = RGBColor(0xF5, 0xF3, 0xFF)
BG_RED = RGBColor(0xFE, 0xF2, 0xF2)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)


def remove_shape(shape):
    sp = shape._element
    sp.getparent().remove(sp)


def set_run(run, text, size_pt, bold=False, color=INK, font=FONT_MAIN):
    run.text = text
    run.font.name = font
    run.font.size = Pt(size_pt)
    run.font.bold = bold
    run.font.color.rgb = color


def add_textbox(slide, x, y, w, h, text="", size_pt=16, bold=False, color=INK,
                align=PP_ALIGN.LEFT, valign=MSO_ANCHOR.TOP, line_spacing=1.18,
                margin_cm=(0.12, 0.06, 0.12, 0.06)):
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
        r = p.add_run()
        set_run(r, text, size_pt, bold=bold, color=color)
    return tb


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


def add_section_heading(slide, x, y, w, title_en, title_kr):
    """KSHS-template style centered bold section header with navy accent underline."""
    tb = add_textbox(
        slide, x, y, w, 2.3,
        align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE,
        margin_cm=(0.05, 0.0, 0.05, 0.0)
    )
    p = tb.text_frame.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    set_run(p.add_run(), f"{title_en} ", 29, bold=True, color=NAVY)
    set_run(p.add_run(), f"({title_kr})", 21.5, bold=True, color=DARK_NAVY)
    add_rect(slide, x + 0.15, y + 2.25, w - 0.3, 0.14, fill=NAVY)


def add_sub_heading(slide, x, y, w, text):
    return add_textbox(
        slide, x, y, w, 1.15, text=text,
        size_pt=17.2, bold=True, color=DARK_NAVY,
        valign=MSO_ANCHOR.MIDDLE, margin_cm=(0.05, 0.0, 0.05, 0.0)
    )


def add_caption(slide, x, y, w, h, fig_label, body_text, size_pt=13.0):
    tb = add_textbox(slide, x, y, w, h, line_spacing=1.18, margin_cm=(0.12, 0.04, 0.12, 0.04))
    p = tb.text_frame.paragraphs[0]
    p.alignment = PP_ALIGN.LEFT
    p.line_spacing = 1.18
    set_run(p.add_run(), fig_label + " ", size_pt, bold=True, color=NAVY)
    set_run(p.add_run(), body_text, size_pt, bold=False, color=SLATE)
    return tb


def add_picture_fit(slide, img_path, x, y, max_w, max_h, border=True):
    """Place image centered inside (x, y, max_w, max_h) preserving exact aspect ratio."""
    with Image.open(img_path) as im:
        iw, ih = im.size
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
        add_rect(slide, x, y, max_w, max_h, fill=WHITE, line_color=BORDER_GRAY, line_pt=0.9)
    return slide.shapes.add_picture(str(img_path), Cm(px), Cm(py), width=Cm(w), height=Cm(h))


def add_arrow_right(slide, x, y, w, h, color=TEAL):
    sh = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Cm(x), Cm(y), Cm(w), Cm(h))
    sh.fill.solid()
    sh.fill.fore_color.rgb = color
    sh.line.fill.background()
    return sh


def build_poster():
    # 1. Load user's exact KSHS template PPTX (90 x 110 cm)
    prs = Presentation(str(TEMPLATE_PPTX))
    slide = prs.slides[0]

    keep_indices = {0, 2, 3, 10, 17, 55, 56}
    for idx in sorted(range(len(slide.shapes)), reverse=True):
        if idx not in keep_indices:
            remove_shape(slide.shapes[idx])

    for sh in slide.shapes:
        if sh.has_text_frame and "P-6-410" in sh.text:
            tf = sh.text_frame
            tf.clear()
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER
            set_run(p.add_run(), "P-6-300", 34, bold=True, color=INK)
        elif sh.has_text_frame and "Applications of Dynamic" in sh.text:
            sh.left = Cm(14.0)
            sh.top = Cm(0.9)
            sh.width = Cm(59.0)
            sh.height = Cm(13.0)
            tf = sh.text_frame
            tf.clear()
            tf.word_wrap = True
            tf.vertical_anchor = MSO_ANCHOR.MIDDLE

            p1 = tf.paragraphs[0]
            p1.alignment = PP_ALIGN.CENTER
            p1.space_after = Pt(4)
            set_run(p1.add_run(), "시계열 기반 농산물 콜드체인 디지털 트윈 및 다이나믹 QR 통합 플랫폼", 42, bold=True, color=INK)

            p2 = tf.add_paragraph()
            p2.alignment = PP_ALIGN.CENTER
            p2.space_after = Pt(9)
            set_run(p2.add_run(), "Time-Series Agricultural Cold-Chain Digital Twin & Dynamic QR Integration Platform", 24, bold=True, color=NAVY)

            p3 = tf.add_paragraph()
            p3.alignment = PP_ALIGN.CENTER
            p3.space_after = Pt(4)
            set_run(p3.add_run(), "한성민(Seong Min Han)¹, 이효은(Hyoeun Lee)², 유동수(Dong Soo Ryu)¹, 김성민(Seong Min Kim)¹,²,³*", 21, bold=True, color=INK)

            p4 = tf.add_paragraph()
            p4.alignment = PP_ALIGN.CENTER
            p4.line_spacing = 1.12
            set_run(
                p4.add_run(),
                "¹전북대학교 생물산업기계공학과  ²전북대학교 대학원 농용기계공학과  ³전북대학교 농기계·ICT융합연구소\n"
                "Dept. of Bioindustrial Machinery Engineering & Institute for Agricultural Machinery & ICT Convergence, Jeonbuk National University",
                14.5, bold=False, color=SLATE
            )

    # Subtle vertical column dividers
    add_rect(slide, 30.55, 16.0, 0.06, 92.2, fill=BORDER_GRAY)
    add_rect(slide, 60.25, 16.0, 0.06, 92.2, fill=BORDER_GRAY)

    # ═══════════════════════════════════════════════════════════════════════
    # COLUMN 1 (x = 1.5 cm, w = 28.5 cm): Abstract & Intro + Materials & Methods
    # ═══════════════════════════════════════════════════════════════════════
    C1_X, C1_W = 1.5, 28.5

    # ── 1. Introduction (Abstract + AS-IS/TO-BE + Generative Concept + KPIs) ──
    add_section_heading(slide, C1_X, 15.6, C1_W, "Introduction", "서론 및 연구 개념")

    tb_abs = add_textbox(slide, C1_X, 18.2, C1_W, 6.4, line_spacing=1.22, margin_cm=(0.12, 0.04, 0.12, 0.04))
    p = tb_abs.text_frame.paragraphs[0]
    p.alignment = PP_ALIGN.JUSTIFY
    p.line_spacing = 1.22
    set_run(
        p.add_run(),
        "신선 농산물(사과 등) 유통은 수확–APC 선별·저장–콜드체인 운송–판매처로 이어지는 다단계 공정을 거치며, "
        "미세 온도 이탈과 하역·운송 중 충격이 시간 축을 따라 누적되어 품질 저하와 폐기 손실을 유발한다. "
        "기존 정적 QR 코드는 수확 시점 정보만 고정 저장해 유통 중 변화의 ",
        14.6, bold=False, color=INK
    )
    set_run(p.add_run(), "‘시계열 사각지대(Blind Spot)’", 14.6, bold=True, color=CRIMSON)
    set_run(
        p.add_run(),
        "를 해결하지 못한다. 본 연구는 자체 제작한 사과 모형 IoT 센서 포드(v24), 다이나믹 QR(v3, A00~D10), "
        "클라우드 시계열 디지털 트윈을 통합해 ",
        14.6, bold=False, color=INK
    )
    set_run(p.add_run(), "일(공급망)·시간(환경/주행)·밀리초(400Hz 충격) 3-타임스케일 시계열 이력", 14.6, bold=True, color=NAVY)
    set_run(p.add_run(), "을 정밀 교정·시각화하는 통합 플랫폼을 구축·실증하였다.", 14.6, bold=False, color=INK)

    # Compact AS-IS vs TO-BE comparison cards (fills previous whitespace cleanly!)
    cw2 = (C1_W - 0.5) / 2.0
    for idx_c, (ctitle, ccol, cbg, bullets) in enumerate([
        ("기존 정적 QR 한계 (AS-IS)", CRIMSON, BG_RED,
         ["인쇄 시점 고정 정보 → 유통 변화 미반영", "온도 이탈·충격 시점 및 공간 특정 불가"]),
        ("본 연구 통합 해법 (TO-BE)", EMERALD, BG_GREEN,
         ["단일 16자리 LotID 단계별 동적 상태 갱신", "국제표준 교정 + LittleFS 무손실(0%) 복구"]),
    ]):
        bx = C1_X + idx_c * (cw2 + 0.5)
        box = add_rect(slide, bx, 24.85, cw2, 3.65, fill=cbg, line_color=ccol, line_pt=1.1, rounded=True)
        tf = box.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = MSO_ANCHOR.TOP
        tf.margin_left = tf.margin_right = Cm(0.28)
        tf.margin_top = Cm(0.18)
        p1 = tf.paragraphs[0]
        p1.alignment = PP_ALIGN.LEFT
        set_run(p1.add_run(), ctitle, 12.6, bold=True, color=ccol)
        for bl in bullets:
            pb = tf.add_paragraph()
            pb.alignment = PP_ALIGN.LEFT
            pb.space_before = Pt(3)
            set_run(pb.add_run(), "• " + bl, 11.4, bold=False, color=INK)

    # Generative Conceptual Image (16:9 -> 28.5 x 15.6 cm) + 4 Native Editable Overlay Pills
    hero_y, hero_h = 28.85, 15.45
    add_picture_fit(slide, ASSETS / "intro_concept_hero.jpg", C1_X, hero_y, C1_W, hero_h, border=True)

    pills = [
        (C1_X + 0.45, hero_y + 0.35, 7.6, 1.3, "① 산지 수확 (A00 · LotID)", EMERALD),
        (C1_X + 5.7,  hero_y + 13.8, 9.5, 1.3, "② APC 선별·센서 포드 (B10~B13)", TEAL),
        (C1_X + 15.0, hero_y + 0.35, 10.9, 1.3, "③ 클라우드 시계열 디지털 트윈", DARK_NAVY),
        (C1_X + 18.4, hero_y + 13.8, 9.6, 1.3, "④ 소비자 다이나믹 QR (D10)", VIOLET),
    ]
    for px, py, pw, ph, ptxt, pcol in pills:
        sh = add_rect(slide, px, py, pw, ph, fill=pcol, line_color=WHITE, line_pt=1.0, rounded=True)
        sh.adjustments[0] = 0.45
        tf = sh.text_frame
        tf.word_wrap = False
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        set_run(p.add_run(), ptxt, 11.4, bold=True, color=WHITE)

    add_caption(
        slide, C1_X, 44.45, C1_W, 2.0,
        "[생성형 개념도]",
        "물리 공급망(산지→APC→냉장운송→판매)과 클라우드 시계열 디지털 트윈·다이나믹 QR의 양방향 동기화 개념 (AI 생성 이미지 + 편집 가능 벡터 주석).",
        size_pt=12.4
    )

    # 4 Native Editable KPI Cards (y = 46.75 ~ 51.65 cm)
    kpis = [
        ("0.06 °C", "온도 교정 MAE\nEN 12830 Class 0.2", TEAL, BG_BLUE),
        ("0.35 %RH", "Magnus 습도 RMSE\n0°C 외삽 15× 향상", EMERALD, BG_GREEN),
        ("-96.4 %", "MPU6050 6자세\n정적 오차 저감", CRIMSON, BG_RED),
        ("0.0 %", "통신 단절 시\nLittleFS 데이터 유실", DARK_NAVY, BG_SOFT),
    ]
    kw = (C1_W - 0.9) / 4.0
    for i, (val, lbl, col, bg) in enumerate(kpis):
        kx = C1_X + i * (kw + 0.3)
        box = add_rect(slide, kx, 46.7, kw, 4.9, fill=bg, line_color=col, line_pt=1.2, rounded=True)
        tf = box.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf.margin_left = tf.margin_right = Cm(0.08)
        p1 = tf.paragraphs[0]
        p1.alignment = PP_ALIGN.CENTER
        set_run(p1.add_run(), val, 21, bold=True, color=col)
        p2 = tf.add_paragraph()
        p2.alignment = PP_ALIGN.CENTER
        p2.space_before = Pt(3)
        set_run(p2.add_run(), lbl, 11.2, bold=True, color=SLATE)

    # ── 2. Materials & Methods (Visual-First, 100% Native Editable!) ──
    add_section_heading(slide, C1_X, 52.5, C1_W, "Materials & Methods", "재료 및 방법")

    # 2.1 4-Layer Architecture
    add_sub_heading(slide, C1_X, 55.2, C1_W, "• 2.1 4계층 시계열 디지털 트윈 아키텍처")
    layers = [
        ("L1. Edge 센서 포드", TEAL, BG_BLUE, "ESP32-C6 MCU\nSHT45·BH1750\nMPU6050 400Hz\nGPS·LittleFS"),
        ("L2. 통신·자가복구", EMERALD, BG_GREEN, "EC2 MQTT 브로커\n주행5s / 창고30s\nWi-Fi RF 자가복구\n자동 무손실 백필"),
        ("L3. 클라우드 DT", AMBER, BG_AMBER, "AWS RDS MySQL\n16자리 LotID 키\n실시간 보정 적용\nFastAPI 4-in-1"),
        ("L4. 시각화·QR UI", VIOLET, BG_VIOLET, "시계열·GPS 관제\n≥1.8G 충격 경보\n소비자 동적 QR\n과일 도감·이력"),
    ]
    lw, lgap = 6.65, 0.63
    ly, lh = 56.5, 11.0
    for i, (ltitle, lcol, lbg, lbody) in enumerate(layers):
        lx = C1_X + i * (lw + lgap)
        add_rect(slide, lx, ly, lw, lh, fill=lbg, line_color=lcol, line_pt=1.2, rounded=True)
        hdr = add_rect(slide, lx, ly, lw, 2.25, fill=lcol, rounded=True)
        tfh = hdr.text_frame
        tfh.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tfh.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        set_run(p.add_run(), ltitle, 12.2, bold=True, color=WHITE)

        tb = add_textbox(slide, lx + 0.15, ly + 2.45, lw - 0.3, lh - 2.6, line_spacing=1.28, margin_cm=(0.08, 0.08, 0.08, 0.05))
        for j, line in enumerate(lbody.split("\n")):
            p = tb.text_frame.paragraphs[0] if j == 0 else tb.text_frame.add_paragraph()
            p.alignment = PP_ALIGN.LEFT
            p.line_spacing = 1.32
            set_run(p.add_run(), "• " + line, 11.8, bold=(j == 0), color=INK)
        if i < 3:
            add_arrow_right(slide, lx + lw + 0.08, ly + lh / 2 - 0.5, 0.48, 1.0, color=NAVY)

    # 2.2 Apple Sensor Pod v24 CAD & Specs (LEFT-ALIGNED, TOP-ANCHORED!)
    add_sub_heading(slide, C1_X, 68.05, C1_W, "• 2.2 사과 모형 IoT 센서 포드 (v24 Cross-Flow CAD)")
    cad_y = 69.35
    add_picture_fit(slide, ASSETS / "pod_v24_assembly.png", C1_X, cad_y, 8.2, 8.2, border=True)
    add_textbox(slide, C1_X, cad_y + 8.25, 8.2, 1.2, "v24 사과 하우징 조립체", 11.5, True, DARK_NAVY, PP_ALIGN.CENTER)

    add_picture_fit(slide, ASSETS / "pod_v24_section.png", C1_X + 8.55, cad_y, 8.2, 8.2, border=True)
    add_textbox(slide, C1_X + 8.55, cad_y + 8.25, 8.2, 1.2, "SHT45 외기 관통 격벽", 11.5, True, DARK_NAVY, PP_ALIGN.CENTER)

    sp_x, sp_w = C1_X + 17.1, C1_W - 17.1
    sp_box = add_rect(slide, sp_x, cad_y, sp_w, 9.45, fill=BG_SOFT, line_color=BORDER_GRAY, line_pt=1.0, rounded=True)
    specs = [
        ("외형 규격", "실물 사과 Ø82mm (PLA)"),
        ("열분리", "SHT45 Cross-Flow 덕트"),
        ("MCU", "Beetle ESP32-C6"),
        ("환경 센서", "SHT45 · BH1750 조도"),
        ("충격 센서", "MPU6050 (±16G, 400Hz)"),
        ("위치/전원", "GPS · 5000mAh 자석"),
    ]
    tf_sp = sp_box.text_frame
    tf_sp.word_wrap = True
    tf_sp.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf_sp.margin_left = tf_sp.margin_right = Cm(0.32)
    tf_sp.margin_top = tf_sp.margin_bottom = Cm(0.2)
    for idx_s, (k, v) in enumerate(specs):
        p = tf_sp.paragraphs[0] if idx_s == 0 else tf_sp.add_paragraph()
        p.alignment = PP_ALIGN.LEFT
        p.line_spacing = 1.38
        set_run(p.add_run(), f"▪ {k}: ", 12.0, bold=True, color=NAVY)
        set_run(p.add_run(), v, 11.8, bold=False, color=INK)

    # 2.3 Supply Chain v3 (A00~D10) Flowchart + 16-Digit LotID
    add_sub_heading(slide, C1_X, 79.4, C1_W, "• 2.3 공급망 v3 (A00~D10) 분기 타임라인 & 16자리 LotID")
    stages = [
        ("A00~A02\n농가수확·출하", EMERALD, BG_GREEN),
        ("B10~B12\nAPC입고·저장", TEAL, BG_BLUE),
        ("B11 선별\n무색→유색QR", DARK_NAVY, DARK_NAVY),
        ("B13~C11\n출하·유통운송", AMBER, BG_AMBER),
        ("D10 판매\n소비자 조회", VIOLET, BG_VIOLET),
    ]
    sw, sgap = 5.2, 0.62
    sy, sh_h = 80.8, 5.4
    for i, (stxt, scol, sbg) in enumerate(stages):
        sx = C1_X + i * (sw + sgap)
        is_dark = (sbg == DARK_NAVY)
        box = add_rect(slide, sx, sy, sw, sh_h, fill=sbg, line_color=scol, line_pt=1.5, rounded=True)
        tf = box.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf.margin_left = tf.margin_right = Cm(0.08)
        lines = stxt.split("\n")
        p1 = tf.paragraphs[0]
        p1.alignment = PP_ALIGN.CENTER
        set_run(p1.add_run(), lines[0], 12.2, bold=True, color=WHITE if is_dark else scol)
        p2 = tf.add_paragraph()
        p2.alignment = PP_ALIGN.CENTER
        p2.space_before = Pt(2)
        set_run(p2.add_run(), lines[1], 11.0, bold=is_dark, color=RGBColor(0xBA, 0xE6, 0xFD) if is_dark else INK)
        if i < 4:
            add_arrow_right(slide, sx + sw + 0.08, sy + sh_h / 2 - 0.42, 0.46, 0.84, color=SLATE)

    lot_y, lot_h = 86.7, 4.0
    lot_segs = [
        (5, "55632 (5자리)", "원산지 AreaCode", DARK_NAVY),
        (2.5, "07 (2)", "농가 ID", TEAL),
        (3.5, "411 (3자리)", "aT 사과코드", EMERALD),
        (5, "261122 (6자리)", "수확일 YYMMDD", VIOLET),
    ]
    total_units = sum(u for u, _, _, _ in lot_segs)
    cur_x = C1_X
    for u, t1, t2, col in lot_segs:
        seg_w = (C1_W - 0.6) * (u / total_units)
        seg = add_rect(slide, cur_x, lot_y, seg_w, lot_h, fill=col, rounded=True)
        tf = seg.text_frame
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf.margin_left = tf.margin_right = Cm(0.05)
        p1 = tf.paragraphs[0]
        p1.alignment = PP_ALIGN.CENTER
        set_run(p1.add_run(), t1, 12.2, bold=True, color=WHITE)
        p2 = tf.add_paragraph()
        p2.alignment = PP_ALIGN.CENTER
        set_run(p2.add_run(), t2, 10.5, bold=False, color=RGBColor(0xE2, 0xE8, 0xF0))
        cur_x += seg_w + 0.2

    # 2.4 Dual International Standard Calibration Cards (TOP-ANCHORED & LEFT-ALIGNED!)
    add_sub_heading(slide, C1_X, 91.35, C1_W, "• 2.4 국제표준 기반 이중 센서 교정 프로토콜")
    cal_y, cal_h = 92.7, 15.6
    cal_w = (C1_W - 0.5) / 2.0

    c_left = add_rect(slide, C1_X, cal_y, cal_w, cal_h, fill=BG_BLUE, line_color=TEAL, line_pt=1.3, rounded=True)
    tf = c_left.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.TOP
    tf.margin_left = tf.margin_right = Cm(0.35)
    tf.margin_top = Cm(0.45)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.LEFT
    set_run(p.add_run(), "① 항온항습 챔버 교정 (BS EN 12830)", 13.6, bold=True, color=NAVY)
    for line, bld, col in [
        ("• 습도 5스텝(25°C, 40~80% RH) 및 온도 7스텝(-10~50°C) 22.4h 계측", False, INK),
        ("• Magnus Psat 물리-통계 결합 보정식:", True, DARK_NAVY),
        ("  RH_Psat = RH_raw · Psat(T_raw) / Psat(T_cal)", True, TEAL),
        ("• 하우징 자체발열(+2.1~3.5°C) 제거 및 급랭 응답시간 τ90 ≤ 60분 검증", False, SLATE),
    ]:
        p = tf.add_paragraph()
        p.alignment = PP_ALIGN.LEFT
        p.space_before = Pt(7)
        p.line_spacing = 1.24
        set_run(p.add_run(), line, 12.2, bold=bld, color=col)

    c_right = add_rect(slide, C1_X + cal_w + 0.5, cal_y, cal_w, cal_h, fill=BG_GREEN, line_color=EMERALD, line_pt=1.3, rounded=True)
    tf = c_right.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.TOP
    tf.margin_left = tf.margin_right = Cm(0.35)
    tf.margin_top = Cm(0.45)
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.LEFT
    set_run(p.add_run(), "② 가속도 교정 (IEEE 1293 / ASTM D5276)", 13.6, bold=True, color=EMERALD)
    for line, bld, col in [
        ("• 1단계: ±X/Y/Z 6자세 정적 중력 교정으로 칩 고유 Bias·Scale 제거", False, INK),
        ("• 2단계: 5~20 cm 수평 자유낙하 400 Hz 동적 검증:", False, INK),
        ("  a_cal,i = (a_raw,i − b_i) / s_i  |  Peak G ∝ √h", True, EMERALD),
        ("• 비포화 유효 24건 QC (회전 < 250 dps, ±16 G 포화 상한 확인)", False, SLATE),
    ]:
        p = tf.add_paragraph()
        p.alignment = PP_ALIGN.LEFT
        p.space_before = Pt(7)
        p.line_spacing = 1.24
        set_run(p.add_run(), line, 12.2, bold=bld, color=col)

    # ═══════════════════════════════════════════════════════════════════════
    # COLUMN 2 (x = 31.1 cm, w = 28.6 cm): Results (All 3 Timescales + UI)
    # ═══════════════════════════════════════════════════════════════════════
    C2_X, C2_W = 31.1, 28.6
    add_section_heading(slide, C2_X, 15.6, C2_W, "Results", "다중 타임스케일 실측 결과")

    # Fig 1: Climatic Chamber 22.4h
    add_sub_heading(slide, C2_X, 18.2, C2_W, "• 1. 항온항습 챔버 22.4시간 12스텝 시계열 교정 (Meso)")
    add_picture_fit(slide, ASSETS / "fig1_chamber_timeseries.png", C2_X, 19.5, C2_W, 16.9, border=True)
    add_caption(
        slide, C2_X, 36.55, C2_W, 4.1,
        "[Fig. 1]",
        "carrier-c6-03 12스텝 시계열(16,160샘플). 자체발열(+2.11°C)을 1차 보정식(y=0.9996x−2.1382)으로 제거해 "
        "0~50°C MAE 0.06°C(EN 12830 Class 0.2), 급랭 τ90=29.3분(≤60분 합격) 달성. Magnus Psat 결합 보정으로 습도 RMSE 8.74→0.35% RH(0°C 외삽 15배 향상).",
        size_pt=12.8
    )

    # Fig 2: 400Hz Impact Waveforms + Peak G vs sqrt(h)
    add_sub_heading(slide, C2_X, 41.1, C2_W, "• 2. 400 Hz 자유낙하 충격 파형 및 동적 검증 (Micro)")
    add_picture_fit(slide, ASSETS / "fig2_impact_400hz_validation.png", C2_X, 42.4, C2_W, 13.0, border=True)
    add_caption(
        slide, C2_X, 55.55, C2_W, 3.9,
        "[Fig. 2]",
        "(A) 5~20 cm 자유낙하 400 Hz 시계열 파형에서 무중력 구간(75~184 ms)과 충돌 피크(3.5~15.1 G)를 ms 해상도로 포착. "
        "(B) IEEE 1293 정적 RMSE 35.85→1.28 mg(−96.4%) 개선 후 Peak G vs √h 선형성 R²=0.9492, CV 4.1~6.7%(10~20 cm) 입증.",
        size_pt=12.8
    )

    # Fig 3: Field Driving Spatio-Temporal Telemetry
    add_sub_heading(slide, C2_X, 59.9, C2_W, "• 3. 실차 운송 3시간 39분 시계열 & GPS 충격 매핑")
    add_picture_fit(slide, ASSETS / "fig3_driving_telemetry_spatiotemporal.png", C2_X, 61.2, C2_W, 14.8, border=True)
    add_caption(
        slide, C2_X, 76.15, C2_W, 3.6,
        "[Fig. 3]",
        "2026-10-11 실차 647건(GPS 646점). 내부 온도(24.8~32.1°C)·습도(36.6~58.8%)·속도(최고 77.7 km/h)·충격(최대 6.88 G)을 시간축으로 동기화하고 "
        "GPS 궤적 위 ≥1.8 G 충격 좌표를 비례 원으로 중첩해 취약 도로 구간을 즉시 식별.",
        size_pt=12.8
    )

    # Fig 4: Latest 2026 4-in-1 Unified Portal UI (Control Dashboard + Consumer Route UI) + Lossless Recovery Table
    add_sub_heading(slide, C2_X, 80.1, C2_W, "• 4. 최신 2026 통합 포털 UI 및 실차 무손실 복원")
    ui_y = 81.4

    # Top row: Side-by-side latest 2026 Portal captures (both independently editable pictures!)
    add_picture_fit(slide, ASSETS / "dashboard_2026_control.png", C2_X, ui_y, 16.0, 14.8, border=True)
    add_picture_fit(slide, ASSETS / "dashboard_2026_consumer_map.png", C2_X + 16.35, ui_y, 12.25, 14.8, border=True)

    add_caption(
        slide, C2_X, ui_y + 14.95, C2_W, 2.3,
        "[Fig. 4]",
        "최신 2026 FastAPI+WebSocket 4-in-1 통합 포털 실구동 화면. (좌) 실시간 차량 관제 대시보드(KPI·GPS 궤적·조도·충격·온습도), "
        "(우) 소비자 다이나믹 QR ‘사과 안심 이력’ 및 1·2구간 이동 경로·온도·충격 검증 UI.",
        size_pt=12.2
    )

    # Bottom row (y = 98.8 ~ 108.4 cm): Left = Dynamic QR State Card, Right = Multi-Trip Lossless Table
    bot_y = ui_y + 17.4
    bot_h = 9.55

    # Left: Dynamic QR State Transition Card
    lq_w = 13.4
    add_rect(slide, C2_X, bot_y, lq_w, bot_h, fill=BG_SOFT, line_color=BORDER_GRAY, line_pt=1.0, rounded=True)
    add_textbox(slide, C2_X + 0.25, bot_y + 0.18, lq_w - 0.5, 1.2, "다이나믹 QR 단계별 상태 전이", 13.0, True, NAVY)

    qstates = [
        ("무색 QR\nA00~B10", RGBColor(0xE2, 0xE8, 0xF0), SLATE, INK),
        ("A등급\n특(청)", BG_BLUE, TEAL, TEAL),
        ("B등급\n상(녹)", BG_GREEN, EMERALD, EMERALD),
        ("C등급\n보통", BG_AMBER, AMBER, AMBER),
    ]
    qbw = (lq_w - 1.1) / 4.0
    for i, (qtxt, qbg, qbd, qfg) in enumerate(qstates):
        qx = C2_X + 0.25 + i * (qbw + 0.2)
        qb = add_rect(slide, qx, bot_y + 1.55, qbw, 3.25, fill=qbg, line_color=qbd, line_pt=1.2, rounded=True)
        tf = qb.text_frame
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf.margin_left = tf.margin_right = Cm(0.03)
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        set_run(p.add_run(), qtxt, 10.4, bold=True, color=qfg)

    add_textbox(
        slide, C2_X + 0.25, bot_y + 5.05, lq_w - 0.5, 4.3,
        "APC 선별(B11) 시 동일 16자리 LotID가 등급별 유색 QR로 자동 분기되며, "
        "3구간 운송·창고 시계열 이력이 소비자 웹에 실시간 반영됨.",
        size_pt=11.4, color=SLATE, line_spacing=1.22
    )

    # Right: Native Editable PowerPoint Table (Multi-Trip Lossless Recovery)
    rx, rw = C2_X + lq_w + 0.45, C2_W - lq_w - 0.45
    add_textbox(slide, rx, bot_y, rw, 1.2, "다회차 실차 LittleFS 무손실 복원 요약", 13.0, True, NAVY)
    tbl_shape = slide.shapes.add_table(4, 4, Cm(rx), Cm(bot_y + 1.3), Cm(rw), Cm(6.7))
    tbl = tbl_shape.table
    for ci, cw in enumerate([3.5, 3.8, 4.4, 3.05]):
        tbl.columns[ci].width = Cm(cw)

    rows_data = [
        ["실증 회차", "레코드(GPS)", "충격(≥1.8G)", "유실률"],
        ["10/11 주간", "647 (646)", "5회 (6.88G)", "0.0%"],
        ["10/16 02호", "484 (277)", "65회 (5.41G)", "0.0%"],
        ["10/18 04호", "395 (331)", "17회 (3.01G)", "0.0%"],
    ]
    for ri, row in enumerate(rows_data):
        for ci, val in enumerate(row):
            cell = tbl.cell(ri, ci)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            cell.fill.fore_color.rgb = NAVY if ri == 0 else (WHITE if ri % 2 == 1 else BG_SOFT)
            tf = cell.text_frame
            tf.margin_left = tf.margin_right = Cm(0.06)
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER
            col_txt = WHITE if ri == 0 else (EMERALD if ci == 3 else INK)
            set_run(p.add_run(), val, 11.2 if ri == 0 else 10.8, bold=(ri == 0 or ci in (0, 3)), color=col_txt)

    add_textbox(
        slide, rx, bot_y + 8.15, rw, 1.4,
        "• Wi-Fi 단절 시 RF 자가복구 + 자동 백필로 3회 모두 유실 0.0% 입증.",
        size_pt=10.8, color=DARK_NAVY, line_spacing=1.15
    )

    # ═══════════════════════════════════════════════════════════════════════
    # COLUMN 3 (x = 60.8 cm, w = 27.7 cm): Discussion + Conclusions + Refs + Ack
    # ═══════════════════════════════════════════════════════════════════════
    C3_X, C3_W = 60.8, 27.7

    # ── 4. Discussion ──
    add_section_heading(slide, C3_X, 15.6, C3_W, "Discussion", "고찰 및 품질 예측 전망")

    add_sub_heading(slide, C3_X, 18.2, C3_W, "• 1. 교정·복구 정량 개선율 및 플랫폼 역량 비교")
    add_picture_fit(slide, ASSETS / "fig4_discussion_error_and_radar.png", C3_X, 19.5, C3_W, 12.6, border=True)
    add_caption(
        slide, C3_X, 32.25, C3_W, 3.6,
        "[Fig. 5]",
        "(A) 물리 기반 교정(Magnus Psat, IEEE 1293)과 LittleFS 백필 결합으로 전 항목 오차·유실을 96.0~100.0% 저감. "
        "(B) 기존 정적 QR 대비 시계열 환경 가시성·충격 감지·공정 분기 추적성에서 압도적 우위 확인.",
        size_pt=12.8
    )

    add_sub_heading(slide, C3_X, 36.2, C3_W, "• 2. 시계열 동적 잔존유통기한(Dynamic Shelf-Life) 모델")
    add_picture_fit(slide, ASSETS / "fig5_discussion_shelflife_curve.png", C3_X, 37.5, C3_W, 10.2, border=True)
    add_caption(
        slide, C3_X, 47.85, C3_W, 3.6,
        "[Fig. 6]",
        "누적 온도·충격 시계열을 Arrhenius·VPD 모델에 연동 시 온도 이탈(+10°C)+충격(5.4G) 로트의 "
        "유통기한 단축(D+14일+ → D+7.6일)을 조기 예측해 우선 출하·동적 가격 조정·폐기 손실 저감 가능.",
        size_pt=12.8
    )

    # 3 Native Editable Future Roadmap Cards (TOP-ANCHORED & LEFT-ALIGNED!)
    road_y, road_h = 51.8, 9.9
    rw3 = (C3_W - 0.6) / 3.0
    roads = [
        ("① 습도 오프셋 확정", TEAL, BG_BLUE, "2·3호기 수증기압은 1.5% 내 일치하나 저습 절편(−27% RH) 원인을 외부 표준계 대조로 확정 후 펌웨어 반영."),
        ("② ISTA 1A 포장 실증", AMBER, BG_AMBER, "검증된 400 Hz 포드를 사과 포장 박스에 탑재해 6면·1각 낙하 방향별 충격 전달률 및 타박상 임계치 규명."),
        ("③ AI 신선도 QR 연동", VIOLET, BG_VIOLET, "누적 온도·VPD·충격량 시계열을 소비자 다이나믹 QR의 ‘실시간 잔여일’ 지표로 자동 시각화 확장."),
    ]
    for i, (rtitle, rcol, rbg, rbody) in enumerate(roads):
        rx3 = C3_X + i * (rw3 + 0.3)
        rc = add_rect(slide, rx3, road_y, rw3, road_h, fill=rbg, line_color=rcol, line_pt=1.2, rounded=True)
        tf = rc.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = MSO_ANCHOR.TOP
        tf.margin_left = tf.margin_right = Cm(0.28)
        tf.margin_top = Cm(0.35)
        p1 = tf.paragraphs[0]
        p1.alignment = PP_ALIGN.LEFT
        set_run(p1.add_run(), rtitle, 12.8, bold=True, color=rcol)
        p2 = tf.add_paragraph()
        p2.alignment = PP_ALIGN.LEFT
        p2.space_before = Pt(5)
        p2.line_spacing = 1.24
        set_run(p2.add_run(), rbody, 11.6, bold=False, color=INK)

    # ── 5. Conclusions (LEFT-ALIGNED, generous balanced spacing!) ──
    add_section_heading(slide, C3_X, 62.7, C3_W, "Conclusions", "결론")
    concs = [
        ("1. 3-타임스케일 시계열 시각화 체계 구현", EMERALD, BG_GREEN,
         "공급망(일~주)·환경/주행(분~시간)·충격(400 Hz ms) 이력을 단일 16자리 LotID로 통합 시각화해 신선 물류 사각지대를 해소하였다."),
        ("2. 국제표준 교정 및 무손실 계측 신뢰성 입증", TEAL, BG_BLUE,
         "온도 MAE 0.06°C, 습도 RMSE 0.35% RH, 가속도 RMSE 1.28 mg(−96.4%), 실차 유실률 0.0%를 달성해 저비용 IoT의 학술적 신뢰도를 확보하였다."),
        ("3. 동적 품질관리 및 소비자 투명성 확장 기반 확립", VIOLET, BG_VIOLET,
         "다이나믹 QR과 시계열 디지털 트윈 결합으로 유통 주체 의사결정 고도화 및 소비자 신뢰 기반 콜드체인 혁신 가능성을 제시하였다."),
    ]
    cy = 65.5
    for ctitle, ccol, cbg, cbody in concs:
        cb = add_rect(slide, C3_X, cy, C3_W, 5.85, fill=cbg, line_color=ccol, line_pt=1.2, rounded=True)
        tf = cb.text_frame
        tf.word_wrap = True
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        tf.margin_left = tf.margin_right = Cm(0.4)
        p1 = tf.paragraphs[0]
        p1.alignment = PP_ALIGN.LEFT
        set_run(p1.add_run(), ctitle, 14.6, bold=True, color=ccol)
        p2 = tf.add_paragraph()
        p2.alignment = PP_ALIGN.LEFT
        p2.space_before = Pt(4)
        p2.line_spacing = 1.24
        set_run(p2.add_run(), cbody, 13.0, bold=False, color=INK)
        cy += 6.25

    # ── 6. References ──
    add_section_heading(slide, C3_X, 84.8, C3_W, "References", "참고문헌")
    refs = [
        "1. BS EN 12830:2018. Temperature recorders for the transport, storage and distribution of temperature sensitive goods.",
        "2. IEEE Std 1293 / ISO 16063-16. Standard specification format guide and test procedure for linear accelerometers.",
        "3. ASTM D5276 & ISTA 1A/2A. Standard test method for drop test of loaded containers by free fall.",
        "4. Dey, S. et al. (2021). FoodSQRBlock: Digitizing Food Production and the Supply Chain with Cloud QR. Sustainability, 13, 3486.",
        "5. Han, S. M., Lee, H. E., Ryu, D. S., & Kim, S. M. (2025/2026). Dynamic QR Code & Digital Twin for Fresh Produce Supply Chain. KSHS Conf. Proc.",
    ]
    tb_ref = add_textbox(slide, C3_X, 87.55, C3_W, 11.4, line_spacing=1.24, margin_cm=(0.15, 0.05, 0.15, 0.05))
    for i, rline in enumerate(refs):
        p = tb_ref.text_frame.paragraphs[0] if i == 0 else tb_ref.text_frame.add_paragraph()
        p.alignment = PP_ALIGN.LEFT
        p.space_after = Pt(5)
        p.line_spacing = 1.22
        set_run(p.add_run(), rline, 13.2, bold=False, color=SLATE)

    # ── 7. Acknowledgement ──
    add_section_heading(slide, C3_X, 99.6, C3_W, "Acknowledgement", "사사")
    tb_ack = add_textbox(slide, C3_X, 102.35, C3_W, 5.9, line_spacing=1.32, margin_cm=(0.15, 0.1, 0.15, 0.05))
    p = tb_ack.text_frame.paragraphs[0]
    p.alignment = PP_ALIGN.LEFT
    p.line_spacing = 1.32
    set_run(
        p.add_run(),
        "본 연구는 농촌진흥청 연구개발사업(과제번호: PJ017108) 및 과학기술정보통신부·한국산업기술진흥협회(KOITA) 계약정원제 지원사업의 지원으로 수행되었습니다.\n"
        "This work was supported by Project No. PJ017108 (Rural Development Administration, Korea) and MSIT/KOITA.",
        13.8, bold=False, color=INK
    )

    prs.save(str(OUT_PPTX))
    print("Saved polished editable PPTX:", OUT_PPTX)


if __name__ == "__main__":
    build_poster()
