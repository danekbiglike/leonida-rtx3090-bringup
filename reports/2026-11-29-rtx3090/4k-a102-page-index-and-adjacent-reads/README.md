# Indexed page reads and adjacent staging copies on the A-102 escort

The Ryzen 7 3700X and RTX 3090 presented **2,146 frames in 120 seconds (17.88 FPS)** on the walk from the A-102 gate. Both runs used the SSD, 3840 × 2160 output, the Series X settings and the same graphics options. Frame generation and DLSS were off. [Frame intervals](escort-frames.csv) · [Start and end images](compared-endpoints.jpg)

| Build | Frames | Mean FPS | Slowest 5 s | Fastest 5 s | p95 frame interval, ms | 5 s intervals at ≥25 FPS |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Batched-descriptor control | 2,177 | 18.14 | 10.4 | 20.8 | 78.25 | 0/24 |
| Indexed page reads and adjacent staging copies | 2,146 | 17.88 | 12.2 | 19.4 | 75.74 | 0/24 |

This variant starts directly from the 18.14 FPS control. It takes gaxolotl's chunk-indexed page stamps from the submission journal. Small batches reuse a journal read lock, and defer a contended shadow to the exact refresh so waiting on its mutexes cannot block a journal writer. We index asked ranges outside the write lock and discard strictly contained intervals before searching, so overlapping and unordered queries agree with an exhaustive scan. Compact staging also shares a transfer when consecutive reads refer to adjoining or overlapping bytes from the same backing and level and their destination satisfies slot alignment. This path preserves input order and reads zero gap bytes. [Upstream page index](https://github.com/trustno1-coder/VIctory-NVIDIA/commit/c3d3206fe968) [Renderer patch](renderer.patch) · [GPU and regression checks](checks.json)

Both walks began at the gate. The input sequence was timed in real seconds, and camera direction and the final positions can differ. These are single runs on a shared desktop. The median draw count was 4,308 in this run and 4,054 in the control. The lowest observed available physical memory during the walk was 4.48 GiB. The renderer used the equivalent of 8.91 logical processors during a 105-second sample inside the walk. [Metrics](escort-metrics.json) · [Reference run](https://github.com/danekbiglike/leonida-rtx3090-bringup/tree/f38908ebc985f05c71f1dfea5427791084948459/reports/2026-11-28-rtx3090/4k-a102-batched-descriptors-vs-parallel)

The patch applies to the batched-descriptor control and retains VIctory's original license.
