# Stable renderer control: startup memory

A control run used the earlier stable renderer, its existing shader cache, the same native 3840 × 2160 graphics profile, two requested pipeline compilation workers, an 8 GiB working-set ceiling and the same test driver. The watchdog requested shutdown when available system RAM fell under 6 GiB; its observed request was at 5.64 GiB. The game did not reach a verified corridor view, so this is not a corridor FPS or visual-quality result.

The stable renderer also showed increasing private process memory on the loading screen before shutdown. Thus the growth is not unique to the newer preload-fix binary under this test configuration. This comparison does not isolate a cause: the driver, worker count, cache contents, and current system state may influence the result. Virtual-region data contains no addresses or memory contents. The system recovered free RAM after the process stopped.
