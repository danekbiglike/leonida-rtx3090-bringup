# Device-scoped NVIDIA boost during the native 4K B35 escort

The RTX 3090 presented **468 native frames in 34.284 seconds (13.65 FPS)** while Lucia followed the officer from B35 to the closed A-102 gate. The worst rolling five seconds reached **12.6 FPS**, and the 95th-percentile frame interval was **105.10 ms**. Moving the endpoint to the first photograph at the closed bars gives 13.71 FPS. The earlier renderer on the same route averaged 13.96 FPS with a 10.8 FPS five-second minimum. This pair establishes no repeatable performance improvement.

| RTX 3090, native 3840 × 2160, Series X settings | Earlier timed-list renderer | Device boost request |
| --- | ---: | ---: |
| Median command submission (ms) | 66.95 | 65.70 |
| Estimated whole game command-list GPU time per native present (ms) | 50.92 | 51.26 |
| Median graphics clock sampled during the walk (MHz) | 1,515 | 1,320 |
| Range of sampled graphics clocks (MHz) | 1,275–1,845 | 1,095–1,620 |
| Mean board power (W) | 160.92 | 143.07 |
| Peak sampled GPU temperature (°C) | unavailable | 57 |
| Median draws per present | 5,136 | 4,408 |
| Complete native present intervals at or below 40 ms | 1.36% | 0.86% |

The bridge set only `bLowLatencyBoost` on the live D3D12 device. The NVIDIA driver returned zero (success) 172.34 seconds before the measured walk. Both P0 and P3 were sampled during the walk. A successful API call did not hold the GPU at maximum clocks. No global driver profile, overclock, resolution change or frame generation was used. The board was sampled every two seconds. Command-list GPU times use a 1-in-32 sample. GPU execution and CPU submission overlap. [NVIDIA documentation](https://docs.nvidia.com/nvapi/group__dx.html).

The runs are separate launches through photographed landmarks. The camera angle, gameplay timing and draw counts vary. The working-set cap was 8 GiB during both measured walks. For the successful candidate launch it briefly increased to 9 GiB during loading, and returned to 8 GiB before cell timing began. A previous launch exited during the intro at the same null-write instruction as the [cache-off controls](../4k-b35-native-root-argument-cache), before the boost API was called. The completed run had at least 5.89 GiB of free physical memory during the walk. The attached cell and gate photographs document the visual comparison. They cannot establish pixel equality on every frame.

The renderer passed 13 release checks. The bridge uses the [NVIDIA NVAPI SDK](https://github.com/NVIDIA/nvapi/tree/51e5aae4bc40c3ccd3fb7d4dfd94256e7bfc496e). After applying the patch on the timed-list renderer, compile `device_clock.cpp` against the SDK with MSVC (/MD), and use the MSVC librarian to create `victory_clock.lib`. Set `VICTORY_CLOCK_LIB_DIR` to its directory and `VICTORY_NVAPI_LIB_DIR` to the SDK's amd64 library directory when building the native renderer. The patch requests boost after the cell benchmark marker exists. The standalone preflight is included with its status output. The regular player remains on its existing build.
