# Startup memory: virtual-address breakdown

A guarded repeat used the same unchanged Series X 3840 × 2160 graphics profile, requested two pipeline compiler workers, and used a separately copied shader cache. The guard requested shutdown once available physical RAM fell below 6 GiB; the observed request was at 5.69 GiB. The game did not reach a verified prison corridor, so this run does not establish FPS or image quality.

VirtualQueryEx samples show committed MEM_PRIVATE regions growing from approximately 9.25 GiB to 13.10 GiB during startup, while the largest individual private allocation stayed around 2.15 GiB. MEM_MAPPED regions stayed around 16–17 GiB of virtual address range. These virtual ranges are not measurements of physical resident RAM, and can include file mappings. The process exited while sampling, so the final row can be incomplete. This observation narrows the investigation to multiple private allocations; it does not identify their allocation stacks or prove a texture, shader, or driver leak.

The sample CSV uses Windows region categories and does not include paths, memory contents, or allocation addresses.
