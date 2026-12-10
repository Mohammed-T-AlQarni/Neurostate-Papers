TITLE: Reliability of EEG microstates in routine clinical EEG: repeat visits, vigilance and the smallest detectable change in 2,094 hospital recordings

RUNNING: Reliability of microstates in clinical EEG

AUTHORS: Mohammed T. AlQarni^1,*^, Nawaf Alghamdi^2^

AFFIL: ^1^ College of Medicine, Imam Abdulrahman Bin Faisal University, Dammam, Saudi Arabia

AFFIL: ^2^ College of Computer Science and Information Technology, Imam Abdulrahman Bin Faisal University, Dammam, Saudi Arabia

CORR: * Corresponding author: Mohammed T. AlQarni, College of Medicine, Imam Abdulrahman Bin Faisal University, Dammam, Saudi Arabia. E-mail: [corresponding author e-mail]

ORCID: Mohammed T. AlQarni [ORCID]; Nawaf Alghamdi [ORCID]

ACK: We thank the Neural Engineering Data Consortium at Temple University for making the TUH EEG corpora available, and the developers of MICROSTATELAB, Pycrostates, MNE-Python, EEGLAB and GNU Octave.

WORDS: Abstract 248 words; main text 5,741 words (Introduction to Conclusions, without tables and legends); 8 tables; 4 figures.

# Abstract

EEG microstates are proposed as markers of brain state in epilepsy and other disorders, but their reliability is known mainly from healthy laboratory volunteers. We measured it in routine hospital EEG (Temple University Hospital corpus) with MICROSTATELAB at default settings and the Koenig 2002 maps, following an analysis plan time-stamped in advance. In 2,094 recordings, two halves of one recording agreed well (intraclass correlation, ICC(2,1), 0.86 to 0.97 for duration, occurrence and coverage of maps A to D), and 2 minutes of clean EEG reproduced the 14-minute values (ICC at least 0.89). Between two hospital visits in 325 people, agreement was moderate (ICC 0.45 to 0.66), similar with normal EEG and with epilepsy, and lower when visits were a year or more apart; pairing visits of different people gave values near 0. Alpha peak frequency was no more stable (ICC 0.44). Changes in a posterior alpha/theta vigilance index explained 7% to 16% of the change in durations between visits and at most 2% of the change in coverage, and correcting for them raised agreement by at most 0.05. The smallest change in one person that exceeded measurement variation was 40% to 71% of the median between visits and 20% to 34% within a recording. Detecting a 10% change would need 34 to 103 people in a paired design, or 88 to 230 per group. Electrode number, template maps and fitting method each changed some measures substantially. Clinical microstate measures suit group studies with fixed settings, not single-patient follow-up.

KEYWORDS: EEG microstates; test-retest reliability; clinical EEG; epilepsy; vigilance; smallest detectable change

# 1. Introduction

The scalp EEG field does not change smoothly. Its topography stays nearly stable for some tens of milliseconds and then switches quickly to a new configuration (Lehmann et al. 1987). These periods of quasi-stable topography are called microstates. Across many studies, four map classes, labelled A to D, explain most of the variance of resting EEG (Koenig et al. 2002; Michel and Koenig 2018). For each map, three temporal measures are usually reported: mean duration, occurrence per second and coverage (the share of time the map is present). Differences in these measures have been described in psychiatric and neurological disorders (Khanna et al. 2015; Michel and Koenig 2018; Tarailis et al. 2024), including temporal lobe epilepsy and its treatment (Ricci et al. 2022).

A marker can only be useful if it gives similar values when the same person is measured again. Several studies have measured the test-retest reliability of microstate measures. Khanna et al. (2014) recorded 10 healthy adults three times about 48 hours apart and found high reliability when one set of maps was used for all sessions. Liu et al. (2020) reported moderate to high reliability for recordings longer than 2 minutes. Antonova et al. (2022) found that transition probabilities were less reliable than duration and coverage. The largest study to date, by Kleinert et al. (2024), recorded more than 500 healthy participants twice on each of two days and found good to excellent short-term reliability for durations. Zhang et al. (2021) showed that results become less consistent when fewer than about 20 electrodes are used.

These studies share three features. Participants were healthy, recordings were made in a laboratory with a controlled eye state, and the time between sessions was short. Clinical EEG differs on each point. Patients are often drowsy, take medicines that change the EEG, may have abnormal EEG, and come back months or years later for a reason related to their illness. Recordings are made with clinical electrode montages, sometimes with missing electrodes, and they contain artefacts and photic stimulation. Studies in low-resource settings often use fewer electrodes. It is not known how reliable microstate measures are under these conditions, and in particular whether they are reliable in people with epilepsy.

A reliability coefficient also leaves two practical questions open. If agreement between visits is lower than within a session, is this because the brain state of the patient differs between visits, for example in vigilance, or because of noise that no correction can remove? And how large must a change be, in one patient or in a group, before it can be trusted? A clinician who wants to follow a patient on a new drug, and a researcher who plans a trial, need an answer in the units of the measure, not only a reliability coefficient.

A second problem is that microstate results depend on analysis choices: which template maps are used, whether labels are assigned only at peaks of global field power (GFP) or at every sample, how labels are smoothed, and which software is used. Two widely used open tools, MICROSTATELAB for EEGLAB (Nagabhushan Kalburgi et al. 2024) and Pycrostates for MNE-Python (Férat et al. 2022), make different default choices. How much these choices change the values in clinical data has not been reported.

We therefore measured the reliability of microstate measures in routine clinical EEG from the Temple University Hospital (TUH) EEG corpus (Obeid and Picone 2016). We asked seven questions, fixed in a written analysis plan before any reliability value was computed: (1) do the main tools agree when given the same data and maps; (2) how much does the choice of template maps change the results; (3) how stable are the measures between two hospital visits, in people with normal EEG and in people with epilepsy; (4) how many minutes of EEG are needed; (5) what changes when 10 instead of 19 electrodes are used; (6) how much does the fitting method change the results; and (7) how strongly are the measures related to vigilance. After the first results were seen, two further questions were added to the plan before they were computed: (8) how much of the change between visits is explained by vigilance, and (9) what is the smallest change that exceeds measurement variation, and how many people would a study need. We used the reference implementation, MICROSTATELAB, with its default settings and the Koenig 2002 normative maps. The results therefore describe a standard analysis that other groups can repeat.

# 2. Materials and methods

## 2.1 Data

All EEG came from public corpora of the Temple University Hospital EEG Data Corpus, collected during routine clinical care and released in de-identified form by the Neural Engineering Data Consortium (Obeid and Picone 2016). Four groups were used: people with normal EEG from the TUH Abnormal EEG Corpus (TUAB; Lopez et al. 2015), read from the TUEG v2.0.2 release; people with and without epilepsy from the TUH EEG Epilepsy Corpus (TUEP; Veloso et al. 2017); people with epilepsy from the TUH EEG Seizure Corpus v2.0.6 (TUSZ; Shah et al. 2018); and people with epilepsy from the general corpus (TUEG v2.0.2). One recording set per person was used for the main analyses (2,094 people). The groups are described in Table 1.

The repeat-visit analysis used every person in TUEP, TUAB and TUSZ with at least two recording sessions (343 people). TUEG was left out of this analysis because its recordings have no seizure annotations; in the main data set, seizures in TUEG recordings had been removed with an automated seizure detector, which we did not rerun for new sessions. Visit 1 was the first session and visit 2 the second session, in the order given by the corpus; both visits were cleaned from the original EDF files. People were included when both visits had at least 3 minutes of clean EEG; 325 of 343 met this rule. The time between visits is known only as calendar years.

## 2.2 Analysis plan and changes to it

The analysis plan was written on 10 December 2026, before any microstate measure was computed for this study. It names every comparison, the statistic, the inclusion rules and the interpretation scale. Three dated amendments were added before any reliability value was computed: (1) MICROSTATELAB under GNU Octave became the main method, replacing our own Python implementation, which was kept only for the tool comparison; (2) TUEG was left out of the repeat-visit analysis, for the reason given above; and (3) four control analyses were added (Section 2.7). A fourth amendment, dated 11 December 2026, was added after the results of questions 1 to 7 had been seen and before either of its two analyses was computed (questions 8 and 9, Section 2.6). Those analyses were therefore planned, but not blind to the earlier results. Each version of the plan is identified by its SHA-256 checksum. The plan, its amendments and the analysis code were placed in a public GitHub repository before the reliability values were computed (Section 2.10). Findings examined after the results were seen are labelled post hoc.

Our group had looked at microstate measures in the TUEP data before this study, in exploratory analyses of whether they separate people with and without epilepsy (area under the curve 0.52 to 0.59). Those analyses concerned group differences, which this study does not test, and they did not compute any reliability value.

## 2.3 Preprocessing

Preprocessing was the same for all groups and was done with the code of our earlier work, unchanged. Channel names were mapped to the 19 electrodes of the 10-20 system (Fp1, Fp2, F7, F3, Fz, F4, F8, T3, C3, Cz, C4, T4, T5, P3, Pz, P4, T6, O1, O2). An electrode missing from the file, or flat (standard deviation below 0.5 µV) in at least 95% of its 1-second pieces, was rebuilt from its neighbours with spherical splines (MNE-Python; Gramfort et al. 2013) when one or two electrodes were affected; recordings with three or more were dropped. The signal was re-referenced to the common average and resampled to 128 Hz. For microstate analysis it was band-pass filtered at 2 to 20 Hz. The first 60 seconds of each recording were never used. The data were cut into non-overlapping 4-second windows. A window was dropped when any channel was flat in any 1-second piece, checked before and after re-referencing; when it overlapped an annotated seizure with a margin of 60 seconds; or when it fell within 10 seconds of photic stimulation. Samples were clipped at ±800 µV and no window was dropped for amplitude. For each person the first 14 minutes of clean EEG were kept, taking recordings in session order. Adjacent clean windows were joined into continuous runs; where windows were not adjacent, a boundary was marked. For the 10-electrode analysis, the same windows were reduced to F7, F3, F4, F8, T3, T4, T5, T6, O1 and O2 and re-referenced to the average of those 10 electrodes.

## 2.4 Microstate analysis

Microstate analysis used MICROSTATELAB (Nagabhushan Kalburgi et al. 2024; commit 3e142e3 of the public repository) under GNU Octave 11.3.0 (Eaton et al. 2025), with EEGLAB data structures (Delorme and Makeig 2004). Its two functions for back-fitting and for computing the measures, AssignMStates and QuantifyMSDynamics, were called without change. Each person's runs were passed as one continuous data set with EEGLAB boundary events between runs.

The template maps were the four-class normative maps of Koenig et al. (2002), taken from the template file distributed with MICROSTATELAB. The 21 electrode positions of that file were reduced to our 19 electrodes (A1 and A2 removed) and re-referenced to the common average. For the 10-electrode analysis the same maps were reduced to the 10 electrodes and re-referenced to their average; they were not refitted.

The main setting was the MICROSTATELAB default: maps are fitted at local maxima of GFP, polarity is ignored, and each sample between two peaks takes the label of the nearer peak. MICROSTATELAB sets to unassigned the segments that touch a boundary or either end of the data, because their true length is not known. The alternative setting fitted every sample and smoothed the labels with the method of Pascual-Marqui et al. (1995), with a window of 30 ms and a smoothness penalty of 5.

## 2.5 Measures

For each map we used the three measures as defined in MICROSTATELAB: mean duration of a segment (ms), occurrence (segments per second) and coverage (percentage of assigned samples). We also report global explained variance (GEV). In MICROSTATELAB, the duration of a segment of n samples is (n - 1) divided by the sampling rate, and occurrence is the number of segments divided by the summed duration of all segments. Coverage counts samples. In the peak setting, GEV is computed over the GFP peaks. Transition probabilities were computed but are not analysed here.

## 2.6 Reliability questions

**Q1. Tool agreement.** For 10 TUAB recordings chosen at random (seed 2026), we compared labels and measures from MICROSTATELAB, Pycrostates 0.6.1 (Férat et al. 2022) and our own Python implementation, using the same data and the same Koenig maps. We compared fitting at every sample without smoothing, with removal of segments shorter than 3 samples, with Pascual-Marqui smoothing, and the MICROSTATELAB peak setting.

**Q2. Template maps.** We repeated the main analysis with a set of four maps fitted to clinical TUSZ data in our earlier work: modified k-means clustering in two steps (first per person, then across persons) on the GFP peaks of 300 TUSZ patients who are not part of the present analyses. Each study map was matched to the Koenig map with the highest absolute spatial correlation. We compared GEV and computed the agreement of each measure between the two map sets.

**Q3. Repeat visits.** We computed the agreement of each measure between visit 1 and visit 2 for all 325 people, for TUAB normal recordings, for people with epilepsy (TUEP and TUSZ), and for TUEP people without epilepsy. We repeated this for visits in the same calendar year and visits at least one year apart, and with 10 electrodes. As an upper bound, we computed the agreement between minutes 0 to 7 and minutes 7 to 14 of the same recording in all people with 14 clean minutes.

**Q4. Recording length.** We compared the measures from the first k minutes (k = 1, 2, 3, 5, 7, 10) with those from all 14 minutes, and the measures from two separate k-minute pieces of the same recording (minutes 0 to k and k to 2k, for k = 1, 2, 3, 5, 7).

**Q5. Number of electrodes.** We compared the 19-electrode and 10-electrode measures by agreement and by Bland-Altman analysis (Bland and Altman 1986).

**Q6. Fitting method.** We compared the peak setting with the all-sample setting.

**Q7. Vigilance.** Eye state and sleep stage are not annotated in a usable way. As an index of vigilance we computed the ratio of alpha (8 to 12 Hz) to theta (4 to 8 Hz) power at P3, P4, O1 and O2 (Welch spectra of the 1 to 40 Hz signal), with lower values meaning drowsier EEG or open eyes (Brodbeck et al. 2012). We computed its Spearman correlation with each measure, and the correlation between the change in the index and the change in each measure between visits.

**Q8. Vigilance and the change between visits.** For each measure, the change between visits (visit 2 minus visit 1) was regressed on the change in the log alpha/theta ratio, and we report the share of variance explained (R^2^). Each value was then corrected for vigilance by subtracting the regression slope times the difference between its log ratio and the mean log ratio of all 650 visits, and the ICC was computed again. To avoid fitting the slope on the people it corrects, the slope was estimated by 10-fold cross-fitting across people (seed 2026): the slope for one tenth of the people came from the other nine tenths. Intervals came from 1,000 resamples of people, with the cross-fitting repeated in each. After seeing the result we repeated the correction with each person's own mean log ratio in place of the mean of all visits (post hoc). This version removes only the change in vigilance within a person and leaves stable differences between people in place.

**Q9. Smallest detectable change and sample size.** From the differences between visits we computed the standard error of measurement (SEM, the standard deviation of the differences divided by the square root of 2) and the smallest detectable change at 95% confidence (SDC, 1.96 times the square root of 2 times the SEM), in the units of each measure and as a percentage of its median at visit 1 (Weir 2005; de Vet et al. 2006). The same was done for the two 7-minute halves of one recording. With normal approximations, a two-sided alpha of 0.05 and a power of 0.80, we computed the number of people needed to detect a change of 10% of the median in a paired design (one group measured twice), without and with the vigilance correction of Q8, and in a design comparing two independent groups.

## 2.7 Controls

Four controls were added to the plan before reliability was computed. (1) In a shuffle control, visit 1 of each person was paired with visit 2 of a randomly chosen other person (1,000 random pairings in which nobody was paired with their own second visit); the agreement should then be near zero. (2) As a positive control, we computed individual alpha peak frequency at each visit, the frequency of maximum power between 7 and 13 Hz in the mean spectrum of P3, P4, O1 and O2 (2 to 20 Hz signal, Welch spectra with 0.25 Hz resolution). Alpha peak frequency has been reported to be a stable trait in healthy adults (Grandy et al. 2013). (3) To test whether recording equipment makes visits look alike, we compared agreement in people whose two visits used the same TUH montage with agreement in people whose visits used different montages. (4) We confirmed that no recording file was used in both visits of a person.

## 2.8 Statistics

Agreement was measured with the intraclass correlation coefficient ICC(2,1), a two-way random-effects model for absolute agreement of single measurements (Shrout and Fleiss 1979; McGraw and Wong 1996). This form counts a shift of the whole group between measurements as disagreement and gives lower values than the consistency form. Our implementation was checked against the worked example of Shrout and Fleiss (1979). For the main repeat-visit results, 95% confidence intervals were computed by resampling people with replacement (1,000 resamples, seed 2026, percentile intervals). We interpret ICC values below 0.5 as poor, 0.5 to 0.75 as moderate, 0.75 to 0.9 as good and above 0.9 as excellent (Koo and Li 2016). No recording was removed as an outlier. Only group summaries are reported.

## 2.9 Ethics

The TUH EEG corpora are de-identified and publicly available to researchers under a data use agreement. This secondary analysis did not involve contact with patients. Ethics approval is described under Statements and Declarations.

## 2.10 Software and code availability

Preprocessing and data handling used Python 3 with MNE-Python, NumPy, SciPy and pandas. MICROSTATELAB ran under GNU Octave 11.3.0. Figures were produced with Matplotlib (Hunter 2007) directly from the group-level results; the plotting script is part of the published code. The analysis plan with its amendments and checksums, and all analysis code, are available at https://github.com/Mohammed-T-AlQarni/Neurostate-Papers (folder paper3_reliability).

## 2.11 Use of AI tools

An AI assistant (Claude, Anthropic) was used to write analysis code and to draft the text of this article. The authors checked the code, the results and the text, and take full responsibility for the content.

# 3. Results

## 3.1 Cohorts

Table 1 describes the 2,094 people of the main analyses and the 325 people of the repeat-visit analysis. In the main data, 2,029 people (96.9%) had the full 14 minutes of clean EEG. In the repeat-visit group, the median clean length was 14 minutes at both visits. The two visits were in the same calendar year for 175 people and at least one year apart for 97; the year was missing for 53 TUAB people.

TABLE: **Table 1** Cohorts
| Group | n | Age, years, median [IQR] | Female, % | Repeat visits: n | Age, median | Female, % | Years between visits, median (max) |
|---|---|---|---|---|---|---|---|
| TUAB normal EEG | 1,297 | 44 [31, 55] | 55.7 | 92 | 40.5 | 57.6 | 1 (3); 53 missing |
| TUEP epilepsy | 100 | 52 [43, 63] | 59.0 | 74 | 53 | 63.5 | 0 (8) |
| TUEP no epilepsy | 99 | 59 [47.5, 76] | 50.5 | 34 | 63 | 50.0 | 0 (5) |
| TUSZ epilepsy | 292 | 48.5 [30, 60] | 50.7 | 125 | 50 | 52.8 | 0 (10) |
| TUEG epilepsy | 306 | 47 [33, 60] | 48.4 | not used | | | |
| All | 2,094 | 46 [32, 58] | 53.8 | 325 | | | 0 (10) |
NOTE: Age at the first recording used. Sex was missing for 3 people. IQR, interquartile range.

## 3.2 Tool agreement

Without smoothing, MICROSTATELAB, Pycrostates and our implementation assigned the same map to 100% of samples in all 10 recordings (Table 2). With removal of short segments, Pycrostates and our implementation again agreed on every sample. Coverage was identical across tools. Durations from MICROSTATELAB were one sample (7.8 ms at 128 Hz) shorter, as expected from its definition of duration. Because occurrence is divided by summed duration, MICROSTATELAB also gave higher occurrence; the difference was largest for unsmoothed labels, where segments are only a few samples long. The two implementations of Pascual-Marqui smoothing agreed on 88% of samples, and the peak setting agreed with all-sample fitting on 69% to 73% of samples.

TABLE: **Table 2** Agreement between tools on the same data and maps (10 TUAB recordings)
| Comparison | Same label, min | Same label, median | Largest difference: duration (ms) | occurrence (per s) | coverage (%) |
|---|---|---|---|---|---|
| Our code vs Pycrostates, no smoothing | 1.000 | 1.000 | 0 | 0 | 0 |
| Our code vs MICROSTATELAB, no smoothing | 1.000 | 1.000 | 0 | 0 | 0 |
| Our code vs Pycrostates, segments < 3 samples removed | 1.000 | 1.000 | 0 | 0 | 0 |
| Pycrostates vs MICROSTATELAB, Pascual-Marqui smoothing | 0.880 | 0.886 | 25.3 | 0.55 | 1.36 |
| Segments < 3 samples removed vs MICROSTATELAB peak fitting | 0.693 | 0.715 | 53.5 | 2.35 | 2.19 |
NOTE: Differences in rows 1 to 3 use one shared definition of each measure. With MICROSTATELAB definitions applied to identical labels, durations were one sample (7.8 ms) shorter and coverage was identical.

## 3.3 Microstate values

Table 3 gives the measures for all 2,094 people with the main setting. Map C had the highest coverage and occurrence and map D the lowest coverage. The Koenig maps explained a median of 58.6% of the variance at GFP peaks (IQR 49.7% to 64.3%); with all-sample fitting the median GEV was 48.7%. With the main setting, a median of 100% of samples was assigned to a map; one recording had a single map covering more than 90% of its samples.

TABLE: **Table 3** Microstate measures, main setting (MICROSTATELAB default, Koenig 2002 maps, 19 electrodes, n = 2,094)
| Map | Duration, ms | Occurrence, per s | Coverage, % |
|---|---|---|---|
| A | 64.0 [58.2, 72.2] | 3.71 [3.23, 4.27] | 24.4 [21.1, 27.8] |
| B | 61.8 [56.0, 70.1] | 3.70 [3.21, 4.21] | 23.5 [20.3, 26.9] |
| C | 67.7 [59.6, 78.0] | 4.24 [3.64, 4.78] | 28.5 [24.6, 33.2] |
| D | 58.2 [49.8, 68.1] | 3.74 [3.07, 4.30] | 21.4 [17.2, 26.7] |
NOTE: Median [IQR], all groups pooled. Durations follow the MICROSTATELAB definition; add 7.8 ms to compare with tools that count n samples.

## 3.4 Repeat visits

Between two visits, agreement was moderate for 9 of the 12 measures and poor (ICC 0.45 to 0.48) for durations of maps C and D and occurrence of map C (Table 4, Fig. 1). ICC values ranged from 0.45 to 0.66. Values in people with epilepsy (0.44 to 0.65) were close to those in people with normal EEG (0.32 to 0.67), with overlapping confidence intervals for every measure. In the 34 TUEP people without epilepsy, intervals were wide (lower limits down to -0.40) and estimates are uncertain.

Within the same recording, agreement between minutes 0 to 7 and 7 to 14 was good to excellent for every measure (0.86 to 0.97; Table 4). Agreement between visits in the same calendar year (n = 175) ranged from 0.41 to 0.71; for visits at least a year apart (n = 97) it ranged from 0.24 to 0.56, with the largest drops for durations of maps A and B and coverage of maps B and C. With 10 electrodes, agreement between visits (0.44 to 0.64) was similar to that with 19.

TABLE: **Table 4** Agreement, ICC(2,1), between two visits and within one recording
| Measure | Visits, all (n = 325) | Visits, normal EEG (n = 92) | Visits, epilepsy (n = 199) | Same recording, 0-7 vs 7-14 min (n = 2,029) |
|---|---|---|---|---|
| Duration A | 0.51 [0.37, 0.62] | 0.54 [0.50, 0.71] | 0.47 [0.30, 0.63] | 0.88 |
| Duration B | 0.59 [0.44, 0.70] | 0.59 [0.32, 0.76] | 0.53 [0.34, 0.70] | 0.97 |
| Duration C | 0.45 [0.32, 0.59] | 0.47 [0.31, 0.60] | 0.51 [0.39, 0.65] | 0.86 |
| Duration D | 0.45 [0.31, 0.58] | 0.56 [0.40, 0.69] | 0.46 [0.27, 0.62] | 0.88 |
| Occurrence A | 0.59 [0.49, 0.67] | 0.60 [0.48, 0.71] | 0.62 [0.50, 0.72] | 0.87 |
| Occurrence B | 0.56 [0.44, 0.65] | 0.57 [0.37, 0.73] | 0.56 [0.44, 0.66] | 0.87 |
| Occurrence C | 0.48 [0.34, 0.59] | 0.53 [0.34, 0.66] | 0.44 [0.29, 0.55] | 0.90 |
| Occurrence D | 0.64 [0.54, 0.72] | 0.67 [0.51, 0.79] | 0.61 [0.52, 0.71] | 0.92 |
| Coverage A | 0.58 [0.48, 0.66] | 0.64 [0.50, 0.73] | 0.56 [0.42, 0.68] | 0.87 |
| Coverage B | 0.66 [0.57, 0.72] | 0.50 [0.26, 0.67] | 0.65 [0.53, 0.73] | 0.88 |
| Coverage C | 0.52 [0.42, 0.59] | 0.32 [0.14, 0.49] | 0.54 [0.43, 0.62] | 0.87 |
| Coverage D | 0.63 [0.57, 0.69] | 0.58 [0.42, 0.70] | 0.62 [0.52, 0.70] | 0.90 |
NOTE: ICC [95% bootstrap interval]. Epilepsy: TUEP epilepsy and TUSZ. Main setting, Koenig maps, 19 electrodes.

FIGURE: Fig1.png | **Fig. 1** Agreement, ICC(2,1), of each measure within one recording (circles: minutes 0 to 7 vs 7 to 14, n = 2,029) and between two hospital visits (squares: all 325 people, with 95% bootstrap intervals; triangles: 97 people whose visits were a year or more apart). Shaded bands mark the interpretation scale of Koo and Li (2016)

## 3.5 Controls

In the shuffle control, the mean ICC over 1,000 random pairings was between -0.004 and 0.001 for every measure, and the 95th percentile was between 0.084 and 0.099. Every observed visit-to-visit ICC was more than four times this percentile.

Individual alpha peak frequency had an ICC of 0.44 (95% interval 0.33 to 0.55) between visits, with a median of 8.0 Hz. This was lower than expected from studies in healthy adults.

The two visits used the same montage in 288 people and different montages in 37. Agreement was similar in the two groups and was not consistently higher with the same montage (Table 5). No recording file appeared in both visits of any person.

TABLE: **Table 5** Agreement between visits by recording montage
| Measure | Same montage (n = 288) | Different montage (n = 37) |
|---|---|---|
| Duration A | 0.51 | 0.46 |
| Duration B | 0.57 | 0.66 |
| Duration C | 0.45 | 0.47 |
| Duration D | 0.45 | 0.41 |
| Occurrence A | 0.59 | 0.59 |
| Occurrence B | 0.55 | 0.59 |
| Occurrence C | 0.46 | 0.54 |
| Occurrence D | 0.65 | 0.49 |
| Coverage A | 0.59 | 0.40 |
| Coverage B | 0.64 | 0.71 |
| Coverage C | 0.52 | 0.52 |
| Coverage D | 0.64 | 0.45 |
NOTE: ICC(2,1). Montage of the first recording of each visit.

## 3.6 Recording length

The first 2 minutes reproduced the 14-minute values with an ICC of at least 0.89 for every measure, and the first 7 minutes with at least 0.96 (Fig. 2). In two separate pieces of the same recording, the median ICC rose from 0.86 for 1-minute pieces to 0.90 for 3-minute pieces and then fell to 0.88 for 5- and 7-minute pieces. Longer pieces lie further apart in time, so changes during the recording reduce their agreement even as each piece becomes more precise.

At 3 minutes, the ICC for duration of map C was 0.01, both against 14 minutes and between pieces. A single recording caused this (post hoc): in its first 3 minutes only 38 seconds of clean EEG remained in short runs, and one segment of map C lasted 19 seconds. Without this recording the ICC was 0.91. As planned, the recording was not removed from the tables.

FIGURE: Fig2.png | **Fig. 2** Agreement between the first k minutes and all 14 minutes (circles), and between two separate k-minute pieces of the same recording (squares), in 2,029 to 2,089 recordings. Lines show the median ICC of the 12 measures and bands their interquartile range. The dashed line marks the lower limit of good agreement. At 3 minutes, one fragmented recording lowers the ICC of map C duration to about 0 (Section 3.6)

## 3.7 Number of electrodes

Agreement between 10 and 19 electrodes ranged from 0.26 to 0.91 (Table 6, Fig. 3). Duration of map A agreed best (0.91). With 10 electrodes, coverage and occurrence of maps A and B were higher and those of map C lower; coverage of map C was on average 8.3 percentage points lower, with 95% limits of agreement from -23.8 to 7.3 points.

## 3.8 Template maps

The study maps matched Koenig maps C, A, B and D with absolute spatial correlations of 0.87, 0.88, 0.91 and 0.50. They explained slightly more variance than the Koenig maps: median GEV 0.622 against 0.586 for all people, 0.625 against 0.601 in TUAB normal recordings and 0.617 against 0.559 in people with epilepsy. Agreement between the two map sets was good for duration of map A and occurrence of maps A and B (0.81 to 0.88) and poor for duration of map C (0.36) and coverage of maps C and D (0.14 and 0.28) (Table 6).

## 3.9 Fitting method

Peak fitting and all-sample fitting with smoothing gave nearly the same coverage (ICC 0.93 to 0.98) but different durations (0.32 to 0.62) and occurrences (0.26 to 0.36) (Table 6).

TABLE: **Table 6** Agreement between analysis choices (n = 2,094)
| Measure | 10 vs 19 electrodes: ICC | 10 minus 19: mean difference [95% limits] | Koenig vs study maps: ICC | Peak vs all-sample fitting: ICC |
|---|---|---|---|---|
| Duration A | 0.91 | 4.9 ms [-5.7, 15.5] | 0.88 | 0.35 |
| Duration B | 0.83 | 3.1 ms [-24.9, 31.1] | 0.65 | 0.62 |
| Duration C | 0.56 | -11.5 ms [-40.8, 17.9] | 0.36 | 0.32 |
| Duration D | 0.70 | -4.2 ms [-31.3, 22.9] | 0.72 | 0.45 |
| Occurrence A | 0.73 | 0.59 /s [-0.18, 1.37] | 0.83 | 0.27 |
| Occurrence B | 0.72 | 0.61 /s [-0.05, 1.26] | 0.81 | 0.26 |
| Occurrence C | 0.55 | -0.75 /s [-2.18, 0.67] | 0.68 | 0.26 |
| Occurrence D | 0.75 | -0.21 /s [-1.47, 1.04] | 0.59 | 0.36 |
| Coverage A | 0.56 | 5.8 % [-1.3, 12.9] | 0.64 | 0.93 |
| Coverage B | 0.64 | 5.1 % [-0.3, 10.5] | 0.64 | 0.98 |
| Coverage C | 0.26 | -8.3 % [-23.8, 7.3] | 0.14 | 0.96 |
| Coverage D | 0.53 | -2.7 % [-15.0, 9.7] | 0.28 | 0.98 |
NOTE: Coverage differences in percentage points. Study maps are labelled by the Koenig map they match best.

FIGURE: Fig3.png | **Fig. 3** Agreement of each measure between analysis choices in 2,094 recordings: 10 vs 19 electrodes (circles), Koenig 2002 maps vs maps fitted to clinical data (squares), and fitting at GFP peaks vs at all samples with smoothing (triangles). Shaded bands mark the interpretation scale of Koo and Li (2016)

## 3.10 Vigilance

The median alpha/theta ratio was 1.57 (IQR 0.67 to 3.57). Higher values, meaning more alert EEG, went with shorter durations (Spearman rho -0.39 for map A, -0.34 for B, -0.25 for C and -0.06 for D) and with higher occurrence, most clearly for map D (rho 0.40). Coverage of map D rose (0.31) and coverage of map A fell (-0.26) with higher values. Between visits, the change in the ratio correlated with the change in duration (rho -0.23 to -0.35) and occurrence (0.22 to 0.27), while changes in coverage were almost unrelated to it (|rho| at most 0.10).

## 3.11 Vigilance and the change between visits

Changes in the vigilance index explained 7% to 16% of the change in durations between visits, 10% to 12% of the change in occurrence and at most 2% of the change in coverage (Table 7). The index itself was moderately stable between visits (ICC 0.68). The planned correction did not raise agreement: it changed the ICC by -0.08 to 0.02 and lowered it for durations of maps A to C, occurrence of map D and, slightly, coverage of maps B and D, with intervals of the change excluding zero. People with higher alpha/theta ratios had shorter durations at both visits, so subtracting the index also removed stable differences between people. The post hoc correction within each person raised agreement by at most 0.05 (largest for durations of maps A and B and occurrence of maps C and D), and all intervals overlapped the uncorrected values. Correction lowered the agreement of alpha peak frequency from 0.44 to 0.22, as expected for a measure that is partly built from the same alpha power.

TABLE: **Table 7** Vigilance and agreement between visits (n = 325)
| Measure | Change explained by change in vigilance, R^2^ | ICC, uncorrected | ICC, corrected (planned) | ICC, corrected within person (post hoc) |
|---|---|---|---|---|
| Duration A | 0.14 | 0.51 | 0.43 [0.29, 0.58] | 0.56 [0.44, 0.67] |
| Duration B | 0.16 | 0.59 | 0.54 [0.38, 0.67] | 0.64 [0.50, 0.74] |
| Duration C | 0.08 | 0.45 | 0.37 [0.24, 0.54] | 0.47 [0.36, 0.61] |
| Duration D | 0.07 | 0.45 | 0.47 [0.35, 0.59] | 0.47 [0.34, 0.59] |
| Occurrence A | 0.10 | 0.59 | 0.58 [0.48, 0.67] | 0.62 [0.52, 0.69] |
| Occurrence B | 0.10 | 0.56 | 0.56 [0.44, 0.66] | 0.59 [0.48, 0.68] |
| Occurrence C | 0.12 | 0.48 | 0.48 [0.36, 0.59] | 0.52 [0.40, 0.63] |
| Occurrence D | 0.12 | 0.64 | 0.57 [0.46, 0.67] | 0.68 [0.59, 0.75] |
| Coverage A | 0.01 | 0.58 | 0.57 [0.46, 0.65] | 0.58 [0.47, 0.66] |
| Coverage B | 0.02 | 0.66 | 0.64 [0.55, 0.72] | 0.66 [0.57, 0.73] |
| Coverage C | 0.01 | 0.52 | 0.52 [0.45, 0.60] | 0.51 [0.43, 0.59] |
| Coverage D | 0.01 | 0.63 | 0.60 [0.54, 0.67] | 0.63 [0.57, 0.69] |
| Alpha peak frequency | 0.20 | 0.44 | 0.22 [0.05, 0.38] | not computed |
NOTE: Vigilance index: log of the posterior alpha/theta power ratio. R^2^: share of the variance of the change between visits explained by the change in the index. Planned correction: values corrected toward the mean index of all visits; within-person correction: toward each person's own mean index. ICC [95% interval from 1,000 resamples of people]; the slope was cross-fitted in 10 folds.

## 3.12 Smallest detectable change and sample size

Between visits, the smallest detectable change ranged from 40% to 71% of the median (Table 8, Fig. 4). For duration of map C, a change of 49 ms, against a median of 70 ms, was needed before a change in one person exceeded measurement variation. Within one recording the smallest detectable change was 20% to 34% of the median. To detect a group change of 10% of the median, a paired design would need 34 to 103 people, and 34 to 97 after the vigilance correction; a comparison of two independent groups would need 88 to 230 people per group. Coverage of maps A and B and occurrence of maps A and B needed the fewest people, and duration of map C and coverage of map D the most.

TABLE: **Table 8** Smallest detectable change and sample size for a change of 10% of the median
| Measure | Median, visit 1 | SEM | SDC between visits (% of median) | SDC within recording (% of median) | n, paired | n, paired, vigilance-corrected | n per group, two groups |
|---|---|---|---|---|---|---|---|
| Duration A | 69.8 ms | 14.3 | 39.8 (57%) | 15.8 (23%) | 67 | 58 | 169 |
| Duration B | 67.2 ms | 14.4 | 39.8 (59%) | 13.5 (20%) | 72 | 61 | 192 |
| Duration C | 69.8 ms | 17.8 | 49.4 (71%) | 20.1 (29%) | 103 | 97 | 160 |
| Duration D | 61.7 ms | 13.0 | 36.1 (59%) | 16.4 (27%) | 70 | 66 | 132 |
| Occurrence A | 3.52 /s | 0.54 | 1.51 (43%) | 0.82 (23%) | 38 | 34 | 94 |
| Occurrence B | 3.60 /s | 0.56 | 1.56 (43%) | 0.83 (23%) | 39 | 35 | 93 |
| Occurrence C | 3.86 /s | 0.75 | 2.09 (54%) | 0.86 (22%) | 60 | 54 | 129 |
| Occurrence D | 3.31 /s | 0.64 | 1.77 (53%) | 0.79 (24%) | 58 | 52 | 171 |
| Coverage A | 25.4 % | 3.7 | 10.3 (41%) | 5.4 (21%) | 34 | 34 | 88 |
| Coverage B | 24.4 % | 3.7 | 10.4 (42%) | 5.6 (23%) | 37 | 37 | 117 |
| Coverage C | 27.6 % | 5.1 | 14.0 (51%) | 7.2 (26%) | 53 | 54 | 103 |
| Coverage D | 19.6 % | 4.6 | 12.6 (64%) | 6.7 (34%) | 85 | 85 | 230 |
NOTE: SEM and SDC (smallest detectable change at 95% confidence) in the units of the median; coverage in percentage points. Between visits: 325 people; within recording: minutes 0 to 7 vs 7 to 14 in 2,029 people. Sample sizes for a two-sided alpha of 0.05 and power of 0.80. Main setting, Koenig maps, 19 electrodes.

FIGURE: Fig4.png | **Fig. 4** Smallest detectable change at 95% confidence, as a percentage of the median, within one recording (circles: minutes 0 to 7 vs 7 to 14, n = 2,029) and between two hospital visits (squares, n = 325)

# 4. Discussion

In routine hospital EEG, microstate measures computed with the reference software and its default settings were precise within a recording and moderately stable between visits. Two halves of one recording agreed with ICC values between 0.86 and 0.97. Two visits agreed with ICC values between 0.45 and 0.66, in people with normal EEG and in people with epilepsy alike. Two minutes of EEG were enough to reproduce the 14-minute values closely. A vigilance index explained only a small part of the change between visits. A change in a single patient had to exceed about half of the median before it could be told apart from measurement variation, while group studies of a 10% change need a few dozen to a few hundred people. Electrode number, template maps and fitting method changed some measures substantially.

## 4.1 Precision within a recording

The within-recording agreement is in the range that Kleinert et al. (2024) reported for short-term retest in more than 500 healthy participants, and it is higher than in most smaller studies (Khanna et al. 2014; Liu et al. 2020). This was found in clinical recordings with variable eye state, drowsiness, medicines and artefacts, so these conditions do not prevent precise measurement. Recording length was not a limiting factor above 2 minutes, consistent with Liu et al. (2020). Short recordings, such as those made in low-resource settings, can therefore be analysed, provided the clean segments are not too fragmented. The single recording that broke the 3-minute result shows how one fragmented recording can dominate an ICC; a simple flag for recordings in which one map covers most of the samples would catch such cases.

## 4.2 Stability between visits

Agreement between visits was clearly lower than within a recording. Since two halves of one recording agree closely, sampling noise within a session explains little of this drop; the visits themselves differ. The shuffle control gave values near zero, so the method does not create agreement where none exists. Alpha peak frequency, which is stable over years in healthy adults (Grandy et al. 2013), reached an ICC of only 0.44 between the same visits. In 29% of visits the spectral maximum lay at the lower edge of the search range, a sign of slow or drowsy EEG without a clear alpha peak. When a standard EEG trait changes this much between visits, the patient's condition on the day of recording must vary considerably. Agreement also fell when visits were a year or more apart.

We expected vigilance to account for much of this variation, because microstate durations lengthen with drowsiness and sleep (Brodbeck et al. 2012) and because the vigilance index correlated with duration in our data. It accounted for little. Changes in the index explained at most 16% of the change in any measure, and correction within each person raised agreement by at most 0.05. Two points temper this result. The index is crude: it mixes drowsiness with eye opening and summarises a whole recording in one number, so it may underestimate the role of vigilance. And the index was itself moderately stable (ICC 0.68), with its stable part tied to stable differences in duration between people. Correcting toward the mean of all visits, as planned, therefore removed some real differences between people and lowered agreement. Other factors that differ between hospital visits remain open: medication, disease activity, time since the last seizure, time of day and the reason for the visit. Differences in recording equipment are unlikely to be the main cause, since agreement was similar with the same and with different montages.

Agreement in people with epilepsy was not lower than in people with normal EEG. This matters for studies that use microstates in epilepsy (Ricci et al. 2022), because it suggests that the measures are no less stable in this group, although the absolute level of stability between visits is modest in both.

## 4.3 What size of change can be trusted

The smallest detectable change puts the ICC into units that a clinician can use. Between two hospital visits, a measure had to change by 40% to 71% of its median before a change in one person exceeded measurement variation; for duration of map C this was about 49 ms. Changes of this size are far larger than the group differences usually reported in clinical microstate studies (Tarailis et al. 2024). A change in one patient's microstate values between two routine EEGs, for example after starting a drug, should therefore not be read as an effect of treatment unless it is larger than the values in Table 8. Within one recording, the smallest detectable change was about half as large, so designs that compare conditions within one session can detect smaller effects than designs that compare sessions.

For groups the picture is better. A paired study of a 10% change, such as a before-and-after drug study (Ricci et al. 2022), would need about 35 to 100 people, depending on the measure; a comparison of two groups would need about 90 to 230 per group. Coverage and occurrence of maps A and B need the fewest people. The vigilance correction reduced the paired sample sizes by up to 15% for durations. Visits in our data were often months or years apart, and agreement was higher for visits within the same year, so for the shorter intervals of most drug studies these numbers are probably conservative.

## 4.4 Analysis choices

The tools gave identical labels when given the same data, maps and settings, which supports pooling or comparing results across software when settings are matched. They differ in definitions, however. MICROSTATELAB computes duration as one sample shorter than Pycrostates and divides occurrence by the summed segment duration, so its durations are shorter and its occurrences higher, by an amount that depends on the sampling rate and segment length. Published values from different tools are therefore not directly comparable unless these definitions are taken into account.

The choice of fitting method mattered more. Peak fitting and all-sample fitting gave nearly identical coverage but different durations and occurrences, because the two methods split the same time into segments differently. Coverage is the measure least affected by this choice. Template choice also changed results, most for maps C and D. Map D of the clinical maps matched the Koenig map D poorly (r = 0.50), and results for map D should be interpreted with care when the maps are not the same as those used in other studies. Reducing the electrodes from 19 to 10 shifted coverage between maps A, B and C, in line with the loss of consistency below about 20 electrodes reported by Zhang et al. (2021). Data recorded with different numbers of electrodes should not be pooled without accounting for this.

## 4.5 Recommendations

From these results we suggest the following for microstate studies of clinical EEG: (1) state the software, version, fitting method, smoothing and template maps, and keep them fixed; (2) report how duration and occurrence are defined; (3) use at least 2 minutes, and preferably 5 or more, of clean EEG; (4) record a vigilance index, such as a posterior alpha/theta ratio, and report results with and without it; in repeated designs, correct within each person, because correcting toward a group mean also removes stable differences between people; (5) do not pool recordings with different numbers of electrodes; (6) do not interpret a change in one patient that is smaller than the smallest detectable change (Table 8); (7) plan sample sizes from between-visit variation, not from within-session reliability; and (8) flag recordings in which one map covers most of the samples.

## 4.6 Limitations

The time between visits is known only in calendar years and was missing for 53 people, and the reasons for the second visit are unknown. Eye state was not available, so the alpha/theta ratio mixes drowsiness and eye opening. The repeat-visit group is a selected group of people who returned to the same hospital. The group of people without epilepsy in TUEP was small. All recordings came from one hospital and one family of recording systems; the 10-electrode results came from reducing 19-electrode recordings, not from recordings made with 10 electrodes. Transition probabilities, which earlier studies found less reliable (Antonova et al. 2022; Kleinert et al. 2024), were not analysed. The positive control did not behave as expected; this is informative about the visits, but it means that we have no independent measure that was stable in this group. Questions 8 and 9 were added after the first results were seen, and the within-person vigilance correction was not planned. The sample sizes rest on normal approximations and on the variation between visits in this group, whose visits were often far apart. Finally, the main analysis used the four Koenig maps; studies with more maps or individually fitted maps may give different results.

# 5. Conclusions

EEG microstate measures can be measured precisely in routine clinical EEG, including EEG from people with epilepsy, with 2 minutes of clean data and the reference software at its default settings. Between hospital visits they are only moderately stable, to about the same degree as alpha peak frequency, and a simple vigilance index explains only a small part of the difference. A change in one patient must be large, about half of the median, before it can be trusted, while group studies of a 10% change need a few dozen to a few hundred people. Microstate measures from clinical EEG are suited to group studies with fixed and reported settings, and not to the follow-up of single patients.

# Statements and Declarations

**Competing interests.** [Authors to confirm or edit: The authors have no relevant financial or non-financial interests to disclose.]

**Funding.** [Authors to confirm or edit: The authors declare that no funds, grants, or other support were received during the preparation of this manuscript.]

**Author contributions.** [Authors to complete, for example: Conceptualization: Mohammed T. AlQarni; Methodology: Mohammed T. AlQarni, Nawaf Alghamdi; Software and formal analysis: ...; Writing, original draft: ...; Writing, review and editing: Mohammed T. AlQarni, Nawaf Alghamdi. All authors read and approved the final manuscript.]

**Ethics approval.** This study used only de-identified EEG data that are publicly available to researchers under a data use agreement, and did not involve contact with patients. [Authors to add the decision of the Institutional Review Board of Imam Abdulrahman Bin Faisal University, with its reference number, or the exemption that applies.]

**Consent to participate.** Not applicable; the data were collected during routine clinical care and released in de-identified form by the data provider.

**Data availability.** The EEG data are available from the Neural Engineering Data Consortium, Temple University (https://isip.piconepress.com/projects/nedc/), under its data use agreement. Group-level results are given in the tables. Per-person results cannot be shared under the data use agreement.

**Code availability.** The analysis plan, its amendments with checksums, and all analysis and figure code are available at https://github.com/Mohammed-T-AlQarni/Neurostate-Papers.

# References

REF: Antonova E, Holding M, Suen HC, Sumich A, Maex R, Nehaniv C (2022) EEG microstates: functional significance and short-term test-retest reliability. Neuroimage Rep 2:100089. https://doi.org/10.1016/j.ynirp.2022.100089
REF: Bland JM, Altman DG (1986) Statistical methods for assessing agreement between two methods of clinical measurement. Lancet 1:307-310
REF: Brodbeck V, Kuhn A, von Wegner F, Morzelewski A, Tagliazucchi E, Borisov S, Michel CM, Laufs H (2012) EEG microstates of wakefulness and NREM sleep. NeuroImage 62:2129-2139. https://doi.org/10.1016/j.neuroimage.2012.05.060
REF: de Vet HCW, Terwee CB, Knol DL, Bouter LM (2006) When to use agreement versus reliability measures. J Clin Epidemiol 59:1033-1039. https://doi.org/10.1016/j.jclinepi.2005.10.015
REF: Delorme A, Makeig S (2004) EEGLAB: an open source toolbox for analysis of single-trial EEG dynamics including independent component analysis. J Neurosci Methods 134:9-21. https://doi.org/10.1016/j.jneumeth.2003.10.009
REF: Eaton JW, Bateman D, Hauberg S, Wehbring R (2025) GNU Octave: a high-level interactive language for numerical computations. https://octave.org/doc/latest/
REF: Férat V, Scheltienne M, Brunet D, Ros T, Michel C (2022) Pycrostates: a Python library to study EEG microstates. J Open Source Softw 7:4564. https://doi.org/10.21105/joss.04564
REF: Gramfort A, Luessi M, Larson E, Engemann DA, Strohmeier D, Brodbeck C, Goj R, Jas M, Brooks T, Parkkonen L, Hämäläinen M (2013) MEG and EEG data analysis with MNE-Python. Front Neurosci 7:267. https://doi.org/10.3389/fnins.2013.00267
REF: Grandy TH, Werkle-Bergner M, Chicherio C, Schmiedek F, Lövdén M, Lindenberger U (2013) Peak individual alpha frequency qualifies as a stable neurophysiological trait marker in healthy younger and older adults. Psychophysiology 50:570-582. https://doi.org/10.1111/psyp.12043
REF: Hunter JD (2007) Matplotlib: a 2D graphics environment. Comput Sci Eng 9:90-95. https://doi.org/10.1109/MCSE.2007.55
REF: Khanna A, Pascual-Leone A, Farzan F (2014) Reliability of resting-state microstate features in electroencephalography. PLoS One 9:e114163. https://doi.org/10.1371/journal.pone.0114163
REF: Khanna A, Pascual-Leone A, Michel CM, Farzan F (2015) Microstates in resting-state EEG: current status and future directions. Neurosci Biobehav Rev 49:105-113. https://doi.org/10.1016/j.neubiorev.2014.12.010
REF: Kleinert T, Koenig T, Nash K, Wascher E (2024) On the reliability of the EEG microstate approach. Brain Topogr 37:271-286. https://doi.org/10.1007/s10548-023-00982-9
REF: Koenig T, Prichep L, Lehmann D, Sosa PV, Braeker E, Kleinlogel H, Isenhart R, John ER (2002) Millisecond by millisecond, year by year: normative EEG microstates and developmental stages. NeuroImage 16:41-48. https://doi.org/10.1006/nimg.2002.1070
REF: Koo TK, Li MY (2016) A guideline of selecting and reporting intraclass correlation coefficients for reliability research. J Chiropr Med 15:155-163. https://doi.org/10.1016/j.jcm.2016.02.012
REF: Lehmann D, Ozaki H, Pal I (1987) EEG alpha map series: brain micro-states by space-oriented adaptive segmentation. Electroencephalogr Clin Neurophysiol 67:271-288. https://doi.org/10.1016/0013-4694(87)90025-3
REF: Liu J, Xu J, Zou G, He Y, Zou Q, Gao JH (2020) Reliability and individual specificity of EEG microstate characteristics. Brain Topogr 33:438-449. https://doi.org/10.1007/s10548-020-00777-2
REF: Lopez S, Suarez G, Jungreis D, Obeid I, Picone J (2015) Automated identification of abnormal adult EEGs. In: IEEE Signal Processing in Medicine and Biology Symposium (SPMB), Philadelphia, pp 1-5. https://doi.org/10.1109/SPMB.2015.7405423
REF: McGraw KO, Wong SP (1996) Forming inferences about some intraclass correlation coefficients. Psychol Methods 1:30-46. https://doi.org/10.1037/1082-989X.1.1.30
REF: Michel CM, Koenig T (2018) EEG microstates as a tool for studying the temporal dynamics of whole-brain neuronal networks: a review. NeuroImage 180:577-593. https://doi.org/10.1016/j.neuroimage.2017.11.062
REF: Nagabhushan Kalburgi S, Kleinert T, Aryan D, Nash K, Schiller B, Koenig T (2024) MICROSTATELAB: the EEGLAB toolbox for resting-state microstate analysis. Brain Topogr 37:621-645. https://doi.org/10.1007/s10548-023-01003-5
REF: Obeid I, Picone J (2016) The Temple University Hospital EEG data corpus. Front Neurosci 10:196. https://doi.org/10.3389/fnins.2016.00196
REF: Pascual-Marqui RD, Michel CM, Lehmann D (1995) Segmentation of brain electrical activity into microstates: model estimation and validation. IEEE Trans Biomed Eng 42:658-665. https://doi.org/10.1109/10.391164
REF: Ricci L, Croce P, Pulitano P, Boscarino M, Zappasodi F, Narducci F, Lanzone J, Sancetta B, Mecarelli O, Di Lazzaro V, Tombini M, Assenza G (2022) Levetiracetam modulates EEG microstates in temporal lobe epilepsy. Brain Topogr 35:680-691. https://doi.org/10.1007/s10548-022-00911-2
REF: Shah V, von Weltin E, Lopez S, McHugh JR, Veloso L, Golmohammadi M, Obeid I, Picone J (2018) The Temple University Hospital Seizure Detection Corpus. Front Neuroinform 12:83. https://doi.org/10.3389/fninf.2018.00083
REF: Shrout PE, Fleiss JL (1979) Intraclass correlations: uses in assessing rater reliability. Psychol Bull 86:420-428. https://doi.org/10.1037/0033-2909.86.2.420
REF: Tarailis P, Koenig T, Michel CM, Griškova-Bulanova I (2024) The functional aspects of resting EEG microstates: a systematic review. Brain Topogr 37:181-217. https://doi.org/10.1007/s10548-023-00958-9
REF: Veloso L, McHugh J, von Weltin E, Lopez S, Obeid I, Picone J (2017) Big data resources for EEGs: enabling deep learning research. In: IEEE Signal Processing in Medicine and Biology Symposium (SPMB), Philadelphia, pp 1-3. https://doi.org/10.1109/SPMB.2017.8257044
REF: Weir JP (2005) Quantifying test-retest reliability using the intraclass correlation coefficient and the SEM. J Strength Cond Res 19:231-240. https://doi.org/10.1519/15184.1
REF: Zhang K, Shi W, Wang C, Li Y, Liu Z, Liu T, Li J, Yan X, Wang Q, Cao Z, Wang G (2021) Reliability of EEG microstate analysis at different electrode densities during propofol-induced transitions of brain states. NeuroImage 231:117861. https://doi.org/10.1016/j.neuroimage.2021.117861
