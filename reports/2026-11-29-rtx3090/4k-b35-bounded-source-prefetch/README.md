# Bounded read-ahead for GPU upload sources on RTX 3090

Lucia followed the officer from the first blue wall panels outside B35 to the STOP sign at A-102. The indexed reference presented 476 frames in 32.737 s. The modified renderer presented 384 in 31.911 s. Both used the Series X profile, native 3840 × 2160 and an 8 GiB working-set ceiling. The unchanged player launcher continues to use the reference renderer.

| On the photographed walk | Reference | Source read-ahead |
| --- | ---: | ---: |
| Native FPS | 14.54 | 12.03 |
| Lowest FPS over any 5 seconds | 11.6 | 10.2 |
| 95th-percentile frame time | 106.63 ms | 129.59 ms |
| Median CPU submission time per reported frame | 65.95 ms | 76.20 ms |
| Buffer refresh within that time | 19.15 ms | 22.70 ms |
| Estimated 3D engine activity per native present | 52.90 ms | 65.32 ms |

The renderer sampled three addresses in eligible 128–512 KiB source copies, with a limit of eight probes and 2 MiB per frame. Seven cumulative reports covered 377 of the 384 presents. There were 2,977 probes and 1,494 working-set queries. All sampled source pages in the completed queries were already resident. No prefetch hint was issued during these 31.032 seconds. The measurements cover selected addresses in eligible copies, so misses elsewhere remain possible. Twelve release checks passed, including tests of bytes and Windows write tracking. [Counter deltas](prefetch-counter.json) · [Implementation](source-page-read-ahead.patch) · [Tests](tests.json)

The camera faced the blue panels more directly at B35 on the modified run. The STOP sign and officer are visible at the end of both runs. The first attempt with read-ahead stayed in the cell and was excluded. One completed run per configuration limits attribution of the FPS difference. Pre-existing lighting artifacts remain visible. The Windows 3D counter covered 30.015 s in the modified run and 32.023 s in the reference. Its time can overlap CPU submission. [Reference landmarks](reference-landmarks.jpg) · [Read-ahead landmarks](candidate-landmarks.jpg) · [Alternate endpoint](first-gate.json) · [Cell crops](cell-window-comparison.jpg) · [Frame pacing](frame-pacing.json) · [GPU intervals](graphics-time.csv)

In the earlier 12.18 and 16.79 FPS walks on the same binary, the slower run averaged 6,695 checks per reported frame versus 6,408 in the faster one, about 4.5% more. Refresh time averaged 29.05 versus 18.60 ms, about 56% more. Five of 34 reports in the slower run exceeded 35 ms on refresh versus one of 29 in the faster run. Extra checks alone would explain little of the difference at constant cost per check. These are means of frame-normalized reports. [Earlier paired walks](../4k-b35-same-binary-phase-difference) · [Refresh counts](same-binary-refresh.json) · [Analysis](refresh_work.py)
