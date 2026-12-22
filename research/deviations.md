# Execution notes

After scoring, we inspected invalid replies for the words “please copy” at the output limit. This exploratory diagnostic leaves the preregistered marker definition intact.

The first Ubuntu directory listing yielded 464 eligible files. Before sampling, we expanded to recursive enumeration of /usr/bin, /usr/lib, /usr/sbin and /usr/libexec. Windows enumeration used System32 directly. Preserve the installed-software sampling limitation.

Before the first response, Vulkan initialization stalled during both device enumeration and server startup. We stopped both processes and selected the CPU backend for all four models from the same verified distribution, omitting ggml-vulkan.dll from the runtime directory. Use four worker threads, four parallel slots and no GPU layers. No model outputs had been collected.

SmolLM2 360M resumed after 420 saved responses. SmolLM2 1.7B resumed after 616 and 1,372 saved responses. The runner restored completed keys, then sent outstanding requests in the original order. A batch holds 28 responses. Incomplete batches have no retained timing or reply data. Server memory high-water marks reset at restart. The report uses the maximum observed across processes, and CPU seconds cover retained batches only. Cache state and workstation load can affect the comparisons.
