# Where the CPU ran on the two identical-binary B35 walks

The six named refresh helpers used **14.55 CPU seconds** on the 12.18 FPS walk and **14.70 CPU seconds** on the 16.79 FPS walk. The elapsed time for the whole corridor changed from 36.709 to 29.892 seconds. The helper pool consumed roughly the same total CPU time over the two walks, spread over a shorter time in the faster run. The largest change among named thread groups was outside that pool: the renderer's pipeline compiler workers recorded **36.36 versus 0.016 CPU seconds**, and the threads named D3D Background Thread recorded **27.67 versus no sampled CPU time**.

| CPU seconds, complete photographed walk | 12.18 FPS | 16.79 FPS |
| --- | ---: | ---: |
| Submission thread | 19.12 | 18.56 |
| Command-list recording workers | 61.29 | 60.73 |
| Refresh helpers | 14.55 | 14.70 |
| Pipeline compiler workers | 36.36 | 0.016 |
| Named D3D background threads | 27.67 | 0 recorded |
| Other process threads, including unnamed threads | 162.61 | 156.39 |
| Total recorded process CPU time | 321.59 | 250.40 |

The extra CPU time on named compiler and D3D background threads accounts for roughly 64 of the 71 additional aggregate CPU seconds in the slower run. Both routes used the same executable, rendering settings and shader-cache directory. The result identifies additional activity. It does not measure how much of the critical path that activity delayed, establish equivalent shader work or prove that either run had an identical warmed cache. [Per-present native draw counts](../4k-b35-same-binary-draw-throughput) and [refresh spikes and scheduling](../../2026-11-29-rtx3090/4k-b35-same-binary-refresh-host-counters).

Windows thread CPU deltas include user and kernel execution. Each sample is weighted by its fractional overlap with the photographed window. In the CSVs each thread-group column is microseconds of CPU time over the entire OS sample. Multiply by overlap divided by sample duration before adding. These figures are aggregate CPU work across multiple threads and can exceed elapsed time. Driver workers with other names are included in the remaining group.
