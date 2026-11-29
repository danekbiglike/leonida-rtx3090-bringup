# GPU time in the game command lists on the B35 escort

The RTX 3090 presented 441 native frames in 31.588 seconds from the access panels outside B35 to the STOP sign at A-102. The result was 13.96 FPS, 10.8 FPS in the slowest sliding five seconds and a 99.65 ms 95th percentile present interval. The buffer-timer control also averaged 13.96 FPS. Its walk took 29.580 seconds. Both used the native 3840 × 2160 Series X profile and an 8 GiB resident ceiling. [Landmarks](candidate-landmarks.jpg), [reference](reference-landmarks.jpg), [frame pacing](frame-pacing.json).

## Where the GPU spent its time

In 29 complete telemetry intervals covering 30.201 seconds and 420 presents, the renderer sampled 3,179 out of 101,760 eligible title command lists. It chooses one position per 32 consecutive lists and varies that position independently of the workload using a deterministic mixer. Every selected query pair completed without an invalid result or a full pool. GPU timestamps totaled 668.310 ms across the sample. Multiplying by the sampling stride and dividing by the 420 presents gives an estimated **50.92 GPU ms per present inside the main title lists**, including the timestamp bracketing cost. Workload and pipeline selection vary over the walk. A single list may bind several pipelines.

| GPU measure | ms per native present |
| --- | ---: |
| Main title lists, sampled estimate | 50.92 |
| Buffer uploads including transition barriers, directly timed | 2.16 |
| Buffer rehash, directly timed | 0.12 |
| Post-draw change checks, directly timed | 0.60 |
| Windows 3D-engine activity, independent estimate over 387 presents | 56.14 |

The largest single group bound 67 distinct pipeline names. Its 22 observations averaged 4.13 ms per list and accounted for 13.59% of sampled GPU time. Another group bound four compute pipelines, averaged 3.41 ms over 14 observations and accounted for 7.14%. The 2,089 sampled lists with no bound pipeline names accounted for 2.39% together. The measurements rank whole lists. They cannot isolate a particular shader within a group or establish that a list is safe to omit. [Sample groups](title-list-summary.json), [interval data](title-list-groups.csv), [buffer timers](buffer-gpu.json) and [Windows counters](graphics-time.json).

## Submission thread

Median CPU preparation and submission time was 66.95 ms. Processing lists took 32.30 ms, including 21.45 ms refreshing buffers and 3.55 ms for copy/fill. Write tracking took 7.30 ms, GPU copy preparation 9.35 ms, planning GPU work 6.05 ms, and sending the lists 3.25 ms. These are separate medians. GPU execution can overlap CPU preparation on this queue. Only 1.36% of the 440 complete native present intervals lasted 40 ms or less. [All CPU intervals](candidate-submission-phases.csv) and [native present intervals](candidate-frames.csv).

Thirteen release checks passed. The D3D12 test bracketed a real 4 KiB copy, verified its bytes, and checked that the query slot was read only after the original fence. The instrumented renderer keeps all original game lists and execute boundaries. A prior attempt stopped in the prison cell with an unhandled access violation after 190 cell presents. We closed that process and repeated from startup. Only the completed walk contributes the corridor figures above. [Interrupted cell](interrupted-cell.json), [patch](title-list-gpu-sampling.patch), [tests](tests.json) and [analysis](title_list_samples.py).
