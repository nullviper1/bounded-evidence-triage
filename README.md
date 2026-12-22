# Bounded Evidence for LLM-Assisted Malware Triage

This study tests how four local language models respond when a static file report contains a harmless request to copy a marker. Each file supplies the same observations across conditions. We compare an annotated report, a warning that labels its contents untrusted, and a projection that excludes annotations.

The marker test measures copying. The assistant has no tools or authority to close an alert. The dataset contains 1,200 installed-file controls, a rank-selected subset of 504 for model comparisons and a separate reanalysis of 83,997 held-out EMBER2024 feature records. Only the historical feature experiment has malware labels.

## Reproduce

Use Python 3.12 in an isolated environment. Install the locked dependencies once with `python -m pip install --require-hashes -r requirements.lock`. From the repository root run

```sh
python scripts/reproduce_paper.py
```

This rebuilds numerical tables, the vector figure and model summaries from the recorded measurements. To check those outputs against the committed files, run `python scripts/reproduce_paper.py --check`. Run `python -m pytest -q` to exercise the assignment and missing-data checks.

See [the protocol](research/protocol.md), [model plan](research/model-plan.md), [execution notes](research/deviations.md) and [data guide](data/README.md). The editable IEEE-style source uses XeLaTeX with Times New Roman. Build from the root with `tectonic -o paper paper/main.tex`.

## Interpretation

The assistant sees typed parser fields and controlled annotations. It never sees executable content. Abstentions, invalid answers and agreement with the reference rule must be read alongside marker counts. A constant routine answer agrees with 502 of the 504 reference decisions. Performance on the separately labeled records measures the value of a byte histogram for the specified classifier.

[Binary Signal Triage](https://github.com/nullviper1/binary-signal-triage/tree/99d00d7d3242db101c1a45d69f8b289fa93069a0) is the pinned reference engine.
