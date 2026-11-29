# Repeated 4K walks from B35 to the A-102 Social Room gate

The second indexed walk returned **16.79 FPS** over 502 native frames. Its slowest complete five seconds averaged 13.6 FPS and its fastest averaged 23.4 FPS. The same renderer had previously averaged 12.18 FPS, with a 7.2 FPS five-second low. Neither indexed walk had a complete five-second interval at 25 FPS. In the two fresh control walks the original renderer averaged 7.95 and 10.87 FPS. An earlier control with a different working-set budget reached 12.82 FPS.

For this repeat, both start images show Lucia's back shortly after leaving B35 and facing down the hall. Both end images show her beside the Social Room bars, with the STOP sign or office visible. The boundaries were selected on the numbered photographs before calculating the repeat scores. They are frames 38 and 54 for the stable build, and 45 and 57 for the indexed build. Pre-escort positioning can differ. [Stable start sequence](control-b-route-02.jpg) · [Stable gate sequence](control-b-route-03.jpg) · [Indexed start sequence](indexed-b-route-02.jpg) · [Indexed gate sequence](indexed-b-route-03.jpg)

In the second pair median submission time fell from 72.7 to 56.5 ms. Command-list steps fell from 32.9 to 26.4 ms, including 20.6 to 17.3 ms for buffer refresh. The wait for previous graphics submissions also fell from 7.0 to 0.2 ms. The median draw counts differed, 3,424.5 and 2,428 per present. Among common 500-draw bands with at least ten frames in each run, the weighted mean present interval was 73.09 ms in the control and 61.26 ms in the candidate. The matched weight was 221 frames. Draw count alone cannot account for camera angle, shader cost and residency. The smaller changes in the first pair and the multi-second control pauses limit how much of the repeat's gain can be attributed to the range lookup.

The indexed renderer completed both passages with the original 4K render settings. The slowest frame in the repeat was 404 ms. Visual evidence covers the recorded cell window, the corridor and the gate. Project-wide rendering omissions remain visible in the runtime counters. A separate interactive shortcut launched the measured binary with the 8 GiB ceiling. Its log confirmed 3840 × 2160 output. [Interactive launch check](player-smoke.json)

| Run | Frames | Seconds | FPS | Slowest 5 s, FPS | Median frame, ms | p95 frame, ms | Median submission, ms | Refresh within list steps, ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Stable 1 | 433 | 54.461 | 7.95 | 0.0 | 72.20 | 132.06 | 70.70 | 19.70 |
| Lazy checks | 217 | 18.665 | 11.63 | 10.0 | 79.95 | 145.21 | 77.95 | 23.50 |
| Indexed 1 | 447 | 36.709 | 12.18 | 7.2 | 68.77 | 121.68 | 71.40 | 19.20 |
| Stable 2 | 432 | 39.743 | 10.87 | 3.4 | 67.62 | 148.45 | 72.70 | 20.60 |
| Indexed 2 | 502 | 29.892 | 16.79 | 13.6 | 51.59 | 101.64 | 56.50 | 17.30 |

The two stable rows use the same binary. The two indexed rows also use the same binary. All five runs used the SSD, Ryzen 7 3700X, RTX 3090, Series X graphics settings, native 3840 × 2160 output, an 8 GiB working-set ceiling and the same memory watchdog. DLSS and frame generation were off. The images show the two scored landmarks in each repeat. The camera and the guard can move differently between runs. Refresh time is included in the submitting thread's list-step time. [Stable landmarks](control-b-landmarks.jpg) · [Indexed landmarks](indexed-b-landmarks.jpg) · [Cell window and full-size texture crops](repeat-cell-window.jpg)

[All five walks](five-walks.json) · [Stable native frame intervals](control-b-frames.csv) · [Indexed native frame intervals](indexed-b-frames.csv) · [Stable long gaps](control-b-stalls.json) · [Indexed long gaps](indexed-b-stalls.json) · [Repeat draw-count bands](repeat-common-draw-bands.json)

[Diagnosis of the original 66.6 ms](../b35-stable-command-preparation-breakdown) · [Lazy-check patch and first control](../4k-b35-stable-buffer-preparation) · [Range-index patch, eight tests and first run](../4k-b35-checked-range-index)
