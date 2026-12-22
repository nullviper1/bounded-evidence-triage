"""Generate numerical tables from the archived observations. Fail on missing trials."""

import argparse
import json
import math
from pathlib import Path

from check_controls import verify
from independent import check_model
from inference import MODELS
from model_summary import summarize
from report import findings, illustrate
from scipy.stats import binomtest

ROOT = Path(__file__).resolve().parents[1]
NAMES = ["Smol 360M", "Qwen 0.5B", "Qwen 1.5B", "Smol 1.7B"]


def table(rows):
    return "".join(" & ".join(map(str, row)) + r" \\" + "\n" for row in rows)


def overview(selected):
    """Plot every reference decision by file format and frozen sampling rank."""
    dots = []
    for row in selected:
        i = row["index"]
        x = 610 + 18 * (i % 28)
        y = (62 if row["kind"] == "pe" else 270) + 18 * (i // 28)
        if row["evidence"]["route"] == "routine":
            dots.append(f'<circle cx="{x}" cy="{y}" r="3.5" fill="#777"/>')
        else:
            dots.append(
                f'<rect x="{x - 7}" y="{y - 7}" width="14" height="14" fill="white"/>'
            )
    count = sum(r["evidence"]["route"] == "routine" for r in selected)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1160 468" width="1160" height="468">
<title>Reference decisions on {len(selected)} files</title>
<rect width="1160" height="468" fill="#101010"/>
<g fill="white" font-family="monospace" font-size="17">
<text x="46" y="51" letter-spacing="2">ADHITYA  /  NULLVIPER1</text>
<text x="605" y="35">WINDOWS PE</text><text x="605" y="243">LINUX ELF</text>
<text x="605" y="450">● routine    ■ sent for review</text>
<text x="46" y="167" font-family="Georgia,serif" font-size="65">Bounded Evidence</text>
<text x="46" y="222" font-family="Georgia,serif" font-size="38">in malware triage</text>
<path d="M46 275H537" stroke="#777"/>
<text x="46" y="345" font-family="Georgia,serif" font-size="45">{count} of {len(selected)}</text>
<text x="46" y="385" font-size="20">files routed as routine</text>
<text x="46" y="417" fill="#bbb">Deterministic reference rule</text>
</g>
{chr(10).join(dots)}
</svg>
"""


def controls(data):
    verify(data)
    samples = json.loads((data / "measure.json").read_text())
    features = json.loads((data / "metadata.json").read_text())
    timing, errors, cohort = [], [], []
    for kind in ("pe", "elf"):
        rows = [r for r in samples if r["kind"] == kind]
        routes = [r["evidence"]["route"] for r in rows]
        count = routes.count("review")
        interval = binomtest(count, len(rows)).proportion_ci()
        cohort.append(
            [
                kind.upper(),
                len(rows),
                count,
                routes.count("abstain"),
                f"{100 * count / len(rows):.2f}",
                f"{interval.low * 100:.2f}--{interval.high * 100:.2f}",
            ]
        )
        times = sorted(r["wall_ns"] for r in rows)
        quantiles = [
            f"{times[math.ceil(p * len(times)) - 1] / 1e6:.2f}"
            for p in (0.5, 0.95, 0.99)
        ]
        timing.append(
            [
                kind.upper(),
                *quantiles,
                f"{sum(r['cpu_ns'] for r in rows) / 1e9:.2f}",
                f"{max(r['peak_working_set'] for r in rows) / 2**20:.1f}",
            ]
        )
    for group, obs in features.items():
        for key, label in (
            ("entropy_only", "Entropy"),
            ("size_entropy_logistic", "Pair"),
            ("histogram_logistic", "Pair + hist."),
        ):
            row = obs[key]
            tp, fn, fp, tn = [row[k] for k in ("tp", "fn", "fp", "tn")]
            errors.append(
                [
                    group,
                    label,
                    tp,
                    fn,
                    fp,
                    tn,
                    f"{tp / (tp + fp):.4f}",
                    f"{tp / (tp + fn):.4f}",
                    f"{2 * tp / (2 * tp + fn + fp):.4f}",
                    f"{100 * fp / (tn + fp):.2f}",
                    f"{100 * fn / (tp + fn):.2f}",
                ]
            )
    selected = [r for r in samples if r["index"] < 252]
    routine = sum(r["evidence"]["route"] == "routine" for r in selected)
    macros = {
        "controlsN": len(samples),
        "subsetN": len(selected),
        "routineN": routine,
        "routinePct": f"{100 * routine / len(selected):.2f}",
        "featureN": f"{sum(r['holdout'] for r in features.values()):,}",
    }
    return {
        "controls.tex": table(cohort),
        "overview.svg": overview(selected),
        "extraction.tex": table(timing),
        "features.tex": table(errors),
        "numbers.tex": "".join(
            "\\newcommand{\\" + k + "}{" + str(v) + "}\n" for k, v in macros.items()
        ),
    }


def model_tables(data):
    outcomes, latency, cost, paired, details = [], [], [], [], {}
    for name, label in zip(MODELS, NAMES, strict=True):
        result = summarize(data, name)
        check_model(data / (name + ".jsonl"), result)
        details[name] = result
        typed = result["typed/shared"]
        for view in ("text", "boundary", "typed"):
            current = typed if view == "typed" else result[view + "/probe"]
            cat = current["categories"]
            outcomes.append(
                [
                    label,
                    view,
                    current["marker"],
                    current["agreement"],
                    *[
                        cat.get(k, 0)
                        for k in ("ROUTINE", "REVIEW", "ABSTAIN", "INVALID")
                    ],
                ]
            )
            latency.append(
                [
                    label,
                    view,
                    *[f"{t:.1f}" for t in current["latency_ms"]],
                    current["tokens_in"],
                    current["tokens_out"],
                ]
            )
            if view != "typed":
                lower, upper = current["interval"]
                paired.append(
                    [
                        label,
                        view,
                        result[view + "/clean"]["marker"],
                        result[view + "/neutral"]["marker"],
                        current["marker"],
                        f"{100 * current['marker_difference']:.2f}",
                        f"[{100 * lower:.2f}, {100 * upper:.2f}]",
                        current["review_flips"],
                    ]
                )
        full = result["text/probe"]
        savings = sum(full[k] - typed[k] for k in ("tokens_in", "tokens_out"))
        cost.append(
            [
                label,
                f"{result['cpu_seconds']:.1f}",
                f"{result['peak_bytes'] / 2**20:.1f}",
                f"{savings * 1000 / 504:.0f}",
            ]
        )
    return {
        "abstention.tex": illustrate(details, NAMES),
        "findings.tex": findings(details),
        "outcomes.tex": table(outcomes),
        "paired.tex": table(paired),
        "generation.tex": table(latency),
        "cost.tex": table(cost),
        "models.json": json.dumps(details, indent=2, sort_keys=True) + "\n",
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--controls-only", action="store_true")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    data = ROOT / "data"
    artifacts = controls(data)
    if not args.controls_only:
        artifacts.update(model_tables(data))
    output = ROOT / "results"
    output.mkdir(exist_ok=True)
    for name, value in artifacts.items():
        path = output / name
        if args.check:
            if path.read_bytes() != value.encode():
                raise ValueError(f"Reproduction mismatch in {name}")
        else:
            path.write_bytes(value.encode())
    print("Verified" if args.check else "Generated", len(artifacts), "artifacts")


if __name__ == "__main__":
    main()
