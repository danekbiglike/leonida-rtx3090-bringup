# Borrowing command declarations on the same B35 to A-102 walk

The CPU prepares ranges of buffers the title may write. This experiment borrows each original range vector when possible, avoids sorting ranges that already arrive ordered and disjoint, reuses one scratch vector for the rest, and indexes the membership check for large inputs. VIctory-NVIDIA [PR 2587](https://github.com/trustno1-coder/VIctory-NVIDIA/pull/2587) describes similar allocation and normalization costs. This implementation fits the stable renderer's synchronous preparation path.

The same executable switches between the two implementations at native telemetry boundaries. The repeated eight-interval order is A B B A B A A B. Both use the same graphics, workload counters and correctness rules within the same walk. Stages after the switch retain command order and shader settings. The original game renderer remains the regular player.

| Complete intervals inside the photographs | Original | Borrowed |
| --- | ---: | ---: |
| Native telemetry intervals | 17 | 17 |
| Observed wall time | 17.599 s | 17.698 s |
| Presents | 225 | 226 |
| Native FPS in the intervals | 12.785 | 12.770 |
| Mean preparation of GPU copies, per reported frame | 10.382 ms | 9.718 ms |
| Mean total submission time, per reported frame | 72.929 ms | 72.488 ms |
| Mean frame interval weighted to common draw bands | 76.966 ms | 77.349 ms |
| Per-interval plans attributed to the other arm | 0 | 0 |

The candidate borrowed all 75,469 declaration rows and used the existing ordered range array for 74,924. Six of the eight complete four-interval blocks had lower CPU copy preparation time with the change, and five had higher FPS. The 0.664 ms difference between mean copy preparation times came with essentially the same native throughput. The switch occurred inside one moving scene. Draw loads and other frame work still varied. [Per-interval data](declaration-intervals.csv), [balanced blocks and draw-band weighting](declaration-crossover.json) and [calculation](declaration_crossover.py).

For the complete photographed walk the two arms together produced 461 native presents in 36.344 seconds (12.68 FPS), a worst sliding five seconds of 11.0 FPS, and a 95th percentile present interval of 121.53 ms. All seven sampled pipeline counters reported zero pipelines building. Output was native 3840 × 2160 at Series X settings with the 8 GiB resident ceiling. A 25.701 s pause during approach ended 11.249 s before the corridor's starting picture. That pause is additional to the measured walk. [Start and finish](candidate-landmarks.jpg), [pacing](frame-pacing.json), [approach pause](approach-pause.json) and [reference](comparison.json).

All eleven release checks passed, including equivalence with the original sorted union for 19,608 ordered inputs spanning empty, adjacent, overlapping, repeated, disjoint and maximum-address intervals, native 4 KiB GPU copies and overlapping title/GPU writes. [Implementation](borrow-card-ranges.patch) and [release checks](tests.json).
