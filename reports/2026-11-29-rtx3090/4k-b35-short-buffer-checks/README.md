# Short-range buffer validation in the B35 corridor

This renderer uses a 512 KiB table of upper bounds on the latest write to a page. A previously copied range of up to eight console pages can reuse its data if every page is known clean and its bucket is older than or equal to the copy. A table collision, unknown range or concurrent journal change can send the caller back to the ordered journal. The patch retains the original write tracking, uploads, graphics settings and output resolution. Eleven release checks passed, including a deliberate bucket collision, a write to only the second page and an active journal writer. [Implementation](short-cover.patch) · [Tests](tests.json)

| Native Series X 4K, B35 to A-102 | Indexed control | Short-range check |
| --- | ---: | ---: |
| Frames / elapsed seconds | 476 / 32.737 | 788 / 71.566 |
| Native FPS | 14.54 | 11.01 |
| Lowest rolling five seconds | 11.6 FPS | 0.0 FPS |
| P95 frame interval | 106.63 ms | 101.72 ms |
| Median command preparation | 65.95 ms | 68.40 ms |
| Median buffer refresh within preparation | 19.15 ms | 20.45 ms |
| Median draws per frame | 3,894 | 4,492.5 |

The renderer reported 196,352 clean checks handled by the new path between two counter samples enclosing 670 native presents, approximately 293 per frame. Each worker publishes completed groups of 256. The camera moved during both walks. Lucia and the officer reached the STOP sign together in each. [Counter timeline](short-cover-counter.csv) · [Reference photographs](reference-landmarks.jpg) · [Candidate photographs](candidate-landmarks.jpg)

There was a 6.542 s pause between presents in the candidate. One update overlapping that pause moved 1 MiB of a roughly 4 MiB range and reported 4.785 s inside the transfer stage. There were other gaps of 3.500 s and 2.756 s. The 95th percentile excludes these rare events. This trial did not justify switching the player. [Pause details](candidate-stalls.json) · [Five-second windows](frame-pacing.json) · [All phases](comparison.json)

Windows also reported time active on this process's 3D engine. Across 16 complete counter intervals in the control, this was approximately 52.90 ms per native present (465 presents in 32.023 s). It was 53.64 ms in the candidate (762 presents in 70.035 s). The code uses just that one engine and counts presents inside the same time intervals. This is aggregate engine activity at the observed clocks and workload. It overlaps CPU time, includes the renderer's compute work on that engine, and does not identify the time of an individual GPU pass. [Interval data](graphics-time.csv) · [Calculation](graphics_time.py)
