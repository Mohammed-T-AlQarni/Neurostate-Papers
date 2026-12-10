"""Build the Paper 3 manuscript (.docx) from paper3_manuscript.md (python-docx).
Format: A4, Times New Roman 12 pt, 1.5 line spacing, continuous line numbers, page numbers, tables and figures
placed where they are first described."""
import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

SRC = Path(sys.argv[1])
OUT = Path(sys.argv[2])
FIG = SRC.parent
FONT = "Times New Roman"


def set_font(run, size=12, bold=None, italic=None):
    run.font.name = FONT
    run._element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic


def add_runs(p, text, size=12, bold=False):
    """**bold** and ^superscript^ markup."""
    for part in re.split(r"(\*\*[^*]+\*\*|\^[^^]+\^)", text):
        if not part:
            continue
        if part.startswith("**"):
            r = p.add_run(part[2:-2])
            set_font(r, size, bold=True)
        elif part.startswith("^"):
            r = p.add_run(part.strip("^"))
            set_font(r, size, bold=bold)
            r.font.superscript = True
        else:
            r = p.add_run(part)
            set_font(r, size, bold=bold)
    return p


def para(doc, text, size=12, bold=False, align=None, space_after=6, line=1.5, indent=False):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_after = Pt(space_after)
    pf.space_before = Pt(0)
    pf.line_spacing = line
    if align:
        p.alignment = align
    add_runs(p, text, size, bold)
    return p


def heading(doc, text, level):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(12 if level == 1 else 8)
    pf.space_after = Pt(6)
    pf.keep_with_next = True
    pf.line_spacing = 1.5
    r = p.add_run(text)
    set_font(r, 14 if level == 1 else 12, bold=True, italic=(level == 3))
    p.style = doc.styles[f"Heading {level}"]
    for rr in p.runs:
        rr.font.color.rgb = RGBColor(0, 0, 0)
        set_font(rr, 14 if level == 1 else 12, bold=True)
    return p


def cell_borders(table):
    tbl = table._tbl
    pr = tbl.tblPr
    b = OxmlElement("w:tblBorders")
    for edge in ("top", "bottom", "insideH"):
        e = OxmlElement(f"w:{edge}")
        e.set(qn("w:val"), "single")
        e.set(qn("w:sz"), "6" if edge != "insideH" else "2")
        e.set(qn("w:color"), "000000" if edge != "insideH" else "BFBFBF")
        b.append(e)
    pr.append(b)


def add_table(doc, caption, rows, note):
    p = para(doc, caption, size=11, bold=True, space_after=4, line=1.0)
    p.paragraph_format.keep_with_next = True
    hdr = [c.strip() for c in rows[0].strip("|").split("|")]
    body = [[c.strip() for c in r.strip("|").split("|")] for r in rows[2:]]
    t = doc.add_table(rows=1 + len(body), cols=len(hdr))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = True
    size = 8.5 if len(hdr) > 5 else 9.5
    for j, h in enumerate(hdr):
        c = t.rows[0].cells[j]
        c.text = ""
        r = c.paragraphs[0].add_run(h)
        set_font(r, size, bold=True)
    for i, row in enumerate(body, 1):
        for j, v in enumerate(row):
            c = t.rows[i].cells[j]
            c.text = ""
            r = c.paragraphs[0].add_run(v)
            set_font(r, size)
    for k, row in enumerate(t.rows):
        trPr = row._tr.get_or_add_trPr()
        cs = OxmlElement("w:cantSplit")
        trPr.append(cs)
        if k == 0:
            trPr.append(OxmlElement("w:tblHeader"))
        for c in row.cells:
            for pp in c.paragraphs:
                pp.paragraph_format.space_after = Pt(1)
                pp.paragraph_format.line_spacing = 1.0
                pp.paragraph_format.keep_with_next = k < len(t.rows) - 1  # keep the table on one page
    cell_borders(t)
    # header row border bottom
    for c in t.rows[0].cells:
        tcPr = c._tc.get_or_add_tcPr()
        bd = OxmlElement("w:tcBorders")
        e = OxmlElement("w:bottom")
        e.set(qn("w:val"), "single")
        e.set(qn("w:sz"), "6")
        e.set(qn("w:color"), "000000")
        bd.append(e)
        tcPr.append(bd)
    if note:
        para(doc, note, size=9.5, space_after=12, line=1.0)
    else:
        para(doc, "", size=6, space_after=6, line=1.0)


def add_figure(doc, file, legend):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(str(FIG / file), width=Cm(11 if file != "fig2.png" else 14))
    lp = para(doc, legend, size=10, space_after=12, line=1.0)
    lp.runs[0].bold = False
    # bold "Figure N." label
    first = lp.runs[0]
    m = re.match(r"(Figure \d+\.)(.*)", first.text, re.S)
    if m:
        first.text = m.group(2)
        lab = lp.runs[0]._element
        r = OxmlElement("w:r")
        lp._p.insert(lp._p.index(lab), r)
        from docx.text.run import Run
        rr = Run(r, lp)
        rr.text = m.group(1)
        set_font(rr, 10, bold=True)


def line_numbers(section):
    ln = OxmlElement("w:lnNumType")
    ln.set(qn("w:countBy"), "1")
    ln.set(qn("w:restart"), "continuous")
    ln.set(qn("w:distance"), "283")
    section._sectPr.append(ln)


def page_numbers(section):
    p = section.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run()
    for kind, txt in (("begin", None), (None, "PAGE"), ("end", None)):
        if kind:
            f = OxmlElement("w:fldChar")
            f.set(qn("w:fldCharType"), kind)
            r._r.append(f)
        else:
            it = OxmlElement("w:instrText")
            it.set(qn("xml:space"), "preserve")
            it.text = txt
            r._r.append(it)
    set_font(r, 10)


def main():
    lines = SRC.read_text(encoding="utf-8").splitlines()
    doc = Document()
    st = doc.styles["Normal"]
    st.font.name = FONT
    st.font.size = Pt(12)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
    for side in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
        setattr(sec, side, Cm(2.5))
    line_numbers(sec)
    page_numbers(sec)
    doc.core_properties.title = "How reliable are EEG microstates in routine clinical EEG?"
    doc.core_properties.author = "Mohammed T. AlQarni, Nawaf Alghamdi, Mohammed Alasad"

    i = 0
    refs = []
    in_refs = False
    while i < len(lines):
        ln = lines[i]
        if not ln.strip():
            i += 1
            continue
        tag = re.match(r"^(TITLE|RUNNING|AUTHORS|AFFIL|CORR|WORDS|KEYWORDS):\s*(.*)$", ln)
        if tag:
            k, v = tag.groups()
            if k == "TITLE":
                para(doc, v, size=16, bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=12)
            elif k == "AUTHORS":
                para(doc, v, size=12, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=6)
            elif k == "AFFIL":
                para(doc, v, size=11, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=12)
            elif k == "RUNNING":
                para(doc, f"**Running title:** {v}", size=11, space_after=4)
            elif k == "CORR":
                para(doc, v, size=11, space_after=4)
            elif k == "WORDS":
                para(doc, f"**Word count:** {v}", size=11, space_after=4)
                doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
            elif k == "KEYWORDS":
                para(doc, f"**Keywords:** {v}", size=12, space_after=6)
                doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
            i += 1
            continue
        if ln.startswith("# "):
            t = ln[2:].strip()
            in_refs = t == "References"
            if t in ("Declarations", "References"):
                doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)
            heading(doc, t, 1)
            i += 1
            continue
        if ln.startswith("## "):
            heading(doc, ln[3:].strip(), 2)
            i += 1
            continue
        if ln.startswith("TABLE:"):
            cap = ln[6:].strip()
            rows = []
            i += 1
            while i < len(lines) and lines[i].startswith("|"):
                rows.append(lines[i])
                i += 1
            note = ""
            if i < len(lines) and lines[i].startswith("NOTE:"):
                note = lines[i][5:].strip()
                i += 1
            add_table(doc, cap, rows, note)
            continue
        if ln.startswith("FIGURE:"):
            f, leg = [x.strip() for x in ln[7:].split("|", 1)]
            add_figure(doc, f, leg)
            i += 1
            continue
        if ln.startswith("REF:"):
            p = para(doc, ln[4:].strip(), size=11, space_after=4, line=1.15)
            p.paragraph_format.left_indent = Cm(0.75)
            p.paragraph_format.first_line_indent = Cm(-0.75)
            i += 1
            continue
        para(doc, ln.strip(), space_after=8)
        i += 1
    doc.save(OUT)
    print("saved", OUT)


if __name__ == "__main__":
    main()
