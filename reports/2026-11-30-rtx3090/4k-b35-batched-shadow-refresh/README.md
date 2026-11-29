# Batching scattered buffer refreshes on the B35 escort

The RTX 3090 and Ryzen 7 3700X completed the native 4K route from the first B35 access panels to the guard at the closed A-102 gate. The candidate averaged 8.45 FPS over 74.518 seconds and froze for 23.742 seconds in the corridor. This build is experimental. Both runs used the original native rendering profile and an 8 GiB working-set limit. The regular launcher retains its existing renderer.

| B35 to A-102 | Previous reference | Batched refresh |
| --- | ---: | ---: |
| Native frames / seconds | 418 / 32.393 | 630 / 74.518 |
| Mean native FPS | 12.90 | 8.45 |
| Lowest sliding five-second FPS | 9.8 | 0.0 |
| Median frame interval | 70.547 ms | 72.634 ms |
| P95 frame interval | 130.284 ms | 113.519 ms |
| Median draws per frame | 4,624 | 4,902 |
| Median command preparation | 66.20 ms | 68.55 ms |

The candidate ports the buffer changes from [VIctory-NVIDIA #3268](https://github.com/trustno1-coder/VIctory-NVIDIA/commit/3809d8ff328b9b1184a9a1610c404886bbd22a5c) to the reference renderer, preserving its local-copy path. Larger scattered refreshes group work into roughly 256 KiB tasks, batch dirty range reporting and track landed pages using an atomic bitmap. The game used an independent copy of the previous reference cache. The release library passed 46 shadow tests and an additional native D3D12 transfer test covering 10 MiB of uneven ranges and unchanged holes. [Port](batched-shadow.patch), [tests](tests.json) and [binary identity](verification.json).

The longest interval without a new frame lasted 23.742 s. During it a single 960 KiB refresh took 23.610 s in the transfer phase. Lock acquisition, scanning and planning together rounded to 0 microseconds. The affected submission thread accrued zero sampled CPU time over 22.733 s of complete sampling intervals. Its 30 observed thread states were all Wait / Executive. A different, unnamed thread used about one logical CPU. The eleven GPU utilization samples inside the interval all read 0%. The tested batching path starts at 1 MiB, above this copy. The trace does not determine the object the submitter waited for. The two other frame gaps above a second were 2.265 and 1.427 s. [Stalls](candidate-stalls.json), [per-worker evidence](transfer-thread-time.json) and [Windows wait chains](windows-wait-chains.json).

The independent candidate walk reached the first near-gate view at 7.85 FPS. Camera poses, draw counts, and time spent walking differ. The first and last [photographs](candidate-landmarks.jpg) and [alternate landmarks](first-gate.jpg) identify the comparable section. The guard's forearms appear brown in the gate capture, where the preceding [warmed sampler experiment](../4k-b35-primed-cache-repeat-stalls) showed blue/purple patches. This single view cannot certify the whole scene. The extra experiment provides no route-level evidence for enabling batched refresh on this PC.
