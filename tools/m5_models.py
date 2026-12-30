"""Validate an optional external M5 installation without copying or downloading it."""
import hashlib
import json
import os
from pathlib import Path

ASSETS = json.loads(Path(__file__).with_name("m5-hashes.json").read_text())


def prepare():
    location = os.getenv("SUPERTONIC_MODEL_DIR")
    if not location:
        raise SystemExit("M5 is external. Use Ryan or set SUPERTONIC_MODEL_DIR as described in M5.md.")
    root = Path(location).expanduser().resolve()
    for name, expected in ASSETS.items():
        if ".part-" in name:
            continue
        path = root / name
        if not path.is_file():
            raise SystemExit(f"Missing external M5 asset {path}. See M5.md.")
        with path.open("rb") as src:
            if hashlib.file_digest(src, "sha256").hexdigest() != expected:
                raise SystemExit(f"External M5 checksum mismatch in {path}")
    return root


if __name__ == "__main__":
    print(prepare())
