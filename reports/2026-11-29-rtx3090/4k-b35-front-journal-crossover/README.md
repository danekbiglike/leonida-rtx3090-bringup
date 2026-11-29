# Testing batched page-journal checks in the B35 corridor

The RTX 3090 rendered 390 frames in 27.352 s from the first access panels outside B35 to the STOP sign at A-102. The complete walk, alternating two CPU buffer-validation paths, averaged 14.26 FPS. Its worst sliding five seconds averaged 12.8 FPS, the 95th percentile present interval was 97.31 ms, and available physical memory stayed above 6.54 GiB. The renderer used native 3840 × 2160, unchanged Series X settings and an 8 GiB working-set cap. [Native frame times](candidate-frames.csv), [landmarks](candidate-landmarks.jpg) and [pacing](frame-pacing.json).

| Complete intervals in the same walk | Original journal read | Batched snapshot |
| --- | ---: | ---: |
| Native telemetry intervals | 13 | 12 |
| Wall time | 13.525 s | 12.413 s |
| Presents | 198 | 172 |
| Native FPS | 14.640 | 13.857 |
| Mean buffer refresh time per reported frame | 19.269 ms | 20.183 ms |
| Mean total submission time per reported frame | 61.615 ms | 64.392 ms |
| Mean buffer checks per reported frame | 6,437 | 6,335 |

The modes alternate in A B B A B A A B order at telemetry boundaries. The candidate had higher refresh cost in four of five complete balanced four-interval blocks and lower FPS in four. Its counters recorded 248,832 clean answers, 38,144 dirty answers and 598,272 fallbacks. Worker threads publish these counters in batches of 256. A fallback runs the original check. Mirroring page versions is common to both modes in this binary. The measurements reflect different portions of the moving scene. [All intervals](front-crossover-intervals.csv), [balanced blocks](front-crossover.json) and [analysis](front_crossover.py).

This adapts the batched validation idea from [VIctory-NVIDIA PR 2175](https://github.com/trustno1-coder/VIctory-NVIDIA/pull/2175) to the older stable rendering branch. The upstream author measured a 3 ms reduction in median refresh time on a 5700X and 4070 Ti with different resolution and DLSS settings. Our implementation uses an exact sparse table of page write generations, retains the existing per-copy locks and returns to the journal if its version changes. Thirteen release checks passed, including leaf boundaries, concurrent writer rejection, invalidated coverage and D3D12 copy regressions. [Patch](front-snapshot.patch) and [tests](tests.json).

The two photographs taken 2.281 s apart show dark marks on the wall during both modes of this run. The camera poses and lighting histories differ. These images document the artifact without assigning it to one CPU path. With no native speed gain, the regular player keeps its original journal reader. [Photograph pair](wall-arm-comparison.jpg) and [capture times](wall-arm-comparison.json).
