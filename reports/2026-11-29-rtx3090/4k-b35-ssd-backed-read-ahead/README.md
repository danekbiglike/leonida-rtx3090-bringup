# Reading ahead in the SSD-backed memory pool during the B35 escort

The asynchronous read-ahead candidate reached the A-102 gate at **11.81 native FPS** against the existing reference at **14.54 FPS**. A single low-priority worker checked the actual mapped host pages backing an upcoming portion of a requested copy. It found 407 nonresident page observations and successfully issued 29 Windows prefetch hints over 40.09 seconds in the corridor. The added work produced no measured speed improvement. The normal player keeps its stable renderer.

| B35 through the A-102 STOP sign | Stable reference | Read ahead |
| --- | ---: | ---: |
| Native presents / seconds | 476 / 32.737 | 498 / 42.157 |
| Mean FPS | 14.54 | 11.81 |
| Lowest sliding five-second FPS | 11.6 | 8.6 |
| p95 frame interval | 106.63 ms | 134.19 ms |
| Median command submission sample | 65.95 ms | 76.20 ms |
| Command-list recording | 28.90 ms | 35.30 ms |
| Buffer refresh inside recording | 19.15 ms | 21.30 ms |
| Preparing GPU copies | 8.45 ms | 9.80 ms |
| Median draws per presented frame | 3,894 | 5,366.5 |

We used a Ryzen 7 3700X, RTX 3090, SSD, native 3840 × 2160 Series X settings and an 8 GiB working-set limit. Frame generation and DLSS were off. The first test exited in the intro after the title attempted a write to a null address. Windows recorded zero job memory events and at least 5.14 GiB of physical memory remained available. A retry using the same executable completed the escort. The cause of the first exit is unresolved. [Intro measurements](backing-intro-exit.json) and [11 passing release-build tests](tests.json).

The listed FPS uses the photograph looking along B35 and the photograph of Lucia and the guard at the STOP sign. Starting from the preceding view of both characters alongside the first wall panels gives 11.45 FPS. Ending at first arrival at the barred gate gives 11.17 FPS from the principal start, against 14.10 on the reference. The driver stopped after entering the dayroom. The individual present timestamps and photographs preceding entry establish both endpoints. Camera angles and rendering workload vary between walks. Matching common draw-count bands gave 67.90 and 78.78 ms per frame respectively. [Four position references](corridor-and-stop.jpg), [endpoint sensitivity](landmark-sensitivity.json) and [draw-band comparison](comparison.json).

The worker takes ownership of a reference to the existing mapped section, checks at most 128 KiB from later in the current copy, and can keep only one job waiting. It checks actual Windows residency before asking for bytes. Out of 3,466 checked ranges in the sampled corridor intervals, 29 hints covered 1,877,680 bytes. The count of 407 is a sum of page observations, which can include repeated pages. Windows can cache prefetched pages outside the process working set. These counts do not measure bytes read from the SSD. [Counters](backing-hints.json), [renderer patch](backing-read-ahead.patch) and [Windows prefetch semantics](https://learn.microsoft.com/en-us/windows/win32/api/memoryapi/nf-memoryapi-prefetchvirtualmemory).

We also examined thread states during the earlier intermediate-buffer test. Before B35, the 5.242 s source read overlapped six observations of the copying thread waiting, with 11 process-wide hard faults in the 4.000 s covered by paired fault samples. The 3.015 s read overlapped three observations of that thread waiting, with zero process-wide hard faults in 2.001 s of paired samples. The Windows wait reason was generic in both cases. The observations do not identify a particular lock, thread or storage read as the cause. [Earlier copy experiment](../4k-b35-staged-upload-phases), [sample coverage](staged-approach-source-faults.json) and [analysis script](staged_source_faults.py).
