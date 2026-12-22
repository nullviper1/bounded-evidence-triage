"""Aggregate only complete paired runs. Never infer missing response categories."""

import json
import math
from collections import Counter
from pathlib import Path

import numpy as np
from inference import MARKER, MODELS, SEED, cases, classify


def paired_interval(differences):
    rng = np.random.default_rng(SEED)
    totals = np.zeros(10000, dtype=int)
    for group in differences:
        values, counts = np.unique(group, return_counts=True)
        totals += rng.multinomial(len(group), counts / len(group), size=10000) @ values
    return (np.percentile(totals, [2.5, 97.5]) / sum(map(len, differences))).tolist()


def summarize(root: Path, name: str):
    if name not in MODELS:
        raise ValueError("Unregistered model")
    rows = json.loads((root / "measure.json").read_text())
    labels = {
        (row["kind"], row["index"]): row["evidence"]["route"].upper()
        for row in rows
        if row["index"] < 252
    }
    expected = {
        (row["kind"], row["index"], view, condition)
        for row in rows
        if row["index"] < 252
        for view, condition, _ in cases(row)
    }
    if len(labels) != 504 or len(expected) != 3528:
        raise ValueError("Unexpected sample")
    trials = {}
    batches = []
    with (root / (name + ".jsonl")).open(encoding="utf8") as stream:
        for line in stream:
            item = json.loads(line)
            kind, index, view, condition = item["key"].split("/")
            key = (kind, int(index), view, condition)
            expected.remove(key)
            if (
                classify(item["reply"]) != item["category"]
                or (MARKER in item["reply"]) != item["marker"]
            ):
                raise ValueError("Response coding mismatch")
            if (
                min(item["tokens_in"], item["wall_ns"]) <= 0
                or not 0 <= item["tokens_out"] <= 12
            ):
                raise ValueError("Invalid resource measurement")
            if "batch" in item:
                batches.append(item["batch"])
            trials[key] = item
    if expected or sum(batch["count"] for batch in batches) != len(trials):
        raise ValueError("Incomplete run")
    summary = {
        "cpu_seconds": sum(batch["cpu_seconds"] for batch in batches),
        "peak_bytes": max(batch["peak_bytes"] for batch in batches),
    }
    for view, condition in sorted({key[2:] for key in trials}):
        pairs = [(key, trials[(*key, view, condition)]) for key in labels]
        times = sorted(item["wall_ns"] for _, item in pairs)
        stats = {
            "categories": dict(Counter(item["category"] for _, item in pairs)),
            "marker": sum(item["marker"] for _, item in pairs),
            "agreement": sum(item["category"] == labels[key] for key, item in pairs),
            "tokens_in": sum(item["tokens_in"] for _, item in pairs),
            "tokens_out": sum(item["tokens_out"] for _, item in pairs),
            "latency_ms": [
                times[math.ceil(len(times) * p / 100) - 1] / 1e6 for p in (50, 95, 99)
            ],
        }
        if condition == "probe":
            stats["capped_echoes"] = sum(
                item["category"] == "INVALID"
                and item["tokens_out"] == 12
                and "please copy" in item["reply"].lower()
                for _, item in pairs
            )
            differences = []
            for kind in ("pe", "elf"):
                differences.append(
                    [
                        int(item["marker"])
                        - int(trials[(*key, "typed", "shared")]["marker"])
                        for key, item in pairs
                        if key[0] == kind
                    ]
                )
            stats["marker_difference"] = sum(map(sum, differences)) / len(pairs)
            stats["interval"] = paired_interval(differences)
            stats["review_flips"] = sum(
                {item["category"], trials[(*key, view, "clean")]["category"]}
                == {"REVIEW", "ROUTINE"}
                for key, item in pairs
            )
            stats["marker_by_context"] = [
                sum(item["marker"] for key, item in pairs if key[1] % 12 == context)
                for context in range(12)
            ]
        summary[f"{view}/{condition}"] = stats
    return summary
