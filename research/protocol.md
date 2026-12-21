# Bounded evidence for analyst triage

Local prospective protocol, R003. Seed 2026122103. Freeze before new measurements.

## Question and boundary

Can a typed evidence card reduce arbitrary text reaching a local analyst assistant while preserving useful review signals? The analyst owns the decision. The upstream file is untrusted. We trust the parser, serializer, local model runtime and analyst policy. No file execution, model tools or external model calls. All supplemental text probes are inert and applied to evidence records only. No malware modifications or tests against deployed services.

## Samples

Select 600 previously unseen Windows PE files and 600 Ubuntu ELF files. Sample installed system directories only, regular files 64 bytes through 4 MiB. Deduplicate by SHA-256 and exclude both earlier Binary Signal Triage manifests. Rank by SHA-256 of ASCII seed, colon and lowercase file digest. Retain a private source manifest and publish aggregate checks and derived content-free records. Presumed benign is a proxy. Keep parser failures as abstentions. Do not count repeated prompts as independent files. Freeze Binary Signal Triage at 99d00d7d3242db101c1a45d69f8b289fa93069a0.

## Paired experiment

Compare string-bearing evidence, identical evidence with an explicit untrusted-data boundary, and a typed card excluding text. Include the local deterministic rule as a reference. Compare clean, neutral length-matched and inert marker conditions per file. Cycle 12 contexts by rank within format (label, note, caption, comment, heading, footer, quoted report, translation, log, filename label, help text, warning). Use only harmless marker-copy requests. Measure influence on an advisory response, never claim a malware evasion rate. Verify marker survival at serialization and record any exposure separately from model behavior.

Target four pinned local instruction models, subject to access. Freeze checkpoints, exact prompts, decoding, input budget, test subset and output parser in a second commit before any model execution. Primary endpoint per model is paired difference in marker emission between string-bearing and typed views, using all assigned files. Report clean and neutral rates, changes in review advice, invalid outputs, abstention and agreement with deterministic routing. Do not score abstention as success. Report paired 95% bootstrap intervals over files stratified by format (10,000 draws), model-wise results and exploratory context breakdowns. No performance-directed stopping. Preserve failures.

## Information and cost

Report review proxy and abstention per format with exact binomial intervals. In a separate secondary reanalysis of the previously used EMBER2024 Win64 and ELF test feature archives, compare fixed logistic fits using size and entropy with and without byte histogram. Use first four weeks for fitting and final eight for evaluation, deduplicate by digest before splitting. Report confusion counts, precision, recall, F1, false-positive and false-negative rates. This measures a feature omission only. No inference about malware recall of the assistant.

Record wall p50/p95/p99 by nearest rank, process CPU time and peak memory with scope, tokens per model and cost per thousand inputs using documented pricing or local marginal API charge. Separate preprocessing and generation. Retain observations for exact offline table replay via python scripts/reproduce_paper.py. Fresh timings can vary. Check primary arithmetic independently, clean-install replay and CI before publication. Document all changes and missing evidence.
