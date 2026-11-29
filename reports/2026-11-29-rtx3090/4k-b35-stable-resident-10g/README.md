# Increasing the stable renderer's working set on the B35 escort

The Ryzen 7 3700X and RTX 3090 ran the same renderer executable from B35 to the officer at the A-102 Social Room gate. Both used the Series X profile, native 3840 × 2160 and native presents. The experimental launcher let Windows increase the process working-set ceiling from 8 to 9 and then 10 GiB after entry to the cell. Each increase required three consecutive memory samples with at least 6.25 GiB available. Its retreat threshold was 4.75 GiB. Both increases were confirmed by reading back the process quota. [Launcher guard](Guard-IntroMemory.ps1) · [Memory counters and limits](residency-comparison.json)

| B35 to A-102 | Stable reference | Higher ceiling |
| --- | ---: | ---: |
| Presents / elapsed | 476 / 32.737 s | 496 / 41.098 s |
| Native FPS | 14.54 | 12.07 |
| Slowest sliding five seconds | 11.6 FPS | 9.6 FPS |
| P95 interval | 106.63 ms | 125.85 ms |
| Median command submission | 65.95 ms | 78.90 ms |
| Median resident memory | 7.988 GiB | 9.975 GiB |
| Lowest available physical memory | 5.736 GiB | 5.366 GiB |
| Process page faults per second | 29,369 | 31,665 |
| Hard process faults per second | 13.13 | 7.00 |

The historical 12.18 and 16.79 FPS passes with the same EXE had 42,122 and 25,732 total process faults per second, respectively. Windows counts soft and hard faults together in that total. This trial lowered hard faults while median resident memory grew by nearly 2 GiB. The native frame rate and five-second floor both fell. The workload differed between passes, with medians of 3,894 and 4,822.5 draws per present. Weighting both recordings by the common draw bands gave mean intervals of 64.94 and 76.00 ms. [Raw intervals and draw bands](comparison.json) · [Five-second floor](frame-pacing.json)

The photographs show Lucia leaving B35 with the officer, passing the office and reaching the STOP sign at the bars. Scoring the experiment at its first approach to the gate gives 11.62 FPS. The experiment used the original pixel and shader settings. The normal player keeps its original working-set limit. [Reference route](reference-landmarks.jpg) · [Candidate route](candidate-landmarks.jpg) · [Earlier gate](first-gate.jpg) · [Cell close-ups](cell-window-comparison.jpg)
