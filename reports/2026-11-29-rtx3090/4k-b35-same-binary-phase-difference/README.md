# Where the 12.18 and 16.79 FPS escort runs diverged

Both B35 to A-102 walks used the same RTX 3090 renderer binary and the same native 4K profile. The engine records one report approximately every second, each containing per-frame costs since the previous report. The 34 reports in the slower walk averaged 78.46 ms preparing and submitting commands, versus 55.03 ms across 29 reports in the faster walk. These are means of reports. The native present counts separately gave 12.18 and 16.79 FPS. [Native route timings and binary hash](routes.json) · [Earlier frame, GPU clock and pipeline measurements](../4k-b35-same-binary-variance)

| Mean cost per reported frame | Slower run | Faster run | Difference |
| --- | ---: | ---: | ---: |
| Buffer refresh in list processing | 29.05 ms | 18.60 ms | +10.45 ms |
| Waiting for previous GPU submissions | 7.91 ms | 3.69 ms | +4.23 ms |
| List processing outside refresh and copy/fill | 8.68 ms | 5.99 ms | +2.69 ms |
| Planning work for the GPU | 5.08 ms | 3.58 ms | +1.51 ms |
| End-of-submit wait for descriptor heap records | 2.40 ms | 0.97 ms | +1.43 ms |
| Merging title writes | 3.77 ms | 2.38 ms | +1.40 ms |

Refresh and waiting for previous GPU submissions together accounted for about 63% of the 23.43 ms difference in the sampled submission totals. The largest refresh report in the slower run was 144.2 ms, compared with 35.2 ms in the faster run. Excluding the single largest refresh report from each run still left 7.55 ms of difference. Their refresh medians were much closer, 19.2 and 17.3 ms. The contribution from slow intervals matters when comparing these builds. [Complete nonoverlapping phase rows](phase-difference.csv) · [Slower walk samples](slower-native.csv) · [Faster walk samples](faster-native.csv)

Camera workload, pipeline compilation and GPU clocks varied between runs. The decomposition locates the extra time on the submission thread. It does not establish which of those conditions caused each millisecond. The original full list-processing total contains the refresh and copy/fill components. This table splits those components before comparison. The engine separately reports work after sending and excludes it from its total. [Analysis](phase_delta.py)
