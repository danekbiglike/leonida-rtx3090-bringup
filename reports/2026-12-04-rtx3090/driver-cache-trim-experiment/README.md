# Driver shader-cache working-set experiment

Adapted [MiniVI PR #306](https://github.com/Androtim/MiniVI/pull/306), GPL-3.0, to the indexed Series X renderer: while pipeline library calls are quiet, a low-priority worker scans for mapped GPU driver shader-cache files and uses `VirtualUnlock` in bounded chunks. Pipeline activity re-arms trimming and aborts a scan in progress. This experiment also includes the separately documented [upload size candidate](../upload-sizing-crash-repeat). Five driver-cache selection, slicing, control and quiet-period tests passed. Release renderer SHA-256: `1cef19886dc8c462fafc58dd76aed694ca012bab30d3c2f499d3cecc06047eac`.

An unattended native 4K run opened the initial screen without the external memory stop. During that screen, an external mapped-file query found zero matching driver-cache mappings; a later load could differ. No prison corridor, FPS comparison, image-quality comparison, reduction in resident memory, or crash fix is established. The game was still open at the time of this observation. Unit tests alone do not prove safety of changing a live driver's mapped-file working set.

Patch contains source only; no title assets or user paths.
