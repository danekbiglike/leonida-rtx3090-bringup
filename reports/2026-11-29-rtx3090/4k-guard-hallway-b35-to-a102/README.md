# Walking the hallway from the cell block to A-102

These two landmarks bound the walk **before** the longer 120-second test that starts at A-102. The first picture looks past Lucia down the hallway outside B35. The last picture shows Lucia at the office window and barred entrance to the Social Room. Each pair is included below the results. This isolates time spent approaching the gate during the escort. [All matched views](corridor-endpoints.jpg)

| Renderer and settings | Walk, s | Frames | Average FPS | Slowest full 5 s | p95 interval, ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Batched descriptors | 20.29 | 260 | 12.82 | 10.6 | 120.6 |
| Parallel command preparation | 18.08 | 223 | 12.33 | 11.4 | 116.7 |
| Page index and adjacent reads | 20.61 | 249 | 12.08 | 8.6 | 124.2 |
| Quick clean-buffer check | 20.40 | 230 | 11.28 | 10.0 | 147.0 |
| Eight refresh workers, run A | 30.78 | 406 | 13.19 | 10.2 | 108.6 |
| Eight refresh workers, run B | 29.01 | 319 | 11.00 | 6.8 | 140.8 |

On the Ryzen 7 3700X and RTX 3090, each run used the Series X profile, 3840 × 2160 output from the SSD, and no DLSS or frame generation. The two eight-worker attempts used the same renderer as the batched-descriptor reference and Normal process priority. The reference used its default worker count and Below Normal priority. Both settings changed together.

To select endpoints, the same two reference images were applied to every run before reading the frame timings. The nearest 32 × 19 RGB thumbnail by mean absolute difference selected the first view and then the nearest later endpoint. The timestamps come from the benchmark's captured images. Only actual presents with timestamps within that interval were counted. The sampled camera and input can differ between runs. Five-second results use consecutive complete intervals from the start and omit the final partial interval. [Route metrics](route-metrics.csv) · [Every frame](frame-times.csv)
