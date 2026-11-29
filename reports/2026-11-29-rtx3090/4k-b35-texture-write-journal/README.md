# Measuring the texture write journal during the native B35 escort

The texture-only renderer reached the A-102 STOP sign in 53.493 s and presented 611 native frames. It averaged **11.42 FPS** and its slowest sliding five seconds averaged **4.0 FPS**. The stable reference averaged 14.54 and 11.6 FPS over the same landmarks. Both used the Series X settings, 3840 × 2160 output, no frame generation or DLSS and an 8 GiB resident ceiling. The regular player keeps the reference renderer.

| B35 to the A-102 STOP sign | Stable reference | Texture query |
| --- | ---: | ---: |
| Seconds and native presents | 32.737 s / 476 | 53.493 s / 611 |
| FPS | 14.54 | 11.42 |
| Lowest sliding five-second FPS | 11.6 | 4.0 |
| 95th percentile frame interval | 106.63 ms | 169.98 ms |
| Median submission time | 65.95 ms | 70.00 ms |
| Buffer refresh within list processing | 19.15 ms | 20.85 ms |
| Texture write-tracking time across workers | 1.8 ms | 1.7 ms |

The candidate ports [ghptc's texture query](https://github.com/trustno1-coder/VIctory-NVIDIA/pull/2795) to the indexed renderer. It reuses the baseline path during startup, then switches in the cell when the trial driver's own marker appears. Only the texture query changes during the measured walk. The buffer-side shadow and in-flight checks use the reference code. Eleven release checks passed, including changes on a fresh Windows write-watched allocation, repeat readers, actual D3D12 copies and lighting values. [Patch](texture-journal.patch) and [tests](tests.json).

Fifty reports covered 600 of 611 presents and counted 129,748 successful texture-range queries, 1,446,768 inspected page records and 725 positive answers. The count includes repeated requests for the same texture. Across-worker texture refresh time had a median of 10.0 ms versus 8.0 ms in the reference, and the median portion spent asking the journal changed by 0.1 ms. Concurrent worker times can overlap. [Counters](journal.json) and [texture timers](texture-times.json).

**Where the reference spent 66 ms.** Two adjacent values around its median give different combinations of costs. The 66.0 ms sample spent 31.7 ms processing lists, including 21.5 ms refreshing buffers, 8.4 ms asking the write watch, another 8.4 ms preparing copies and 2.9 ms waiting for prior GPU submissions. Of 6,822 buffer checks, 5,821 were already known clean. In the 65.9 ms sample, refresh cost 15.5 ms and waiting for previous submissions cost 10.6 ms. The eleven separate stages reconcile with the native total to within 0.2 ms in every reference report. [Phase budget](submit-budget.json) and [reference samples](reference-submission-phases.csv).

The control and candidate camera paths and driver conditions differed. The build queue samples ranged from 118 to 200 pipelines on the candidate and from 15 to 29 in the reference. Median GPU clock was 915 versus 1,320 MHz. At the earlier barred-office landmark the candidate averaged 11.48 FPS and the reference 14.10 FPS. Weighting their common draw-count bands gave 82.97 versus 65.54 ms per frame. The Windows 3D engine accounted for an estimated 67.3 versus 52.9 active milliseconds per present over covered intervals. The comparison cannot determine how much of the FPS difference the texture patch caused. [Candidate photos](candidate-landmarks.jpg), [reference photos](reference-landmarks.jpg), [earlier gate](first-gate.jpg), [frame pacing](frame-pacing.json), [3D engine](graphics-time.json) and [comparison](comparison.json).

The earlier combined journal and buffer variant exited twice before the corridor. [Separate intro measurements](../4k-write-journal-intro-retries).
