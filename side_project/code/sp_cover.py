"""Cover letter for Experimental Brain Research."""
from pathlib import Path
from docx import Document
from docx.shared import Pt, Cm
from docx.oxml.ns import qn

OUT = Path(__file__).resolve().parents[1] / "manuscript" / "Cover_letter_EBR.docx"
d = Document()
st = d.styles["Normal"]; st.font.name = "Times New Roman"; st.font.size = Pt(12)
st.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
st.paragraph_format.space_after = Pt(8)
for m in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
    setattr(d.sections[0], m, Cm(2.5))
P = [
    "Mohammed Alqarni\nCollege of Medicine, Imam Abdulrahman Bin Faisal University\nDammam, Saudi Arabia\n2240007498@iau.edu.sa\nORCID 0009-0006-5195-8173",
    "12 December 2026",
    "The Editor-in-Chief\nExperimental Brain Research",
    "Dear Editor,",
    "Please consider the enclosed Research Article, \"EEG microstates and reported dream experience in NREM sleep: a pre-registered test in five open datasets\", for publication in Experimental Brain Research.",
    "A widely cited study reported that two EEG microstate maps change strongly, by about one standard deviation, before reports of dreaming from NREM sleep. This finding is often taken as evidence that microstates track conscious experience. I tested it in five independent serial awakening datasets from the open Dream EEG and Mentation (DREAM) database, comparing only awakenings from the same person and sleep stage. The analysis plan was published with a time stamp before any EEG was downloaded, and the main test was run once.",
    "The pre-registered contrast did not differ between awakenings with and without reported experience (d = −0.02, 90% interval −0.20 to 0.17), and effects of the published size are unlikely. The paper reports the limits of this result openly: the same contrast did not separate NREM from REM sleep, and a spectral benchmark of dreaming was also absent. In addition, an audit in data that overlap with the original sample shows that learning microstate maps separately for each condition produces large differences even when the reports are shuffled. This methodological point applies to any microstate comparison between conditions.",
    "I believe the work suits the journal's interest in human electrophysiology and in rigorous, reproducible methods. All data are public, and the analysis plan, its amendments, the code and the frozen maps are available on GitHub.",
    "This manuscript has not been published and is not under consideration elsewhere. I am the sole author and approve the submission. The study received no funding, and I have no competing interests. The use of an AI assistant for code and drafting is described in the Methods.",
    "Suggested reviewers are entered in the submission system.",
    "Thank you for your consideration.",
    "Yours sincerely,\n\nMohammed Alqarni",
]
for t in P:
    p = d.add_paragraph()
    lines = t.split("\n")
    for i, ln in enumerate(lines):
        r = p.add_run(ln)
        if i < len(lines) - 1:
            r.add_break()
d.save(OUT)
print("saved", OUT.name)
