# Avoiding redundant buffer checks on the walk from B35 to A-102

The candidate starts from the stable batched-descriptor renderer. It enumerates buffer ranges on demand, so a flush can immediately reuse the active submission-wide write query. Each shadow buffer also keeps its page stamps and the last and longest copied subranges behind a single lock. Both changes preserve the original rules for partial writes and overlapping ranges. Seven release tests exercised the memory-copy logic, actual D3D12 buffer values and exact lighting-plane pixels.

The candidate returned 11.63 FPS against 7.95 FPS in the new control. Three gaps between presents in the control lasted 11.89, 4.97 and 4.41 seconds, accounting for 21.27 seconds of its 54.46-second walk. The candidate's longest interval was 199 ms. In the control's 4.41-second gap one buffer operation reported 4.286 seconds transferring 2.81 MiB. Sampling inside the two longer gaps recorded eight and one hard process page faults respectively, and the renderer logged no slow buffer transfer in either. The cause of those two pauses remains open. [Control gaps](control-stalls.json) · [Candidate gaps](candidate-stalls.json)

The candidate's median submission time was 77.95 ms against 70.70 ms in the new control. Its p95 frame interval was also higher. The candidate processed a median 8,954 refresh requests per reported frame compared with 7,228.5 in the control. The original stable walk previously ran at 12.82 FPS. These differences prevent attributing the overall FPS gain to faster routine command preparation on this one pair. [Earlier stable walk and timing breakdown](https://github.com/danekbiglike/leonida-rtx3090-bringup/tree/d5a00510625768fd5ab010cecd81b18a213dd257/reports/2026-11-29-rtx3090/b35-stable-command-preparation-breakdown)

| Build | Presents / seconds | FPS | Slowest full 5 s, FPS | p95, ms | Submission, ms | List steps, ms | Buffer refresh within steps, ms | Draws per present |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Control | 433 / 54.461 | 7.95 | 0.0 | 132.06 | 70.70 | 30.15 | 19.70 | 5057 |
| Candidate | 217 / 18.665 | 11.63 | 10.0 | 145.21 | 77.95 | 38.15 | 23.50 | 5402 |

Each run follows Lucia from the cell block at B35 to the office and barred Social Room entrance A-102. The two fixed visual references select the endpoints before reading the native present timestamps. The input can give different camera angles and route durations. The table includes one run per renderer. Stage values are medians of the one-second reports. The buffer refresh time is part of list steps.

Both runs used the same Ryzen 7 3700X, RTX 3090, SSD, Series X settings, 3840 × 2160 output and an 8 GiB working-set ceiling. Frame generation and DLSS were off. The renderer hashes, missing-pipeline counters and memory headroom are in the quality files. The patch preserves the render settings. The endpoint images and GPU correctness tests cover a subset of possible visual regressions.

[Control endpoints](control-landmarks.jpg) · [Candidate endpoints](candidate-landmarks.jpg) · [Control frames](control-frames.csv) · [Candidate frames](candidate-frames.csv) · [Control phases](control-submission-phases.csv) · [Candidate phases](candidate-submission-phases.csv) · [Patch](renderer.patch) · [Checks](verification.json)

At common draw counts, the weighted mean present intervals were 113.90 ms for the control and 81.36 ms for the candidate. Each band spans 500 draws and requires ten observations in each run. Its weight is the smaller of the two counts. Total matched weight was 105. This partial comparison still includes variation in shaders, geometry and paging. [Band counts and means](common-draw-bands.json)
