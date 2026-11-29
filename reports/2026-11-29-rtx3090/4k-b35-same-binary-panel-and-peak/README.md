# Same binary, same corridor panel, different draw workload

The RTX 3090 walk that averaged 16.79 native FPS briefly reached **24.16 FPS** while the camera faced the red sign and blue panel on the side wall. At that part of the walk, the slower 12.18 FPS run reached **17.85 FPS**. The faster run submitted far fewer draws even at the similar angle. The four photographs show the wall, the officer, and the differences in their positions. [Photographic boundaries](panel-boundaries.jpg) and [measurements](matched-panel.json).

| Native 4K, same renderer | Slower walk | Faster walk |
| --- | ---: | ---: |
| Complete corridor FPS | 12.18 | 16.79 |
| Fastest complete rolling five seconds | 16.8 FPS | 23.8 FPS |
| Short side-wall interval | 41 presents / 2.297 s | 54 presents / 2.235 s |
| Side-wall interval FPS | 17.85 | 24.16 |
| Median recorded draws per present during that interval | 2,395 | 882 |
| Presents below 1,000 recorded draws during that interval | 0 / 41 | 35 / 54 |

In the first five-second window attaining the faster run's maximum, 90 of 119 presents had fewer than 1,000 recorded draws and two had fewer than 100. The whole run's median was 2,428 draws per present. Both runs used the same executable and settings. The observations establish a difference in work reported by the renderer. They cannot separate camera culling, content readiness, work split between presents or other causes, and the photographs do not verify every present's pixels. The maximum was found by scanning all possible five-second windows, with the earliest winning window retained. The short manually matched intervals were selected for scene comparability and are distinct from the full-walk headline. [Analysis](matched_panel.py), [original measurements](../4k-b35-same-binary-variance) and [CPU phase analysis](../4k-b35-same-binary-phase-difference).
