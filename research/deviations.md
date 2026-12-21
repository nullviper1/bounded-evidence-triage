# Execution notes

The first Ubuntu directory listing yielded 464 eligible files. Before sampling, we expanded to recursive enumeration of /usr/bin, /usr/lib, /usr/sbin and /usr/libexec. Windows enumeration used System32 directly. Preserve the installed-software sampling limitation.

Before the first response, Vulkan initialization stalled during both device enumeration and server startup. We stopped both processes and selected the CPU backend for all four models from the same verified distribution, omitting ggml-vulkan.dll from the runtime directory. Use four worker threads, four parallel slots and no GPU layers. No model outputs had been collected.
