# The up-front refresh accounts for most refresh time on the B35 escort

The indexed control and a candidate that skips redundant CPU enumeration of 64 KiB pieces both reached the STOP sign at A-102 on the RTX 3090. The candidate took 37.114 s for 491 native presents. The control took 32.737 s for 476. Both used Series X settings, 3840 × 2160 output, frame generation disabled, and the 8 GiB resident ceiling.

| B35 to A-102 | Indexed control | Sorted piece enumeration |
| --- | ---: | ---: |
| Native FPS | 14.54 | 13.23 |
| Lowest aligned five-second interval | 12.6 FPS | 10.2 FPS |
| Lowest sliding five seconds | 11.6 FPS | 10.0 FPS |
| P95 frame interval | 106.63 ms | 115.58 ms |
| Median draws | 3,894 | 3,941 |
| Median submission | 65.95 ms | 69.05 ms |
| Common draw-band weighted mean frame interval | 64.26 ms | 71.35 ms |
| FPS to the first side view of the STOP sign | 14.10 | 12.88 |

Within the candidate's 18.75 ms median for buffer refresh, 16.85 ms went to the up-front stage that schedules both textures and buffers. Subsequent parallel batch work took 1.235 ms and serial work took 0.196 ms. For GPU copy preparation, gathering dirty intervals took 0.565 ms, snapshotting them took 3.035 ms, recording the upload and rehash list took 2.900 ms, and constructing and recording the compare plan took 1.353 ms. These are independently sampled medians. The candidate left the renderer queue empty while preparing work for a median of 18.05 ms per frame. [Native phase samples](rehash-upload-refresh.csv) · [Copy preparation](rehash-upload-prelude.csv) · [GPU and submission measurements](comparison.json)

Sorted dirty ranges allowed a binary search past writes contained in a piece. The separate upload ranges, GPU programs and hash outputs were preserved. All eleven release tests passed, including differential comparisons with the prior enumeration for dense, sparse, overlapping, unaligned and clipped fixtures. The new traversal did not deliver a gameplay speedup in this pair. [Patch](sorted-rehash.patch) · [Test output and executable hash](tests.json)

The initial driver failed to read a briefly locked state file for this candidate. Data collection and input were attached to the same process at the account-selection screen, before entering the prison. The additional menu wait and the camera movement during the walks differ between runs. The candidate had no pipelines still compiling in its seven corridor samples, while the control had 15 to 29. The window crops show the fence and hair at slightly different exposures. The two views document the available detail but cannot establish identical pixels in motion. [Cell crops](cell-window-comparison.jpg) · [Control route](reference-landmarks.jpg) · [Candidate route](candidate-landmarks.jpg) · [Five-second windows](frame-pacing.json)
