# Side project analysis plan: do EEG microstates track dreaming, or only sleep state?

**Author:** Mohammed Alqarni (College of Medicine, Imam Abdulrahman Bin Faisal University)

**Version 1, locked 11 December 2026.** Revised over three rounds with an independent AI reviewer. Written before any EEG for this project was downloaded or opened. Once locked, the text above the amendments is never edited; every change is a dated amendment with a new SHA-256.

## 1. Question

When someone is woken from non-REM sleep, do the microstates just before waking differ between "I was experiencing something" and "nothing", comparing only awakenings from the same person in the same sleep stage?

**Why it matters.** Microstates change with sleep, anaesthesia and brain injury, and are often called markers of consciousness. But those comparisons change arousal, drugs and brain damage at the same time. Dream reports within one sleep stage remove most of that.

**What we can claim:** microstates and *reported experience*. **Not:** consciousness itself, because a forgotten dream looks the same as no dream.

## 2. What we already knew (disclosed)

- **[Bréchet 2020](https://doi.org/10.1038/s41598-020-74075-z):** 37 people, N2, five maps. With dream reports, map 3 (frontal sources) explained more of the EEG and map 4 (occipital sources) less (GEV; F(1,36) = 25.9 and 65.3).
- **[Sleep-onset study](https://doi.org/10.1007/s10548-022-00923-y), the opposite direction:** 45 people; dream-like ratings went with *more* of a map sharing 93% of its variance with Bréchet's map 4. It rated experience while falling asleep, rather than dream against none.
- **Other EEG measures on the same data:** Lempel-Ziv complexity [did not track dreaming](https://doi.org/10.3389/fnhum.2022.987714) in the Oslo sets, nor spectral power [in the Turku set](https://doi.org/10.1093/nc/niaa006). The [DREAM paper](https://doi.org/10.1038/s41467-025-61945-1) predicted NREM experience only weakly (AUC 0.586, roughly *d* = 0.3).
- **Labels seen:** the DREAM index table, with every report and stage. We used it to count awakenings and design this study. No EEG value has been seen.

## 3. Data (about 21 GB)

| Role | DREAM set | EEG | Experience / none (N2 + N3) | People | Informative people | Share of information |
|---|---|---|---|---|---|---|
| Test | 9 De Gennaro (Rome) | 28 ch, 250 Hz | 186 / 91 | 19 | 18 | 52% |
| Test | 16 Noreika DATA1 (Turku) | 25 ch, 2000 Hz | 70 / 112 | 10 | 9 | 33% |
| Test | 1 Zhang-Wamsley (USA) | 58 ch, 400 Hz | 69 / 41 | 27 | 6 | 6% |
| Test | 17 Aamodt evening (Oslo) | 62 ch, 1000 Hz | 101 / 14 | 24 | 6 | 6% |
| Test | 18 Aamodt morning (Oslo) | 62 ch, 1000 Hz | 51 / 10 | 16 | 4 | 4% |
| **Test total** | | | **477 / 268** | **96** | **43** | |
| Maps and audit only | 13 Tononi (Wisconsin) | 257 ch, 500 Hz | 124 / 107 (N2) | 39 | not counted | |

- **Set 13 is never part of the test:** 32 of Bréchet's 38 people come from the same source study.
- **Included:** last sleep stage N2 or N3, report "Experience" or "No experience". Left out: "without recall", unclear or merged codes (20 in set 9), N1, wake. REM is used only in section 8.
- **Possible extra test set:** [a 2026 study](https://doi.org/10.1371/journal.pbio.3003683) has 1,024 N2 awakenings in 44 people. Its Zenodo record may hold only summary values. If its raw EEG can be had *before reports are unlocked*, it becomes a second, separate test with this same plan.
- **Licence:** CC BY 4.0 for every set according to DataCite (some Figshare pages leave it blank).
- **Storage:** drive C. Originals read-only; no EEG committed or uploaded. Set 9 file names contain initials, so files are renamed to codes on import.

## 4. Fair comparisons: blocks

In set 1, N2 dream reports mostly come from **sleep onset** (45 of 68), but only 14 of 37 "no experience" reports do. A simple comparison would mix dreaming with time asleep.

**Rule:** awakenings are compared only inside a **block**: same person, same set, same sleep stage and, in set 1, same awakening type (from the file name). Only blocks with both kinds of report count: **49 blocks, 43 people, 478 awakenings**.

## 5. EEG processing (identical for every set, reports hidden)

1. **Channels:** our 19 (10-20; T7, T8, P7, P8 renamed T3, T4, T5, T6). Set 13 uses the sensor nearest each position. A set missing more than 2 is dropped.
2. **Trim** flat padding at the end of set 17 and 18 files.
3. **Window:** 60 s to 5 s before the end (55 s). The last 5 s go because some markers were late.
4. **Filter:** **1-30 Hz** zero-phase (set 9 was recorded at about 0.5-30 Hz), 128 Hz, average reference, mirrored edges.
5. **Bad channels:** SD below 0.5 µV, or more than 5 times the median channel. Interpolated; more than 3 bad drops the awakening.
6. **Bad seconds:** any channel above ±300 µV, or 20-30 Hz power more than 5 robust SDs above that awakening's median. Only clean runs of 2 s or longer are kept.
7. **Minimum:** 30 clean seconds.
8. **Checks:** median channel SD must be 3-100 µV, otherwise investigate units. An awakening is flagged if one map covers over 90% or under half of samples get a map.

## 6. Microstate maps

- **Learned from set 13 only, without reports:** all 287 awakenings, the same 55 s, five maps, 19 channels, MICROSTATELAB (commit 3e142e3, Octave 11.3.0). Maps are found per person, then averaged across people with equal weight (polarity ignored, 100 restarts). Then frozen: nothing is fitted to the test sets.
- **Map 3** is whichever of the five correlates most with Koenig map C (front against back).
- **Map 4** is chosen from the other four by two raters, independently, comparing them with Bréchet's Figure 2 (a central pattern), before any report is unlocked: the author, and a separate AI agent that is shown only the five map images and that figure.
- **Gate:** map 3's correlation with Koenig C is at least 0.8, and both raters pick the same map 4. If the gate fails, the "anything at all" test (10.2) becomes the main test at α = .05 and no ±0.4 conclusion is drawn. Then the section 9 table and 10.1 are not used. The only possible conclusions are 10.2's: "some microstate feature differs; which one needs replication" (no direction claimed), or "no evidence in any of 15 measures". The yardstick is run on all measures only; if it fails, add "method not sensitive".
- **Fitting:** GFP peaks, as in Paper 3 (folder `paper3_reliability` in this repository). **GEV** of a map: at the GFP peaks given to that map, the summed squared fit, divided by the summed squared signal at all labelled peaks.
- **Why not Koenig maps:** in Paper 3, C and D were the two maps that depended most on the map set chosen (agreement 0.14 and 0.28). They are a robustness check here.

## 7. The test (only one)

**Dream contrast = GEV(map 3) − GEV(map 4).** Prediction from Bréchet: higher with experience.

1. Divide by the pooled within-block SD, separately per set, using all awakenings whatever the report.
2. Subtract each block's mean. Each person's score is the sum of centred report x centred contrast.
3. **Statistic:** sum of person scores divided by the square root of the sum of their squares.
4. **p value:** reports shuffled within blocks, 10,000 times, two-sided, α = .05, seed 2026.
5. **Effect size:** *d* = sum of person scores ÷ sum of squared centred reports, so informative blocks count more. For each person: (score − *d* × own sum of squared centred reports) ÷ (1 − own share of that total). The standard error is the square root of the sum of squares of these, ÷ the total. 90% and 95% intervals use a t distribution with 30 degrees of freedom. The scaling SD in step 1 uses all N2 and N3 awakenings in the set, whatever the report.
6. **Roles:** the p value alone decides significance; the 90% interval alone decides the ±0.4 margin.

The statistic is the version that kept false alarms at the right level in simulation when effects vary between people.

| True effect *d* | 0 | 0.1 | 0.2 | 0.3 | 0.4 | 0.5 |
|---|---|---|---|---|---|---|
| Chance the test is significant | 5% | 14% | 39% | **71%** | **92%** | 99% |
| Chance the 90% interval is inside ±0.4 | **92%** | 80% | 51% | 21% | 5% | <1% |

(Simulated on the real counts; effect SD between people 0.3.) **Margin ±0.4:** smaller than a rough conversion of Bréchet's effects (about 0.7 and 1.1). It does *not* rule out an effect as small as the DREAM paper's (about 0.3). In simulation the 90% interval covered the truth 90% of the time, and wrongly fell inside the margin 5% of the time when the true effect was 0.4.

**Failures, ties and overlap**
- p = (1 + shuffles at least as extreme, ties included) ÷ 10,001.
- An unreadable or too-short file is dropped, listed and never replaced; a block left with one kind of report is dropped.
- One or two channels missing from a set are interpolated.
- Flagged awakenings (section 5.8) stay in; the result without them is reported.
- A map that never occurs gets GEV and occurrence 0, and duration missing.
- If the owners confirm before unlocking that sets 17 and 18 share people, each shared person is one person in steps 2, 3 and 5 (blocks stay separate); otherwise they are treated as different people, and the result without set 18 is reported.
- In 8.2, "differs" means p < .05, two-sided. In 10.1, a set with any missing time uses power only.

## 8. Two checks on the test itself

**8.1 Sleep-state yardstick: does the method work on these data?** The same contrast, statistic and SD, comparing **N2 with REM, both with experience reported**, in the same person: 40 people, 425 awakenings. Also run on all measures together, as in 10.2. Because REM brings eye movements, it is repeated without Fp1, Fp2, F7 and F8. Blocks are person within set; the stage label (N2 or REM) is shuffled, 10,000 times, two-sided. SDs come from section 7. **It passes only if p < .01 both with 19 channels and without Fp1, Fp2, F7 and F8** (maps restricted to the 15 channels and re-referenced). N2 against N3 (27 people) is descriptive.

Passing shows the pipeline works. It does **not** show it can detect a small dream effect; only the interval speaks to that.

**8.2 Report benchmark: do the dream reports carry any EEG signal?** Same blocks and test as section 7, on log 1-4 Hz power over the back of the head (O1, O2, P3, P4, T5, T6), expected lower with experience ([Siclari 2017](https://doi.org/10.1038/nn.4545)). It does not change section 9, but it qualifies a null:
- Delta differs, microstates do not: the reports carry an EEG signal that this contrast misses.
- Neither differs: weak reports and weak EEG effects cannot be separated.

## 9. How we will read the result

| Dream contrast | 90% interval | Yardstick (8.1) | Conclusion |
|---|---|---|---|
| Significant, predicted direction | Any | Any | **Microstates track reported dreaming.** "Beyond sleep depth" only if 10.1 also passes. If inside ±0.4: real but small |
| Significant, opposite direction | Any | Any | **Contradicts Bréchet** |
| Not significant | Inside ±0.4 | Contrast passes | **The contrast tracks sleep state; any difference with reported dreaming is below 0.4 SD** |
| Not significant | Inside ±0.4 | Contrast fails, all-measures passes | **Difference below 0.4 SD, but this contrast is also insensitive to state** |
| Not significant | Inside ±0.4 | Both fail | **Method not sensitive enough to conclude** |
| Not significant | Crosses ±0.4 | Any | **Inconclusive** |

**The first row is never quoted without 10.1's result,** because a difference in sleep depth alone could make section 7 significant. Results without set 9 and without set 16 are always reported beside the main one. If fewer than 30 people have usable blocks after cleaning, results are descriptive only.

## 10. Headline secondary tests

**10.1 Beyond sleep depth** (only if section 7 is significant; α = .05). Covariates: log 1-4 Hz power averaged over 19 channels, and clock time (time since lights-off in set 16; power only where no time exists). Contrast, report and covariates are centred within block. Per set, contrast and report are each regressed on the covariates; person scores use report residual x contrast residual. p value: contrast residuals shuffled within blocks, 10,000 times (Freedman-Lane). *Failing means "not separable from sleep depth", not "caused by it".*

**10.2 Anything at all** (always reported; α = .05; secondary). Largest studentised statistic over 15 measures (five maps x GEV, duration, occurrence), shuffling reports within blocks. If only this is significant: "some microstate feature differs; which one needs replication". If not: "no evidence in any of 15 measures". **That is not evidence of absence,** because it has no margin.

## 11. Audit of the original finding (set 13)

Bréchet's paper says maps were found *separately* for dream and no-dream sleep, then fitted back. It is unclear whether each condition was fitted with its own maps. If so, small random differences between map sets could look like a consistent difference between conditions.

In set 13 we compute the effect **(a)** with own maps per condition, **(b)** with shared maps, and **(c)** both again after shuffling reports within person (200 times), re-finding and re-matching the maps each time.

We report: how often an ordinary paired test gives p < .05 for any map after Bonferroni (called *inflated* if its 95% interval lies above 5%); the real effect's p value against these shuffles; and the worst map correlation. "With" and "without" experience only, last 30 s, person averages as in Bréchet, 19 channels and then all. Worded neutrally: *"we tested whether condition-specific maps inflate the difference"*. Run **after** the main test; it changes nothing in section 9.

## 12. Other analyses

**Secondary (FDR-corrected):** map 3 and map 4 separately; the size of the dream effect as a share of the N2-REM effect (only if the yardstick passes); any experience (including "without recall") against none, without set 9, which does not separate the two; "without recall" against each; set 13 perception and thought ratings.

**Robustness (reported whatever they show):** leave out each set; each other map as map 4; set-level random-effects estimate; N2 only; last 30 s (Bréchet's window); 120 s; dropping the last 15 s; 2-20 Hz; Koenig four maps; MetaMaps 2023 with 4 to 7 maps; blocks split by night (sets 9, 16); mixed logistic model.

## 13. Order of work

1. Lock this plan (public timestamp).
2. Download; record sizes and checksums.
3. Write and test the code on existing TUH windows.
4. Clean the EEG using a table **with the report column removed**; write a quality report.
5. Learn the set 13 maps, apply the gate in section 6, and freeze them.
6. Dry run with shuffled reports. Any change of method is a dated amendment.
7. Record the code's hash, unlock the reports, run once.

## 14. Limits we already know

- Two sets carry 85% of the information.
- Set 9 recorded yes/no answers only, so some "none" reports may be forgotten dreams. Wrong labels shrink *d*, so ±0.4 bounds *reported*, not true, dreaming.
- Protocols differ (one set after a night without sleep, one after partial sleep loss, one after a learning task).
- The stage label covers only the last 30 s.
- Sets 17 and 18 may share people (to ask).

## 15. Still to settle

- **Ethics:** ask IAU whether analysing public, de-identified data needs an exemption.
- **Registered Report:** decided against (11 Dec 2026). The plan is locked by a public timestamp instead; a null result goes to a journal that publishes null results.
- **Set 16 channels:** confirm its 25 include our 19.
- **Authors:** Mohammed Alqarni, sole author (decided 11 Dec 2026).

## Amendments

### Amendment 1, 11 December 2026 (after cleaning was first run; before any map was learned, any measure computed or any report unlocked)

1. **Reference channel.** In sets 1 and 13, Cz was the recording reference: it never changes in 574 of their 580 files. Its true value under that reference is zero, so in those two sets a Cz that never changes is set to zero, is not called bad, and becomes a normal channel after the average reference. Section 5.5 had treated it as flat and interpolated it, replacing a known value with an estimate. Any other channel that never changes is a dead electrode and is still bad and interpolated, as section 5.5 says.
2. **Facts found, no change of method:** set 16 has all 19 of our channels (section 15). Set 9 labels O1 as "01" (a zero) in every file; it is read as O1. Octave 11.3.0 lacks MATLAB's `contains`, which MICROSTATELAB's `eeg_kMeans` calls; a 3-line stand-in is added on the path and the toolbox is unchanged.

### Amendment 2, 11 December 2026 (record before unlocking the reports; no change of method)

1. **Gate (section 6) passed.** Map 3 is the learned map closest to Koenig C (r = 0.937; 39 people, 284 set 13 awakenings). For map 4, the author and a separate AI agent, shown only the five map pictures and Bréchet's Figure 2, both chose the same map independently (the central map, numbered 5 in the picture). The main test is GEV(map 3) − GEV(that map).
2. **Cleaning:** 1,606 of 1,630 awakenings kept (20 too many bad channels, 2 under 30 clean seconds, 1 too short, 1 file missing from its archive).
3. **Dry run with shuffled reports (step 6) ran without error and changed nothing.** The sleep-state yardstick (8.1) compares sleep stages, not reports (it only keeps awakenings with experience, a subset that the dry run shuffled within blocks), so a close version of its result was seen in the dry run: the main contrast does **not** separate N2 from REM (p = 0.75 with 19 channels, 0.27 with 15), while all 15 measures together do (p < 0.001). The method is not changed because of this; section 9 already says how a null result is read in that case.
4. **Code** (section 13, step 7): SHA-256 of the analysis code files, as listed in `sp_stats.py`, is `34178f31a1d353ad2547c265ce4da031069117c1d0fb15015b4374caace2c599`.

### Amendment 3, 11 December 2026 (correction of a count, after unlocking; no change of method)

Amendment 1 says Cz never changes in "574 of their 580 files". That count was taken from a partial table. Counted over all files, Cz never changes in 589 of 595 files: all 308 in set 1 and 281 of 287 in set 13. The rule and the results are unchanged.

