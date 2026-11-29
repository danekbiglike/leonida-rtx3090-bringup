# Inline medium buffer copies from B35 to A-102

The indexed reference executable has an option to copy 1–8 MiB buffer batches on the requesting worker. This avoids dispatching or helping nested copy jobs during those batches. The game confirmed that the option was active. Both runs used the same executable, native Series X graphics at 3840 × 2160, and an 8 GiB working-set ceiling. [Activation and binary hash](activation.json) · [Earlier code and testing](https://github.com/danekbiglike/leonida-rtx3090-bringup/tree/9cf6079e4ad8acf3804e4ef3cad4a9a1abaae17f/reports/2026-11-28-rtx3090/4k-gate-buffer-copy-worker)

| B35 panels to the side-on STOP sign at A-102 | Reference | Inline copies |
| --- | ---: | ---: |
| Presents / time | 476 / 32.737 s | 736 / 66.626 s |
| Native FPS | 14.54 | 11.05 |
| Lowest FPS over any five seconds | 11.6 | 0.4 |
| 95th-percentile frame time | 106.63 ms | 122.15 ms |
| Median submission time per reported frame | 65.95 ms | 68.95 ms |
| Buffer refresh within that time | 19.15 ms | 18.60 ms |

The candidate took longer to turn toward the STOP sign after arriving at the gate. Ending both measurements at the first photograph with a visible STOP sign gave 14.10 and 12.18 FPS. The guard's forearms showed colored artifacts in the candidate. These live images use different camera angles and do not isolate their cause. The regular player configuration was retained. [Reference photographs](reference-landmarks.jpg) · [Candidate photographs](candidate-landmarks.jpg) · [First sign and guard](first-gate.jpg) · [First-sign timing](first-gate.json) · [Native frame pacing](frame-pacing.json)

During the 4.024 s corridor frame, one worker reported 3.843 s transferring 704 KiB. The CPU sampler recorded zero CPU time for that worker across three complete intervals spanning 3.111 s. Windows sampled it waiting for PageIn four times. The copy was smaller than the 1 MiB lower bound of the switch. A second 512 KiB transfer took 2.303 s and had a single Executive wait observation. Ten wait-chain queries fell in confirmed presentation gaps of at least 1.65 s. None exposed a multi-node dependency. These readings locate the wait in the transfer but do not identify which source or destination page was responsible. [Frame gaps](candidate-stalls.json) · [Copy workers](copy-workers.json) · [Wait chains](windows-wait-chains.json)

The first launch only completed the cell measurement. It presented 1,689 frames in 120 seconds, with a longest frame of 5.802 s. A 256 KiB transfer overlapped 5.727 s of that frame. Windows sampled the worker waiting for PageIn seven times. Across the 3.999 s between process-counter samples inside that frame, the entire process registered two hard faults. The full corridor numbers above come from the second launch. [Cell interval](cell-only.json) · [Cell worker samples](cell-copy-workers.json)
