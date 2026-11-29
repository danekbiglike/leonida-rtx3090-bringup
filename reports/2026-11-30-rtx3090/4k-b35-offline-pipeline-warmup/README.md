# Repeating a native 4K B35 escort after pipeline warmup

Lucia followed the officer from the first access panels outside B35 to the closed A-102 gate. The RTX 3090 presented 418 frames in 32.393 seconds after the warmup, or **12.90 FPS**. The preceding pass with the same renderer presented 356 frames in 27.561 seconds, or **12.92 FPS**. Both runs used the same executable path and SHA-256, Ryzen 7 3700X, native 3840 × 2160 output, buffer-worker scheduling sequence and 8 GiB resident working-set limit in the corridor.

| Measurement | Previous walk | After warmup |
| --- | ---: | ---: |
| FPS across the photographed walk | 12.92 | 12.90 |
| Slowest rolling five seconds, FPS | 8.8 | 9.8 |
| 95th-percentile present interval, ms | 112.49 | 130.28 |
| Intervals within the 40 ms budget for 25 FPS | 0.85% | 1.44% |
| Median draw calls per present | 4,228.5 | 4,624 |
| Pipeline compiler CPU time, summed seconds | 27.76 | 33.38 |
| Named D3D background thread CPU time, summed seconds | 4.42 | 33.00 |
| Median command preparation, ms per frame | 71.2 | 66.2 |
| Sampled title command-list GPU time, estimated ms per present | 53.35 | 55.51 |
| Windows 3D engine active time, estimated ms per present | 59.01 | 61.76 |

The candidate's 2,962 completed GPU timestamp samples cover 30 reporting intervals and 405 native presents. The engine and command-list estimates measure overlapping work. CPU time is summed across threads. With both gate endpoints moved to the first matching near-gate approach, the two rates were 12.36 and 13.56 FPS. The camera and animation varied between runs. The distribution of frame times and the compiler activity provide no evidence of a sustained gain. The minimum available physical RAM during the candidate walk was 5.49 GiB.

## Offline experiment

Sixteen entries were selected from a local book of 83,566 pipelines. The selection required a recorded previous draw and used the longest historical creation times. Their use in this particular corridor was unverified. Each batch ran in a separate process, one at a time on the RTX 3090, and produced a host pipeline for every entry.

| Sum of elapsed pipeline creation calls | First batch | Repeat |
| --- | ---: | ---: |
| Standard warm command, same executable and path as gameplay | 19.869 s | 19.657 s |
| Bounded helper using the renderer's persistent D3D library | 18.724 s | 18.735 s |

The helper requested a library save after the last entry. The seeded host pipeline library remained 23,927,198 bytes with an identical SHA-256. The game used a private copy of the cache for the second walk. These measurements cover this selection and host configuration. They do not distinguish pre-existing library entries, static-sampler exclusions or time spent translating shaders. The helper source and per-entry elapsed times are included.

The renderer retained the original sampler and rendering policies. Landmark images and cell crops document the result. Whole-frame pixel equality across these live runs is unverified. The 25 FPS target remains open.
