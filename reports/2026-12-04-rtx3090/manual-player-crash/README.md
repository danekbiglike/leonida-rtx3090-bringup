# Stable player without automatic memory stop

A native Series X 3840 × 2160 player launch used the stable renderer and its existing shader cache. The test-specific automatic memory stop and the process private-memory and working-set limits were disabled. The game exited with 0xc0000005, an unhandled null write in the title image at offset 0x23cf683, after approximately 6 minutes 43 seconds; no test stop was recorded. The same offset occurred in earlier runs, including runs with more available RAM, so this report does not establish a single cause.

Before the exception, free physical memory reached approximately 2.18 GiB, and the renderer logged refresh/copy operations lasting tens of seconds, including one around 44.9 seconds. Peak process private commitment was approximately 24.00 GiB. The stall and memory pressure preceded the crash, but the available evidence does not prove which triggered the null write. The system recovered free RAM after exit.

The session did not include a verified corridor benchmark and cannot establish corridor FPS or visual quality. The attached counters omit local paths and game data.
