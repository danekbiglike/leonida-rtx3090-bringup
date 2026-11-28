# Batched descriptors and parallel copy recording on the A-102 escort

On the Ryzen 7 3700X and RTX 3090, the build with batched constant-buffer descriptor writes presented **2,177 frames in 120 seconds (18.14 FPS)**. The experimental build that also recorded a copy list concurrently with descriptor preparation presented **2,000 (16.67 FPS)**. Both runs began with Lucia and the officer at the A-102 gate and kept the original graphics settings. [Route comparison](compared-endpoints.jpg) · [Control frames](escort-frames.csv) · [Parallel run](../4k-parallel-command-prep-a102)

| Build | Frames | Mean FPS | Lowest 5 s | Highest 5 s | 5 s intervals at 25 FPS |
| --- | ---: | ---: | ---: | ---: | ---: |
| Batched descriptors | 2,177 | 18.14 | 10.4 | 20.8 | 0/24 |
| Batched descriptors + parallel copy recording | 2,000 | 16.67 | 9.6 | 20.0 | 0/24 |

Both runs used the SSD, Series X graphics settings, 3840 × 2160 output, the same depth and resource write tracking, and a 12 GiB renderer resident limit. DLSS and frame generation were off. The endpoints face different directions. The control shows the group of inmates inside the common room, while the parallel run shows Lucia at its bars facing the corridor. The control averaged 1.48 FPS more in this pair. A single pass per build, different final views and different background loads limit attribution. In the middle of each walk, system-wide CPU utilization averaged 86.91% for the control and 90.92% for the parallel build. [Control metrics](escort-metrics.json) · [Processor utilization](logical-processor-load.csv) · [Counter sampler](Measure-LogicalCpu.ps1)

The 95th-percentile frame interval was 78.25 ms in the control and 96.60 ms in the parallel run. The submission thread used 38.56 and 37.94 ms of CPU per measured present, respectively. In the parallel run, copies and descriptor preparation overlapped in 62 of 69 sampled batches. [Control worker timings](worker-results.json) · [Parallel worker timings](../4k-parallel-command-prep-a102/worker-results.json)

The previous highest mean, 17.95 FPS, used the compact staging build and kept its worst five seconds at 11.8 FPS. This run raises the observed average by 0.19 FPS while producing a lower five-second minimum. The parallel patch remains experimental. [Previous measured walk](../4k-compact-staging-a102-escort) · [Descriptor change](../d3d12-batched-cbv-slot-readback) · [Parallel patch and hardware tests](../parallel-command-list-and-descriptor-preparation)
