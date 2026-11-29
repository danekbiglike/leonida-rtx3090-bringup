# Compacting consecutive buffer reads on the B35 escort

The retry followed the guard to the A-102 STOP sign in **34.575 s**, presenting **422 native frames at 12.21 FPS**. On the existing stable reference the same landmarks gave 14.54 FPS. The candidate removed about 294 command-list steps per presented frame in the sampled intervals. These represent only 0.818% of recorded host steps. Command preparation and frame pacing did not improve in this comparison.

| B35 to A-102, RTX 3090 | Stable reference | Adjacent reads |
| --- | ---: | ---: |
| Native FPS | 14.54 | 12.21 |
| Lowest sliding five-second FPS | 11.6 | 9.0 |
| 95th percentile frame interval | 106.63 ms | 132.14 ms |
| Median command submission | 65.95 ms | 73.60 ms |
| Buffer refresh within command-list recording | 19.15 ms | 20.40 ms |
| Median draw calls per present | 3,894 | 4,589.5 |

Both runs use the Series X graphics profile, 3840 × 2160, an 8 GiB working-set cap and no frame generation or DLSS. Candidate and reference camera paths differ. Ending the runs at the first gate landmark also leaves the candidate behind, at 11.83 versus 14.10 FPS. Weighting common draw-count bands gives 73.49 versus 66.08 ms per present. [Landmarks](candidate-landmarks.jpg), [earlier gate](first-gate.jpg) and [comparison](comparison.json).

After a list has received its asynchronous descriptor reads, the patch combines adjacent same-buffer reads whose bytes overlap or meet. A different buffer, a gap or an intervening operation prevents merging. This keeps the byte union exact and retains write boundaries. Eleven release tests passed, including the range edge cases and GPU data and lighting checks. The regular player keeps its reference renderer. [Patch](adjacent-refresh.patch) and [tests](tests.json).

The 33 in-route reports cover 408 of 422 presents. The renderer examined 14,666,871 host steps, found 840,795 adjacent same-buffer comparisons, and removed 119,940 steps. The texture refresh timer, summed across workers, had a median of 10.7 ms per frame with 2.0 ms spent querying write tracking. The reference reported 8.0 and 1.8 ms. Worker times may overlap. [Compaction counters](compaction.json) and [texture timings](texture-times.json).

The first attempt exited before the corridor with Windows status 0xc0000005. A 46.918 s transfer of 2,801,344 bytes overlapped 61 samples of the submitting thread in a generic executive wait. The CPU sampler reported no CPU time for that thread over 45.620 s of complete intervals. Across 46.002 s of paired samples the entire process incurred 28 hard faults. Another overlapping 39.451 s transfer was on a different worker. These observations do not identify what released either wait or what caused the later exit. The retry completed. [First-attempt worker samples](cell-worker-samples.json) and [page-fault coverage](cell-faults.json).
