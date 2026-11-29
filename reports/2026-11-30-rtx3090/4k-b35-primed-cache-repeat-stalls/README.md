# Warming the pipeline cache twice on the B35 to A-102 escort

On an RTX 3090 and Ryzen 7 3700X, the same executable produced 13.04 FPS on its first walk and 11.26 FPS on its second walk. Both used the native 3840 × 2160 profile and an 8 GiB process working-set limit. The second walk had faster typical frames, two long freezes and visible blue/purple patches on the guard at the gate. The experimental renderer and its cache remain separate from the regular launcher.

| Photographed B35 to closed A-102 | Earlier reference | First walk | Repeat |
| --- | ---: | ---: | ---: |
| Frames / seconds | 418 / 32.393 | 646 / 49.550 | 497 / 44.153 |
| Native FPS | 12.90 | 13.04 | 11.26 |
| Lowest sliding five-second FPS | 9.8 | 11.0 | 0.0 |
| 95th percentile frame interval, ms | 130.28 | 114.03 | 96.12 |
| Intervals at or below the 40 ms target | 1.44% | 1.09% | 3.23% |

The earlier reference used a different executable. The first and repeat walks both used SHA-256 `54f97bc2df5fdfa8bb7bb0d41f8a384a6e3c68abbda6ae2589c9609955c9e197`. They started with pipeline library files of 47,869,064 and 142,119,100 bytes. Paths through the corridor share photographed endpoints. Camera position, guard movement and draw counts vary. Median draws were 4,218 on the first walk and 4,587 on the repeat. See [gate photographs](a102-comparison.jpg), [cell screenshots](cell-window-comparison.jpg) and [the alternate endpoint](first-gate.json).

Median command preparation fell from 69.20 to 60.85 ms. Median time between presents fell from 74.064 to 65.602 ms. All eight repeat telemetry samples showed zero pipelines building throughout the scored corridor, and the Windows sampler attributed zero CPU time to the pipeline workers. The first walk still compiled pipelines. See [CPU groups](thread-cpu.json), [pipeline library events](library-timeline.csv) and [the separate store/load validation](../rtx3090-primed-sampler-cache).

Two repeat frame intervals of 7.562 and 3.620 s consumed 25.3% of the 44.153 s walk. The first coincided with a 7.514 s refresh of 192 KiB. In the second, two concurrent transfers of 128 and 320 KiB each took about 3.50 s. While those transfers were in progress, the relevant workers recorded zero sampled CPU time and Windows reported them waiting for page-in across 9, 4 and 4 observations respectively. The process hard-fault counter did not advance between interior samples. These observations localize the wait to the transfer path but do not identify the page, its backing store or the component responsible for servicing it. See [timed transfers](candidate-stalls.json), [per-worker states](transfer-thread-time.json) and [native frame intervals](candidate-frames.csv).

Before the first freeze, one five-second window on the repeat reached 16.0 FPS. Both whole-route averages include every freeze. Removing stalls alone would still leave typical frames over the 40 ms budget for 25 FPS. The repeat's visible forearm discoloration also prevents a visual-quality pass. Its cause has not been isolated.
