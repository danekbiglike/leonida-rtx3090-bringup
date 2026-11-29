# Indexing the ranges already checked for writes on the B35 to A-102 walk

This candidate includes the lazy range enumeration and single-lock copy history from the first experiment. It sorts the ranges accepted by the kernel and discards contained intervals. Each buffer refresh can then use a binary search to find a containing range. While additional kernel answers are being appended, the existing prefix uses the index and the new tail is scanned in its original order. A query must still fit inside one original answer. The index follows the containment rule previously used in the project's journal branch. The new tail handling was compared with exhaustive search across every split of an overlapping and unordered fixture.

The indexed candidate presented 447 frames in 36.709 seconds, or 12.18 FPS. Its slowest full five seconds averaged 7.2 FPS. The median submission time of 71.4 ms was close to the stable control's 70.7 ms. Camera load differed materially. Median draw counts were 2,890 for the candidate and 5,057 for the control. Neither this result nor the earlier stable reference of 12.82 FPS establishes an upgrade for the normal player.

The original two-image matcher selected two consecutive camera angles in the middle of the indexed run. That 2.28-second interval failed visual inspection and was discarded. The full numbered sequence shows Lucia leaving B35, waiting in the hall with the officer, and then reaching the STOP sign and Social Room bars at A-102. Frame 30 is the last rear-facing view at B35 before the walk resumes. Frame 46 shows the bars and sign alongside Lucia from the side. These two frames were identified by scene content before calculating the new interval. The control uses the previously validated closest-reference pair. Temporal precision is limited by the roughly two-second capture cadence. [Photos 1–24](route-01.jpg) · [Photos 25–46](route-02.jpg) · [Photo timestamps](photo-index.json)

The actual cell window captures show the foreground hair and the yard through the mesh. The overview and three unscaled crops per build show the original detail at the two game-camera positions. [Visual comparison](cell-window-comparison.jpg) · [Crop coordinates](cell-window-comparison.json)

| Build | Presents / seconds | FPS | Slowest full 5 s, FPS | p95, ms | Submission, ms | List steps, ms | Buffer refresh within steps, ms | Draws per present |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Control | 433 / 54.461 | 7.95 | 0.0 | 132.06 | 70.70 | 30.15 | 19.70 | 5057 |
| Candidate | 447 / 36.709 | 12.18 | 7.2 | 121.68 | 71.40 | 32.00 | 19.20 | 2890 |

Each run follows Lucia from the cell block at B35 to the office and barred Social Room entrance A-102. The recorded frames are bounded by photographs of the two landmarks. The input can give different camera angles and route durations. The table includes one run per renderer. Stage values are medians of the one-second reports. The buffer refresh time is part of list steps.

Both runs used the same Ryzen 7 3700X, RTX 3090, SSD, Series X settings, 3840 × 2160 output and an 8 GiB working-set ceiling. Frame generation and DLSS were off. The renderer hashes, missing-pipeline counters and memory headroom are in the quality files. The patch preserves the render settings. The endpoint images and GPU correctness tests cover a subset of possible visual regressions.

[Control endpoints](control-landmarks.jpg) · [Candidate endpoints](candidate-landmarks.jpg) · [Control frames](control-frames.csv) · [Candidate frames](candidate-frames.csv) · [Control phases](control-submission-phases.csv) · [Candidate phases](candidate-submission-phases.csv) · [Patch](renderer.patch) · [Checks](verification.json)

At common draw counts, the weighted mean present intervals were 91.82 ms for the control and 78.66 ms for the candidate. Each band spans 500 draws and requires ten observations in each run. Its weight is the smaller of the two counts. Total matched weight was 243. This partial comparison still includes variation in shaders, geometry and paging. [Band counts and means](common-draw-bands.json)
