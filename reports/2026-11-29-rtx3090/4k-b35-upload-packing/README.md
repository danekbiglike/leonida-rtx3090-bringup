# Single-pass upload packing on the B35 to A-102 escort

On its second launch the experimental renderer reached the STOP sign at A-102. The RTX 3090 presented 575 native frames in 42.421 seconds (13.55 FPS). The indexed reference presented 476 in 32.737 seconds (14.54 FPS). Both used the Series X 3840 × 2160 profile, an 8 GiB resident ceiling and no frame generation. The first launch of this candidate [stalled in the cell](../4k-b35-upload-transfer-stalls).

| Metric | Indexed reference | Packed upload |
| --- | ---: | ---: |
| Lowest aligned five seconds | 12.6 FPS | 9.4 FPS |
| Lowest sliding five seconds | 11.6 FPS | 9.2 FPS |
| P95 present interval | 106.63 ms | 116.74 ms |
| Median submission | 65.95 ms | 64.90 ms |
| Median draws | 3,894 | 3,551 |
| Mean present interval weighted to common draw-count bands | 65.50 ms | 71.55 ms |
| Median upload snapshot | 2.845 ms | 2.820 ms |
| Average FPS to the first side view of the STOP sign | 14.10 | 13.27 |

The candidate measured 0.104 ms per frame for packing layout, 0.006 ms for memory acquisition, 0.253 ms for scattered writes and move setup, and 2.499 ms for ordinary buffer copies. These are medians from 41 one-second reports. The small layout cost limits what this optimization can recover. The candidate still spent a median of 9.1 ms in total GPU copy preparation, which includes generating GPU commands and other work outside the snapshot. The cell-window views have different camera positions and lighting, and both show the fence through the window. [Packing counters](upload-upload-phases.csv) · [Native frames](candidate-frames.csv) · [Route landmarks](candidate-landmarks.jpg) · [Window crops](cell-window-comparison.jpg) · [Patch](upload-packing.patch)

In a separate hardware fixture, the reference compare shader and a variant with the final 63 hash steps unrolled ran in reference–variant–variant–reference order on the physical adapter. For 400 dispatches of 64 pieces the stock measurements were 4.16 and 4.17 ms; the variant took 4.17 and 4.14 ms. The one-piece and 500-piece cases also overlapped between runs. The gameplay measurements above use the stock shader. [Per-run hardware times](hash-fold.csv)
