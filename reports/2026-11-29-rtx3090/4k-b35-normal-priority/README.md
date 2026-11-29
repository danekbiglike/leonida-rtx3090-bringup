# Normal scheduling priority on the indexed B35 escort

The same renderer executable ran the same escort with the default number of refresh workers. The control used Below Normal scheduling priority. Windows reported Normal priority and a mask allowing all 16 logical processors in the candidate. Both used the native Series X 3840 × 2160 profile, frame generation off and an 8 GiB resident limit. [Observed process settings](normal-scheduler.json) · [Renderer hash](tests.json)

| B35 to A-102 STOP sign | Below Normal | Normal |
| --- | ---: | ---: |
| Presents / duration | 476 / 32.737 s | 387 / 30.592 s |
| Native FPS | 14.54 | 12.65 |
| Slowest sliding five seconds | 11.6 FPS | 8.8 FPS |
| P95 frame interval | 106.63 ms | 127.89 ms |
| Median submission time | 65.95 ms | 68.5 ms |
| Median refresh inside command lists | 19.15 ms | 25.7 ms |
| Median draws per present | 3,894 | 4,752 |
| Mean intervals in common draw bands | 65.83 ms | 72.19 ms |

The GPU clock median increased from 1,320 to 1,935 MHz in these two walks. The change of process priority still produced no speed gain on the route. The walks had different camera angles and draws, which limits causal attribution. Both presented the officer alongside Lucia at the B35 entrance and beside the STOP sign. Five-second minima include every possible complete sliding window between these photos. [Route comparison](comparison.json) · [Native intervals](candidate-frames.csv) · [Frame pacing](frame-pacing.json) · [Reference photographs](reference-landmarks.jpg) · [Normal-priority photographs](candidate-landmarks.jpg)
