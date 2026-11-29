# Testing the stable renderer's write-fault setting in the B35 corridor

The two trials used the same indexed renderer executable, 8 GiB working-set ceiling, native 3840 × 2160, Series X settings and default refresh-worker count. The candidate launcher set `VICTORY_FAULT_UNLOCKED=1`, an existing renderer option also measured [by the upstream project](https://github.com/readmet3xt-lab/foxhound/issues/8). The normal player retained its previous configuration. Two existing write-tracking tests passed using the release test binary with the matching watch module. [Renderer and launcher hashes](tests.json)

| Walk from B35 to the A-102 sign | Reference | Unlocked write faults |
| --- | ---: | ---: |
| Native FPS | 14.54 | 10.38 |
| Counted presents / duration | 476 / 32.737 s | 599 / 57.715 s |
| Slowest sliding five seconds | 11.6 FPS | 0.0 FPS |
| P95 frame interval | 106.63 ms | 121.24 ms |
| Median command submission | 65.95 ms | 66.50 ms |
| Median draws per present | 3,894 | 3,957 |
| Mean interval, common draw bands | 65.14 ms | 85.28 ms |

The candidate's longest gap between presents was 5.269 seconds. Ten slow-copy reports fell in that gap. One 384 KiB transfer took 2.907 seconds. Inside the gap the process incurred 28 hard faults over about five seconds and three GPU samples were at 5% utilization. The logs locate overlapping delays and do not establish their cause. Because of the full pause, several shorter windows at 16 FPS still resulted in a slower walk. [Stall measurements](candidate-stalls.json) · [Frame pacing](frame-pacing.json) · [Native intervals](candidate-frames.csv)

The officer's exposed forearms appear bright blue-purple in this trial. The reference image near the B35 door shows the usual skin tone. These captures demonstrate a visual difference between the runs. Its cause has not been isolated. The finish shows the STOP sign as Lucia turns into the Social Room, after passing the office and bars with the officer. This configuration did not meet the speed or visual target. [Officer in both runs](officer-at-B35.jpg) · [Reference landmarks](reference-landmarks.jpg) · [Candidate landmarks](candidate-landmarks.jpg) · [All timings](comparison.json)
