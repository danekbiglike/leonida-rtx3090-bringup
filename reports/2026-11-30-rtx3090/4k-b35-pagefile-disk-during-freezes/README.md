# Disk activity during slow native B35 to A-102 frames

The system pagefile was on a mechanical HDD (E:) and the game and temporary physical page pool were on an SSD (D:). These Windows PhysicalDisk counters include all processes and files on each disk. We compared six native 4K escort walks on the same PC. The largest freeze coincided with HDD activity, while the two long freezes in the repeated sampler-cache experiment occurred with little disk reading.

| Native frame gap | Complete disk samples | HDD read over these samples | Game SSD read | Median HDD read latency |
| --- | ---: | ---: | ---: | ---: |
| Batched shadow, 23.742 s | 23 | 108.667 MiB | 4.948 MiB | 25.830 ms |
| Repeat cache, 7.562 s | 7 | 0.117 MiB | 0.055 MiB | 0.000 ms |
| Repeat cache, 3.620 s | 3 | 0.062 MiB | 0.000 MiB | 0.000 ms |

On the 23.742 s freeze, the process's hard-fault counter increased by 11 over the 22.999 s covered by interior fault samples. Its submission thread had no sampled CPU time during the 960 KiB refresh. The same pair of hard-fault samples in each warmer freeze showed a delta of zero. These counters cannot identify who issued each read, which file was accessed or what any particular waiter needed. A median of zero includes samples with no reads. [Batched transfer evidence](../4k-b35-batched-shadow-refresh), [repeat cache evidence](../4k-b35-primed-cache-repeat-stalls).

The older 12.18 and 16.79 FPS runs used the same executable. The faster walk had *more* HDD read traffic during ordinary frames, at a median 1.074 MiB/s compared with 0.063 MiB/s on the slower walk. Neither had a complete one-second disk sampling interval wholly inside a freeze of at least one second. Disk traffic alone does not explain the FPS spread.

The [calculation](escort_disk_load.py) uses each rate over the interval ending at its timestamp. It reports samples completely inside the photographed walk and wholly inside a native frame gap or outside every gap of at least a second. It discards samples spanning a boundary. The [measurements](disk.json) include sample counts, integrated bytes, disk latency, physical memory and system paging rates.
