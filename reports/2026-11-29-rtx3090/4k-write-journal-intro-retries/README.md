# Testing write-journal queries before the B35 escort

This native 4K RTX 3090 candidate exited during the introduction on two attempts. Neither reached the prison-window marker, so neither has a B35 to A-102 FPS result. The second renderer stopped presenting frames and was closed after its unhandled exception was confirmed.

The patch ports [ghptc's texture query from VIctory-NVIDIA #2795](https://github.com/trustno1-coder/VIctory-NVIDIA/pull/2795) to the indexed renderer. It reads whether any page has changed without building a list. Two additional changes walk sorted buffer-page records in order and check for the first changed page in a pending GPU range. Twelve release tests passed, including native D3D12 copy, lighting and write-tracking checks. [Patch](journal-projections.patch) and [tests](tests.json).

| Intro attempt | First | Second |
| --- | ---: | ---: |
| Long mapped transfer | 49.040 s | 74.102 s |
| Bytes transferred | 488,560 | 196,608 |
| Complete CPU sample coverage within transfer | 48.683 s | 73.351 s |
| CPU time reported for transferring worker during coverage | 0 s | 0 s |
| Minimum available physical memory | 4.545 GiB | 4.895 GiB |
| Minimum system commit headroom | 21.112 GiB | 21.220 GiB |

Most sampled thread states in the first transfer and all 97 in the second showed an executive wait. Both runs recorded an access violation. Other renderer variants have also exited in the intro. These observations leave the cause of the failure and the wait unresolved. The regular launcher retains its verified renderer. [First attempt](first-exit.json), [second attempt](second-exit.json), [first worker](first-workers.json) and [second worker](second-workers.json).
