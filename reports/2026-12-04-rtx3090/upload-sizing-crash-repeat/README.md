# Upload allocation size candidate: crash still reproduced

A native Series X 3840 × 2160 player launch tested rounding submission upload allocations above 64 MiB in 32 MiB increments instead of powers of two, following the [upstream report](https://github.com/trustno1-coder/VIctory-NVIDIA/issues/628#issuecomment-7236723786). The isolated renderer was built from the earlier indexed candidate with preload-default fixes; its SHA-256 was `e520d6fd3569e24e23e3ce99a8434e06298720742a694c638ae860d57ef6112f`. The rounding boundary test passed. The player ran without an automatic host-memory stop, as requested.

The candidate reached 3D but exited at the same guest null-write offset `0x23cf683`. The log recorded a buffer transfer taking over 35 seconds near the end. Immediately beforehand the game reported many missing pipelines and sub-3 FPS; minimum sampled free physical memory was below 3 GiB. This run does not show that the upload-size change fixes the stall or improves performance. The route and image quality were not verified and no B35–A-102 FPS can be reported. The measurement is not a controlled comparison of this patch's memory contribution.

The CSV excludes machine-specific paths and game assets.
