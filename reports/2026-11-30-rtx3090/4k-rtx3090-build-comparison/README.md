# Our GTA VI PC build reaches 16.79 FPS in the 4K prison corridor

Our open-source RTX 3090 research build reached **16.79 native FPS** following the prison guard from B35 to the A-102 gate at 3840 × 2160. The run recorded 502 presented frames over 29.892 seconds. Its best five-second window reached 23.4 FPS and its slowest reached 13.6 FPS. The render settings remained at Series X with DLSS and frame generation off. [Full corridor measurements](../../2026-11-29-rtx3090/4k-b35-index-repeat/)

We are sharing the code, patches and per-frame measurements so other developers and testers can reproduce the work and help push performance further. The build uses the VIctory family of compatibility layers and includes our buffer-range indexing experiment. [Project and source](../../../) · [Range-index patch and checks](../../2026-11-29-rtx3090/4k-b35-checked-range-index/) · [Recorded corridor runs](../../2026-11-29-rtx3090/4k-b35-index-repeat/)

## Our build and Vice-Tay

We also built Vice-Tay and ran it on the same PC with a 4K Series X output. For a 120-second interval beginning after the initial movement at the prison window, the VIctory-NVIDIA build used in our tests recorded **9.45 FPS**, while Vice-Tay recorded **7.10 FPS**. Vice-Tay reached the dayroom and exited normally.

| 120-second run | VIctory-NVIDIA build | Vice-Tay |
| --- | ---: | ---: |
| Average rendered FPS | 9.45 | 7.10 |
| Presented frames | 1,134 | 852 |
| 95th-percentile frame time | 217.7 ms | 460.0 ms |
| Slowest five seconds | 2.6 FPS | 2.2 FPS |

These are results from two individual runs. Camera views, scene workload and cache state differed. The 16.79 FPS result above comes from our separate indexed experiment, so it is not a direct head-to-head comparison with Vice-Tay. The automated Vice-Tay test missed the A-102 marker, and a matched visual-quality comparison remains open. [Vice-Tay run, patches and frame data](../vicetay-preliminary-4k-120s/)

## Try the research build

The repository publishes **source patches and build instructions** for testers working with their own game files. The indexed experiment is distributed as a patch against our experimental renderer. A prebuilt binary and a complete clean-checkout recipe for that exact 16.79 FPS build are not currently available. Start with the [project README](../../../) and the [pinned VIctory build instructions](../../../reports/2026-11-26-rtx3090/parallel-relay.md#prepare-the-exact-renderer-sources). The [buffer-range experiment](../../2026-11-29-rtx3090/4k-b35-checked-range-index/) and [preceding buffer-preparation experiment](../../2026-11-29-rtx3090/4k-b35-stable-buffer-preparation/) contain the patches and checks behind the indexed candidate. The [repeat-run report](../../2026-11-29-rtx3090/4k-b35-index-repeat/) contains the measured outcomes and comparison data.

When reporting a result, include the GPU, CPU, resolution, console profile, upscaling and frame-generation settings, tested commit, route, average FPS and frame times. These details make it possible to compare results across systems and identify changes worth carrying forward.

<sub>Test system: GeForce RTX 3090, Ryzen 7 3700X, 32 GiB RAM, Windows, SSD. Both 120-second runs used an 8 GiB working-set ceiling. Our build was faster in this preliminary comparison on this configuration; wider testing is needed. Vice-Tay used a separate cold cache, and its run included 2 FPS desktop recording with unmeasured overhead. Graphics equivalence was not verified.</sub>
