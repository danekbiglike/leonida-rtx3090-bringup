# Repeated D3D12 root arguments on the RTX 3090

Lucia followed the officer from B35 to the closed A-102 gate. The candidate presented **430 frames in 33.274 seconds (12.92 FPS)** at native 3840 × 2160. Its slowest rolling five seconds delivered **11.0 FPS** and its 95th-percentile interval was **117.1 ms**. The earlier timed-list renderer covered the same photographed landmarks at **13.96 FPS** (441 frames in 31.588 seconds, 10.8 FPS in its slowest rolling five seconds). The comparison uses two different builds. Two further passes with the candidate executable and caching explicitly disabled ended before the gate. Both logged an unhandled guest access violation while writing to address zero at the same guest instruction. Their partial FPS measurements are excluded. The crashes do not establish their cause.

| Native 4K, fixed 8 GiB renderer working-set ceiling | Earlier renderer | Root-argument cache |
| --- | ---: | ---: |
| Median recorded draws per present | 5,136 | 4,397 |
| Median GPU clock (MHz) | 1,515 | 1,245 |
| Median command submission measurement (ms) | 66.95 | 67.50 |
| Sampled whole-list GPU time estimated per present (ms) | 50.92 | 59.06 |
| Pipeline count reported as building, first to last sample | 31 to 23 | 132 to 57 |

The implementation adapts [upstream PR 3068](https://github.com/trustno1-coder/VIctory-NVIDIA/pull/3068) for the measured renderer. With caching enabled, the recorder skipped **952,576 of 7,978,752 native root-argument setters (11.94%)** during a 32.279-second interval covering 416 presents. Of those, 944,000 were resource bindings. Only 8,576 were constant writes. The counters count CPU-side recordings in batches of 128. The dedicated D3D12 test reduced actual setters from 16 to 8 with matching values read back from both GPU output buffers. The 14 checks, submitted patch and counters are attached.

The faster earlier run had higher clocks and fewer pipelines still building. Grouping completed GPU timestamps by shader signature and GPU clock gives 4.03% longer sampled list times for the cache build in the matched subset. This subset accounts for only 17.43% and 14.87% of sampled GPU time. Whole-list times use a 1-in-32 sample. CPU and GPU measurements overlap. These walks cannot isolate the cache's effect on FPS.

Both runs used the Series X rendering settings. The attached cell and landmark captures document the scenes reached. Exact whole-game pixel equivalence and sustained 25 FPS remain unverified. The candidate remains experimental.
