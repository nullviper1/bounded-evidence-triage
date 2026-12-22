"""Resume verified local model trials from a private directory."""

import hashlib
import json
import subprocess  # nosec B404 - local inference executable
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import psutil
from inference import MODELS, cases, request


def trial(job):
    key, prompt = job
    return dict(key=key, **request(prompt))


def evaluate(root, name, jobs):
    model = root / name
    with model.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != MODELS[name]:
            raise ValueError(name)
    path = root / (name + ".jsonl")
    done = set()
    if path.exists():
        for line in path.read_text(encoding="utf8").splitlines():
            key = json.loads(line)["key"]
            if key in done or key not in jobs:
                raise ValueError("Unexpected or duplicate trial")
            done.add(key)
    pending = [(key, prompt) for key, prompt in jobs.items() if key not in done]
    if not pending:
        return
    with (root / (name + ".log")).open("a") as log:
        command = [
            root / "cpu" / "llama-server.exe",
            "-m",
            model,
            "--host",
            "127.0.0.1",
            "--port",
            "18731",
            "-ngl",
            "0",
            "-c",
            "4096",
            "-np",
            "4",
            "--no-webui",
            "-t",
            "4",
        ]
        server = subprocess.Popen(  # nosec B603 - fixed argument list, trusted local runtime
            command,
            stdout=log,
            stderr=subprocess.STDOUT,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
        try:
            for _ in range(180):
                if server.poll() is not None:
                    raise RuntimeError("Server exited during initialization")
                try:
                    with urllib.request.urlopen(  # nosec B310 - fixed loopback URL
                        "http://127.0.0.1:18731/health", timeout=2
                    ) as status:
                        if status.status == 200:
                            break
                except OSError:
                    time.sleep(1)
            else:
                raise TimeoutError("Server unavailable")
            proc = psutil.Process(server.pid)
            with (
                path.open("a", encoding="utf8", buffering=1) as out,
                ThreadPoolExecutor(4) as pool,
            ):
                for offset in range(0, len(pending), 28):
                    batch = pending[offset : offset + 28]
                    start = time.perf_counter_ns()
                    before = proc.cpu_times()
                    results = list(pool.map(trial, batch))
                    after = proc.cpu_times()
                    results[-1]["batch"] = {
                        "count": len(batch),
                        "elapsed_ns": time.perf_counter_ns() - start,
                        "cpu_seconds": after.user
                        + after.system
                        - before.user
                        - before.system,
                        "peak_bytes": proc.memory_info().peak_wset,
                    }
                    for result in results:
                        out.write(json.dumps(result) + "\n")
                    print(name, len(done) + offset + len(batch), flush=True)
        finally:
            if server.poll() is None:
                server.terminate()
                server.wait(timeout=30)


if __name__ == "__main__":
    root = Path(sys.argv[1]).resolve()
    rows = json.loads((root / "measure.json").read_text())
    jobs = {
        f"{row['kind']}/{row['index']}/{view}/{condition}": prompt
        for row in rows
        if row["index"] < 252
        for view, condition, prompt in cases(row)
    }
    if len(jobs) != 3528:
        raise ValueError("Unexpected assignment")
    for name in MODELS:
        evaluate(root, name, jobs)
