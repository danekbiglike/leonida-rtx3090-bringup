# Testing the guarded view shortcut on the RTX 3090

From the first B35 access panels to the closed A-102 gate, VIctory presented 401 native frames in 31.550 seconds, averaging 12.71 FPS. The worst sliding five seconds averaged 10.8 FPS, the 95th-percentile interval was 112.706 ms, and three of the 400 complete present intervals met the 40 ms target. Finishing one photograph earlier gave 12.70 FPS. The native capture driver finished its run after the gate. [Landmarks](candidate-landmarks.jpg), [per-frame series](candidate-frames.csv) and [pacing](frame-pacing.json).

| Complete intervals in one walk | Original query | Skip the known refusal |
| --- | ---: | ---: |
| Number of intervals | 14 | 15 |
| Presents and elapsed time | 187 in 14.539 s | 196 in 15.712 s |
| Native FPS | 12.862 | 12.475 |
| Mean submission thread write-watch phase | 8.050 ms | 8.387 ms |
| Mean buffer refresh inside list handling | 21.036 ms | 21.033 ms |
| Mean total command submission | 71.193 ms | 74.513 ms |
| Elided native requests | 0 | 36,909 |

The candidate identifies guard-protected view memory before making an unguarded write-watch query that Windows would refuse. A Windows pagefile-section test confirmed matching unguarded and guarded answers. Each elision increments one relaxed atomic counter. The benchmark alternates readers at native telemetry boundaries in A B B A B A A B order. The modified path averaged about 188 skipped requests per present while enabled. FPS was lower in five of seven complete balanced blocks. Changing workload during movement limits attribution. This test did not demonstrate a gain that would justify changing the regular player. [Source idea and Proton measurement](https://github.com/trustno1-coder/VIctory-NVIDIA/pull/2745), [patch](guarded-range-shortcut.patch), [12 release checks](tests.json) and [comparison](guarded-range.json).

The title used the original Series X settings at native 3840 × 2160. The Windows 3D-engine estimate was 63.00 active ms per present during the sampled periods. The 8 GiB process cap was read back from Windows before the corridor, with a peak sampled resident size of 8.00 GiB and at least 6.01 GiB physical memory available during the walk. The helper missed its usual startup quota log because it briefly could not read the launcher's state file. This report uses the separately observed Windows maximum for that field. [Settings and memory samples](candidate-quality.json) and [GPU measurements](graphics-time.json).

The opening already showed a dark horizontal lighting artifact before the experimental path was enabled. Renderer settings stay the same in both arms. The separate test-window change keeps the system arrow visible over the client area while the driver supplies virtual controller input. [Opening frame](before-shortcut-cutscene.jpg), [cell comparison](cell-window-comparison.jpg) and [benchmark cursor patch](benchmark-cursor.patch).
