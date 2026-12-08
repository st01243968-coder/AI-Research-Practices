"""Формує results/manifest.json: SHA-256 і розміри файлів реалізації та даних."""
import hashlib
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INCLUDE = ["data", "configs", "src", "tests", "requirements.txt", "results"]
SKIP = {"manifest.json", "__pycache__"}


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main(out=None):
    out = out or os.path.join(ROOT, "results", "manifest.json")
    files = []
    for item in INCLUDE:
        p = os.path.join(ROOT, item)
        paths = [p] if os.path.isfile(p) else [
            os.path.join(d, f) for d, ds, fs in os.walk(p) for f in fs
            if f not in SKIP and "__pycache__" not in d]
        for q in sorted(paths):
            files.append({"path": os.path.relpath(q, ROOT).replace(os.sep, "/"),
                          "size_bytes": os.path.getsize(q), "sha256": sha256(q)})
    json.dump({"version": "sprint-04", "files": files}, open(out, "w"), indent=1)
    print(f"{len(files)} files -> {out}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
