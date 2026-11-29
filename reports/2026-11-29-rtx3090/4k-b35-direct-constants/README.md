# Direct GPU reads from title constants in the B35 corridor

On an RTX 3090, the indexed renderer averaged 13.82 FPS on a reference walk and 15.15 FPS on a walk with direct title constant-buffer reads enabled. The direct-read walk showed colored squares on the officer's forearms. The regular launcher keeps the original buffer path.

| Measured between the B35 doorway and the barred A-102 office | Reference | Direct reads |
| --- | ---: | ---: |
| Native frames / duration | 456 / 32.994 s | 425 / 28.053 s |
| Slowest complete five-second interval | 10.2 FPS | 13.8 FPS |
| 95th-percentile frame time | 114.45 ms | 105.29 ms |
| Median submission time | 67.2 ms | 47.8 ms |
| List steps, including refresh | 31.5 ms | 21.4 ms |
| Buffer refresh within list steps | 19.7 ms | 12.0 ms |
| Preparation of GPU-side copies | 8.5 ms | 5.1 ms |
| Median draws per present | 3,801.5 | 4,483 |
| Pipelines being built during route samples | 33–49 | 0 |
| Minimum free physical RAM | 5.38 GiB | 6.48 GiB |

Both runs used the same renderer binary, a verified 3840 × 2160 window, the same Series X graphics settings, the SSD and an 8 GiB process working-set ceiling. The direct-read option mapped one 185 MiB region and reported one buffer. The shots bracket the same corridor. Camera pose, walk duration and compilation activity differed. The reference sampled about 0.96 logical CPU cores on emulator pipeline workers and 1.03 on D3D background workers. Neither group accumulated a sampled CPU interval on the direct-read walk. These differences prevent isolating the speedup attributable to the buffer change.

The original 66.6 ms reference sample in the preceding stable-build report included 32.4 ms of command-list steps. Of that, 16.0 ms went to buffer refresh. The renderer checked 6,830 ranges and identified 5,936 as clean. Other components included 8.2 ms for GPU copy preparation, 6.7 ms waiting for earlier GPU submissions, 5.9 ms checking CPU writes, 4.5 ms merging writes, 4.4 ms planning GPU steps, 2.3 ms submitting lists, and 2.2 ms of heap bookkeeping and waits. Rounded measurements total 66.6 ms. Refresh is included in list steps.

The capture files show the route boundaries and the forearm artifact. The raw frame intervals and sampled submission phases use elapsed time from the first photograph. Camera and content differences also remain within bins of similar draw counts. On the common draw-count bins, the mean intervals were 70.19 ms and 60.76 ms.
