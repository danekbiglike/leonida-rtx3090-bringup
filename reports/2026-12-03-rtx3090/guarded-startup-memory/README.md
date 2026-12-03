# RTX 3090: guarded startup memory investigation

Two repeat attempts used the unchanged Series X 3840 × 2160 graphics profile, the preload-default fix build, two requested pipeline compilation workers and a copied shader cache (5,362 files, 182.74 MiB). Both were stopped before the prison corridor when the physical-memory watchdog crossed 4.5 GiB available. They provide no valid corridor FPS measurement or visual-quality comparison.

The last samples show private process memory rising from 12.65 to 19.33 GiB in about three seconds in run 3; available physical memory fell from 6.13 to 3.22 GiB. Sampling and shutdown are not instantaneous, so the final sample can be below the 4.5 GiB stop threshold. The 8 GiB working-set ceiling did not cap private committed memory. Shortly before shutdown the renderer reported hundreds of pipelines pending and thousands of indexed textures waiting. These are correlations, not a proven allocation source.

A first separate launch failed before rendering with an access violation; its cause has not been established. The input driver did not reach a verified corridor view. Neither the worker limit nor the cache copy is claimed to improve sustained FPS or solve the memory surge. The user-facing stable launcher was not switched.

`memory.csv` contains the time series, with local identifiers and paths removed.
