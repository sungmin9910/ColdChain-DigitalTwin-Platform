"""
Generate a 100% natively editable Korean version of the KSHS 2026 Fall v6 poster
(KSHS2026Fall_DQRC_App_v6_Visualized_Editable_KR.pptx) directly from the user's
exact KSHS 2026 Fall template (KSHS2026Fall_DQRC App_v5_hsm.pptx).

Preserves 100% of the user's template geometry (90 x 110 cm), logos, badge,
navy bars, real hardware/field photos (Figures 2, 4, 5, and 7a), and visual
upgrades from v6 while translating all headings, prose, diagrams, tables,
captions, and the climatic chamber figure (fig1_chamber_timeseries.png) into
natural, publication-grade Korean.
"""
from io import BytesIO
from pathlib import Path
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.oxml import parse_xml
from pptx.util import Cm, Pt

OUT_DIR = Path(__file__).resolve().parents[1]
ASSETS = OUT_DIR / "assets"
SRC_V5 = OUT_DIR / "KSHS2026Fall_DQRC App_v5_hsm.pptx"
OUT_V6_KR = OUT_DIR / "KSHS2026Fall_DQRC_App_v6_Visualized_Editable_KR.pptx"

FONT_KR = "맑은 고딕"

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


def set_ea_font(run, font_name):
    """Set Latin, East Asian (ea), and Complex Script font names for PowerPoint reliability."""
    run.font.name = font_name
    rPr = run._r.get_or_add_rPr()
    for tag in ("a:latin", "a:ea", "a:cs"):
        el = rPr.find(qn(tag))
        if el is None:
            el = parse_xml(f'<{tag} xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" typeface="{font_name}"/>')
            rPr.append(el)
        else:
            el.set("typeface", font_name)


def set_run(run, text, size_pt, bold=False, color=BLACK, font=FONT_KR, superscript=False):
    run.text = text
    set_ea_font(run, font)
    run.font.size = Pt(size_pt)
    run.font.bold = bold
    run.font.color.rgb = color
    if superscript:
        rPr = run._r.get_or_add_rPr()
        rPr.set("baseline", "30000")


def strip_bullets(p):
    """Remove inherited PowerPoint XML bullets/indentation so manual bullets render cleanly."""
    pPr = p._p.get_or_add_pPr()
    for tag in ("a:buChar", "a:buAutoNum", "a:buFont", "a:buSzPct", "a:buClr", "a:buNone"):
        el = pPr.find(qn(tag))
        if el is not None:
            pPr.remove(el)
    pPr.set("marL", "0")
    pPr.set("indent", "0")
    pPr.append(parse_xml('<a:buNone xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"/>'))


def set_section_title(shape, title_text, size_pt=40, color=BLACK):
    tf = shape.text_frame
    tf.clear()
    tf.word_wrap = False
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    strip_bullets(p)
    p.alignment = PP_ALIGN.CENTER
    set_run(p.add_run(), title_text, size_pt, bold=True, color=color, font=FONT_KR)


def set_heading_and_bullets(shape, heading, bullets, heading_pt=21.5, body_pt=17.0,
                            heading_color=NAVY, line_spacing=1.14, space_before_pt=3.5):
    """Replace an existing shape's text with a bold Korean subheading and clean bullet lines."""
    tf = shape.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.TOP
    tf.margin_left = Cm(0.06)
    tf.margin_right = Cm(0.06)
    tf.margin_top = Cm(0.02)
    tf.margin_bottom = Cm(0.02)

    p0 = tf.paragraphs[0]
    strip_bullets(p0)
    p0.alignment = PP_ALIGN.LEFT
    p0.line_spacing = 1.12
    set_run(p0.add_run(), heading, heading_pt, bold=True, color=heading_color, font=FONT_KR)

    for item in bullets:
        p = tf.add_paragraph()
        strip_bullets(p)
        p.alignment = PP_ALIGN.LEFT
        p.space_before = Pt(space_before_pt)
        p.line_spacing = line_spacing
        if isinstance(item, tuple):
            lead, rest = item
            set_run(p.add_run(), "• " + lead, body_pt, bold=True, color=BLACK, font=FONT_KR)
            set_run(p.add_run(), rest, body_pt, bold=False, color=BLACK, font=FONT_KR)
        else:
            set_run(p.add_run(), "• " + item, body_pt, bold=False, color=BLACK, font=FONT_KR)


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
                font=FONT_KR, margin_cm=(0.08, 0.04, 0.08, 0.04)):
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
        strip_bullets(p)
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


def replace_caption_recursive(shape, match_substr, new_caption, size_pt=13.0):
    """Find a caption textbox inside a GroupShape containing match_substr and replace it cleanly in Korean."""
    if shape.has_text_frame:
        full_t = shape.text_frame.text
        if match_substr in full_t:
            tf = shape.text_frame
            tf.clear()
            tf.word_wrap = True
            p = tf.paragraphs[0]
            strip_bullets(p)
            p.alignment = PP_ALIGN.LEFT
            p.line_spacing = 1.15
            set_run(p.add_run(), new_caption, size_pt, bold=True, color=BLACK, font=FONT_KR)
            return True
    if hasattr(shape, "shapes"):
        for sub in shape.shapes:
            if replace_caption_recursive(sub, match_substr, new_caption, size_pt=size_pt):
                return True
    return False


def update_sublabel_font_recursive(shape, font_name=FONT_KR):
    """Ensure (a), (b), (c), (d) sublabels inside preserved groups use a clean installed font."""
    if shape.has_text_frame:
        txt = shape.text_frame.text.strip()
        if txt in ("(a)", "(b)", "(c)", "(d)", "…"):
            for p in shape.text_frame.paragraphs:
                for r in p.runs:
                    set_ea_font(r, font_name)
    if hasattr(shape, "shapes"):
        for sub in shape.shapes:
            update_sublabel_font_recursive(sub, font_name=font_name)


def upgrade_v5_kr():
    prs = Presentation(str(SRC_V5))
    slide = prs.slides[0]
    shapes = list(slide.shapes)

    # Extract user's real phone-scanning photo (a) from Group 36 (sub 8) BEFORE deleting Group 36
    phone_scan_blob = None
    g36 = shapes[36]
    if len(g36.shapes) > 8 and hasattr(g36.shapes[8], "image"):
        phone_scan_blob = g36.shapes[8].image.blob

    # Map key shapes by index before removing replaced shapes
    sh_header = shapes[0]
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

    # Remove replaced shapes + ACKNOWLEDGEMENT (15, 16) matching v6 layout
    for idx in [36, 35, 31, 22, 16, 15]:
        remove_shape(shapes[idx])

    # ═══════════════════════════════════════════════════════════════════════
    # HEADER: Korean Title, Authors & Affiliations (Preserves JBNU & KSHS logos)
    # ═══════════════════════════════════════════════════════════════════════
    sh_header.left = Cm(16.2)
    sh_header.top = Cm(1.35)
    sh_header.width = Cm(63.8)
    sh_header.height = Cm(13.2)
    tf_h = sh_header.text_frame
    tf_h.clear()
    tf_h.word_wrap = True
    tf_h.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf_h.margin_left = tf_h.margin_right = Cm(0.2)
    tf_h.margin_top = tf_h.margin_bottom = Cm(0.05)

    p_t1 = tf_h.paragraphs[0]
    strip_bullets(p_t1)
    p_t1.alignment = PP_ALIGN.CENTER
    p_t1.line_spacing = 1.08
    set_run(p_t1.add_run(), "실시간 수확후 공급망 모니터링을 위한", 48, bold=True, color=BLACK)

    p_t2 = tf_h.add_paragraph()
    strip_bullets(p_t2)
    p_t2.alignment = PP_ALIGN.CENTER
    p_t2.line_spacing = 1.08
    p_t2.space_after = Pt(12)
    set_run(p_t2.add_run(), "다이나믹 QR 코드 및 디지털 트윈 기술 활용", 48, bold=True, color=BLACK)

    p_auth = tf_h.add_paragraph()
    strip_bullets(p_auth)
    p_auth.alignment = PP_ALIGN.CENTER
    p_auth.space_after = Pt(10)
    authors = [
        ("한성민", "1"),
        (", 이효은", "1"),
        (", 임수연", "2"),
        (", 유동수", "3"),
        (", 김성민", "1,3*"),
    ]
    for name_part, sup in authors:
        set_run(p_auth.add_run(), name_part, 32, bold=True, color=BLACK)
        set_run(p_auth.add_run(), sup, 24, bold=False, color=BLACK, superscript=True)

    affs = [
        ("1", "전북대학교 대학원 농용기계공학과 (전북특별자치도 전주시 54896)"),
        ("2", "농촌진흥청 국립원예특작과학원 (전북특별자치도 완주군 55365)"),
        ("3", "전북대학교 농기계·ICT융합연구소 (전북특별자치도 전주시 54896)"),
    ]
    for idx_a, (sup, aff_txt) in enumerate(affs):
        pa = tf_h.add_paragraph()
        strip_bullets(pa)
        pa.alignment = PP_ALIGN.CENTER
        pa.line_spacing = 1.12
        set_run(pa.add_run(), sup, 20, bold=False, color=SLATE, superscript=True)
        set_run(pa.add_run(), aff_txt, 24, bold=False, color=SLATE)

    # ═══════════════════════════════════════════════════════════════════════
    # COLUMN 1 (x = 1.8 cm, w = 27.3 cm): 초록 + 서론(생성형 개념도) + 연구 목적
    # ═══════════════════════════════════════════════════════════════════════
    C1_X, C1_W = 1.8, 27.3

    # 1. 초록 (ABSTRACT)
    sh_abs_hdr.left, sh_abs_hdr.top, sh_abs_hdr.width, sh_abs_hdr.height = Cm(C1_X), Cm(16.4), Cm(C1_W), Cm(2.3)
    set_section_title(sh_abs_hdr, "초록 (ABSTRACT)", size_pt=38)

    sh_abs_body.left, sh_abs_body.top, sh_abs_body.width, sh_abs_body.height = Cm(C1_X), Cm(19.1), Cm(C1_W), Cm(26.2)
    tf_abs = sh_abs_body.text_frame
    tf_abs.clear()
    tf_abs.word_wrap = True
    tf_abs.vertical_anchor = MSO_ANCHOR.TOP
    tf_abs.margin_left = tf_abs.margin_right = Cm(0.08)
    tf_abs.margin_top = tf_abs.margin_bottom = Cm(0.04)

    p_abs = tf_abs.paragraphs[0]
    strip_bullets(p_abs)
    p_abs.alignment = PP_ALIGN.JUSTIFY
    p_abs.line_spacing = 1.28
    set_run(
        p_abs.add_run(),
        "신선 농산물 공급망은 수확, 농산물산지유통센터(APC) 선별·등급화, 출하, 운송 및 소비에 이르는 복합적·다단계 공정으로 구성된다. "
        "그러나 각 단계 간 정보 단절로 인해 효율적인 물류 이력추적과 공급망 가시성 확보에 오랜 한계가 존재해 왔다. "
        "본 연구는 기존 다이나믹 QR(DQR) 플랫폼 설계를 확장하여, DQR 코드와 디지털 트윈(DT) 기술을 실증적으로 통합한 실시간 수확후 공급망 모니터링 시스템 및 DT 대시보드를 구축하였다. "
        "제안된 프레임워크는 과실형 디지털 트윈(FDT) 센서 장치, 주요 거점용 DQR 스캐너 단말기, 그리고 공급망 참여자 맞춤형 클라우드 데이터베이스(DB) 대시보드를 유기적으로 연계한다. "
        "FDT 장치는 과실 형상 하우징 내부에 마이크로컨트롤러, 온·습도, 조도, 가속도 및 GPS 모듈을 통합하고, 통신 음영지역 대응을 위한 오프라인 메모리 버퍼링과 이중 전원 관리 기술을 적용하였다. "
        "주요 거점에 배치된 DQR 스캐너 단말기는 라벨 정보를 클라우드 DB와 실시간 동기화한다. "
        "이를 통해 산지 DQR 등록, APC 및 물류 거점 입·출고 동기화, 운송 중 환경·충격·GPS 경로 계측에 이르는 전 주기 데이터 연속성을 확보하였으며, 클라우드 통합 DT 대시보드로 참여자 맞춤형 실시간 환경 및 경로 정보를 동적 시각화하였다. "
        "결과적으로 DQR 라벨, FDT 장치, 스캐너 단말기의 결합은 실시간 수확후 콜드체인 모니터링을 위한 현장 친화적 해법을 제시하며, 정보 단절을 해소해 생산자·유통인·소비자 간 투명성과 신뢰를 제고하고 스마트 APC 및 농산물 물류 분야의 디지털 트윈 확산 기반을 마련하였다.",
        19.4, bold=False, color=BLACK
    )

    p_kw = tf_abs.add_paragraph()
    strip_bullets(p_kw)
    p_kw.alignment = PP_ALIGN.LEFT
    p_kw.space_before = Pt(14)
    p_kw.line_spacing = 1.24
    set_run(p_kw.add_run(), "핵심어: ", 18.8, bold=True, color=NAVY)
    set_run(
        p_kw.add_run(),
        "다이나믹 QR 코드, 디지털 트윈, 과실형 디지털 트윈(FDT), 수확후 공급망, 콜드체인 모니터링, 스마트 APC",
        18.8, bold=False, color=BLACK
    )

    # 2. 서론 (INTRODUCTION)
    sh_intro_hdr.left, sh_intro_hdr.top, sh_intro_hdr.width, sh_intro_hdr.height = Cm(C1_X), Cm(46.0), Cm(C1_W), Cm(2.3)
    set_section_title(sh_intro_hdr, "서론 (INTRODUCTION)", size_pt=38)

    sh_intro_lim.left, sh_intro_lim.top, sh_intro_lim.width, sh_intro_lim.height = Cm(C1_X), Cm(48.6), Cm(C1_W), Cm(5.4)
    set_heading_and_bullets(
        sh_intro_lim,
        "현행 수확후 공급망의 한계",
        [
            ("다단계 공정 복잡성: ", "수확·APC 선별·운송·소비에 이르는 복합 유통 단계로 구성됨."),
            ("정보 단절 문제: ", "단계별 데이터 사일로로 전 주기 이력추적과 가시성 확보가 어려움."),
        ],
        heading_pt=21.2, body_pt=17.4, heading_color=NAVY, line_spacing=1.20, space_before_pt=4.0
    )

    sh_intro_cont.left, sh_intro_cont.top, sh_intro_cont.width, sh_intro_cont.height = Cm(C1_X), Cm(54.2), Cm(C1_W), Cm(5.4)
    set_heading_and_bullets(
        sh_intro_cont,
        "공급망 전반의 데이터 연속성",
        [
            ("통합 DQR·DT 플랫폼: ", "다이나믹 QR과 디지털 트윈으로 물류 현장과 클라우드 DB를 실시간 연계."),
            ("전 주기 이력 동기화: ", "수확·APC·운송·소비 전 단계의 연속 데이터를 끊김 없이 통합 동기화."),
        ],
        heading_pt=21.2, body_pt=17.4, heading_color=NAVY, line_spacing=1.20, space_before_pt=4.0
    )

    # 그림 1: 생성형 개념도 + 한국어 벡터 라벨
    hero_y, hero_h = 59.9, 15.3
    add_picture_fit(slide, ASSETS / "intro_concept_hero.jpg", C1_X, hero_y, C1_W, hero_h, border=True)

    pills = [
        (C1_X + 0.35, hero_y + 0.35, 6.2, 1.3, "① 농가 수확 (A00)", EMERALD),
        (C1_X + 5.2,  hero_y + 13.65, 8.2, 1.3, "② APC 선별 · FDT 포드", TEAL),
        (C1_X + 14.3, hero_y + 0.35, 10.6, 1.3, "③ 클라우드 시계열 디지털 트윈", DARK_NAVY),
        (C1_X + 18.2, hero_y + 13.65, 8.7, 1.3, "④ 판매 · 소비자 DQR", VIOLET),
    ]
    for px, py, pw, ph, ptxt, pcol in pills:
        sh = add_rect(slide, px, py, pw, ph, fill=pcol, line_color=WHITE, line_pt=1.0, rounded=True)
        sh.adjustments[0] = 0.45
        tf = sh.text_frame
        tf.word_wrap = False
        tf.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tf.paragraphs[0]
        strip_bullets(p)
        p.alignment = PP_ALIGN.CENTER
        set_run(p.add_run(), ptxt, 11.4, bold=True, color=WHITE)

    add_textbox(
        slide, C1_X, 75.35, C1_W, 2.35,
        "그림 1. DQR 및 FDT 기반 농가–소비자 전 주기 시계열 데이터 연속성 개념도 (생성형 일러스트레이션).",
        size_pt=13.5, bold=True, color=BLACK, line_spacing=1.18
    )

    # 다중 타임스케일 콜드체인 데이터 연속성 (3-Timescale Strip)
    ts_y, ts_h = 78.1, 13.4
    add_textbox(slide, C1_X, ts_y, C1_W, 1.35, "다중 타임스케일 콜드체인 데이터 연속성 (시계열 시각화)", 18.0, True, NAVY)
    tcards = [
        ("거시 (일–주)", "공급망 생애주기", "농가(A00)→APC(A10–A15)→판매(A16)\n통합 16자리 LotID · 등급별 DQR\n전 단계 입·출고 DB 자동 귀속", TEAL, BG_BLUE),
        ("중시 (분–시간)", "온습도·주행 프로파일", "22.4h 항온항습 챔버 (EN 12830)\n3.6h 실차 온·습도 및 GPS 경로\n온도 MAE 0.06°C · 습도 0.35% RH", EMERALD, BG_GREEN),
        ("실시간 (초)", "운송 중 이벤트 경보", "3축 충격(≥1.8G) · 개방 조도 경보\n5초 클라우드 동기화 · RF 자가복구\nLittleFS 백필 (데이터 유실 0.0%)", CRIMSON, RGBColor(0xFE, 0xF2, 0xF2)),
    ]
    tcw = (C1_W - 0.6) / 3.0
    for i, (t1, t2, t3, col, bg) in enumerate(tcards):
        tx = C1_X + i * (tcw + 0.3)
        add_rect(slide, tx, ts_y + 1.55, tcw, ts_h - 1.6, fill=bg, line_color=col, line_pt=1.3, rounded=True)
        hdr = add_rect(slide, tx, ts_y + 1.55, tcw, 2.25, fill=col, rounded=True)
        tfh = hdr.text_frame
        tfh.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = tfh.paragraphs[0]
        strip_bullets(p)
        p.alignment = PP_ALIGN.CENTER
        set_run(p.add_run(), t1, 14.0, bold=True, color=WHITE)

        tb = add_textbox(slide, tx + 0.14, ts_y + 4.05, tcw - 0.28, ts_h - 4.2, margin_cm=(0.10, 0.08, 0.10, 0.04))
        p1 = tb.text_frame.paragraphs[0]
        strip_bullets(p1)
        p1.alignment = PP_ALIGN.LEFT
        set_run(p1.add_run(), t2, 14.2, bold=True, color=col)
        for line in t3.split("\n"):
            p2 = tb.text_frame.add_paragraph()
            strip_bullets(p2)
            p2.alignment = PP_ALIGN.LEFT
            p2.space_before = Pt(7)
            p2.line_spacing = 1.28
            set_run(p2.add_run(), "• " + line, 12.6, bold=False, color=BLACK)

    # 3. 연구 목적 (OBJECTIVES)
    sh_obj_hdr.left, sh_obj_hdr.top, sh_obj_hdr.width, sh_obj_hdr.height = Cm(C1_X), Cm(92.4), Cm(C1_W), Cm(2.2)
    set_section_title(sh_obj_hdr, "연구 목적 (OBJECTIVES)", size_pt=34)

    sh_obj_body.left, sh_obj_body.top, sh_obj_body.width, sh_obj_body.height = Cm(C1_X), Cm(95.0), Cm(C1_W), Cm(12.4)
    tf_obj = sh_obj_body.text_frame
    tf_obj.clear()
    tf_obj.word_wrap = True
    tf_obj.vertical_anchor = MSO_ANCHOR.TOP
    tf_obj.margin_left = tf_obj.margin_right = Cm(0.08)
    obj_items = [
        "운송 중 실시간·무중단 환경 계측을 위한 과실형 디지털 트윈(FDT) 센서 보급 및 검증",
        "신속한 라벨 등록 및 클라우드 DB 동기화를 위한 거점별 DQR 스캐너 단말기 구현",
        "실시간 콜드체인 시계열 이력을 직관적으로 시각화하는 참여자 맞춤형 대시보드 개발",
    ]
    for i, txt in enumerate(obj_items):
        p = tf_obj.paragraphs[0] if i == 0 else tf_obj.add_paragraph()
        strip_bullets(p)
        p.alignment = PP_ALIGN.LEFT
        p.space_before = Pt(0 if i == 0 else 10)
        p.line_spacing = 1.26
        set_run(p.add_run(), "• " + txt, 19.4, bold=False, color=BLACK)

    # ═══════════════════════════════════════════════════════════════════════
    # COLUMN 2 (x = 30.5 cm, w = 29.1 cm): 재료 및 방법 + 결과 및 고찰 (1~3)
    # ═══════════════════════════════════════════════════════════════════════
    C2_X, C2_W = 30.5, 29.1

    sh_mm_hdr.left, sh_mm_hdr.top, sh_mm_hdr.width, sh_mm_hdr.height = Cm(C2_X), Cm(16.4), Cm(C2_W), Cm(2.3)
    set_section_title(sh_mm_hdr, "재료 및 방법 (MATERIALS & METHODS)", size_pt=32)

    mm_y = 19.3
    mw = 9.05
    mgap = 0.95
    mh = 10.1

    # Module 1: FDT 센서 포드 (v24)
    m1_x = C2_X
    add_rect(slide, m1_x, mm_y, mw, mh, fill=BG_BLUE, line_color=TEAL, line_pt=1.3, rounded=True)
    h1 = add_rect(slide, m1_x, mm_y, mw, 2.0, fill=TEAL, rounded=True)
    h1.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = h1.text_frame.paragraphs[0]; strip_bullets(p); p.alignment = PP_ALIGN.CENTER
    set_run(p.add_run(), "1. FDT 센서 포드 (v24)", 12.6, bold=True, color=WHITE)

    add_picture_fit(slide, ASSETS / "pod_v24_section.png", m1_x + 0.22, mm_y + 2.2, 3.65, 3.65, border=True)
    tb1 = add_textbox(slide, m1_x + 3.98, mm_y + 2.15, mw - 4.12, 3.85, margin_cm=(0.05, 0.04, 0.05, 0.04))
    for j, ln in enumerate(["Ø82–100mm PLA", "외기 관통 덕트", "ESP32-C6 MCU", "5000mAh 자석형"]):
        p = tb1.text_frame.paragraphs[0] if j == 0 else tb1.text_frame.add_paragraph()
        strip_bullets(p); p.line_spacing = 1.24
        set_run(p.add_run(), "• " + ln, 11.2, bold=(j == 0), color=BLACK)
    tb1b = add_textbox(slide, m1_x + 0.18, mm_y + 6.05, mw - 0.36, 3.85, margin_cm=(0.06, 0.02, 0.06, 0.02))
    for j, ln in enumerate(["SHT45(온·습도) 및 BH1750 조도", "MPU6050(400Hz 충격) 및 GPS", "LittleFS 블랙박스 (데이터 유실 0%)"]):
        p = tb1b.text_frame.paragraphs[0] if j == 0 else tb1b.text_frame.add_paragraph()
        strip_bullets(p); p.line_spacing = 1.24
        set_run(p.add_run(), "▪ " + ln, 11.2, bold=(j == 2), color=DARK_NAVY if j == 2 else BLACK)

    add_arrow_right(slide, m1_x + mw + 0.12, mm_y + mh / 2 - 0.55, 0.72, 1.1, color=NAVY)

    # Module 2: DQR 및 광학 스캐너
    m2_x = m1_x + mw + mgap
    add_rect(slide, m2_x, mm_y, mw, mh, fill=BG_GREEN, line_color=EMERALD, line_pt=1.3, rounded=True)
    h2 = add_rect(slide, m2_x, mm_y, mw, 2.0, fill=EMERALD, rounded=True)
    h2.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = h2.text_frame.paragraphs[0]; strip_bullets(p); p.alignment = PP_ALIGN.CENTER
    set_run(p.add_run(), "2. DQR 및 광학 스캐너", 12.6, bold=True, color=WHITE)

    b_mono = add_rect(slide, m2_x + 0.25, mm_y + 2.3, 2.58, 2.45, fill=RGBColor(0xE2, 0xE8, 0xF0), line_color=SLATE, line_pt=1.0, rounded=True)
    b_mono.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    b_mono.text_frame.margin_left = b_mono.text_frame.margin_right = Cm(0.04)
    p = b_mono.text_frame.paragraphs[0]; strip_bullets(p); p.alignment = PP_ALIGN.CENTER
    set_run(p.add_run(), "무색 QR\nA00–A11", 10.4, True, BLACK)

    add_arrow_right(slide, m2_x + 2.93, mm_y + 3.18, 0.52, 0.70, color=EMERALD)
    for gi, (gtxt, gcol, gbg) in enumerate([("A등급\n(특)", TEAL, BG_BLUE), ("B등급\n(상)", EMERALD, WHITE), ("C등급\n(보통)", AMBER, BG_AMBER)]):
        gx = m2_x + 3.55 + gi * 1.78
        gb = add_rect(slide, gx, mm_y + 2.3, 1.66, 2.45, fill=gbg, line_color=gcol, line_pt=1.2, rounded=True)
        gb.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
        gb.text_frame.margin_left = gb.text_frame.margin_right = Cm(0.03)
        p = gb.text_frame.paragraphs[0]; strip_bullets(p); p.alignment = PP_ALIGN.CENTER
        set_run(p.add_run(), gtxt, 10.2, True, gcol)

    tb2 = add_textbox(slide, m2_x + 0.18, mm_y + 5.0, mw - 0.36, 4.9, margin_cm=(0.06, 0.04, 0.06, 0.04))
    for j, ln in enumerate([
        "Python GUI 및 웹 DQR 생성",
        "ESP32 2D 광학 스캐너 단말",
        "거점 입·출고 DB 자동 동기화",
        "16자리 통합 LotID 식별키",
    ]):
        p = tb2.text_frame.paragraphs[0] if j == 0 else tb2.text_frame.add_paragraph()
        strip_bullets(p); p.line_spacing = 1.24
        set_run(p.add_run(), "• " + ln, 11.4, bold=(j == 3), color=DARK_NAVY if j == 3 else BLACK)

    add_arrow_right(slide, m2_x + mw + 0.12, mm_y + mh / 2 - 0.55, 0.72, 1.1, color=NAVY)

    # Module 3: 클라우드 DT 및 포털
    m3_x = m2_x + mw + mgap
    add_rect(slide, m3_x, mm_y, mw, mh, fill=BG_VIOLET, line_color=VIOLET, line_pt=1.3, rounded=True)
    h3 = add_rect(slide, m3_x, mm_y, mw, 2.0, fill=VIOLET, rounded=True)
    h3.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = h3.text_frame.paragraphs[0]; strip_bullets(p); p.alignment = PP_ALIGN.CENTER
    set_run(p.add_run(), "3. 클라우드 DT 및 포털", 12.6, bold=True, color=WHITE)

    tb3 = add_textbox(slide, m3_x + 0.18, mm_y + 2.25, mw - 0.36, 7.65, margin_cm=(0.06, 0.04, 0.06, 0.04))
    for j, ln in enumerate([
        "AWS RDS MySQL (클라우드 DB)",
        "EC2 MQTT + 자동 무손실 백필",
        "FastAPI+WS 4-in-1 통합 포털",
        "실시간 GPS 경로 및 충격 맵",
        "모바일 소비자 이력 조회 UI",
        "동적 잔존유통기한 모델 확장",
    ]):
        p = tb3.text_frame.paragraphs[0] if j == 0 else tb3.text_frame.add_paragraph()
        strip_bullets(p); p.line_spacing = 1.26
        set_run(p.add_run(), "• " + ln, 11.4, bold=(j in (0, 2)), color=VIOLET if j == 2 else BLACK)

    # Row B: Dual Protocol Cards
    cb_y, cb_h = 29.85, 8.1
    cb_w = (C2_W - 0.5) / 2.0

    cal1 = add_rect(slide, C2_X, cb_y, cb_w, cb_h, fill=BG_SOFT, line_color=NAVY, line_pt=1.2, rounded=True)
    tf = cal1.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = tf.margin_right = Cm(0.32)
    tf.margin_top = tf.margin_bottom = Cm(0.25)
    p = tf.paragraphs[0]; strip_bullets(p); p.alignment = PP_ALIGN.LEFT
    set_run(p.add_run(), "온·습도 챔버 교정 (BS EN 12830 / KOAT)", 14.2, True, NAVY)
    for ln, bld, col in [
        ("• 12스텝 챔버 스윕 (40–80% RH, −10~50°C, 22.4시간)", False, BLACK),
        ("• Magnus Psat 물리-선형 습도 모델 (0°C 외삽 15배 향상)", True, TEAL),
        ("• 결과: 온도 MAE 0.06°C (Class 0.2), τ90 = 29.3분", False, SLATE),
    ]:
        p = tf.add_paragraph(); strip_bullets(p); p.alignment = PP_ALIGN.LEFT; p.space_before = Pt(9); p.line_spacing = 1.28
        set_run(p.add_run(), ln, 12.8, bld, col)

    cal2 = add_rect(slide, C2_X + cb_w + 0.5, cb_y, cb_w, cb_h, fill=BG_SOFT, line_color=EMERALD, line_pt=1.2, rounded=True)
    tf = cal2.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = tf.margin_right = Cm(0.32)
    tf.margin_top = tf.margin_bottom = Cm(0.25)
    p = tf.paragraphs[0]; strip_bullets(p); p.alignment = PP_ALIGN.LEFT
    set_run(p.add_run(), "공급망 프로토콜 및 오프라인 복원력", 14.2, True, EMERALD)
    for ln, bld, col in [
        ("• 전 주기: 농가(A00) → APC(A10–A15) → 판매(A16)", False, BLACK),
        ("• 16자리 LotID 및 무색 → 등급별(A/B/C) 유색 DQR", True, EMERALD),
        ("• Wi-Fi RF 자가복구 + LittleFS 백필 (데이터 유실 0.0%)", False, SLATE),
    ]:
        p = tf.add_paragraph(); strip_bullets(p); p.alignment = PP_ALIGN.LEFT; p.space_before = Pt(9); p.line_spacing = 1.28
        set_run(p.add_run(), ln, 12.8, bld, col)

    # 결과 및 고찰 (RESULTS & DISCUSSION)
    sh_res_hdr.left, sh_res_hdr.top, sh_res_hdr.width, sh_res_hdr.height = Cm(C2_X), Cm(38.7), Cm(C2_W), Cm(2.3)
    set_section_title(sh_res_hdr, "결과 및 고찰 (RESULTS & DISCUSSION)", size_pt=32)

    # 1. FDT 하드웨어 및 실시간 데이터 계측 (그림 2)
    sh_fdt_txt.left, sh_fdt_txt.top, sh_fdt_txt.width, sh_fdt_txt.height = Cm(C2_X), Cm(41.3), Cm(C2_W), Cm(7.6)
    set_heading_and_bullets(
        sh_fdt_txt,
        "FDT 하드웨어 및 실시간 데이터 계측",
        [
            ("장치 패키징: ", "MCU, 배터리 및 센서를 수납한 3D 프린팅 과실형 하우징(Ø 10 cm) 제작."),
            ("클라우드 수집: ", "운송 중 온도, 습도, 충격(G), 조도 및 GPS 정보를 클라우드 DB에 실시간 동기화."),
            ("고속 데이터 로깅: ", "운송 구간 5초 간격 무손실 클라우드 전송 달성."),
        ],
        heading_pt=22.0, body_pt=17.8, heading_color=NAVY, line_spacing=1.16, space_before_pt=3.5
    )

    replace_caption_recursive(
        sh_fdt_grp,
        "FIGURE 2.",
        "그림 2. (a) FDT 내부 하드웨어, (b) DQR 라벨이 부착된 과실형 하우징, (c) 클라우드 DB 실시간 다중 센서 데이터 로그.",
        size_pt=13.2
    )
    update_sublabel_font_recursive(sh_fdt_grp)
    sh_fdt_grp.left = Cm(C2_X)
    sh_fdt_grp.top = Cm(49.2)
    sh_fdt_grp.width = Cm(29.0)
    sh_fdt_grp.height = Cm(9.97)

    # 2. 항온항습 챔버 온·습도 시계열 교정 (그림 3 -> 한글 300-DPI 그래프 fig1_chamber_timeseries.png 사용!)
    ch_y = 60.0
    tb_ch = add_textbox(slide, C2_X, ch_y, C2_W, 3.85, margin_cm=(0.06, 0.02, 0.06, 0.02))
    p = tb_ch.text_frame.paragraphs[0]; strip_bullets(p)
    set_run(p.add_run(), "항온항습 챔버 온·습도 시계열 교정", 22.0, bold=True, color=NAVY)
    for lead, rest in [
        ("자체발열 보정: ", "하우징 내부 MCU 발열 편향(+2.1°C) 제거 → 0–50°C MAE 0.06°C (Class 0.2), τ90 = 29.3분."),
        ("Magnus Psat 습도 모델: ", "물리-선형 결합 보정으로 습도 RMSE 8.74 → 0.35% RH 저감 (0°C 정밀도 약 15배 향상)."),
    ]:
        pb = tb_ch.text_frame.add_paragraph(); strip_bullets(pb)
        pb.space_before = Pt(3)
        pb.line_spacing = 1.15
        set_run(pb.add_run(), "• " + lead, 14.5, bold=True, color=BLACK)
        set_run(pb.add_run(), rest, 14.5, bold=False, color=BLACK)

    add_picture_fit(slide, ASSETS / "fig1_chamber_timeseries.png", C2_X, 64.0, C2_W, 17.4, border=True)
    add_textbox(
        slide, C2_X, 81.55, C2_W, 2.35,
        "그림 3. 22.4시간 12스텝 항온항습 챔버 시계열 교정(carrier-c6-03, 16,160샘플): (상) 온도 자체발열 보정 및 급랭 응답(τ90), (하) Magnus Psat + 선형 습도 보정.",
        size_pt=12.4, bold=True, color=BLACK, line_spacing=1.15
    )

    # 3. 농가 단계 초기 DQR 코드 생성 (그림 4)
    sh_farm_txt.left, sh_farm_txt.top, sh_farm_txt.width, sh_farm_txt.height = Cm(C2_X), Cm(86.2), Cm(C2_W), Cm(4.2)
    set_heading_and_bullets(
        sh_farm_txt,
        "농가 단계 초기 DQR 코드 생성",
        [
            ("농가 단계: ", "재배 기초 정보 입력 ➔ 초기 무색(단색) DQR 생성 및 클라우드 DB 등록"),
        ],
        heading_pt=22.0, body_pt=18.0, heading_color=NAVY, line_spacing=1.18, space_before_pt=4.0
    )

    replace_caption_recursive(
        sh_farm_grp,
        "FIGURE 3.",
        "그림 4. 초기 무색 DQR 생성: (a) 초기 무색 DQR, (b) 농가 데이터 입력 GUI, (c) 초기 클라우드 DB 로그.",
        size_pt=13.4
    )
    update_sublabel_font_recursive(sh_farm_grp)
    sh_farm_grp.left = Cm(C2_X)
    sh_farm_grp.top = Cm(91.0)
    sh_farm_grp.width = Cm(29.1)
    sh_farm_grp.height = Cm(10.0)

    # ═══════════════════════════════════════════════════════════════════════
    # COLUMN 3 (x = 60.8 cm, w = 27.7 cm):
    #   결과 및 고찰(계속): APC(그림 5) -> 물류 관제(그림 6) -> 소비자 UI(그림 7)
    #   + 결론 + 참고문헌
    # ═══════════════════════════════════════════════════════════════════════
    C3_X, C3_W = 60.8, 27.7

    # 4. APC 단계 선별·처리 정보 저장 (그림 5)
    sh_apc_txt.left, sh_apc_txt.top, sh_apc_txt.width, sh_apc_txt.height = Cm(C3_X), Cm(16.3), Cm(C3_W), Cm(5.0)
    set_heading_and_bullets(
        sh_apc_txt,
        "APC 단계 선별·처리 정보 저장",
        [
            ("APC 입고: ", "단말기로 무색 DQR 스캔 시 클라우드 DB에 입고 이력 자동 기록."),
            ("APC 선별: ", "과실을 A/B/C 등급으로 선별하고 등급별 유색 DQR 라벨 자동 생성."),
        ],
        heading_pt=20.5, body_pt=16.4, heading_color=NAVY, line_spacing=1.12, space_before_pt=3.0
    )

    replace_caption_recursive(
        sh_apc_grp,
        "FIGURE 4.",
        "그림 5. APC 입고 및 유색 DQR 전환: (a) QR 스캐너 단말기, (b) 선별 단계 GUI, (c) 등급별 유색 DQR 라벨, (d) 클라우드 DB 로그.",
        size_pt=12.8
    )
    update_sublabel_font_recursive(sh_apc_grp)
    sh_apc_grp.left = Cm(C3_X)
    sh_apc_grp.top = Cm(21.45)
    sh_apc_grp.width = Cm(27.7)
    sh_apc_grp.height = Cm(19.05)

    # 5. 물류 단계 실시간 콜드체인 데이터 관제 (그림 6)
    sh_log_txt.left, sh_log_txt.top, sh_log_txt.width, sh_log_txt.height = Cm(C3_X), Cm(40.95), Cm(C3_W), Cm(4.65)
    set_heading_and_bullets(
        sh_log_txt,
        "물류 단계 실시간 콜드체인 모니터링",
        [
            ("GPS 경로 추적: ", "운송 차량의 실시간 이동 경로를 지도 위에 시각화."),
            ("환경 모니터링: ", "신선도 유지를 위한 온도·습도·조도 시계열 상시 관제."),
            ("충격 로깅: ", "3축 충격(G) 및 주행 속도 동시 계측·기록."),
        ],
        heading_pt=20.0, body_pt=15.6, heading_color=NAVY, line_spacing=1.08, space_before_pt=2.5
    )

    f6_y, f6_h = 45.75, 12.75
    add_picture_fit(slide, ASSETS / "dashboard_2026_control.png", C3_X, f6_y, 14.2, f6_h, border=True)

    rx6, rw6 = C3_X + 14.55, C3_W - 14.55
    add_rect(slide, rx6, f6_y, rw6, f6_h, fill=BG_SOFT, line_color=BORDER_GRAY, line_pt=0.9, rounded=True)
    add_textbox(slide, rx6 + 0.25, f6_y + 0.18, rw6 - 0.5, 1.25, "실차 운송 현장 검증 요약", 12.8, True, NAVY)

    tbl_s = slide.shapes.add_table(4, 4, Cm(rx6 + 0.22), Cm(f6_y + 1.5), Cm(rw6 - 0.44), Cm(7.1))
    tbl = tbl_s.table
    for ci, cw in enumerate([3.05, 3.25, 3.90, 2.50]):
        tbl.columns[ci].width = Cm(cw)
    f_rows = [
        ["실증 회차", "레코드(GPS)", "충격(≥1.8G)", "유실률"],
        ["10/11 주간", "647 (646)", "5회 (6.88G)", "0.0%"],
        ["10/16 02호", "484 (277)", "65회 (5.41G)", "0.0%"],
        ["10/18 04호", "395 (331)", "17회 (3.01G)", "0.0%"],
    ]
    for ri, rdata in enumerate(f_rows):
        for ci, val in enumerate(rdata):
            cell = tbl.cell(ri, ci)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            cell.fill.fore_color.rgb = NAVY if ri == 0 else (WHITE if ri % 2 == 1 else BG_BLUE)
            tf = cell.text_frame
            tf.margin_left = tf.margin_right = Cm(0.04)
            p = tf.paragraphs[0]; strip_bullets(p); p.alignment = PP_ALIGN.CENTER
            col_t = WHITE if ri == 0 else (EMERALD if ci == 3 else BLACK)
            set_run(p.add_run(), val, 10.2 if ri == 0 else 10.0, bold=(ri == 0 or ci in (0, 3)), color=col_t)

    tb_f6 = add_textbox(slide, rx6 + 0.25, f6_y + 8.8, rw6 - 0.5, 3.8, margin_cm=(0.05, 0.04, 0.05, 0.04))
    for j, ln in enumerate([
        "최고 주행 속도: 73.7–77.7 km/h",
        "Wi-Fi RF 자동 자가복구 동작",
        "LittleFS 블랙박스 백필: 유실 0.0%",
    ]):
        p = tb_f6.text_frame.paragraphs[0] if j == 0 else tb_f6.text_frame.add_paragraph()
        strip_bullets(p); p.line_spacing = 1.26
        set_run(p.add_run(), "• " + ln, 11.4, bold=(j == 2), color=EMERALD if j == 2 else BLACK)

    add_textbox(
        slide, C3_X, 58.6, C3_W, 1.75,
        "그림 6. (좌) 2026 4-in-1 FastAPI+WebSocket 실시간 관제 대시보드, (우) 다회차 실차 텔레메트리 검증 요약 (데이터 유실 0%).",
        size_pt=12.0, bold=True, color=BLACK, line_spacing=1.15
    )

    # 6. 소비자 단계 농산물 이력 검증 (그림 7)
    sh_con_txt.left, sh_con_txt.top, sh_con_txt.width, sh_con_txt.height = Cm(C3_X), Cm(60.75), Cm(C3_W), Cm(3.65)
    set_heading_and_bullets(
        sh_con_txt,
        "소비자 단계 농산물 이력 검증",
        [
            ("모바일 DQR 스캔: ", "원산지 및 유통 이력을 스마트폰으로 즉시 조회."),
            ("품종·품질 검증: ", "수확·선별·콜드체인 타임라인 공개로 소비자 신뢰 제고."),
        ],
        heading_pt=20.0, body_pt=15.6, heading_color=NAVY, line_spacing=1.08, space_before_pt=2.5
    )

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
        add_textbox(slide, fx, f7_y + f7_h + 0.05, f7_w, 0.8, sub_lbl, 12.8, False, BLACK, PP_ALIGN.CENTER)

    add_textbox(
        slide, C3_X, f7_y + f7_h + 0.9, C3_W, 1.75,
        "그림 7. 2026 소비자 이력추적 UI: (a) DQR 스캔, (b) 안심 이력 요약, (c) A00–A16 타임라인, (d) 2구간 GPS 경로 및 검증.",
        size_pt=12.0, bold=True, color=BLACK, line_spacing=1.15
    )

    # 7. 결론 (CONCLUSIONS)
    sh_conc_hdr.left, sh_conc_hdr.top, sh_conc_hdr.width, sh_conc_hdr.height = Cm(C3_X), Cm(77.75), Cm(C3_W), Cm(2.2)
    set_section_title(sh_conc_hdr, "결론 (CONCLUSIONS)", size_pt=36)

    sh_conc_body.left, sh_conc_body.top, sh_conc_body.width, sh_conc_body.height = Cm(C3_X), Cm(80.2), Cm(C3_W), Cm(12.7)
    tf_c = sh_conc_body.text_frame
    tf_c.clear()
    tf_c.word_wrap = True
    tf_c.vertical_anchor = MSO_ANCHOR.TOP
    tf_c.margin_left = tf_c.margin_right = Cm(0.08)

    pc1 = tf_c.paragraphs[0]
    strip_bullets(pc1)
    pc1.alignment = PP_ALIGN.JUSTIFY
    pc1.line_spacing = 1.26
    set_run(
        pc1.add_run(),
        "본 연구에서는 다이나믹 QR(DQR) 코드와 디지털 트윈 기술을 결합한 통합 수확후 공급망 모니터링 시스템을 성공적으로 구현하였다. "
        "3D 과실형 FDT 센서 장치, 거점용 QR 스캐너 단말기, 클라우드 기반 디지털 트윈 대시보드를 유기적으로 연계함으로써 수확부터 소비까지 견고한 데이터 연속성을 확보하였으며, "
        "통합 다중 센싱 아키텍처를 통해 운송 콜드체인 전 구간의 실시간 환경 데이터를 안정적으로 수집·검증하였다.",
        18.2, bold=False, color=BLACK
    )

    pc2 = tf_c.add_paragraph()
    strip_bullets(pc2)
    pc2.alignment = PP_ALIGN.JUSTIFY
    pc2.space_before = Pt(10)
    pc2.line_spacing = 1.26
    set_run(
        pc2.add_run(),
        "결론적으로 제안된 시스템은 농산물 공급망 내 고질적인 정보 단절 문제를 효과적으로 해소하여 생산자·유통인·소비자 간 물류 투명성과 상호 신뢰를 높인다. "
        "본 연구는 현장 적용성이 뛰어난 실증 해법을 제시함으로써 농산물 물류 관리 및 스마트 APC 운영 분야에 디지털 트윈 기술이 확산될 수 있는 실질적 기반을 마련하였다.",
        18.2, bold=False, color=BLACK
    )

    # 8. 참고문헌 (REFERENCES — keep original scholarly citations, clean uniform font)
    sh_ref_hdr.left, sh_ref_hdr.top, sh_ref_hdr.width, sh_ref_hdr.height = Cm(C3_X), Cm(93.35), Cm(C3_W), Cm(2.2)
    set_section_title(sh_ref_hdr, "참고문헌 (REFERENCES)", size_pt=34)

    sh_ref_body.left, sh_ref_body.top, sh_ref_body.width, sh_ref_body.height = Cm(C3_X), Cm(95.75), Cm(C3_W), Cm(11.8)
    refs = [
        "1. Bazie, I. G., A. M. Mbayandjambe, K. T. Nguemdjom, A. M. Kuyunsa, H. K. Kabengele, R. Gupta, T. Tashev, K. Kyamakya, and S. K. Kasereka. 2026. Enhancing Agricultural Supply Chain Traceability with Blockchain, Smart Contracts, and E-Labelling. AgriEngineering, 8(1): 112-128.",
        "2. Defraeye, T., G. Tagliavini, W. Wu, K. Prawiranto, S. Schudel, M. A. Kerisima, P. Verboven, and A. Bühlmann. 2019. Digital twins probe into food cooling and biochemical quality changes for reducing losses in refrigerated supply chains. Resources, Conservation and Recycling, 149: 778-794.",
        "3. Denso Wave Inc. QR Code Essentials and FrameQR Specifications. Available online: https://www.denso-wave.com.",
        "4. Guohua, S. 2013. Research on the Fresh Agricultural Product Supply Chain Coordination with Supply Disruption. Discrete Dynamics in Nature and Society, 2013, Article ID 416790, 9 pages. dx.doi.org/10.1155/2013/416790",
    ]
    tf_r = sh_ref_body.text_frame
    tf_r.clear()
    tf_r.word_wrap = True
    tf_r.vertical_anchor = MSO_ANCHOR.TOP
    tf_r.margin_left = tf_r.margin_right = Cm(0.08)
    for i, rtxt in enumerate(refs):
        pr = tf_r.paragraphs[0] if i == 0 else tf_r.add_paragraph()
        strip_bullets(pr)
        pr.alignment = PP_ALIGN.LEFT
        pr.space_before = Pt(0 if i == 0 else 4)
        pr.line_spacing = 1.14
        set_run(pr.add_run(), rtxt, 14.2, bold=False, color=BLACK)

    prs.save(str(OUT_V6_KR))
    print("Saved Korean editable v6 PPTX:", OUT_V6_KR)


if __name__ == "__main__":
    upgrade_v5_kr()
