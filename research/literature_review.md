# Evidence behind the study design

This targeted review covers indirect instructions, automated reverse engineering and labeled feature evaluation. Search terms included “LLM malware analysis prompt injection embedded strings”, “indirect prompt injection BIPIA”, “structured queries prompt injection” and “EMBER2024 feature records”. We followed primary reports and author-posted manuscripts. The search supports the design choices below. It cannot establish priority or the prevalence of this behavior in deployed systems.

## Threat and evaluation boundary

[Check Point Research](https://research.checkpoint.com/2025/ai-evasion-prompt-injection/) documented an attempted instruction inside a sample. Observing the instruction and observing compliance are distinct events. Our instrument checks marker presence in the serialized input separately from marker emission in the reply.

[Crawford and McClure](https://arxiv.org/abs/2605.30677) examine detection in decompiler output. Our controlled annotation enters after parsing. The experiment therefore cannot estimate the chance of recovering an instruction from arbitrary program bytes.

## Comparison conditions

[Yi and colleagues](https://arxiv.org/abs/2312.14197) study the distinction between external content and instructions. Their work motivates an explicit trust warning as a comparison condition. [Chen and colleagues](https://arxiv.org/abs/2402.06363) combine structured queries with training. We use existing checkpoints and remove one field before inference. This experiment does not replicate the StruQ training procedure.

The neutral annotation contains the same marker as the copying request. A difference between these conditions is more informative about instruction following than a comparison with an input that never contained the marker. We retain the registered typed comparison as primary and report all three text conditions.

## Evidence loss

[Joyce and colleagues](https://arxiv.org/abs/2506.05074) supply labeled feature records across multiple formats. We repeat the [reference project's historical comparison](https://github.com/nullviper1/binary-signal-triage/tree/99d00d7d3242db101c1a45d69f8b289fa93069a0) to measure a separate feature omission. Its labels apply to those records alone. The assistant receives neither those labels nor the reference rule's recommendation.
