# Current upstream on the native RTX 3090 B35 escort

The first native 4K walk on [VIctory-NVIDIA 41adb55](https://github.com/trustno1-coder/VIctory-NVIDIA/commit/41adb55167fa778fcaa5dc36fa18a1fa8dacd657) delivered **11.38 FPS** from the B35 wall panels to the officer at the closed A-102 bars, where he started opening the gate. No complete five-second interval achieved 25 FPS. The earlier reference using the same native display profile achieved 12.90 FPS. The first upstream walk had a fresh private shader and host pipeline cache. Only the known shader and pipeline descriptions were seeded. The first-run comparison includes differences in workload, cache state and camera position.

| B35 to A-102 | Previous reference | First upstream walk |
| --- | ---: | ---: |
| Native frames / seconds | 418 / 32.393 | 227 / 19.948 |
| FPS over every native frame | 12.90 | 11.38 |
| Slowest sliding five seconds | 9.8 | 7.4 |
| Median native frame interval | 70.547 ms | 78.947 ms |
| P95 native frame interval | 130.284 ms | 137.023 ms |
| Intervals meeting 40 ms | 1.44% | 8.85% |
| Median command preparation | 66.20 ms | 66.70 ms |
| Median draws | 4,624 | 4,405 |

The GPU engine counters sampled about 66.07 ms of 3D engine activity per present in nine complete intervals. The GPU clock median was 832.5 MHz. GPU and CPU times can overlap. The four largest gaps in the photographed upstream walk lasted 549, 517, 453 and 452 ms. Scoring to the first near-gate view instead gave 11.22 FPS. Four in-game samples still showed pipelines under construction (54, 24, 21 and 20). The guard was visible next to Lucia and at the marked gate; no blue forearm patch was apparent at that endpoint. The camera angles differ and this does not establish general visual parity.

The [local adapter](measurement-adapter.patch) uses the existing per-present meter to record UTC, reads the archives from the configured SSD game directory, uses a private on-SSD physical pool and leaves the desktop cursor available for the measured run. The game ran under the existing 8 GiB working-set limit and retained at least 5.52 GiB of free system RAM in the corridor. The native meter and the file-backed pool each passed two focused release tests. [Tests](tests.json), [build identity](package-ready.json), [per-frame series](candidate-frames.csv), [CPU preparation phases](candidate-submission-phases.csv) and [engine samples](graphics-time.json).
