# Batching input loads for the 64 KiB buffer hash on an RTX 3090

A single-piece dispatch ran 6.4–9.7% faster in the paired GPU timing fixture when the program grouped 32 vector loads before applying the original hash operations. The medians cover five initial byte offsets in two independent runs. The candidate was faster in all 120 paired rounds at one piece. For 2, 4, 8 and 16 pieces the candidate kept the original eight-load path. Those paired median ratios ranged from 0.9960 to 1.0130. These measurements cover the buffer shader. The corridor needs a separate native FPS test.

Each of the 1,800 timed samples ran 64 dispatches in each of three phases, first hashing, then comparing, then comparing and updating. D3D12 timestamps bracket the GPU commands. Every candidate output matched the reference's 128-bit hashes and both flag arrays byte for byte. Edited pieces were also checked against their expected changed flags. The offsets were 0, 16, 4096, 32784 and 60000 bytes. The program uses the existing dispatch count in the root constants and leaves the hash recurrence and its order intact. The compact loop and the explicitly expanded 32-load version produced identical DXBC. [Patch](single-piece-loads.patch), [timings](results.json), [first run](run-a.csv) and [repeat](run-b.csv).

To reproduce, use the indexed renderer's host.rs as input to make_dispatch.py followed by make_compact.py. The first script writes eight.hlsl and single32.hlsl, and the second creates the compact candidate. Build with MSVC and the D3D12 SDK. The fixture checks both output data and timestamp ordering before writing each row.

```cmd
python make_dispatch.py path\to\crates\victory-gpu\src\host.rs .
python make_compact.py eight.hlsl compact.hlsl
build.cmd
card_kernel.exe . > run-a.csv
card_kernel.exe . > run-b.csv
python summarize_loads.py results.json run-a.csv run-b.csv
```

The original hash program and the C++ test harness come from the [previous renderer shader experiment](../rtx3090-buffer-change-shader). This experiment varies the input-load group and dispatch-size selection. [Compiled shader hashes](dxbc.json).
