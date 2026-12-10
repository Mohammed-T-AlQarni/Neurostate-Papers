# Paper 3 analysis plan: how reliable are microstate measures in clinical EEG?

Written 10 Dec 2026, **before any Paper 3 result was computed**. The file's SHA-256 is recorded in `PLAN.sha256`.
Any later change is added as a dated amendment at the end; the text above it is never edited.

## What was already seen before this plan (disclosed)

- Study template (our own 4 maps), fitted 5 Dec 2026 on 300 TUSZ train patients: GEV 0.584; half-split stability
  minimum |r| 0.975; closest Koenig 2002 map |r|: A 0.88, B 0.91, C 0.87, D 0.50.
- Two classifier tests used the 24 microstate measures on TUEP (24 Nov exploration, AUC 0.52; Study 1
  `microstates_lr`, AUC about 0.54-0.59). No reliability, channel, length or cross-tool result has been computed.
- Counts of patients with repeat visits (below) were looked up while planning; no EEG of a second visit was read.

## Data (read only)

- Cleaned windows: `NS_DATA` = `C:\NeuroState_Fast\epilepsy\data` (Study 1 package, 30 Nov 2026): 2-20 Hz band
  `x_ms`, 128 Hz, average reference, 4-s windows, first 14 clean minutes per person in session order; seizures
  (+/- 60 s), flat stretches and photic stimulation removed; clipping at +/- 800 uV. 10-channel copies
  (F7 F3 F4 F8 T3 T4 T5 T6 O1 O2, own average reference) exist for every person.
- TUH people in `windows19`: 2,094 (TUEP 199, TUEG Y 306, TUSZ Y 295, TUAB 1,297).
- Repeat visits (2+ sessions in `recordings.csv`): TUEP 112 (76 epilepsy / 36 no epilepsy), TUAB 92, TUEG Y 94,
  TUSZ Y 139 (about 437 people).
- No group labels (epilepsy vs not) are used in any Paper 3 analysis, except to report results separately for
  normals vs people with epilepsy.

## Method fixed for every analysis (the "main pipeline")

1. Maps: **Koenig 2002 normative 4 maps** (MICROSTATELAB file `Templates/Koenig2002.set`, commit `3e142e3`,
   SHA-256 `56244c30...0f8c`), restricted to our 19 channels and average referenced (`koenig2002_19ch.json`).
   Secondary: our study template (SHA-256 `7c321de2...`).
2. Labelling: every sample of `x_ms`, label = map with the highest |spatial correlation| (polarity ignored).
3. Windows that follow each other (start times 4 s apart) are joined into continuous runs; nothing crosses a gap.
4. Smoothing: **segments shorter than 3 samples (23 ms) are removed** with the Pycrostates rule
   (`min_segment_length = 3`). Secondary: no smoothing.
5. Measures per person and map: mean duration (ms), occurrence (per s), coverage (%); the first and last segment
   of every run are unlabeled (truncated), so they count toward neither duration nor occurrence; denominators are
   labeled time. A map that never appears gives NaN, not 0. Also: GEV of the backfit, and transition
   probabilities (secondary).

## Questions and analyses

### Q1. Does our code give the same answer as established tools? (cross-tool check)
- 10 people drawn at random (seed 2026) from TUAB normals, first 14 minutes, Koenig maps.
- (a) Pycrostates 0.6.1 `ModKMeans.predict` with the same fixed maps; (b) MICROSTATELAB `AssignMStates` +
  `QuantifyMSDynamics` (commit `3e142e3`) run under GNU Octave 11.3.0, if it runs.
- Settings compared: all samples without smoothing; all samples with smoothing (Pycrostates segment rule; and
  MICROSTATELAB / Pascual-Marqui smoothing with matched settings); MICROSTATELAB's GFP-peak fitting (its default
  practice) as a method variant.
- Reported: share of samples with the same label; largest difference in each measure. Expected: identical labels
  without smoothing (any difference explained); measure differences come only from stated definition differences.

### Q2. Do the published maps fit our EEG? (map choice and the D problem)
- All 2,094 TUH people: GEV of Koenig maps vs study template, per person (median, IQR), separately for normals and
  people with epilepsy.
- Agreement of each measure computed with Koenig vs study template maps: ICC(2,1) absolute agreement and
  Spearman rho, per map. Expected weakest for D.
- 5-map solution: fitted on the same 300 template patients with the same method; its GEV gain over 4 maps and the
  best match of each of its maps to Koenig A-D.

### Q3. Are the measures stable over time? (repeat visits)
- People with 2+ sessions (about 437). Visit 1 = first session, visit 2 = second session; each cleaned from EDF
  with the Study 1 preprocessing code and settings, unchanged, capped at 14 clean minutes; a visit needs
  >= 3 clean minutes to be included (counts reported).
- Main statistic: ICC(2,1), absolute agreement, two-way random, per measure and map, 95% CI by patient bootstrap
  (2,000). Labels: < 0.5 poor, 0.5-0.75 moderate, 0.75-0.9 good, > 0.9 excellent (Koo & Li 2016).
- Reported separately for TUAB normals and for people with epilepsy (TUEP, TUEG Y, TUSZ Y); also by time between
  visits (< 1 year, >= 1 year).
- Upper bound: within-session split-half (first 7 minutes vs minutes 8-14 of visit 1), same statistic.

### Q4. How many minutes are enough? (length)
- All 2,094 people with >= 14 minutes: measures from the first 1, 2, 3, 5, 7 and 10 minutes vs all 14
  (ICC(2,1) with the 14-minute value), and split-half reliability of two independent k-minute pieces
  (k = 1, 2, 3, 5, 7).
- Smallest length at which every main measure reaches ICC >= 0.75 is reported.

### Q5. What do 10 channels change? (electrodes)
- All 2,094 TUH people: measures from the 19-channel data vs the 10-channel copies (Koenig maps restricted to the
  10 channels, re-referenced and unit-normed, not refitted). ICC(2,1), mean difference (Bland-Altman with limits
  of agreement), per map. Also within-person repeat-visit ICC in 10 channels (from Q3 data) vs 19 channels.

### Q6. What does smoothing change?
- All 2,094 people: smoothing off vs on; median change in each measure and ICC between the two.

### Q7. How much do drowsiness and eye state move the measures?
- Per person, from the 1-40 Hz band: posterior (O1, O2, P3, P4) alpha (8-12 Hz) / theta (4-8 Hz) power ratio as a
  drowsiness index. Spearman rho of each measure with the index; in Q3, change in the index between visits vs
  change in each measure.

### Q8. Do we reproduce published normal values? (validity)
- TUAB normals by age band vs the normative values published with the Koenig 2002 template (values taken from
  the paper's tables once obtained; if they cannot be obtained, this analysis is dropped and the reason given).

## Reporting rules
- Aggregate numbers only; no patient codes, file paths with patient codes, passwords or private links.
- Every result reported, including poor ones. Analyses not listed here are labelled exploratory.
- TUH (NEDC) and the Nigeria / Guinea-Bissau datasets are credited; MICROSTATELAB, Pycrostates, MNE-Python and
  NeuroState-Microstates are cited.

## Amendment 1 (10 Dec 2026, evening): Koenig's MICROSTATELAB becomes the main method

Decided by the project lead before any Paper 3 result except the first person of the Q1 cross-check (seen:
identical labels across our code, Pycrostates and MICROSTATELAB without smoothing; MICROSTATELAB's durations
are one sample shorter by definition; Pascual-Marqui smoothing agreed on 88% of samples between the two tools;
GFP-peak fitting vs all-sample fitting agreed on 73%).

- **Main method:** MICROSTATELAB (commit `3e142e3`) functions `AssignMStates` and `QuantifyMSDynamics`, unchanged,
  run under GNU Octave 11.3.0 (portable, GNU signature verified), with MICROSTATELAB's **default fitting**:
  `PeakFit = 1` (maps fitted at GFP peaks, linear interpolation between peaks), polarity ignored, Koenig 2002 maps.
- Maps: the same Koenig 2002 file, restricted to our 19 (or 10) channels and average referenced, as in the plan.
- Gaps: the continuous runs of a person are joined with EEGLAB `boundary` events; MICROSTATELAB leaves the
  segments next to every boundary and at both ends unassigned.
- Measures: MICROSTATELAB's own definitions (`MeanDuration`: time from the first to the last sample of a segment;
  `MeanOccurrence`: segments per second of assigned time; `Coverage`: % of assigned samples; `IndExpVar`: GEV per
  map; `OrgTM`: transitions).
- Sensitivity (replaces Q6): all-sample fitting with MICROSTATELAB's smoothing (`PeakFit = 0`, `b = 30 ms`,
  `lambda = 5`).
- The Python pipeline (ms_core.py) is kept only for the Q1 cross-check of 10 people, which finishes as planned.
- Everything else in the plan is unchanged.

## Amendment 2 (10 Dec 2026, night): TUEG Y left out of the repeat-visit analysis (Q3)

Made before any repeat-visit EEG was cleaned or analysed. TUEG Y recordings have no seizure timing; Study 1
removed their seizures with its AI seizure detector, which this analysis does not rerun. Q3 therefore uses
TUEP (76 epilepsy / 36 no epilepsy), TUAB normals (92) and TUSZ Y (139): 343 people with 2+ sessions.
Time between visits is known only as calendar years, so Q3 reports "same year" vs "1 year or more" instead of
"< 1 year" vs ">= 1 year".

## Amendment 3 (10 Dec 2026, night): checks that the reliability result is not an artefact

Added before any reliability (ICC) value was computed; at this point only the per-person measure tables exist
(main values, repeat visits, map-choice pass) and the Q1 cross-tool check is done. Q3 adds:

1. **Shuffle control (fake pairs).** Visit 1 of each person is paired with visit 2 of a randomly chosen other
   person (1,000 random derangements, seed 2026); ICC(2,1) per measure. Expected near 0; reported as mean and
   95th percentile. A value well above 0 would mean the pipeline creates similarity by itself.
2. **Positive control (a known-stable EEG measure).** Individual alpha peak frequency per visit (posterior
   channels P3 P4 O1 O2, Welch spectrum of the 2-20 Hz band, peak between 7 and 13 Hz); visit 1 vs visit 2
   ICC(2,1). Expected high, as reported in the literature.
3. **Same-equipment check.** ICC of each measure for pairs whose two visits used the same TUH montage/reference
   (from recordings.csv, first recording of each visit) vs pairs with different ones.
4. **Separate visits.** Confirmed in code that no recording file appears in both visits of a person.

The plan, its amendments and the analysis code are pushed to a GitHub repository before the ICCs are computed,
as an outside timestamp.

## Amendment 4 (11 Dec 2026): state vs trait, and the smallest real change

Added after the Q1-Q7 results were seen (they are reported in results/paper3_results.md), and BEFORE either analysis
below was computed. Both analyses are motivated by those results (moderate between-visit agreement, vigilance
correlations); they are reported as planned in this amendment, and the paper states that they were added after the
first results. Data: the 325 repeat-visit people, main setting (MICROSTATELAB peak fitting, Koenig maps, 19
electrodes), the 12 measures (duration, occurrence, coverage of maps A-D); vigilance index v = log of the posterior
alpha/theta ratio of each visit (already computed, work/visits/alpha_theta.csv).

**Q8. State vs trait.**
(a) For each measure, linear regression of the change between visits (visit 2 minus visit 1) on the change in v,
with intercept; report the slope and R^2 (share of the between-visit change explained by the change in vigilance).
(b) Vigilance-adjusted agreement: each value is corrected with the within-person slope b from (a),
x_adj = x - b * (v - mean v over all 650 visits), and ICC(2,1) is computed on x_adj. To avoid fitting b on the same
people it corrects, b is estimated by 10-fold cross-fitting over people (seed 2026): b for the people of one fold
comes from the other nine folds. 95% intervals by resampling people (1,000 resamples, seed 2026, cross-fitting
repeated in each resample). Reported next to the unadjusted ICC. The same is done for alpha peak frequency.

**Q9. Smallest real change and sample sizes.**
For each measure: standard error of measurement SEM = SD of the between-visit differences / sqrt(2); smallest
detectable change MDC95 = 1.96 * sqrt(2) * SEM, in the measure's units and as % of its visit-1 median; the same from
the two 7-minute halves of one recording (n = 2,029; measurement noise without a time gap). Sample sizes (two-sided
alpha 0.05, power 0.80): (i) paired before/after design, n = ((1.96 + 0.84) * SD_diff / delta)^2; (ii) two
independent groups, n per group = 2 * ((1.96 + 0.84) * SD_v1 / delta)^2; delta = 10% of the visit-1 median. Both
unadjusted and, for (i), with vigilance-adjusted differences from Q8.
