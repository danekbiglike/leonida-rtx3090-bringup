# Buffer work continues after the final texture refresh on the B35 escort

The RTX 3090 and Ryzen 7 3700X ran both renderers from B35 to the A-102 STOP sign with native 3840 × 2160 output, Series X quality settings, frame generation disabled and an 8 GiB resident limit. The candidate copies changed four-byte words with masked AVX2 stores on eligible pages. It also avoids gathering an empty set of watch parts and accumulates four transfer counters locally. The latter two changes follow [upstream work on upload handling](https://github.com/trustno1-coder/VIctory-NVIDIA/pull/2530). The included patch applies to the indexed reference source.

| Escort measurement | Indexed reference | Fused word copies |
| --- | ---: | ---: |
| Presents / duration | 476 / 32.737 s | 356 / 35.016 s |
| Native FPS | 14.54 | 10.17 |
| Slowest sliding five seconds | 11.6 FPS | 6.8 FPS |
| P95 frame interval | 106.63 ms | 179.49 ms |
| Median preparation including waits | 65.95 ms | 96.30 ms |
| Median draws per present | 3,894 | 4,810.5 |
| GPU clock, median | 1,320 MHz | 1,140 MHz |
| Outstanding pipeline compilations, observed range | 15–29 | 37–96 |

The candidate spent a median of 0.881 ms setting up the front refresh, 4.374 ms from worker launch to the last texture completion and another 13.103 ms finishing buffers and joining workers. The longest individual texture in each batch summed to 3.393 ms per frame. Buffers also run during the texture interval. A sampled clean buffer check averaged 1.706 µs and an update including its check averaged 69.949 µs, taking the median of 33 one-second reports. These parallel task costs overlap. [Timing samples](words-upload-front.csv) · [Task costs](words-upload-front_tasks.csv)

On a 64 KiB CPU fixture, changing every twelfth byte took 36.723 µs with the reference and 27.064 µs with the candidate. An unchanged page took 1.212 and 1.402 µs respectively. Eleven release tests passed, including a comparison against the original range emitter and byte copies. This microbenchmark gain did not translate into faster gameplay. Even with common draw bands reweighted equally across runs, average intervals were 65.11 and 85.34 ms. The different pipeline backlogs, GPU clocks and camera poses limit how much of the difference can be attributed to the patch. [CPU fixtures](fixture.json) · [Patch](fused-words.patch) · [Tests](tests.json) · [Matched bands](comparison.json)

Every counted present falls between a photographed corridor entrance with the officer at left and the side view of the A-102 sign. In the candidate the first side view also shows the officer beside Lucia. The five-second minimum uses a sliding window. The close-ups document detail at the cell window and do not measure per-pixel equivalence throughout the walk. The indexed reference remains the default for this comparison. [Route landmarks](candidate-landmarks.jpg) · [Window comparison](cell-window-comparison.jpg) · [Frame pacing](frame-pacing.json)
