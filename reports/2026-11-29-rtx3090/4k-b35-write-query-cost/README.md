# Finding changed pages costs more than the stale copy on the native B35 escort

The RTX 3090 and Ryzen 7 3700X ran from B35 to the A-102 gate and STOP sign with native 3840 × 2160 output, Series X settings, frame generation off and an 8 GiB resident limit. This candidate uses the last complete copy of a buffer interval to skip scanning pages whose recorded write is too old. Previously uncopied intervals retain the dense scan. Eleven release tests passed, including comparison of the resulting byte runs, per-page stamps and timestamps on partial pages. [Implementation](covered-page-plan.patch) · [Tests and renderer hash](tests.json)

| B35 to A-102 | Indexed control | Candidate |
| --- | ---: | ---: |
| Native presents / elapsed | 476 / 32.737 s | 601 / 48.788 s |
| Native FPS | 14.54 | 12.32 |
| Lowest sliding five seconds | 11.6 FPS | 7.8 FPS |
| P95 frame interval | 106.63 ms | 110.15 ms |
| Median preparation | 65.95 ms | 68.9 ms |
| Median draws per present | 3,894 | 4,735 |
| Common draw-band weighted interval | 68.03 ms | 74.96 ms |

Every worker sampled one in 32 calls. Across 46 one-second reports, the median of the sampled mean durations was 49.014 µs querying which pages were written, 0.083 µs checking the guard state and 18.138 µs inside the stale copy. Those times include waits within each call. A separate sample inside the copy measured 0.290 µs scanning pages, 1.430 µs planning subpage work and 14.616 µs transferring the data. The previously covered path applied to 98.2% of its sampled updates. The two sampling points are independent. They report individual worker durations and cannot be added directly to frame wall time. [Watched updates](sparse-upload-watched.csv) · [Copy stages](sparse-upload-stale.csv)

The candidate camera faced Lucia when she and the officer were first alongside each other outside B35. At the final photograph the bars are on her right and the STOP sign is visible on her left. The control camera faced down the corridor at the start and the sign side-on at the finish. Moving the candidate endpoint to its earlier arrival beside the barred office window gives 12.38 FPS. Both routes reached the same gate, but their duration and views differed. The candidate's median GPU clock was 1,935 MHz and the control's 1,320 MHz. [Route photos](candidate-landmarks.jpg) · [Gate sensitivity](first-gate.jpg) · [Frame pacing](frame-pacing.json) · [Full comparison](comparison.json) · [Window detail](cell-window-comparison.jpg)
