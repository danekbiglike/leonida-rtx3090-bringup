# A 32-load hash shader on the B35 escort to A-102

On the native 3840 × 2160 Series X route, the reference with buffer timers presented 413 frames in 29.580 s (13.96 FPS). The candidate with the single-piece hash change presented 307 frames in 25.448 s (12.06 FPS). The photo endpoints capture entry to the corridor and arrival at the STOP gate. The candidate's view at entry faces directly down the hall. Both runs include the escort, and their camera paths and walk lengths differ. The earlier gate photograph gives 13.99 and 11.96 FPS respectively. [Start and finish](candidate-landmarks.jpg), [earlier gate](first-gate.json).

| Route metric | Reference | 32 loads |
| --- | ---: | ---: |
| Worst sliding 5 s, FPS | 12.6 | 10.4 |
| 95th percentile present interval, ms | 106.61 | 133.81 |
| Median submission time, ms | 64.30 | 71.70 |
| Median wait for earlier GPU flights, ms | 2.20 | 7.35 |
| Median reported pipelines still building, first to last | 28 → 15 | 215 → 181 |
| Median sampled GPU clock, MHz | 1350 | 1125 |
| Median draws per present | 4666 | 4672 |
| Lowest reported available physical memory, GiB | 5.93 | 5.67 |

The building counts are consecutive telemetry snapshots during each walk. Frequency, background driver work and scene motion differed. This comparison measures the outcome on the machine and cannot isolate an FPS cost caused by this shader. [Route comparison](comparison.json) and [frame pacing](frame-pacing.json).

Hardware timestamps covered 404 reference and 296 candidate presents. Mean total rehash plus comparison cost was 0.7205 and 0.7825 GPU ms per present respectively. There were no skipped or invalid buffer timestamps. A separate controlled fixture found the 32-load path faster for a single 64 KiB piece with identical 128-bit results. The in-game test did not reproduce an improvement. The default renderer keeps its original shader. [GPU timestamp totals](buffer-gpu.json), [candidate change](single-piece-loads.patch), [release regressions](tests.json) and [controlled fixture](../rtx3090-single-piece-hash-loads).
