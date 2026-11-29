# Separating range coverage from page writes on the B35 escort

The RTX 3090 presented 273 native frames in 23.056 seconds between the first access panels outside B35 and the closed A-102 gate. The whole walk averaged 11.84 FPS. The worst rolling five seconds averaged 9.0 FPS. The 95th percentile interval was 131.42 ms and 1.84% of complete intervals met the 40 ms target. Moving the finish one photograph earlier gives 11.88 FPS. The game reached the gate before the desktop cursor was released. [Landmarks](candidate-landmarks.jpg), [gate sensitivity](first-gate.json) and [frame times](candidate-frames.csv).

| Within the same walk | Original reader | Separate coverage generation |
| --- | ---: | ---: |
| Complete telemetry intervals | 11 | 10 |
| Presents / time | 135 / 11.371 s | 125 / 10.592 s |
| Native FPS | 11.873 | 11.801 |
| Mean CPU buffer refresh per reported frame | 23.436 ms | 24.080 ms |
| Mean CPU submission per reported frame | 84.191 ms | 80.600 ms |

Ordinary writes now advance individual page generations while changes to the list of tracked ranges advance a separate generation. Readers still check for concurrent writers before using the result. Control and candidate share the instrumentation and page mirror. The executable alternates the readers at native telemetry boundaries in the order A B B A B A A B. Of four complete balanced blocks, two favored each reader for both refresh time and FPS. Camera position and draw counts change while walking. [Intervals](front-crossover-intervals.csv) and [per-block comparison](front-crossover.json).

The new reader returned 565,248 clean and 65,280 dirty results. It fell back 18,432 times, including 6,912 concurrent writes and 11,520 uncovered ranges. There were zero expired coverage lists or unsupported addresses. About 2.84% of the counted requests fell back, versus 67.58% in the [first snapshot experiment](../4k-b35-front-journal-crossover) on a different walk. Counters are published in batches of 256. The reduction yielded no measurable corridor FPS gain on this PC. [Source experiment by another developer](https://github.com/trustno1-coder/VIctory-NVIDIA/pull/2175), [local patch](coverage-generation.patch) and [13 release checks](tests.json).

The run used native 3840 × 2160 Series X settings, the 8 GiB resident ceiling and the same SSD. Available physical memory stayed above 5.57 GiB in the measured walk. Windows 3D engine samples gave an estimated 65.81 active GPU ms per present. The control run on a separate launch averaged 13.96 FPS. The within-walk figures above provide the closer comparison. The player retains its existing renderer. Different poses and lighting prevent a pixel-for-pixel quality comparison. [Settings](candidate-quality.json), [GPU activity](graphics-time.json) and [window captures](cell-window-comparison.jpg).
