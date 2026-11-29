# Skipping the pending-write lock on read-only buffer copies

The native 4K walk from B35 to the STOP sign at A-102 averaged 11.73 FPS on the experimental renderer. The reference averaged 13.82 FPS. The candidate rendered 423 frames over 36.055 seconds, averaged 8.6 FPS in its lowest complete five seconds, and had a 133.77 ms 95th-percentile frame interval. The earlier cutoff beside the bars gave 11.17 FPS versus 14.13 FPS on the reference.

The change bypasses the pending-write mutex until a host copy receives its first GPU write declaration. Each declared copy retains the original overlap and retirement checks. Ten tests passed, including actual GPU readback, the first-write transition and concurrent landing of title and GPU bytes. The fixed 8 GiB launcher was used; measured resident memory peaked at 8.00 GiB and free system memory stayed at or above 5.31 GiB on the walk.

Median submission was 77.55 ms versus 67.2 ms for the reference. Refresh inside list preparation was 20.2 versus 19.7 ms. The experiment had more draws per frame (median 4,891 versus 3,801.5). Within common draw-count bands its mean frame time was 76.41 versus 70.08 ms. A single pair cannot isolate the mutex cost from other changes in workload. This result leaves the regular launcher on its previous version.
