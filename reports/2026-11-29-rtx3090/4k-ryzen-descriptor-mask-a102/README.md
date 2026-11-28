# A 16-way descriptor mask on the 4K A-102 escort

On the Ryzen 7 3700X and RTX 3090, Lucia's two-minute walk on the modified renderer produced **16.38 FPS**, with **10.6 FPS** in its slowest five seconds. Both the parent and this build used page-indexed updates and combined adjacent GPU reads. This build added one change to enumeration of buffer views. Each occupied 64-slot word is filtered by the repeating bit pattern of its refresh partition before its slots are enumerated. The route used Series X settings and 3840 × 2160 output with DLSS and frame generation off. [Comparison images](compared-endpoints.jpg)

| Build | Frames in 120 s | Mean FPS | Slowest 5 s | p95 frame interval, ms | 5 s windows at 25 FPS |
| --- | ---: | ---: | ---: | ---: | ---: |
| Batched descriptors | 2177 | 18.14 | 10.4 | 78.25 | 0/24 |
| Page index and adjacent reads | 2146 | 17.88 | 12.2 | 75.74 | 0/24 |
| Page index, adjacent reads and 16-way mask | 1965 | 16.38 | 10.6 | 97.82 | 0/24 |

The mask was inspired by [biega-dev’s Ryzen experiments](https://github.com/trustno1-coder/VIctory-NVIDIA/pull/1560). The current renderer rotates through exactly 16 partitions. Other partition counts use its existing scan. Six checks cover the bitmap, descriptor heaps on the GPU, exact depth/lighting reads, and the parent’s buffer changes. The CPU timing test alternated the scan and mask for 72,023 slots with three occupancy levels and took the median of eleven measured rounds. [Descriptor timings](descriptor-measurements.csv) · [Source and tests](slotmask.patch)

The scored route kept at least 4.14 GiB physical memory available. Single-pass results include variation from camera position and background work. Renderer SHA-256 `e138aecd9caa5fe4f67182dffac0d33df89f11a2345dd7935a6e6e5233196433`. [All frame times](escort-frames.csv) · [Full metrics](escort-metrics.json)

## From B35 to the A-102 gate

The earlier walk from the cell block to the office and barred Social Room entrance averaged **13.66 FPS** over 39.53 s. Its slowest complete five seconds averaged 11.4 FPS. The original batched-descriptor renderer recorded 12.82 FPS over 20.29 s and the page-index parent 12.08 FPS over 20.61 s. The paths between landmarks took different amounts of time. The tested build also used live image recognition to start the following two-minute walk. These figures are single observations. [Three paired views](guard-landmarks.jpg) · [All three results](guard-walks.json)

The same two reference images were selected before this candidate was measured. To check an existing trial with timestamped approach images and native present times, run `python measure_guard_hallway.py TRIAL b35-reference.jpg a102-reference.jpg` and inspect the two selected images. [Measurement script](measure_guard_hallway.py) · [B35 reference](b35-reference.jpg) · [A-102 reference](a102-reference.jpg)
The final screenshot of this 120-second trial shows Lucia seated at the interview desk. The parent and original reference ended in the common room. Differences in scene content limit the attribution of the two-minute FPS differences to the mask.
