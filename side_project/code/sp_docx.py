"""Build the Word manuscript from side_project_EBR.md (Experimental Brain Research style)."""
import re
import sys
from pathlib import Path
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, Cm, Mm

MS = Path(__file__).resolve().parents[1] / "manuscript"
src = MS / (sys.argv[1] if len(sys.argv) > 1 else "side_project_EBR.md")
out = MS / (sys.argv[2] if len(sys.argv) > 2 else "Alqarni_microstates_dreams_EBR.docx")
FIG = MS / "figures"

doc = Document()
st = doc.styles["Normal"]
st.font.name = "Times New Roman"; st.font.size = Pt(12)
st.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
st.paragraph_format.line_spacing = 2.0
st.paragraph_format.space_after = Pt(0)
for name, size in (("Heading 1", 14), ("Heading 2", 12)):
    h = doc.styles[name]
    h.font.name = "Times New Roman"; h.font.size = Pt(size); h.font.bold = True
    h.font.italic = name == "Heading 2"; h.font.color.rgb = None
    h.element.rPr.rFonts.set(qn("w:asciiTheme"), "") if False else None
    rf = h.element.rPr.find(qn("w:rFonts"))
    for a in list(rf.attrib):
        del rf.attrib[a]
    for a in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rf.set(qn(a), "Times New Roman")
    h.paragraph_format.space_before = Pt(12); h.paragraph_format.space_after = Pt(6)
    h.paragraph_format.keep_with_next = True; h.paragraph_format.line_spacing = 2.0

sec = doc.sections[0]
sec.page_height, sec.page_width = Mm(297), Mm(210)
for m in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
    setattr(sec, m, Cm(2.5))
ln = OxmlElement("w:lnNumType"); ln.set(qn("w:countBy"), "1"); ln.set(qn("w:restart"), "continuous")
sec._sectPr.append(ln)
fp = sec.footer.paragraphs[0]; fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = fp.add_run()
for tag, txt in (("begin", None), (None, "PAGE"), ("end", None)):
    if tag:
        e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), tag); r._r.append(e)
    else:
        e = OxmlElement("w:instrText"); e.set(qn("xml:space"), "preserve"); e.text = txt; r._r.append(e)


def runs(p, text):
    for part in re.split(r"(\*\*[^*]+\*\*|\*[^*]+\*)", text):
        if not part:
            continue
        if part.startswith("**"):
            p.add_run(part[2:-2]).bold = True
        elif part.startswith("*"):
            p.add_run(part[1:-1]).italic = True
        else:
            p.add_run(part)
    return p


def para(text, bold=False, align=None, indent=None, size=None, spacing=None):
    p = doc.add_paragraph()
    runs(p, text)
    if bold:
        for r_ in p.runs:
            r_.bold = True
    if align:
        p.alignment = align
    if indent is not None:
        p.paragraph_format.left_indent = Cm(indent); p.paragraph_format.first_line_indent = Cm(-indent)
    if size:
        for r_ in p.runs:
            r_.font.size = Pt(size)
    if spacing:
        p.paragraph_format.line_spacing = spacing
    return p


def page_break():
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)


def table(rows):
    cells = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows if not re.match(r"^\|[-| ]+\|$", r.strip())]
    t = doc.add_table(rows=len(cells), cols=len(cells[0]))
    t.style = "Table Grid"
    if len(cells[0]) == 7:
        t.autofit = False
        for j, w in enumerate((1.6, 4.2, 2.3, 2.2, 1.3, 2.4, 2.0)):
            for row in t.rows:
                row.cells[j].width = Cm(w)
            t._tbl.tblGrid.findall(qn("w:gridCol"))[j].set(qn("w:w"), str(int(w * 567)))
    for i, row in enumerate(cells):
        for j, c in enumerate(row):
            cp = t.cell(i, j).paragraphs[0]
            runs(cp, c)
            cp.paragraph_format.line_spacing = 1.0
            for r_ in cp.runs:
                r_.font.size = Pt(9); r_.bold = r_.bold or i == 0
    doc.add_paragraph()


lines = src.read_text(encoding="utf-8").splitlines()
i, figs = 0, []
while i < len(lines):
    L = lines[i]
    if not L.strip():
        i += 1; continue
    if L.startswith("TITLE: "):
        para(L[7:], bold=True, size=14, spacing=1.5)
    elif L.startswith(("AUTHORS: ", "AFFIL: ", "CORR: ", "ORCID: ")):
        para(L.split(": ", 1)[1])
    elif L.startswith("ACKH: "):
        doc.add_heading(L[6:], level=2)
    elif L.startswith("ACK: "):
        para(L[5:]); page_break()
    elif L.startswith("# "):
        h = L[2:]
        if h in ("Abstract",):
            pass
        elif h in ("Introduction", "References", "Figure captions"):
            page_break()
        doc.add_heading(h, level=1)
    elif L.startswith("## "):
        doc.add_heading(L[3:], level=2)
    elif L.startswith("KEYWORDS: "):
        p = doc.add_paragraph(); p.add_run("Keywords ").bold = True; p.add_run(L[10:])
    elif L.startswith("TABLE: "):
        para(L[7:]).paragraph_format.keep_with_next = True
        rows = []
        i += 1
        while i < len(lines) and not lines[i].strip():
            i += 1
        while i < len(lines) and lines[i].startswith("|"):
            rows.append(lines[i]); i += 1
        table(rows); continue
    elif L.startswith("DECL: "):
        head, body = L[6:].split(": ", 1)
        p = doc.add_paragraph(); p.add_run(head + " ").bold = True; runs(p, body)
    elif L.startswith("REF: "):
        para(L[5:], indent=0.75)
    elif L.startswith("FIG: "):
        name, cap = L[5:].split(" | ", 1)
        para(cap); figs.append(name)
        doc.add_picture(str(FIG / f"{name}.png"), width=Cm(15.5))
        doc.add_paragraph()
    elif re.match(r"^\d+\. ", L):
        n, txt = L.split(" ", 1)
        para(n + "\t" + txt, indent=0.75)
    elif L.startswith("- "):
        para("•\t" + L[2:], indent=0.75)
    else:
        para(L)
    i += 1
doc.save(out)
print("saved", out.name, "figures", figs)
