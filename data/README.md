# Data and replay scope

The publisher offers the original measurements and annotations under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) to the extent that the publisher holds rights. Attribute the paper and version and indicate changes. Third-party files remain subject to their original terms. The archive distributes derived statistics and short model responses. It excludes OS binaries, model weights and the underlying EMBER2024 archives.

The installed-file measurements in measure.json contain format, rank, process and wall time in nanoseconds, peak working set in bytes and the reference decision with its typed observations. Indexing starts at zero within format. Original binary files, paths and private machine manifests stay local. The [sampling script](../scripts/sample.py) requires previous exclusion manifests. Independent installations produce different samples.

The historical confusion matrices in metadata.json come from the [pinned reference experiment](https://github.com/nullviper1/binary-signal-triage/blob/99d00d7d3242db101c1a45d69f8b289fa93069a0/scripts/metadata.py). To refit, obtain the ELF_test.zip and Win64_test.zip feature archives under the terms of the [EMBER2024 release](https://huggingface.co/datasets/joyce8/EMBER2024/tree/3d23efef7c0f0b702c5024400cfff4c3744a3832). Set OPENBLAS_NUM_THREADS to 1, then run `python scripts/metadata.py ARCHIVE_DIRECTORY OUTPUT.json` from that engine checkout with its dependencies. The script checks both archive hashes before fitting. The paper replay works directly from the aggregate counts and independently recomputes error rates.

Each model JSONL record uses a format/rank/view/condition key. It preserves reply, strict category, literal marker match, wall nanoseconds and prompt and completion token counts. The final row of each batch carries aggregate CPU seconds, elapsed nanoseconds and peak working set bytes. The typed request is shared across conditions. A missing or duplicate key invalidates a run.

## Fresh model run

Use an empty Windows working directory outside the checkout. Copy measure.json into that directory. Download the four model filenames pinned in [inference.py](../scripts/inference.py) from their original model repositories.

- [SmolLM2 360M](https://huggingface.co/HuggingFaceTB/SmolLM2-360M-Instruct-GGUF/tree/593b5a2e04c8f3e4ee880263f93e0bd2901ad47f)
- [SmolLM2 1.7B](https://huggingface.co/HuggingFaceTB/SmolLM2-1.7B-Instruct-GGUF/tree/2d4a76a30b4af41ecd395c35725ac11688d4cfe4)
- [Qwen2.5 0.5B](https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct-GGUF/tree/9217f5db79a29953eb74d5343926648285ec7e67)
- [Qwen2.5 1.5B](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF/tree/91cad51170dc346986eccefdc2dd33a9da36ead9)

Use the [llama.cpp b13581 release](https://github.com/ggml-org/llama.cpp/releases/tag/b13581) and the Windows x64 Vulkan zip digest recorded in the model plan. Place the extracted executable and libraries in the working directory's cpu subdirectory, omitting ggml-vulkan.dll as documented in the execution notes. Install psutil 7.2.2 for instrumentation. From this study's root run `python scripts/run_models.py WORKING_DIRECTORY`. The runner checks weights and uses loopback port 18731. It resumes existing unique trial keys. Use a new directory for an independent run. Fresh times and generated responses can vary. Model weights and runtime binaries retain their upstream terms and are excluded from the release.
