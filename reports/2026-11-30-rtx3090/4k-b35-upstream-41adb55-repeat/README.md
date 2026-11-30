# First and repeated runs of upstream 41adb55 on the RTX 3090 escort

The second run averaged **13.00 native FPS** over 411 presents in 31.604 s. It used the same executable, native 3840 × 2160 profile and private cache directory as the [first walk](../4k-b35-upstream-41adb55). At launch the repeat had the 18,117,282-byte host pipeline library written during the first run. The first and final corridor photographs were checked independently for the B35 utility panels and the officer at the closed A-102 bars. The automatic driver subsequently recognized the dayroom and closed the player. All frames through the closed gate are counted.

| Native corridor measurements | First walk | Repeat |
| --- | ---: | ---: |
| Presents / seconds | 227 / 19.948 | 411 / 31.604 |
| FPS | 11.38 | 13.00 |
| Lowest / highest continuous five-second FPS | 7.4 / 13.4 | 7.8 / 16.2 |
| Median / P95 present interval | 78.947 / 137.023 ms | 67.420 / 133.573 ms |
| Intervals at or below 40 ms | 8.85% | 9.02% |
| Median command preparation | 66.70 ms | 55.40 ms |
| Median draws per present | 4,405 | 5,060 |

All six repeat in-game telemetry samples reported zero pipelines building. The first walk still had 20 to 54 building in its four samples. Differences in cache state, draw counts, route duration and camera angle limit causal attribution. The first near-gate marker gives 13.14 FPS on the repeat. The longest repeat frame interval was 387.780 ms. No multi-second freeze occurred inside the scored repeat. [Frame times](candidate-frames.csv), [frame pacing](frame-pacing.json), [native preparation phases](candidate-submission-phases.csv), [alternate endpoints](first-gate.json) and [quality counters](candidate-quality.json).

During the repeat, the 32 one-second NVIDIA samples reported no thermal slowdown, hardware slowdown or software power cap. The graphics clock varied from 810 to 1,485 MHz with a median of 1,230 MHz. Maximum recorded temperature was 62 °C and peak sampled board power was 159.77 W with a configured limit of 370 W. The Windows 3D engine sampled approximately 57.74 ms of active time per present across 15 complete intervals. This is an average based on engine utilization and native presents. Its time can overlap CPU preparation. [NVIDIA clock reasons](gpu-clock-reasons.json) and [Windows engine activity](graphics-time.json).

The guard's forearms and wall signs were visible at the closed gate. This comparison does not verify visual equivalence throughout the scene. The regular player continues to use its earlier stable renderer.
