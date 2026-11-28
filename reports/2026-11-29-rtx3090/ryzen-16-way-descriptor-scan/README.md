# Filtering the 16-way descriptor refresh on a Ryzen 7 3700X

The renderer scans a bitmap of buffer views and refreshes one of sixteen partitions in each pass. This experiment filters each 64-bit word to the four positions belonging to that partition before enumerating the set bits. The fixed mask follows the 16-way rotation in this renderer. Other partition sizes retain the existing scan. [Implementation and checks](slotmask.patch) · [Original Ryzen proposal by biega-dev](https://github.com/trustno1-coder/VIctory-NVIDIA/pull/1560)

| Occupancy in 72,023 slots | Full scan, µs | Masked scan, µs | Time saved per scan, µs |
| --- | ---: | ---: | ---: |
| Every slot | 53.36 | 6.73 | 46.63 |
| Every third slot | 17.50 | 2.75 | 14.75 |
| Every thirteenth slot | 4.22 | 1.24 | 2.98 |

The release test alternated the order of both implementations, rotated over all 16 partitions, discarded a warm-up round and reported the median of 11 rounds of 128 lookups. Returned slot indices and order matched the existing full scan after insertion and removal, including partially filled bitmap words. D3D12 checks on the RTX 3090 passed for descriptor values across two heaps, lighting depth values, and copies into staging memory. A rendered frame includes other work besides this scan. [Timing data in nanoseconds](descriptor-measurements.csv)
