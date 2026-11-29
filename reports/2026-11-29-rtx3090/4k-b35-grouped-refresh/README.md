# Grouped checks and individual buffer updates at B35

The two-stage refresh renderer delivered **13.75 native FPS**, compared with **13.82 FPS** on the indexed reference. Both walked from B35 to the STOP sign at A-102 in the Series X 4K profile. The candidate took 65.807 seconds to arrive, with several turns along the corridor, compared with 32.994 seconds on the reference. The camera and timing differences matter.

| Route metric | Reference | Two-stage refresh |
| --- | ---: | ---: |
| Native presents | 456 | 905 |
| Median draws per present | 3,801.5 | 3,806 |
| Lowest complete five seconds | 10.2 FPS | 7.6 FPS |
| 95th-percentile interval | 114.45 ms | 107.27 ms |
| Median submission | 67.2 ms | 66.2 ms |
| List processing, including refresh | 31.5 ms | 28.9 ms |
| Buffer refresh within list processing | 19.7 ms | 19.4 ms |
| Mean interval weighted to common draw-count bands | 68.00 ms | 67.14 ms |
| FPS to the earlier view at the bars | 14.13 | 13.67 |

The patch groups 32 checks at a time, collects the indices that require a buffer refresh, and makes each retained update individually available to the existing worker threads. Textures stay in the queue. This tests a scheduling idea also discussed in [VIctory-NVIDIA PR 1298](https://github.com/trustno1-coder/VIctory-NVIDIA/pull/1298). Ten release tests passed. Dark strips and patches appear on the corridor walls in the trial photo; the corresponding reference image has smoother walls. These captures cannot isolate the cause of the visual difference. The patch stays experimental.

Windows performance counters attributed an average 77.26% busy time to the renderer's 3D engine and 1.27% to its busiest copy engine over these photographs. There were 34 samples, weighted by overlap with the 65.807-second walk. These counters cover all work the process submitted to each engine. VIctory separately logged a median 12.4 ms with its queue empty while the submitting thread worked. The candidate used at most 8.00 GiB resident and free system RAM stayed above 5.58 GiB.
