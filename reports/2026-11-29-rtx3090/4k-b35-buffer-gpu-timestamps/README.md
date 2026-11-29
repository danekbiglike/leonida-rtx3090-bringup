# GPU timestamps for buffer work on the B35 escort

The instrumented indexed renderer reached the A-102 STOP sign with 413 native presents in 29.580 s, or 13.96 FPS. Its slowest sliding five seconds averaged 12.6 FPS and its 95th percentile present interval was 106.61 ms. The RTX 3090 used the native Series X 3840 × 2160 settings, an 8 GiB resident ceiling and no frame generation or DLSS.

| Buffer work timed by the RTX 3090 | Mean GPU ms per present |
| --- | ---: |
| Upload and scatter work through its transition barriers | 2.1372 |
| Rehash the updated pieces | 0.1275 |
| Post-draw comparison, including its opening UAV barrier | 0.5930 |
| Sum | 2.8577 |

The 29 reports contain 28 complete intervals, spanning 28.921 s and 404 of the 413 presents. They collected 4,830 upload lists and 5,437 compare lists, with zero exhausted slots, invalid timestamps or unavailable pools. Query pairs are read when the existing fence permits the plan's command allocator to be reused. The front list resolves its three queries together and the post-draw list resolves its two queries together. The draw work between the lists is outside these three timers. GPU barriers can contribute to the measured interval. Windows independently estimated 56.54 active 3D-engine milliseconds per present across 390 frames in its sampling windows. [D3D12 counters](buffer-gpu.json), [intervals](gputime-buffer-gpu.csv) and [Windows activity](graphics-time.json).

The median submission-thread time on this run was 64.30 ms. CPU preparation and GPU execution can overlap. With the original player the previous photographed reference averaged 14.54 FPS with a 106.63 ms 95th percentile. Camera paths and driver conditions vary between walks. The new readings put the two hash phases together at about 0.72 GPU ms per present in this traversal. [Frame pacing](frame-pacing.json), [comparison](comparison.json) and [start and finish](candidate-landmarks.jpg).

The native D3D12 regression covered slot exhaustion, reuse only after the fence, nondecreasing hardware ticks and exact readback of two 4 KiB copies on the 3090. Ten release checks passed. [Code](buffer-gpu-timestamps.patch), [tests](tests.json) and [analysis](buffer_gpu_times.py).
