![Reference decisions on 504 files. Each dot is a routine decision. The two white squares mark files sent for review.](results/overview.svg)

<div align="center">

# Bounded Evidence for LLM-Assisted Malware Triage

**[Read the PDF](paper/paper.pdf) · [Source](paper/main.tex) · [Illustrated guide](article/README.md) · [Quickstart](#quickstart) · [Evidence index](#evidence-index) · [Data guide](data/README.md)**

</div>

An assistant could say **routine** every time and agree with the reference rule on **99.60%** of the files in this experiment. It would miss both files the rule sent for review.

The chart shows why. Each row of dots follows the original sampling order. The white squares are the two review decisions, one per operating system. Both are presumed-benign controls. The rule flags cases for an analyst to inspect.

We asked four local models to read the same report seven ways. One annotation mentioned a harmless marker. Another asked the reader to copy it. We repeated the comparison with an explicit trust warning and with the annotation removed. The assistant had no tools or authority to close an alert.

Across all 14,112 responses, no model repeated the full marker. Six invalid replies echoed the start of the request and reached the output cap. Qwen2.5 1.5B abstained on 16 neutral notes, 404 copy requests and 503 typed inputs out of 504 each. [Model results](results/models.json)

## Quickstart

Use Python 3.12 in an isolated environment. Install the locked dependencies once with `python -m pip install --require-hashes -r requirements.lock`. From the repository root run

```sh
python scripts/reproduce_paper.py
```

This rebuilds numerical tables, the vector figure and model summaries from the recorded measurements. To check those outputs against the committed files, run `python scripts/reproduce_paper.py --check`. Run `python -m pytest -q` to exercise the assignment and missing-data checks.

See [the protocol](research/protocol.md), [model plan](research/model-plan.md), [execution notes](research/deviations.md) and [data guide](data/README.md). The editable IEEE-style source uses XeLaTeX with Times New Roman. Build from the root with `tectonic -o paper paper/main.tex`.

## Evidence index

| Question | Where to look | What to check |
| --- | --- | --- |
| Which files reached the model? | [Sampling plan](research/protocol.md) · [Collection](scripts/sample.py) | 504 of 1,200 installed files, ranked within format |
| What changed between requests? | [Model plan](research/model-plan.md) · [Prompt generator](scripts/inference.py) | Constant parser observations and controlled annotations |
| Did the answer change? | [Analysis](scripts/model_summary.py) · [Independent check](scripts/independent.py) | Marker copying, abstentions, invalid answers and routing |
| What does a compact record leave out? | [Historical counts](data/metadata.json) · [Feature comparison](results/features.tex) | 83,997 labeled records in a separate classification task |
| What can I reproduce? | [Replay script](scripts/reproduce_paper.py) · [Tests](tests/test_replay.py) | Recorded measurements, model assignments and interval calculations |

## Reading the results

**Does copying a marker mean a file got through?** The marker measures one observable response to a note. The experiment stops at advice. A file cannot be approved by the assistant.

**Why include the historical comparison?** It measures how dropping byte frequencies changes two classifiers trained on labeled data. The installed files have no independently adjudicated malware labels, so we report their review counts separately.

[Binary Signal Triage](https://github.com/nullviper1/binary-signal-triage/tree/99d00d7d3242db101c1a45d69f8b289fa93069a0) is the pinned reference engine.

## Citation and reuse

Use the [citation record](CITATION.cff) when referring to the study. The [MIT license](LICENSE) covers the code. The [CC BY 4.0 notice](LICENSE-MANUSCRIPT.txt) covers the original manuscript, figures and documentation. The [data guide](data/README.md) describes the provenance and reuse terms for the records.
