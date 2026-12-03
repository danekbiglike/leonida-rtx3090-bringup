# Stable renderer: 6 GiB working-set experiment

Two guarded native Series X 3840 × 2160 startup tests used the stable renderer, two requested pipeline compilation workers, and a 6 GiB maximum working set; the first also imposed an 18 GiB private process commit limit, the second 24 GiB. Neither reached a verified corridor view, so these tests do not establish corridor FPS or visual quality.

With the 18 GiB cap, the process reached the limit (job event PROCESS_MEMORY_LIMIT) and GPU buffer allocations and a command-list close failed with 0x8007000E. The process exited with 0x887A0005. The 18 GiB cap is therefore unsuitable for that startup.

With the 24 GiB cap, private memory rose to 20.21 GiB in the last sampled second while the working set stayed near 6 GiB. The watchdog requested a stop at 5.92 GiB available physical memory; the last sampled value reached 5.28 GiB while shutdown was in progress. This was a requested test stop, not an observed crash. Free physical RAM recovered after exit.

Reducing the resident working set did not prevent rapid system-wide physical memory pressure, and can increase paging. The original user launcher was not changed. The CSV omits local file paths.
