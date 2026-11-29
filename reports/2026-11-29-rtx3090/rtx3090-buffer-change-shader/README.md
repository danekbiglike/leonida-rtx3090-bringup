# RTX 3090 GPU timings for the 64 KiB change-detection shader

Two changes to the final serial reduction produced the same 128-bit hashes and change flags as the renderer's original loop. Neither improved GPU time consistently on an RTX 3090. Across two independent runs the median paired time ratio ranged from 0.9911 to 1.0022 for variants that unrolled all 63 iterations or loaded four shared values at a time in original order.

Each sample measures 64 D3D12 dispatches per phase with GPU timestamps. The phases build hashes, compare them, and compare and update them. The fixture checks readback bytes against the baseline and checks dirty/clean flags for alternating modified and unmodified pieces. It tests 1, 4 and 16 pieces per dispatch, and offsets of 0 and 4096 bytes. The two runs cover 432 scored samples with rotated variant order and separate warmup. These measurements describe shader execution in this fixture. They do not estimate corridor FPS.

To reproduce on Windows with the D3D12 SDK and MSVC, run the following in the report folder. The input is the renderer source containing `CARD_COMPARE`. The tested host.rs SHA-256 is `49a920305383cc00a918b8ba1a4bef23d1c513ae4eda69cc24e7ad22f2446b7e`. The build script selects the local VS 18 Build Tools installation. Adjust its vcvars64 path for a different installation.

```cmd
python make_shaders.py path\to\crates\victory-gpu\src\host.rs .
build.cmd
card_kernel.exe . > run-a.csv
card_kernel.exe . > run-b.csv
python compare_samples.py results.json run-a.csv run-b.csv
```

[GPU sample A](run-a.csv), [GPU sample B](run-b.csv), [paired results](results.json) and [compiled shader hashes](dxbc.json).
