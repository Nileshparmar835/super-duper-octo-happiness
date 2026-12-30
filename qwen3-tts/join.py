import hashlib, json, sys
from pathlib import Path

root = Path(__file__).parent
for name, digest in json.loads((root / "checksums.json").read_text()).items():
    out, h = root / name, hashlib.sha256()
    with out.open("wb") as f:
        for part in sorted(out.parent.glob(out.name + ".part-*")):
            data = part.read_bytes()
            f.write(data)
            h.update(data)
            if "--clean" in sys.argv:  # save disk space
                part.unlink()
    if h.hexdigest() != digest:
        raise SystemExit("Checksum mismatch: " + name)
    print("Rebuilt", name)
