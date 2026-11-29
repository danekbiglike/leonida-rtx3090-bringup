# Native draw throughput on two walks with an identical executable

On the full B35-to-A-102 walk, the 16.79 FPS run recorded **3.81% fewer draws in 18.57% less wall time** than the 12.18 FPS run. The brief view of the side-wall panel accounts for 50,247 of the 60,595 fewer draws. Outside that view, the faster run recorded nearly the same total number of draws in substantially less time. Both measurements used the same RTX 3090, executable and Series X settings at 3840 × 2160.

| Native draw meter | 12.18 FPS run | 16.79 FPS run |
| --- | ---: | ---: |
| Complete walk, draws | 1,590,581 | 1,529,986 |
| Complete walk, wall time | 36.709 s | 29.892 s |
| Complete walk, recorded draws/s | 43,329 | 51,184 |
| Matched side-wall interval, draws | 98,104 | 47,857 |
| Matched side-wall interval, wall time | 2.297 s | 2.235 s |
| Remaining walk, draws | 1,492,477 | 1,482,129 |
| Remaining walk, wall time | 34.412 s | 27.657 s |
| Remaining walk, recorded draws/s | 43,371 | 53,590 |

The shorter side-wall window had 51.22% fewer recorded draws. Outside it, total draws differed by only 0.69% and the rate of recording them differed by 23.56%. The result distinguishes a local drop in recorded work from the higher overall rate on this pair. The per-present meter takes the difference between readings of the cumulative draw counter. It does not measure triangle counts, shader duration, equivalent GPU work per draw, or pixel equality. Small timing differences at photographed boundaries remain possible. These data alone cannot assign a single cause to the faster run. [Photographs and interval selection](../../2026-11-29-rtx3090/4k-b35-same-binary-panel-and-peak) and [host-thread measurements](../../2026-11-29-rtx3090/4k-b35-same-binary-refresh-host-counters).

Reproduce the sums with `python draw_throughput.py slower-frames.csv faster-frames.csv matched-panel.json draw-throughput.json`.
