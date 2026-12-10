# Paper 3 Q1: cross-tool check (aggregate, 10 TUAB normals, Koenig 2002 maps)

Labels: share of samples with the same map (over samples labeled by either tool); differences are the
largest absolute difference over the 10 people and 4 maps.

| comparison | same_label_min | same_label_median | dur_ms_max | occ_max | cov_pct_max |
|---|---|---|---|---|---|
| ours vs Pycrostates, no smoothing | 1.0000 | 1.0000 | 0.0000 | 0.0000 | 0.0000 |
| ours vs MICROSTATELAB, no smoothing | 1.0000 | 1.0000 | 0.0000 | 0.0000 | 0.0000 |
| ours vs Pycrostates, min segment 3 | 1.0000 | 1.0000 | 0.0000 | 0.0000 | 0.0000 |
| Pycrostates vs MICROSTATELAB, Pascual-Marqui smoothing | 0.8801 | 0.8860 | 25.2996 | 0.5504 | 1.3576 |
| ours (min seg 3) vs MICROSTATELAB GFP-peak fitting | 0.6930 | 0.7152 | 53.5271 | 2.3480 | 2.1855 |

## Measure definitions on identical labels (longest run per person)

- dur ours-vs-pyc: largest |difference| 0
- dur ours-vs-msl: largest |difference| 7.8125
- occ ours-vs-pyc: largest |difference| 0
- occ ours-vs-msl: largest |difference| 8.61742
- cov ours-vs-pyc: largest |difference| 0
- cov ours-vs-msl: largest |difference| 0
