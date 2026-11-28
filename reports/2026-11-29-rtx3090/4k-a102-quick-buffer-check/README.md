# Checking unchanged buffers before waking worker threads on the A-102 escort

The Ryzen 7 3700X and RTX 3090 presented **1,962 frames in 120 seconds (16.35 FPS)** on the walk from the A-102 gate. Both runs used the SSD, 3840 × 2160 output, the Series X settings and the same graphics options. Frame generation and DLSS were off. [Frame intervals](escort-frames.csv) · [Start and end images](compared-endpoints.jpg)

| Build | Frames | Mean FPS | Slowest 5 s | Fastest 5 s | p95 frame interval, ms | 5 s intervals at ≥25 FPS |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Batched-descriptor control | 2,177 | 18.14 | 10.4 | 20.8 | 78.25 | 0/24 |
| Checking unchanged buffers before waking worker threads | 1,962 | 16.35 | 5.8 | 20.0 | 88.94 | 0/24 |

We backported the quick clean-range check and the small-workload scheduling rule from 0xkn0wh3r3. During a quick check we verify the per-resource generation again after consulting the per-page marks. This keeps a range for the full check if a writer invalidated it partway through. The original buffer, lighting and output settings remain active. [Upstream design and workload](https://github.com/trustno1-coder/VIctory-NVIDIA/pull/1501) [Renderer patch](renderer.patch) · [GPU and regression checks](checks.json)

Both walks began at the gate. We steered Lucia out of the cell before starting the clock in this run. The input sequence was timed in real seconds, and camera direction and the final positions can differ. These are single runs on a shared desktop. The median draw count was 4,274 in this run and 4,054 in the control. The lowest observed available physical memory during the walk was 4.31 GiB. The renderer used the equivalent of 8.60 logical processors during a 105-second sample inside the walk. [Metrics](escort-metrics.json) · [Reference run](https://github.com/danekbiglike/leonida-rtx3090-bringup/tree/f38908ebc985f05c71f1dfea5427791084948459/reports/2026-11-28-rtx3090/4k-a102-batched-descriptors-vs-parallel)

The patch applies to the batched-descriptor control and retains VIctory's original license.
