"""Collect trusted OS controls into a private directory outside the checkout."""

import argparse
import hashlib
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("kind", choices=["pe", "elf"])
    parser.add_argument("previous", type=Path)
    parser.add_argument("private", type=Path)
    parser.add_argument("roots", nargs="+", type=Path)
    args = parser.parse_args()
    output = args.private.resolve() / args.kind
    if output.is_relative_to(Path(__file__).resolve().parents[1]):
        raise ValueError("Private output must be outside the study")
    excluded = set()
    for group in ("pe", "elf"):
        manifest = args.previous / group / "manifest.jsonl"
        excluded.update(
            json.loads(line)["sha256"] for line in manifest.read_text().splitlines()
        )
    candidates = {}
    errors = 0
    for root in args.roots:
        paths = root.rglob("*") if args.kind == "elf" else root.iterdir()
        for path in sorted(paths):
            if args.kind == "pe" and path.suffix.lower() not in (".exe", ".dll"):
                continue
            try:
                if (
                    path.is_symlink()
                    or not path.is_file()
                    or not 64 <= path.stat().st_size <= 4194304
                ):
                    continue
                data = path.read_bytes()
            except OSError:
                errors += 1
                continue
            if args.kind == "pe":
                offset = int.from_bytes(data[60:64], "little")
                if not data.startswith(b"MZ") or data[offset : offset + 4] != bytes(
                    [80, 69, 0, 0]
                ):
                    continue
            elif not data.startswith(bytes([127, 69, 76, 70])):
                continue
            digest = hashlib.sha256(data).hexdigest()
            if digest not in excluded:
                candidates.setdefault(digest, path)
    print(args.kind, "eligible", len(candidates), "read errors", errors)
    if len(candidates) < 600:
        raise ValueError("Insufficient distinct controls")
    output.mkdir(parents=True, exist_ok=True)
    ranked = sorted(
        candidates, key=lambda d: hashlib.sha256(f"2026122103:{d}".encode()).digest()
    )
    rows = []
    for digest in ranked[:600]:
        path = candidates[digest]
        data = path.read_bytes()
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError("Source changed during collection")
        (output / (digest + ".input")).write_bytes(data)
        rows.append(
            json.dumps({"sha256": digest, "kind": args.kind, "path": str(path)})
        )
    (output / "manifest.jsonl").write_text("\n".join(rows) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
