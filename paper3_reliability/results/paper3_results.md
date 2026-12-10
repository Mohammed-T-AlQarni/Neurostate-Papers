# Paper 3 results (aggregate)

Method: MICROSTATELAB (commit 3e142e3) under GNU Octave 11.3.0, default GFP-peak fitting, Koenig 2002
maps, 19 channels, cleaned Study 1 windows (PLAN.md with amendments 1-2). ICC = ICC(2,1) absolute
agreement, 95% patient-bootstrap interval; levels after Koo & Li 2016.

## Main values (all TUH people pooled; descriptive)

People: 2094. Median [IQR] per map:

| measure | median | q1 | q3 |
|---|---|---|---|
| duration_ms_A | 64.04 | 58.22 | 72.22 |
| duration_ms_B | 61.83 | 55.95 | 70.08 |
| duration_ms_C | 67.68 | 59.60 | 77.96 |
| duration_ms_D | 58.17 | 49.81 | 68.10 |
| occurrence_A | 3.71 | 3.23 | 4.27 |
| occurrence_B | 3.70 | 3.21 | 4.21 |
| occurrence_C | 4.24 | 3.64 | 4.78 |
| occurrence_D | 3.74 | 3.07 | 4.30 |
| coverage_A | 24.43 | 21.11 | 27.79 |
| coverage_B | 23.52 | 20.33 | 26.94 |
| coverage_C | 28.45 | 24.55 | 33.21 |
| coverage_D | 21.41 | 17.22 | 26.68 |

GEV (total, Koenig maps): median 0.586 [0.497, 0.643]

## Q2. Map choice: Koenig 2002 vs our study template

Study map -> closest Koenig map (|r|): A->C (0.87), B->A (0.88), C->B (0.91), D->D (0.50)

- GEV TUAB normals (n=1297): Koenig median 0.601, study template 0.625; difference (study - Koenig) median 0.023
- GEV people with epilepsy (n=698): Koenig median 0.559, study template 0.617; difference (study - Koenig) median 0.046
- GEV all (n=2094): Koenig median 0.586, study template 0.622; difference (study - Koenig) median 0.030

### Agreement of each measure, Koenig vs study template maps

| measure | ICC | n | level |
|---|---|---|---|
| duration_ms_A | 0.881 | 2094 | good |
| duration_ms_B | 0.653 | 2094 | moderate |
| duration_ms_C | 0.361 | 2094 | poor |
| duration_ms_D | 0.715 | 2094 | moderate |
| occurrence_A | 0.834 | 2094 | good |
| occurrence_B | 0.813 | 2094 | good |
| occurrence_C | 0.683 | 2094 | moderate |
| occurrence_D | 0.589 | 2094 | moderate |
| coverage_A | 0.643 | 2094 | moderate |
| coverage_B | 0.642 | 2094 | moderate |
| coverage_C | 0.137 | 2094 | poor |
| coverage_D | 0.276 | 2094 | poor |

## Q4. How many minutes are enough?

First k minutes vs all 14 minutes:

| minutes | n | min_ICC | median_ICC | worst |
|---|---|---|---|---|
| 1 | 2029 | 0.821 | 0.881 | duration_ms_C |
| 2 | 2029 | 0.888 | 0.910 | duration_ms_C |
| 3 | 2029 | 0.008 | 0.924 | duration_ms_C |
| 5 | 2029 | 0.874 | 0.948 | duration_ms_C |
| 7 | 2029 | 0.960 | 0.969 | duration_ms_C |
| 10 | 2029 | 0.988 | 0.990 | occurrence_B |

Split-half: two independent k-minute pieces of the same recording:

| minutes | n | min_ICC | median_ICC | worst |
|---|---|---|---|---|
| 1 | 2089 | 0.792 | 0.862 | duration_ms_C |
| 2 | 2087 | 0.853 | 0.895 | duration_ms_D |
| 3 | 2085 | 0.003 | 0.902 | duration_ms_C |
| 5 | 2077 | 0.795 | 0.878 | duration_ms_C |
| 7 | 2029 | 0.862 | 0.878 | duration_ms_C |

Smallest piece with every measure at ICC >= 0.75: 1 minutes.

### Q5. 19 vs 10 channels (Koenig maps restricted, not refitted)

| measure | ICC | n | level |
|---|---|---|---|
| duration_ms_A | 0.913 | 2094 | excellent |
| duration_ms_B | 0.830 | 2094 | good |
| duration_ms_C | 0.557 | 2094 | moderate |
| duration_ms_D | 0.700 | 2094 | moderate |
| occurrence_A | 0.726 | 2094 | moderate |
| occurrence_B | 0.722 | 2094 | moderate |
| occurrence_C | 0.547 | 2094 | moderate |
| occurrence_D | 0.749 | 2094 | moderate |
| coverage_A | 0.557 | 2094 | moderate |
| coverage_B | 0.640 | 2094 | moderate |
| coverage_C | 0.263 | 2094 | poor |
| coverage_D | 0.528 | 2094 | moderate |

Bland-Altman (10 minus 19 channels):

| measure | mean_diff_10_minus_19 | loa_low | loa_high |
|---|---|---|---|
| duration_ms_A | 4.92 | -5.68 | 15.53 |
| duration_ms_B | 3.13 | -24.88 | 31.13 |
| duration_ms_C | -11.46 | -40.83 | 17.92 |
| duration_ms_D | -4.24 | -31.34 | 22.87 |
| occurrence_A | 0.59 | -0.18 | 1.37 |
| occurrence_B | 0.61 | -0.05 | 1.26 |
| occurrence_C | -0.75 | -2.18 | 0.67 |
| occurrence_D | -0.21 | -1.47 | 1.04 |
| coverage_A | 5.81 | -1.25 | 12.87 |
| coverage_B | 5.10 | -0.29 | 10.49 |
| coverage_C | -8.26 | -23.77 | 7.25 |
| coverage_D | -2.65 | -15.00 | 9.69 |

### Q6. GFP-peak fitting (main) vs all-sample fitting with smoothing

| measure | ICC | n | level |
|---|---|---|---|
| duration_ms_A | 0.351 | 2094 | poor |
| duration_ms_B | 0.616 | 2094 | moderate |
| duration_ms_C | 0.315 | 2094 | poor |
| duration_ms_D | 0.450 | 2094 | poor |
| occurrence_A | 0.265 | 2094 | poor |
| occurrence_B | 0.264 | 2094 | poor |
| occurrence_C | 0.256 | 2094 | poor |
| occurrence_D | 0.361 | 2094 | poor |
| coverage_A | 0.934 | 2094 | excellent |
| coverage_B | 0.981 | 2094 | excellent |
| coverage_C | 0.962 | 2094 | excellent |
| coverage_D | 0.982 | 2094 | excellent |

## Q7. Drowsiness index (posterior alpha/theta ratio) vs each measure

Alpha/theta median 1.57 [0.67, 3.57].

| measure | spearman_rho |
|---|---|
| duration_ms_A | -0.394 |
| duration_ms_B | -0.336 |
| duration_ms_C | -0.250 |
| duration_ms_D | -0.059 |
| occurrence_A | 0.098 |
| occurrence_B | 0.150 |
| occurrence_C | 0.250 |
| occurrence_D | 0.404 |
| coverage_A | -0.255 |
| coverage_B | -0.169 |
| coverage_C | 0.013 |
| coverage_D | 0.307 |

## Q3. Repeat visits (visit 1 vs visit 2)

Visits cleaned from EDF with the Study 1 code; >= 3 clean minutes at both visits.

### All (19 channels)

| measure | ICC | lo95 | hi95 | n | level |
|---|---|---|---|---|---|
| duration_ms_A | 0.507 | 0.369 | 0.624 | 325 | moderate |
| duration_ms_B | 0.587 | 0.440 | 0.698 | 325 | moderate |
| duration_ms_C | 0.448 | 0.318 | 0.588 | 325 | poor |
| duration_ms_D | 0.447 | 0.308 | 0.577 | 325 | poor |
| occurrence_A | 0.588 | 0.489 | 0.672 | 325 | moderate |
| occurrence_B | 0.555 | 0.442 | 0.646 | 325 | moderate |
| occurrence_C | 0.475 | 0.337 | 0.593 | 325 | poor |
| occurrence_D | 0.641 | 0.544 | 0.719 | 325 | moderate |
| coverage_A | 0.577 | 0.477 | 0.660 | 325 | moderate |
| coverage_B | 0.655 | 0.565 | 0.722 | 325 | moderate |
| coverage_C | 0.515 | 0.420 | 0.586 | 325 | moderate |
| coverage_D | 0.630 | 0.569 | 0.688 | 325 | moderate |

### TUAB normals (19 channels)

| measure | ICC | lo95 | hi95 | n | level |
|---|---|---|---|---|---|
| duration_ms_A | 0.541 | 0.502 | 0.705 | 92 | moderate |
| duration_ms_B | 0.590 | 0.324 | 0.762 | 92 | moderate |
| duration_ms_C | 0.467 | 0.312 | 0.604 | 92 | poor |
| duration_ms_D | 0.559 | 0.400 | 0.691 | 92 | moderate |
| occurrence_A | 0.597 | 0.480 | 0.711 | 92 | moderate |
| occurrence_B | 0.569 | 0.373 | 0.729 | 92 | moderate |
| occurrence_C | 0.526 | 0.341 | 0.656 | 92 | moderate |
| occurrence_D | 0.674 | 0.511 | 0.785 | 92 | moderate |
| coverage_A | 0.637 | 0.497 | 0.726 | 92 | moderate |
| coverage_B | 0.499 | 0.264 | 0.671 | 92 | poor |
| coverage_C | 0.321 | 0.138 | 0.492 | 92 | poor |
| coverage_D | 0.578 | 0.423 | 0.699 | 92 | moderate |

### People with epilepsy (TUEP, TUSZ) (19 channels)

| measure | ICC | lo95 | hi95 | n | level |
|---|---|---|---|---|---|
| duration_ms_A | 0.467 | 0.297 | 0.626 | 199 | poor |
| duration_ms_B | 0.533 | 0.342 | 0.700 | 199 | moderate |
| duration_ms_C | 0.514 | 0.390 | 0.646 | 199 | moderate |
| duration_ms_D | 0.462 | 0.267 | 0.616 | 199 | poor |
| occurrence_A | 0.622 | 0.501 | 0.720 | 199 | moderate |
| occurrence_B | 0.557 | 0.435 | 0.661 | 199 | moderate |
| occurrence_C | 0.439 | 0.290 | 0.552 | 199 | poor |
| occurrence_D | 0.614 | 0.519 | 0.707 | 199 | moderate |
| coverage_A | 0.564 | 0.424 | 0.680 | 199 | moderate |
| coverage_B | 0.653 | 0.531 | 0.732 | 199 | moderate |
| coverage_C | 0.543 | 0.426 | 0.624 | 199 | moderate |
| coverage_D | 0.618 | 0.517 | 0.701 | 199 | moderate |

### TUEP no epilepsy (19 channels)

| measure | ICC | lo95 | hi95 | n | level |
|---|---|---|---|---|---|
| duration_ms_A | 0.269 | -0.282 | 0.739 | 34 | poor |
| duration_ms_B | 0.454 | -0.129 | 0.724 | 34 | poor |
| duration_ms_C | 0.074 | -0.184 | 0.528 | 34 | poor |
| duration_ms_D | 0.265 | -0.008 | 0.566 | 34 | poor |
| occurrence_A | 0.361 | -0.027 | 0.657 | 34 | poor |
| occurrence_B | 0.510 | -0.009 | 0.804 | 34 | moderate |
| occurrence_C | 0.275 | -0.188 | 0.697 | 34 | poor |
| occurrence_D | 0.080 | -0.401 | 0.590 | 34 | poor |
| coverage_A | 0.292 | -0.078 | 0.547 | 34 | poor |
| coverage_B | 0.580 | 0.232 | 0.778 | 34 | moderate |
| coverage_C | 0.677 | 0.410 | 0.806 | 34 | moderate |
| coverage_D | 0.552 | 0.369 | 0.643 | 34 | moderate |

### All, same calendar year

| measure | ICC | n | level |
|---|---|---|---|
| duration_ms_A | 0.509 | 175 | moderate |
| duration_ms_B | 0.623 | 175 | moderate |
| duration_ms_C | 0.406 | 175 | poor |
| duration_ms_D | 0.426 | 175 | poor |
| occurrence_A | 0.557 | 175 | moderate |
| occurrence_B | 0.528 | 175 | moderate |
| occurrence_C | 0.440 | 175 | poor |
| occurrence_D | 0.579 | 175 | moderate |
| coverage_A | 0.567 | 175 | moderate |
| coverage_B | 0.706 | 175 | moderate |
| coverage_C | 0.624 | 175 | moderate |
| coverage_D | 0.631 | 175 | moderate |

### All, 1 year or more apart

| measure | ICC | n | level |
|---|---|---|---|
| duration_ms_A | 0.335 | 97 | poor |
| duration_ms_B | 0.243 | 97 | poor |
| duration_ms_C | 0.408 | 97 | poor |
| duration_ms_D | 0.432 | 97 | poor |
| occurrence_A | 0.564 | 97 | moderate |
| occurrence_B | 0.560 | 97 | moderate |
| occurrence_C | 0.424 | 97 | poor |
| occurrence_D | 0.533 | 97 | moderate |
| coverage_A | 0.544 | 97 | moderate |
| coverage_B | 0.439 | 97 | poor |
| coverage_C | 0.304 | 97 | poor |
| coverage_D | 0.554 | 97 | moderate |

### All, 10 channels

| measure | ICC | n | level |
|---|---|---|---|
| duration_ms_A | 0.494 | 325 | poor |
| duration_ms_B | 0.627 | 325 | moderate |
| duration_ms_C | 0.501 | 325 | moderate |
| duration_ms_D | 0.435 | 325 | poor |
| occurrence_A | 0.604 | 325 | moderate |
| occurrence_B | 0.521 | 325 | moderate |
| occurrence_C | 0.477 | 325 | poor |
| occurrence_D | 0.613 | 325 | moderate |
| coverage_A | 0.605 | 325 | moderate |
| coverage_B | 0.637 | 325 | moderate |
| coverage_C | 0.561 | 325 | moderate |
| coverage_D | 0.523 | 325 | moderate |

### Upper bound: minutes 0-7 vs 7-14 of the same recording (all TUH people)

| measure | ICC | n | level |
|---|---|---|---|
| duration_ms_A | 0.877 | 2029 | good |
| duration_ms_B | 0.970 | 2029 | excellent |
| duration_ms_C | 0.862 | 2029 | good |
| duration_ms_D | 0.880 | 2029 | good |
| occurrence_A | 0.869 | 2029 | good |
| occurrence_B | 0.867 | 2029 | good |
| occurrence_C | 0.897 | 2029 | good |
| occurrence_D | 0.917 | 2029 | excellent |
| coverage_A | 0.872 | 2029 | good |
| coverage_B | 0.881 | 2029 | good |
| coverage_C | 0.871 | 2029 | good |
| coverage_D | 0.901 | 2029 | excellent |

Change between visits vs change in the drowsiness index (Spearman):

| measure | rho_change_vs_alpha_theta_change |
|---|---|
| duration_ms_A | -0.314 |
| duration_ms_B | -0.346 |
| duration_ms_C | -0.227 |
| duration_ms_D | -0.245 |
| occurrence_A | 0.222 |
| occurrence_B | 0.247 |
| occurrence_C | 0.269 |
| occurrence_D | 0.239 |
| coverage_A | -0.074 |
| coverage_B | -0.100 |
| coverage_C | 0.085 |
| coverage_D | 0.056 |

## Q3 controls (amendment 3)

### 1. Shuffle control (visit 1 paired with another person's visit 2; 1,000 shuffles)

| measure | shuffled_ICC_mean | shuffled_ICC_p95 |
|---|---|---|
| duration_ms_A | -0.000 | 0.091 |
| duration_ms_B | -0.003 | 0.092 |
| duration_ms_C | -0.001 | 0.097 |
| duration_ms_D | -0.002 | 0.095 |
| occurrence_A | -0.003 | 0.091 |
| occurrence_B | -0.000 | 0.099 |
| occurrence_C | -0.003 | 0.088 |
| occurrence_D | -0.002 | 0.086 |
| coverage_A | -0.002 | 0.090 |
| coverage_B | 0.001 | 0.092 |
| coverage_C | -0.004 | 0.084 |
| coverage_D | -0.000 | 0.087 |

### 2. Positive control: individual alpha peak frequency, visit 1 vs visit 2

ICC(2,1) 0.441 [0.326, 0.548], n = 325; median 8.00 Hz.

### 3. Same-equipment check (montage of the first recording of each visit)

Same montage at both visits: 288; different: 37.

| measure | ICC_same_montage | ICC_different_montage |
|---|---|---|
| duration_ms_A | 0.511 | 0.458 |
| duration_ms_B | 0.571 | 0.659 |
| duration_ms_C | 0.446 | 0.474 |
| duration_ms_D | 0.452 | 0.412 |
| occurrence_A | 0.586 | 0.594 |
| occurrence_B | 0.552 | 0.586 |
| occurrence_C | 0.462 | 0.543 |
| occurrence_D | 0.653 | 0.490 |
| coverage_A | 0.592 | 0.403 |
| coverage_B | 0.644 | 0.711 |
| coverage_C | 0.516 | 0.516 |
| coverage_D | 0.643 | 0.447 |

### 4. Separate visits

People with a recording file in both visits: 0 of 325.

## Post hoc notes (not in the plan; checked after seeing the results, reported as such)

1. **3-minute anomaly.** The ICC of 0.008 for map C duration at 3 minutes (first 3 minutes and first split-half piece)
   comes from one recording. In its first 3 minutes only 38 s of clean EEG were left, 21% of samples were
   assigned, and map C covered 99.8% (one "segment" of 19 s). Without that recording the ICC is 0.912. As planned, no
   recording is removed from the main tables. Suggested quality rule for later plans: flag a recording when a
   single map covers > 90% or fewer than half the samples are assigned.
2. **Alpha peak control.** In 29% of visits the 7-13 Hz maximum sits at the 7 Hz edge (no clear alpha peak:
   drowsy or slow EEG). ICC 0.441 as planned; 0.461 when both visits have a real peak (n = 178); 0.620 with the
   7-13 Hz centre of gravity. A well-known stable EEG feature is only moderately stable between these clinical
   visits, in the same range as the microstate measures (0.45-0.65), while the within-recording halves give
   0.86-0.97.
