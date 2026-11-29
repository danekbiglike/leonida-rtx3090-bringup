# Sparse page-write tracking in the B35 escort

The RTX 3090 produced 13.10 FPS with a sparse index of written pages and 13.82 FPS with the reference renderer. This run gave no performance reason to change the regular player.

| Native 3840 × 2160, B35 to the STOP sign at A-102 | Reference | Sparse page index |
| --- | ---: | ---: |
| Frames / elapsed seconds | 456 / 32.994 | 484 / 36.955 |
| Lowest complete five seconds | 10.2 FPS | 9.8 FPS |
| 95th-percentile frame interval | 114.45 ms | 115.43 ms |
| Median command submission | 67.2 ms | 69.3 ms |
| Processing command lists | 31.5 ms | 29.3 ms |
| Refresh within command lists | 19.7 ms | 18.5 ms |
| Waiting for earlier GPU submissions in the submission breakdown | 2.2 ms | 7.8 ms |
| Median draws per frame | 3,801.5 | 4,683 |
| Mean frame time in common draw-count bands | 69.78 ms | 70.42 ms |

The new index keeps 512 page stamps per allocated chunk and a summary per 64 pages. The ordered-journal differential test and nine other release tests passed, including hardware readback of depth and dynamic constants. Both players retained the same graphics settings and an 8 GiB working-set limit. The observed minimum free physical memory on the candidate walk was 6.02 GiB. Processing lists got a little shorter. Camera and GPU load differed, and a longer wait for earlier submissions coincided with the change.

The paired photographs include the window before the escort and the STOP sign at its end. To check the effect of time spent turning beside the office, the same frames were also rescored to the earlier view beside the bars. The reference ran at 14.13 FPS, the page-index candidate at 13.04 FPS, and the earlier direct-read experiment at 15.41 FPS. The first-gate images show these landmarks.
