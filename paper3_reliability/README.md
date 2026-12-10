# Reliability of EEG microstates in routine clinical EEG: analysis plan and code

This repository timestamps an analysis plan **before** its main results (the reliability scores) were computed.

- `plan/PLAN.md`: the analysis plan, written 10 Dec 2026, with dated amendments appended at the end (the text above
  an amendment is never edited).
- `plan/PLAN.sha256`, `plan/PLAN_history.txt`: SHA-256 of the plan at each version.
- `plan/q1_crosscheck.md`: the one result computed before this push, the cross-tool check (aggregate, 10 people),
  disclosed in amendment 1.
- `code/`: the analysis code as it stands at this push (Python; MICROSTATELAB functions run under GNU Octave).

No EEG data, patient identifiers or per-person results are included. The EEG comes from the Temple University
Hospital EEG Corpus (NEDC), available to researchers on request. Microstate tools used: MICROSTATELAB
(Nagabhushan Kalburgi et al. 2024, Brain Topography), Pycrostates (Férat et al. 2022, JOSS), MNE-Python;
template maps: Koenig et al. 2002, NeuroImage.

## Added after the reliability values were computed (11 Dec 2026)

- `results/paper3_results.md`: all group-level results, with the post hoc notes marked as such.
- `manuscript/`: the manuscript draft (Markdown source and Word file) and its three figures. The figures are drawn
  with Matplotlib by `code/p3_figures.py` directly from the group-level results; `fig2_data.csv` holds the numbers
  behind Figure 2.
- `code/p3_build_docx.py` builds the Word file; `code/ai_style_check.py` is the writing-style check used on the text.
- `code/p3_analyze.py`: one fix since the plan was pushed. The same-montage check failed when a recording file was
  listed twice in the recording table; duplicates are now dropped before the lookup.

The plan in `plan/` is unchanged since the first push.
