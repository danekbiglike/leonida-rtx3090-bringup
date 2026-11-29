# Windows CPU and paging counters during B35 buffer-refresh spikes

Two walks on the same 4K RTX 3090 executable averaged 12.18 and 16.79 native FPS. Of the 33 fully bounded preparation intervals in the slower walk, five spent more than 35 ms per reported frame refreshing buffers. We aligned those intervals with Windows thread CPU and process page fault counters. The average time that the submitting thread actually ran fell when the refresh phase took longer in wall time. [Earlier comparison, binary hash and landmarks](../4k-b35-same-binary-phase-difference).

| Average over complete native reporting intervals | Slower walk, refresh above 35 ms | Remaining slower intervals | Faster walk, all intervals |
| --- | ---: | ---: | ---: |
| Number of intervals | 5 | 28 | 28 |
| CPU time on submitting thread, logical processors | 0.367 | 0.556 | 0.627 |
| Threads named D3D Background Thread, logical processors | 1.068 | 0.707 | 0.000 |
| All measured process threads, logical processors | 8.340 | 8.882 | 8.397 |
| Process hard page faults per second | 24.95 | 8.64 | 8.78 |

The five slow intervals averaged 88.94 ms refreshing buffers, against 19.00 ms for the other 28. The 121.0 ms refresh report near the start of the slow walk overlapped two logical processors of D3D background activity, 0.26 logical processors of submitter execution, and only 0.6 process hard page faults per second. The 144.2 ms report overlapped 1.05, 0.23 and 14.5 respectively. Some other slow intervals had many more hard faults. Disk-backed page faults are insufficient as a single explanation across the five. Windows does not record which call in the submission thread overlapped a fault in this dataset. Background activity can coincide with other work during the same scene.

Only intervals with both native reporting boundaries inside the photographed walk were included. Windows samples were apportioned by their fractional wall-clock overlap, assuming a constant rate inside each OS sample. This gives approximate co-occurrence at roughly one-second resolution. The named threads cover just the subset Windows identified by that prefix. CPU time describes execution, so a low fraction is compatible with waits as well as competition for scheduling. [Means, medians and counts](aligned-host.json), [slower walk](slower-intervals.csv), [faster walk](faster-intervals.csv) and [analysis](align_refresh_host.py).
