"""AI-writing style check: a re-implementation of the published rules of two open-source GitHub linters,
smellcheck (fbuchinger/smellcheck, MIT: typography, unicode, buzzwords, unnatural words, sentence uniformity) and
dslop (aaazzam/dslop, Apache-2.0: em dash, spaced double hyphen, contrastive / negation patterns, filler adverbs,
weasel connectives, flourishes, structural patterns, sentence-length CV and kurtosis, word-frequency dispersion).
Rules and thresholds as listed in their sources (read Dec 2026). Usage: python ai_style_check.py <file.md>
Checks prose only: lines starting with REF:, table rows (|) and TITLE/AUTHORS/... header lines are skipped for
word and sentence checks, but every line is checked for characters.
"""
import re
import statistics as st
import sys
from collections import Counter

CHARS = {"—": "em dash", "–": "en dash", " ": "non-breaking space", "​": "zero-width space",
         "‌": "zero-width non-joiner", "‍": "zero-width joiner", "﻿": "byte order mark",
         "‘": "curly single quote", "’": "curly single quote", "“": "curly double quote",
         "”": "curly double quote", "…": "ellipsis character", "­": "soft hyphen"}
for c in "       ":
    CHARS[c] = "typographic space"
EMOJI = [(0x1F600, 0x1F64F), (0x1F300, 0x1F5FF), (0x1F680, 0x1F6FF), (0x1F700, 0x1F77F), (0x1F780, 0x1F7FF),
         (0x1F800, 0x1F8FF), (0x1F900, 0x1F9FF), (0x1FA00, 0x1FA6F), (0x1FA70, 0x1FAFF), (0x2600, 0x26FF),
         (0x2700, 0x27BF), (0x1F1E0, 0x1F1FF)]
BUZZ = """delve delves delved delving tapestry tapestries unleash unleashes unleashed unleashing unpack unpacks
unpacked unpacking nuanced nuance nuances multifaceted groundbreaking pivotal transformative revolutionary paradigm
paradigms synergy synergies synergistic holistic robust leverage leverages leveraged leveraging scalable
scalability ecosystem empower empowers empowered empowering streamline streamlines streamlined streamlining
innovative innovation innovations cutting-edge state-of-the-art game-changer game-changing disruptive disrupt
disruption actionable impactful overarching bespoke curated foster fosters fostered fostering facilitate
facilitates facilitated facilitating utilize utilizes utilized utilizing utilization endeavor endeavors endeavour
endeavours commendable meticulous meticulously comprehensive invaluable vibrant dynamic remarkable crucial vital
imperative""".split()
BUZZ_PHRASES = ["it's worth noting", "it is worth noting", "it's important to note", "it is important to note",
                "in conclusion", "in summary", "to summarize", "as mentioned earlier", "as previously mentioned",
                "as noted above", "needless to say", "at the end of the day", "in the realm of",
                "in the landscape of", "the world of", "dive deep", "dive deeper", "deep dive", "shed light on",
                "stands as a testament", "testament to", "let's explore", "let's delve", "let's unpack",
                "navigating the", "journey of", "a wealth of", "a plethora of"]
UNNATURAL = """aforementioned aforesaid heretofore hitherto herein hereof hereinafter therein thereof thereto whereby
wherein whereupon whilst notwithstanding insofar inasmuch forthwith henceforth thenceforth theretofore ergo
effectuate operationalize conceptualize institutionalize incentivize prioritize systematize contextualize
problematize reimagine reconceptualize plenitude preponderance ubiquity ubiquitous efficacy efficacious
perspicacious perspicacity sagacious sagacity propitious auspicious felicitous propound elucidate elucidates
elucidated elucidating elucidation explicate explicates explicated explicating explication delineate delineates
delineated delineating delineation promulgate promulgates promulgated instantiate instantiates instantiated subsume
subsumes subsumed undergird undergirds undergirded presuppose presupposes presupposed dialectic dialectical
epistemological epistemology ontological ontology axiomatically teleological substantiate substantiates
substantiated corroborate corroborates corroborated ameliorate ameliorates ameliorated exacerbate exacerbates
exacerbated proliferate proliferates proliferated mitigate mitigates mitigated obviate obviates obviated reiterate
reiterates reiterated reiterating extrapolate extrapolates extrapolated interpolate interpolates
interpolated""".split()
UNNATURAL_PHRASES = ["vis-à-vis", "inter alia", "mutatis mutandis", "ipso facto", "prima facie", "de facto",
                     "de jure", "modus operandi", "sine qua non", "status quo ante", "ex ante", "ex post"]
DSLOP = {
    "filler-adverb": r"\b(quietly|materially|exactly|actually|really|simply|essentially|fundamentally|effectively|arguably)\b",
    "weasel-connective": r"\b(which means|in turn|so that|which is to say|it is worth noting|the reality is|at the end of the day)\b",
    "flourish": r"\b(worth noting|in the end|to be clear|let me be specific|needless to say|fails to translate|structurally can(?:not|'t)|in a meaningful way|in any real sense)\b",
    "demonstrative-is": r"\b(?:this|that)\s+is\s+the\b",
    "negation-pair": r"\bnot\s+\w+\s*[,.]\s+(?:not|no)\s+\w+",
    "contrastive": r"\b(it'?s not|it isn'?t|this isn'?t|this is not|that'?s not|that isn'?t)\s+(just|merely|simply\s+)?.{1,50}(?:[,;—]|--)\s*(it'?s|it is|this is|that'?s)\b",
    "symmetric-negation": r"\bfine if\b.{0,40}\bwrong if\b|\bnot\b[^,.;\n]{0,30}\bbut\b|,\s*or nothing\.",
    "double-hyphen": r"(?<![-]) -- (?![-])",
}
NEG = r"\bnot\b|\b[a-zA-Z]+n['’]t\b"
STOP = set("""the a an and or but in on at to for of with by from is it its as are was were be been being have has had do
does did will would could should may might shall can this that these those i you he she we they me him her us them
my your his our their not no if so than""".split())
ABBR = r"\b(?:Dr|Mr|Mrs|Ms|Prof|Sr|Jr|vs|e\.g|i\.e|etc|No|Fig|al|ca|approx|vol|ed|est|dept|eq|ref|sec|ch)\."


def words_rx(ws):
    ws = sorted(set(ws), key=len, reverse=True)
    return re.compile(r"(?<![\w-])(" + "|".join(re.escape(w) for w in ws) + r")(?![\w-])", re.I)


def sentences(text, minw):
    t = re.sub(ABBR, lambda m: m.group(0).replace(".", "<DOT>"), text)
    t = re.sub(r"\b([A-Z])\.", r"\1<DOT>", t)
    t = re.sub(r"(\d)\.(\d)", r"\1<DOT>\2", t)
    parts = re.split(r"(?<=[.!?])\s+(?=[A-ZÀ-Ü(])", t)
    out = [p.replace("<DOT>", ".").strip() for p in parts]
    return [s for s in out if len(s.split()) >= minw]


def main(path):
    raw = open(path, encoding="utf-8").read()
    lines = raw.splitlines()
    hits = Counter()
    found = []
    for i, ln in enumerate(lines, 1):
        for ch in ln:
            if ch in CHARS:
                found.append((i, CHARS[ch], ch))
            elif any(a <= ord(ch) <= b for a, b in EMOJI):
                found.append((i, "emoji/symbol", ch))
    prose_lines = [ln for ln in lines if ln.strip() and not ln.startswith(("REF:", "|", "TABLE:", "NOTE:", "FIGURE:",
                                                                             "TITLE:", "RUNNING:", "AUTHORS:",
                                                                             "AFFIL:", "CORR:", "WORDS:", "KEYWORDS:",
                                                                             "#"))]
    prose = "\n\n".join(prose_lines)
    checks = [("buzzword", words_rx(BUZZ)), ("buzz-phrase", words_rx(BUZZ_PHRASES)),
              ("unnatural", words_rx(UNNATURAL)), ("unnatural-phrase", words_rx(UNNATURAL_PHRASES))]
    checks += [(k, re.compile(v, re.I)) for k, v in DSLOP.items()]
    for name, rx in checks:
        for m in rx.finditer(prose):
            s = prose[max(0, m.start() - 40):m.end() + 40].replace("\n", " ")
            found.append((name, m.group(0), s))
    nneg = len(re.findall(NEG, prose, re.I))
    paras = [p for p in prose_lines]
    struct = []
    for p in paras:
        ss = sentences(p, 1)
        for s in ss:
            if s.lower().count(" which ") + s.lower().startswith("which") >= 3:
                struct.append(("which-chain", s[:80]))
            if s.startswith("But ") and len(s.split()) <= 8:
                struct.append(("but-opener", s))
            if len(s.split()) <= 6 and re.match(r"^\s*\S+\s+(?:does|do|doesn'?t|don'?t)(?:\s+not)?\s+\w+\s*[.!?]+\s*$", s, re.I):
                struct.append(("aphorism", s))
        if ss:
            last = ss[-1]
            if re.match(r"^\s*(?:that|this|it|here)(?:'s| is| was| will be)(?:\s+(?:the|a|our))?\s+\w{1,12}\s*[.!?]+\s*$", last, re.I):
                struct.append(("summary-capstone", last))
            if re.match(r"^\s*(?:that|this) is the \w+\s*\.\s*$", last, re.I):
                struct.append(("declarative-callback", last))
        run = 0
        for s in ss:
            run = run + 1 if len(s.split()) <= 7 else 0
            if run >= 3:
                struct.append(("three-beat", s))
                run = 0
    # statistics
    s3 = [len(s.split()) for s in sentences(prose, 3)]
    s2 = [len(s.split()) for s in sentences(prose, 2)]
    cv = st.pstdev(s3) / st.mean(s3)
    m = st.mean(s3)
    m2 = sum((x - m) ** 2 for x in s3) / len(s3)
    m4 = sum((x - m) ** 4 for x in s3) / len(s3)
    kurt = m4 / (m2 * m2) - 3
    sd2 = st.pstdev(s2)
    uni = 1.0 if sd2 <= 4.5 else 0.0 if sd2 >= 12 else 1 - (sd2 - 4.5) / 7.5
    toks = [t for t in re.split(r"[^\w']+", prose) if len(t) > 1]
    chunks = [toks[i:i + 200] for i in range(0, len(toks) - 199, 200)]
    top = [w for w, _ in Counter(t for t in toks if t.lower() not in STOP).most_common(20)]
    disp = []
    for w in top:
        c = [ch.count(w) for ch in chunks]
        mu = st.mean(c)
        if mu > 0:
            disp.append(st.pvariance(c) / mu)
    dispersion = st.mean(disp)
    print(f"# AI-writing style check: {path}")
    print(f"prose words: {len(prose.split())}, sentences: {len(s3)}")
    print("\n## Characters (smellcheck typography/unicode; dslop em dash)")
    chars = [f for f in found if isinstance(f[0], int)]
    print("none" if not chars else "\n".join(f"line {a}: {b} {c!r}" for a, b, c in chars))
    print("\n## Words and phrases (smellcheck buzzwords/unnatural; dslop patterns)")
    words = [f for f in found if not isinstance(f[0], int)]
    print("none" if not words else "\n".join(f"[{a}] '{b}' ... {c} ..." for a, b, c in words))
    print("\n## Structure (dslop)")
    print("none" if not struct else "\n".join(f"[{a}] {b}" for a, b in struct))
    print("\n## Statistics")
    print(f"sentence-length CV {cv:.2f} (dslop flags < 0.30): {'FLAG' if cv < 0.3 else 'ok'}")
    print(f"sentence-length excess kurtosis {kurt:.2f} (dslop flags < 1.5): {'FLAG' if kurt < 1.5 else 'ok'}")
    print(f"word-frequency dispersion {dispersion:.2f} (dslop flags < 0.6): {'FLAG' if dispersion < 0.6 else 'ok'}")
    print(f"sentence-length SD {sd2:.1f} words, uniformity score {uni:.2f} (smellcheck flags > 0): "
          f"{'FLAG' if uni > 0 else 'ok'}")
    print(f"\n(info) dslop 'banned-negation' counts every 'not' / n't: {nneg} in {len(prose.split())} words; "
          f"reported, not treated as an error in scientific prose.")


if __name__ == "__main__":
    main(sys.argv[1])
