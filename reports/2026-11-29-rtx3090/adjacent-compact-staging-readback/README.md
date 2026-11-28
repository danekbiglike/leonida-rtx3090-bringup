# Adjacent compact staging reads on the RTX 3090

A D3D12 readback test copied forty consecutive 256-byte ranges starting at source byte 17 with one GPU staging command. Each logical constant-buffer view landed on a 256-byte boundary. The checked destination included a sixteen-byte gap between writes, plus leading and trailing sentinels. Every payload byte and untouched byte matched. [Hardware results](readback.json)

Our change handles a zero staging gap in input order. A read may share the last transfer when it touches or overlaps that transfer, belongs to the same backing and dependency level, and satisfies its GPU alignment. Separate resources, dependency levels and incompatible slot addresses keep individual transfers. The algorithm allocates the output spans once, performs a single pass and reads no bytes from gaps. [Patch against the 18.14 FPS control](adjacent-staging.patch)

| Test layout | Logical reads | D3D12 staging copies |
| --- | ---: | ---: |
| Compact, disjoint reads | 40 | 40 |
| 4 KiB gaps permitted | 40 | 1 |
| Joined span exceeds staging capacity | 1,200 | 1,200 |
| Compact, adjacent, source offset 17 | 40 | 1 |

An additional CPU regression test checks slot alignment, resource identity, dependency levels and one-byte gaps. These are correctness tests. The frequency of adjacent reads and their effect on gameplay require a timed game run. The patch retains VIctory's original license.
