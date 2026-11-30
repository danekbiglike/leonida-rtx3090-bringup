# Testing VIctory-Neo and VIctory-RDNA on a 32 GiB RTX 3090 PC

We built VIctory-Neo `6eaa2f30a7e8da1d68d0c48615abf2d238268b47` and VIctory-RDNA `d5662ea3fe09721bbc658be0ddd21486a2306964` for a native 4K Series X comparison on a Ryzen 7 3700X and RTX 3090. Both opened the game, but neither completed the B35 to A-102 route under the test's memory safety limit. No corridor FPS or visual-quality ranking is established.

For the final tests we adapted each build to use the game content root, record accepted presents, and provide test input. We also applied the previously published optional SSD-backed physical-page pool. Neo used additional early shader-cache cleanup settings. Both file-pool implementations passed `file_pool_aliases_windows_and_releases_its_file`. The tests used separate caches and a cloned profile. A system watchdog requested shutdown when available physical memory fell below 5 GiB. Working sets were limited to 6 GiB; these settings can affect performance.

| Final test | File pool in game log | Time in memory log | Stop request | Renderer SHA-256 |
| --- | ---: | ---: | ---: | --- |
| Neo | 6,538,919,936 bytes | 123 seconds | 5,303,676,928 bytes free | `13bd509b684ae8a40320ea14bf45956d59485c6b7a1acd9b3435a3826489373e` |
| RDNA | 6,538,919,936 bytes | 204 seconds | 5,357,387,776 bytes free | `0bbfa5e63f34005d3046f79afd100cfc2945f77e2c527dbf3d28c92ec10295df` |

Both stop requests were acknowledged as `requested test stop`. The time column is the last one-second memory sample, not the length of a gameplay segment. In earlier tests without the SSD-backed pool, the same safety guard stopped Neo and RDNA during loading. An initial Neo attempt also recorded an access violation around a manual stop request; the cause is unconfirmed. The desktop recovered free memory after the tests.

The saved memory samples include private bytes, working set, system commit and available physical memory. The adapter patches apply to the pinned source commits and require `frame_log.rs` under `crates/victory-gpu/src/host/` and `ssd_pool.rs` under `crates/victory-hle/src/modules/xmem/`. They are experimental test adaptations, and no game files are included. [Neo memory samples](neo-memory.csv) · [RDNA memory samples](rdna-memory.csv) · [Neo patch](neo-adapter.patch) · [RDNA patch](rdna-adapter.patch) · [Original SSD-pool explanation](../../2026-11-27-rtx3090/ssd-physical-pool-patch/)
