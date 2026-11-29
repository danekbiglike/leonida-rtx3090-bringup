# Separating source reads from GPU upload writes on the RTX 3090

Adding a reusable per-worker CPU buffer slowed this B35 to A-102 escort. Both runs use the native Series X graphics profile, 3840 × 2160 output and an 8 GiB working-set cap. The patch changes the copy path for plain uploads of 64 KiB through 1 MiB. It preserves the requested bytes, including unaligned ranges, and records the time spent reading the source and writing the destination. Twelve release-build checks passed. The regular launcher continues to use the reference build.

| Escort metric | Reference | With intermediate buffer |
| --- | ---: | ---: |
| Native presents / seconds | 476 / 32.737 | 557 / 44.733 |
| Mean native FPS | 14.54 | 12.45 |
| Lowest sliding five-second FPS | 11.6 | 9.6 |
| 95th percentile frame interval | 106.63 ms | 128.19 ms |
| Median command submission sample | 65.95 ms | 71.40 ms |
| Buffer refresh inside command-list recording | 19.15 ms | 19.20 ms |
| Preparing GPU copies | 8.45 ms | 9.70 ms |
| Median draw calls per present | 3,894 | 4,339 |

The two runs follow the guard from the photographed B35 landmark to the A-102 STOP sign. Camera position and draws vary. Ending both runs at the earlier first gate sighting also put the candidate behind, at 12.23 versus 14.10 FPS. The [landmarks](candidate-landmarks.jpg), [first gate comparison](first-gate.jpg) and [interval-by-interval results](comparison.json) document the endpoints and workload differences.

Within the corridor, eight complete reporting intervals covered 445 of 557 presents and 144,058 instrumented copies totaling 11.95 GB. The sums across workers were 2.557 s for source reads and 1.804 s for destination writes. Worker intervals can overlap. Neither of the two frames longer than 250 ms coincided with a single instrumented copy lasting at least 80 ms. [Corridor counters](upload-stage-summary.json) and [long frame intervals](upload-stages-in-long-frames.json).

Between the cell and B35, twelve individual transfers took at least 80 ms. The longest source read took 5.242 s for 192 KiB. Writing those bytes to the GPU upload buffer took 16 µs. Another read took 3.015 s for 256 KiB, followed by a 24 µs write. These elapsed times include any waits and thread scheduling inside the read operation. This run does not establish the cause of the four-second corridor event seen in a different run. [Individual approach transfers](approach-upload-slow-stages.json) and [coverage](approach-upload-stage-summary.json).

The candidate executable SHA-256 is `f727278131e857b1fe52cd21839c06f7e0857958cb20d290ad7188ba351946d3`. The [renderer patch](staged-upload.patch), [test results](tests.json) and [measurement script](staged_upload_times.py) accompany the samples.
