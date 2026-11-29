# Grouping the early buffer refreshes on the B35 escort

On the Ryzen 7 3700X and RTX 3090 the candidate dispatched a median of 5,084 buffers as 2,246.5 tasks per frame, alongside 217.8 individual texture tasks. It offered buffers of at least 256 KiB individually and grouped up to eight adjacent smaller buffers when an initial batch had more than 256 entries. All jobs stayed in one wave. Buffer checks, copies and draw submission retained their original semantics. Eleven release tests passed, including coverage of every input exactly once at the grouping boundaries. [Patch](front-work.patch) · [Tests](tests.json)

| Native Series X 4K, B35 to A-102 | Indexed control | Grouped front refresh |
| --- | ---: | ---: |
| Presents / seconds | 476 / 32.737 | 380 / 36.986 |
| FPS | 14.54 | 10.27 |
| Slowest sliding five seconds | 11.6 FPS | 7.4 FPS |
| P95 frame interval | 106.63 ms | 151.38 ms |
| Median draws per present | 3,894 | 5,299.5 |
| Common draw bands, mean interval | 66.58 ms | 86.90 ms |
| Median submission time | 65.95 ms | 96.8 ms |
| Buffer refresh inside list steps | 19.15 ms | 25.6 ms |

Across 35 native reports, the front refresh measured a median 19.409 ms wall time from before its small-batch filtering to the workers finishing. The number of tasks fell by over half. The measured walk still ran slower, including after matching draw bands. The pipeline compilation backlog was 37–106 compared with 15–29 on the control. Both runs kept the 8 GiB resident limit and disabled frame generation. The different workload and queue prevent attributing the entire frame gap to the scheduler. [Worker samples](front-upload-front_groups.csv) · [Comparison](comparison.json) · [Complete frame intervals](frame-pacing.json)

The start photograph faces down the corridor as the officer enters at the left. The finish shows Lucia and the officer next to the STOP sign. The grouped run's first side view of the sign already contains the officer. Both runs preserve native 3840 × 2160 output. The images document detail and scene differences at two landmarks. [Reference route](reference-landmarks.jpg) · [Candidate route](candidate-landmarks.jpg) · [Cell detail](cell-window-comparison.jpg)
