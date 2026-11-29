# Timing mapped-memory copies on Ryzen 7 3700X and GeForce RTX 3090

The candidate reuses scratch space during merge-by-comparison and uses a small stack array for staging. The timing patch records bookkeeping and actual data movement separately when a large transfer stalls. Eleven release tests passed. Both runs kept native 3840 × 2160, Series X settings and the 8 GiB resident limit. [Patch](relay-scratch-and-transfer-timing.patch) · [Tests](tests.json)

| B35 to officer at A-102 | Stable reference | Candidate |
| --- | ---: | ---: |
| Native presents / wall time | 476 / 32.737 s | 539 / 45.181 s |
| Native FPS | 14.54 | 11.93 |
| Slowest sliding five seconds | 11.6 FPS | 8.2 FPS |
| P95 frame interval | 106.63 ms | 124.77 ms |
| Median submission estimate | 65.95 ms | 76.10 ms |
| Median draws per present | 3,894 | 4,833 |

Of 84 ordinary transfers triggering the logger in the candidate, all completed outside the photographed section. Each had one matching detailed entry. One 256 KiB transfer spent 7.387199 s in the data-movement call and 3 microseconds publishing the change. It finished 50.86 s before the starting landmark. Logging selects transfers of at least 128 KiB and 20 ms. Wall time in the call includes preemption and paging. This trace cannot attribute that time to a particular Windows or GPU operation. [Transfer timeline](slow-transfers.csv) · [Reference](reference-landmarks.jpg) · [Candidate](candidate-landmarks.jpg) · [Frame intervals](frame-pacing.json)

A separate bounded CPU test compared ordinary copying, a byte-move instruction and streaming loads on owned Windows write-back and write-combined allocations. For 384 KiB the medians of six rounds were approximately 10, 22 and 17 microseconds on write-back, and 1,136, 1,140 and 1,139 microseconds on write-combined memory. The benchmark checks copied bytes, including misaligned addresses. Its allocations are independent of the game's mapped resources. The fixture provides no evidence for a blanket replacement of ordinary copies. The stable player retains the reference renderer. [Fixture](cpu-copy-fixture.cpp) · [Raw times](cpu-copy-fixture.csv)
