# Where the stable RTX 3090 renderer spent 66.6 milliseconds

From B35 to the A-102 Social Room gate, the original renderer presented 260 frames in 20.288 seconds (12.82 FPS). Across nineteen one-second reports its submitting thread spent a median 66.6 ms per frame in submissions. These are elapsed times, including waits. The renderer divides each reporting interval by the number of frames it presented. [Raw phase samples](submission-phases.csv) · [All metrics](profile.json) · [Original walk images and six-run comparison](https://github.com/danekbiglike/leonida-rtx3090-bringup/tree/518502bf8521b34736f6d43634cd01cc76f9886c/reports/2026-11-29-rtx3090/4k-guard-hallway-b35-to-a102)

| Stage in one reporting interval with a 66.6 ms total | ms per frame |
| --- | ---: |
| Command-list steps | 32.4 |
| Prepare copies in GPU memory | 8.2 |
| Wait for previous GPU submissions | 6.7 |
| Query the write-watch journal | 5.9 |
| Merge title writes into buffers used by pending work | 4.5 |
| Plan GPU-side steps | 4.4 |
| Send command lists | 2.3 |
| Start heap bookkeeping and sweeps | 1.1 |
| Wait for heap bookkeeping | 1.1 |
| Snapshots and waiting to acquire the submission lock | 0.0 |

The command-list steps include 16.0 ms of buffer refresh. In that interval 5,936 of 6,830 refresh requests found no work to copy, across 38 flushes per frame. The 3.2 ms reported for copies and fills can overlap refreshes issued before a copy. An additional 1.0 ms of bookkeeping after sending is outside the 66.6 ms total. Treat the displayed stage values as rounded.

Across all nineteen samples, the median for command-list steps was 29.0 ms, including a median 17.4 ms on refreshes. Independent phase medians need not sum to the median total. The 8.2 ms GPU-memory copy entry times the submitting thread's work for that phase. It does not measure execution time on the graphics card.

To repeat, run the included Python script with a trial directory, the two reference images and an output directory. It matches the photographs, reads native presentation times and checks the eleven disjoint phases against each reported total. Inspect the start and end photographs when using another trial. [Phase parser](profile_guard_submit.py) · [Landmark matcher](measure_guard_hallway.py)
