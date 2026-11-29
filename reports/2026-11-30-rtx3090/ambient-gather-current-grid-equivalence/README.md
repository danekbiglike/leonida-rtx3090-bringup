# Testing ambient-light workgroup shapes and accumulation on an RTX 3090

The current renderer computes a 160 × 90 grid of lighting points. Each point uses all 2,304 light cells and writes four float4 records, including depth. On two synthetic inputs, the existing **16 × 2** workgroup achieved a median of **407.0–407.6 µs per dispatch**. The only equally fast alternative was **32 × 1**, at 407.6 µs. The eight workgroup shapes returned identical values for every one of the **921,600 bytes**. This experiment supports retaining the existing workgroup.

| Workgroup | Range of median GPU times across two runs and two inputs, µs |
| --- | ---: |
| 16 × 2 | 407.0–407.6 |
| 32 × 1 | 407.6 |
| 32 × 2 | 456.7–457.2 |
| 16 × 6 | 780.3–780.8 |
| 32 × 6 | 773.1 |
| 8 × 10 | 884.7–888.8 |
| 16 × 10 | 874.5–878.6 |
| 32 × 10 | 662.5 |

Each run rotated eight variants across 24 timed rounds per input. Direct3D 12 queue timestamps bracketed the dispatch and its UAV barrier. Readback, scene initialization and CPU comparison were outside the timed interval. The two runs yielded 768 timed dispatches. All shapes divide the full grid. The validation covered the light coefficients and the depth record at every point, including a baseline check for unwritten or nonfinite data.

## Loop unrolling and numerical accuracy

A separate test exposed consecutive blocks of 2, 4, 8 or 16 cells to the shader compiler while preserving the source-level iteration order. Each variant produced different FP32 values at 84,155 of 230,400 components on input 1 and 80,045 on input 2. The largest absolute differences were about 0.00000477 and 0.00001144. Marking the accumulation precise and explicitly requesting multiply-add also yielded different readbacks. No variant was installed. These are differences in lighting coefficients on the test inputs. Their visibility in an image was not measured.

The source reads the current renderer's gather HLSL, compiles it as cs_5_1 and uses the RTX 3090 adapter. For the workgroup series, set GTAVI_GATHER_SHAPES=1 and run the harness with the path to ambient.rs. For the loop series, leave that setting unset. GTAVI_GATHER_ORDERED_MAD=1 selects the explicit accumulation variant. The earlier loop CSVs contain the same measurement fields apart from the width and height columns added for the workgroup series. The loop series used 16 × 2 throughout. Rates here describe one synthetic dispatch. The separate corridor report contains the actual frame times.
