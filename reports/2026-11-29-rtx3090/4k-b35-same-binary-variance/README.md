# Why the same indexed renderer showed 12.18 and 16.79 FPS

The binary, RTX 3090, 8 GiB working-set ceiling and native 4K Series X rendering matched. The frame-time distribution, the graphics work and the state of the driver varied during the B35 to A-102 walk.

| Observation | 12.18 FPS walk | 16.79 FPS walk |
| --- | ---: | ---: |
| Mean time between native presents | 82.11 ms | 59.15 ms |
| Mean after clipping each frame to 125 ms | 73.55 ms | 57.75 ms |
| Mean excess beyond that cap, including zeros | 8.56 ms | 1.40 ms |
| Frames over 250 ms | 7 | 2 |
| Median submitting-thread time | 71.4 ms | 56.5 ms |
| Median steps inside command lists | 32.0 ms | 26.4 ms |
| Median wait for earlier GPU submissions | 3.55 ms | 0.20 ms |
| Median GPU graphics clock | 1275 MHz | 1665 MHz |
| Pipelines still being built, six snapshots each | 46 to 106 | 0 |
| Median draw calls per presented frame | 2890 | 2428 |

The 22.96 ms mean gap splits into 15.80 ms below the 125 ms cutoff and 7.16 ms above it. With common draw-count bands, mean frame intervals were 73.32 and 56.85 ms at a matched weight of 250 frames. The first walk includes 816.7 and 762.6 ms reported buffer transfers during two slow frames. GPU clock, outstanding pipelines and camera workload are observations that co-vary. In particular the renderer's GPU clock helper contributes to sampled GPU utilization. These captures do not isolate a clock setting or prove the entire difference was caused by compilation. Actual draws can differ inside the same band. Both start and end photographs have been reviewed. [Native frames, images and driver counters](../4k-b35-index-repeat) · [Phase samples and first indexed walk](../4k-b35-checked-range-index) · [Data and individual draw bands](variance.json)
