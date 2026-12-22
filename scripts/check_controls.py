"""Independent checks of the rule counts and the external confusion matrices."""

import json
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path


def verify(root):
    controls = json.loads((root / "measure.json").read_text())
    metadata = json.loads((root / "metadata.json").read_text())
    expected = {(kind, index) for kind in ("pe", "elf") for index in range(600)}
    counts = Counter()
    for row in controls:
        kind = row["kind"]
        expected.remove((kind, row["index"]))
        evidence = row["evidence"]
        if evidence["observations"]["kind"] != kind:
            raise ValueError("Format mismatch")
        if row["wall_ns"] <= 0 or row["cpu_ns"] < 0 or row["peak_working_set"] <= 0:
            raise ValueError("Invalid instrumentation")
        counts[kind, evidence["route"]] += 1
    if expected:
        raise ValueError("Missing controls")
    print(counts)
    for kind in ("Win64", "ELF"):
        group = metadata[kind]
        totals = set()
        for model in ("entropy_only", "size_entropy_logistic", "histogram_logistic"):
            row = group[model]
            tp, fp, tn, fn = (row[key] for key in ("tp", "fp", "tn", "fn"))
            if min(tp, fp, tn, fn) < 0 or tp + fp + tn + fn != group["holdout"]:
                raise ValueError("Bad confusion matrix")
            totals.add((tp + fn, tn + fp))
            precision = Fraction(tp, tp + fp)
            recall = Fraction(tp, tp + fn)
            measures = {
                "precision": precision,
                "recall": recall,
                "fpr": Fraction(fp, fp + tn),
                "f1": 2 / (1 / precision + 1 / recall),
            }
            for key, value in measures.items():
                if abs(value - Fraction(str(row[key]))) > Fraction(1, 200000):
                    raise ValueError((kind, model, key))
        if len(totals) != 1:
            raise ValueError("Inconsistent class counts")
        print(kind, group["holdout"], "records checked")


if __name__ == "__main__":
    verify(Path(sys.argv[1]))
