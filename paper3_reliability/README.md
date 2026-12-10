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
