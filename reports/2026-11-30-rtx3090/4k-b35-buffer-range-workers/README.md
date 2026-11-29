# Direct scheduling of renderer buffer-work ranges on the B35 escort

Lucia followed the officer from the first B35 access panels to the closed gate marked A-102. The RTX 3090 presented **356 native frames in 27.561 seconds (12.92 FPS)** at 3840 × 2160. The slowest rolling five seconds delivered **8.8 FPS** and the 95th-percentile present interval was **112.49 ms**. The earlier timed-list renderer recorded 13.96 FPS on the same landmarks. The experiment preserved rendering settings and the work assigned to each buffer range.

The two schedulers alternated **inside one native run**. The direct version puts one helper closure per participating helper into the persistent queue. The submitting thread starts claiming ranges immediately. Both it and the other workers use one shared pass record. An atomic counter and the final notifier replace the original completion lock taken by each helper. The number of worker threads, range grain and GPU command generation stayed the same.

| Complete telemetry intervals within the walk | Original scheduler | Direct scheduler |
| --- | ---: | ---: |
| Intervals | 13 | 12 |
| Native presents | 179 | 160 |
| Elapsed time (s) | 13.533 | 12.533 |
| FPS | 13.23 | 12.77 |
| Mean reported refresh (ms per frame) | 21.50 | 22.65 |
| Mean reported command preparation (ms per frame) | 66.71 | 71.83 |
| Mean draws per native present | 4,076 | 4,266 |

All five complete balanced four-interval groups had lower FPS with direct scheduling. The camera, workload and thread scheduling continued to change. The 339 frames in the table come from fully enclosed intervals. The complete route contained 356. Each mode is reconstructed from its deterministic eight-interval sequence. The log filter omitted the optional mode text. The compiled code emits an existing GPU-counter message immediately after each transition, and the analysis matched every one of the 160 such boundaries since cell entry through the scored endpoint to a separate CPU phase message. The route images, native frames, code, and grouped results are attached. The regular build retains its original scheduler.

All 19 release checks passed. A nested/concurrent test checked that every range was processed exactly once. On identical input buffers the old/new median pass times were 4/3 µs for two ranges, 10/7 µs for seven, 25/23 µs for 512 and 150/160 µs for 4,096. The readbacks agree. The fixture measures scheduling and lightweight CPU calculations. It does not reproduce the frame workload. The candidate was built in a fresh Cargo target directory. The working-set cap was 8 GiB for the scored walk after briefly allowing 9 GiB during loading. The minimum free physical RAM in the walk was 5.91 GiB. Whole-frame pixel equivalence is unverified.
