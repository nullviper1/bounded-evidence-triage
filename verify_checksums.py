"""Check release tree integrity against its tracked SHA-256 manifest."""

import hashlib
from pathlib import Path


def verify(root):
    entries = (root / "CHECKSUMS.sha256").read_text(encoding="utf-8").splitlines()
    seen = set()
    for record in entries:
        expected, pathstr = record.split("  ", 1)
        rel = Path(pathstr)
        path = (root / rel).resolve()
        if not path.is_relative_to(root) or rel in seen or pathstr == "CHECKSUMS.sha256":
            raise ValueError(f"Invalid manifest entry: {pathstr}")
        seen.add(rel)
        with path.open("rb") as stream:
            observed = hashlib.file_digest(stream, "sha256").hexdigest()
        if expected != observed:
            raise ValueError(f"Checksum mismatch: {pathstr}")
    if not seen:
        raise ValueError("Empty checksum manifest")
    print(f"Verified SHA-256 for {len(seen)} files")


if __name__ == "__main__":
    verify(Path(__file__).resolve().parent)
