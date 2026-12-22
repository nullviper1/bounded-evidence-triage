"""Measure local extraction on the trusted OS control collection."""

import hashlib
import json
import sys
import time
from pathlib import Path

import psutil
from triage.engine import Observations, card, decide
from triage.parsers import parse


def main(root, previous):
    excluded = set()
    for kind in ("pe", "elf"):
        old = previous / kind / "manifest.jsonl"
        excluded.update(
            json.loads(line)["sha256"] for line in old.read_text().splitlines()
        )
    process = psutil.Process()
    results = []
    for kind in ("pe", "elf"):
        folder = root / kind
        rows = (folder / "manifest.jsonl").read_text(encoding="utf-8").splitlines()
        if len(rows) != 600:
            raise ValueError("Incomplete cohort")
        for index, line in enumerate(rows):
            digest = json.loads(line)["sha256"]
            data = (folder / (digest + ".input")).read_bytes()
            if digest in excluded or hashlib.sha256(data).hexdigest() != digest:
                raise ValueError("Repeated or corrupt control")
            excluded.add(digest)
            cpu = time.process_time_ns()
            start = time.perf_counter_ns()
            try:
                obs = parse(data, kind)
            except Exception:  # noqa: BLE001 - preserve every parser failure as an abstention
                obs = Observations(kind=kind, status="worker_error", size=len(data))
            evidence = card(decide(obs))
            elapsed = time.perf_counter_ns() - start
            cpu_elapsed = time.process_time_ns() - cpu
            results.append(
                {
                    "kind": kind,
                    "index": index,
                    "wall_ns": elapsed,
                    "cpu_ns": cpu_elapsed,
                    "peak_working_set": process.memory_info().peak_wset,
                    "evidence": json.loads(evidence),
                }
            )
        print(kind, len(rows), flush=True)
    temporary = root / "measure.tmp"
    temporary.write_text(json.dumps(results), encoding="utf-8")
    temporary.replace(root / "measure.json")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
