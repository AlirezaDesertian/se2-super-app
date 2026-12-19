import os
from pathlib import Path
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Inches, Pt, RGBColor

DOCS_DIR = Path(__file__).resolve().parents[1]
OUTPUT_FILE = str(DOCS_DIR / "Project_Report.docx")

UNIVERSITY = "دانشگاه صنعتی امیرکبیر (پلیتکنیک تهران)"
COURSE_NAME = "پروه درس مهندسی نرمافزار ۲ — سامانه یکپارچه خدمات روزمره"
GROUP_MEMBERS = [
    ("علیرضا صحرائیان", "۴۰۲۳۱۰۳۵"),
    ("سینا منصوری", "۴۰۲۳۱۰۵۰"),
    ("علی محمدی", "۴۰۲۳۱۰۴۸"),
]

FONT_FA = "B Nazanin"
FONT_EN = "Times New Roman"

COLOR_PRIMARY = RGBColor(26, 54, 93)
COLOR_SECONDARY = RGBColor(49, 130, 206)
COLOR_TEXT = RGBColor(45, 55, 72)
COLOR_MUTED = RGBColor(113, 128, 150)
COLOR_DANGER = RGBColor(197, 48, 48)
COLOR_SUCCESS = RGBColor(47, 133, 90)
COLOR_BG_HEADER = "EDF2F7"


def apply_rtl_to_p(p):
    """Apply bidirectional RTL property to a paragraph."""
    pPr = p._p.get_or_add_pPr()
    if pPr.find(qn("w:bidi")) is None:
        bidi = OxmlElement("w:bidi")
        bidi.set(qn("w:val"), "1")
        pPr.append(bidi)
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT


def style_run_fa(run, text, size_pt=11.5, bold=False, italic=False, color=COLOR_TEXT):
    """Format a Persian run with B Nazanin and RTL flag."""
    run.text = text
    run.bold = bold
    run.italic = italic
    run.font.size = Pt(size_pt)
    run.font.color.rgb = color
    run.font.name = FONT_EN
    rPr = run._r.get_or_add_rPr()
    rFonts = OxmlElement("w:rFonts")
    rFonts.set(qn("w:ascii"), FONT_EN)
    rFonts.set(qn("w:hAnsi"), FONT_EN)
    rFonts.set(qn("w:cs"), FONT_FA)
    rPr.append(rFonts)
    rtl = OxmlElement("w:rtl")
    rtl.set(qn("w:val"), "1")
    rPr.append(rtl)


def style_run_en(run, text, size_pt=11, bold=False, italic=False, color=COLOR_TEXT):
    """Format an English run with Times New Roman and LTR flag."""
    run.text = text
    run.bold = bold
    run.italic = italic
    run.font.size = Pt(size_pt)
    run.font.color.rgb = color
    run.font.name = FONT_EN
    rPr = run._r.get_or_add_rPr()
    rFonts = OxmlElement("w:rFonts")
    rFonts.set(qn("w:ascii"), FONT_EN)
    rFonts.set(qn("w:hAnsi"), FONT_EN)
    rFonts.set(qn("w:cs"), FONT_EN)
    rPr.append(rFonts)
    rtl = OxmlElement("w:rtl")
    rtl.set(qn("w:val"), "0")
    rPr.append(rtl)


def _append_segments(p, segments, fa_sz=11.5, en_sz=11):
    """Append mixed Persian/English segments to a paragraph."""
    for seg in segments:
        text = seg[0]
        is_en = seg[1] if len(seg) > 1 else False
        bold = seg[2] if len(seg) > 2 else False
        size = seg[3] if len(seg) > 3 else (en_sz if is_en else fa_sz)
        color = seg[4] if len(seg) > 4 else COLOR_TEXT
        run = p.add_run()
        if is_en:
            style_run_en(run, text, size_pt=size, bold=bold, color=color)
        else:
            style_run_fa(run, text, size_pt=size, bold=bold, color=color)


def add_mixed_paragraph(doc, segments, align=WD_ALIGN_PARAGRAPH.RIGHT, space_after=6):
    """Add an RTL paragraph supporting mixed Persian and LRM-wrapped English."""
    p = doc.add_paragraph()
    if align == WD_ALIGN_PARAGRAPH.RIGHT:
        apply_rtl_to_p(p)
    else:
        p.alignment = align
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.25
    _append_segments(p, segments)
    return p


def add_heading_rtl(doc, text_fa, text_en="", level=1):
    """Add a styled RTL heading."""
    p = doc.add_paragraph()
    apply_rtl_to_p(p)
    p.paragraph_format.keep_with_next = True
    if level == 1:
        p.paragraph_format.space_before = Pt(18)
        p.paragraph_format.space_after = Pt(8)
        style_run_fa(p.add_run(), f"■ {text_fa} ", size_pt=14.5, bold=True, color=COLOR_PRIMARY)
        if text_en:
            style_run_en(p.add_run(), f"\u200e({text_en})\u200e", size_pt=13, bold=True, color=COLOR_PRIMARY)
    elif level == 2:
        p.paragraph_format.space_before = Pt(12)
        p.paragraph_format.space_after = Pt(6)
        style_run_fa(p.add_run(), f"● {text_fa} ", size_pt=12.5, bold=True, color=COLOR_SECONDARY)
        if text_en:
            style_run_en(p.add_run(), f"\u200e({text_en})\u200e", size_pt=11.5, bold=True, color=COLOR_SECONDARY)
    else:
        p.paragraph_format.space_before = Pt(8)
        p.paragraph_format.space_after = Pt(4)
        style_run_fa(p.add_run(), f"◀ {text_fa} ", size_pt=11.5, bold=True, color=COLOR_PRIMARY)
        if text_en:
            style_run_en(p.add_run(), f"\u200e({text_en})\u200e", size_pt=10.5, bold=True, color=COLOR_PRIMARY)
    return p


def apply_table_rtl_and_borders(table):
    """Set RTL visual column ordering and clean borders on a table."""
    tblPr = table._tbl.tblPr
    if tblPr.find(qn("w:bidiVisual")) is None:
        tblPr.append(OxmlElement("w:bidiVisual"))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="6" w:space="0" w:color="CBD5E0"/>'
        f'<w:bottom w:val="single" w:sz="8" w:space="0" w:color="A0AEC0"/>'
        f'<w:left w:val="none"/><w:right w:val="none"/>'
        f'<w:insideH w:val="single" w:sz="4" w:space="0" w:color="E2E8F0"/>'
        f'<w:insideV w:val="none"/>'
        f"</w:tblBorders>"
    )
    tblPr.append(borders)


def set_cell_shading(cell, color_hex):
    """Set background fill hex color on a table cell."""
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{color_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)


def add_styled_table(doc, headers, rows_data, center_cols=None):
    """Build an RTL styled table."""
    center_cols = set(center_cols or [0])
    table = doc.add_table(rows=1, cols=len(headers))
    apply_table_rtl_and_borders(table)
    hdr_cells = table.rows[0].cells
    for i, title in enumerate(headers):
        set_cell_shading(hdr_cells[i], COLOR_BG_HEADER)
        p = hdr_cells[i].paragraphs[0]
        apply_rtl_to_p(p)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        style_run_fa(p.add_run(), title, size_pt=11, bold=True, color=COLOR_PRIMARY)
    for row_cells in rows_data:
        row = table.add_row()
        for idx, segments in enumerate(row_cells):
            p = row.cells[idx].paragraphs[0]
            apply_rtl_to_p(p)
            if idx in center_cols:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            _append_segments(p, segments, fa_sz=10.5, en_sz=10.0)
    add_mixed_paragraph(doc, [("", False)], space_after=6)
    return table


def add_callout_box(doc, items_segments, title="نکات کلیدی"):
    """Add a shaded RTL callout box with a right blue border."""
    table = doc.add_table(rows=1, cols=1)
    apply_table_rtl_and_borders(table)
    cell = table.cell(0, 0)
    set_cell_shading(cell, "F0F4F8")
    border = parse_xml(
        f'<w:tcBorders {nsdecls("w")}>'
        f'<w:right w:val="single" w:sz="24" w:space="0" w:color="3182CE"/>'
        f'<w:top w:val="none"/><w:left w:val="none"/><w:bottom w:val="none"/>'
        f"</w:tcBorders>"
    )
    cell._tc.get_or_add_tcPr().append(border)
    p_title = cell.paragraphs[0]
    apply_rtl_to_p(p_title)
    p_title.paragraph_format.space_after = Pt(4)
    style_run_fa(p_title.add_run(), f"📌 {title}:", size_pt=11.5, bold=True, color=COLOR_PRIMARY)
    for seg_list in items_segments:
        p = cell.add_paragraph()
        apply_rtl_to_p(p)
        p.paragraph_format.space_after = Pt(3)
        p.paragraph_format.line_spacing = 1.2
        _append_segments(p, seg_list, fa_sz=11, en_sz=10.5)
    p_sp = doc.add_paragraph()
    p_sp.paragraph_format.space_after = Pt(4)
    return p_sp


def add_figure(doc, img_path, caption_fa, caption_en="", width_inches=6.3):
    """Insert a centered figure with an RTL caption."""
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(4)
    p_img.paragraph_format.space_after = Pt(4)
    p_img.paragraph_format.keep_with_next = True
    p_img.add_run().add_picture(str(img_path), width=Inches(width_inches))
    p_cap = doc.add_paragraph()
    apply_rtl_to_p(p_cap)
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_after = Pt(10)
    style_run_fa(p_cap.add_run(), caption_fa, size_pt=10.5, bold=True, color=COLOR_MUTED)
    if caption_en:
        style_run_en(p_cap.add_run(), f" \u200e({caption_en})\u200e", size_pt=9.5, bold=True, color=COLOR_MUTED)
    return p_cap


def add_invisible_bookmark(p, name, b_id):
    """Attach an invisible Word bookmark around a paragraph."""
    b_start = OxmlElement("w:bookmarkStart")
    b_start.set(qn("w:id"), str(b_id))
    b_start.set(qn("w:name"), name)
    b_end = OxmlElement("w:bookmarkEnd")
    b_end.set(qn("w:id"), str(b_id))
    p._p.insert(0, b_start)
    p._p.append(b_end)


def clear_section_if_exists(doc, sec_num):
    """Remove existing bookmarked section SEC_{sec_num}_START..END and return next sibling."""
    body = doc._element.body
    children = list(body)
    start_tag, end_tag = f"SEC_{sec_num}_START", f"SEC_{sec_num}_END"
    start_idx, end_idx = None, None
    for idx, child in enumerate(children):
        xml = child.xml
        if start_tag in xml and start_idx is None:
            start_idx = idx
        if end_tag in xml:
            end_idx = idx
    if start_idx is not None and end_idx is not None and start_idx <= end_idx:
        next_sibling = children[end_idx + 1] if end_idx + 1 < len(children) else None
        if next_sibling is not None and next_sibling.tag.endswith("sectPr"):
            next_sibling = None
        for i in range(end_idx, start_idx - 1, -1):
            body.remove(children[i])
        print(f"[INFO] Replaced existing section {sec_num} in document.")
        return next_sibling
    return None


def begin_section(doc, sec_num):
    """Clear previous section version and snapshot existing XML elements."""
    next_sibling = clear_section_if_exists(doc, sec_num)
    return next_sibling, set(doc._element.body)


def end_section(doc, sec_num, p_start, p_end, next_sibling, pre_elements):
    """Attach boundary bookmarks and preserve section order if overwritten."""
    add_invisible_bookmark(p_start, f"SEC_{sec_num}_START", sec_num * 100 + 1)
    add_invisible_bookmark(p_end, f"SEC_{sec_num}_END", sec_num * 100 + 2)
    if next_sibling is not None:
        new_els = [el for el in list(doc._element.body) if el not in pre_elements and not el.tag.endswith("sectPr")]
        for el in new_els:
            next_sibling.addprevious(el)


def get_or_create_document():
    """Load existing Project_Report.docx or create an A4 document."""
    if os.path.exists(OUTPUT_FILE):
        try:
            return Document(OUTPUT_FILE)
        except PermissionError:
            print(f"[ERROR] '{OUTPUT_FILE}' is open in Word. Close it and retry.")
            raise SystemExit(1)
    os.makedirs(DOCS_DIR, exist_ok=True)
    doc = Document()
    for section in doc.sections:
        section.page_width = Inches(8.27)
        section.page_height = Inches(11.69)
        section.top_margin = Inches(0.8)
        section.bottom_margin = Inches(0.8)
        section.left_margin = Inches(0.8)
        section.right_margin = Inches(0.8)
    return doc


def add_document_header(doc):
    """Add university, course, and 3-member group header if not present."""
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                if "۴۰۲۳۱۰۳۵" in cell.text:
                    return
    table = doc.add_table(rows=1, cols=2)
    apply_table_rtl_and_borders(table)
    cell_right, cell_left = table.cell(0, 0), table.cell(0, 1)
    p_uni = cell_right.paragraphs[0]
    apply_rtl_to_p(p_uni)
    style_run_fa(p_uni.add_run(), UNIVERSITY, size_pt=11, bold=True, color=COLOR_PRIMARY)
    p_course = cell_right.add_paragraph()
    apply_rtl_to_p(p_course)
    style_run_fa(p_course.add_run(), COURSE_NAME, size_pt=12, bold=True, color=COLOR_SECONDARY)

    for idx, (name, sid) in enumerate(GROUP_MEMBERS):
        p_m = cell_left.paragraphs[0] if idx == 0 else cell_left.add_paragraph()
        apply_rtl_to_p(p_m)
        p_m.alignment = WD_ALIGN_PARAGRAPH.LEFT
        style_run_fa(p_m.add_run(), f"{name} ({sid})", size_pt=10.5, bold=(idx == 0), color=COLOR_TEXT)

    set_cell_shading(cell_right, COLOR_BG_HEADER)
    set_cell_shading(cell_left, COLOR_BG_HEADER)
    p_div = doc.add_paragraph()
    p_div.paragraph_format.space_before = Pt(6)
    p_div.paragraph_format.space_after = Pt(10)
    r_div = p_div.add_run("―" * 52)
    r_div.font.color.rgb = COLOR_SECONDARY
    p_div.alignment = WD_ALIGN_PARAGRAPH.CENTER


def save_document(doc):
    """Save report safely."""
    doc.save(OUTPUT_FILE)
    print(f"[OK] Saved report to: {OUTPUT_FILE}")