#!/usr/bin/env python3
"""Measure installed editor footprints from the filesystem without estimates.

du -sk gives allocated 1024-byte blocks; file_bytes is the sum of regular
file lengths (symlinks excluded) and files is the regular file count.
Pass --platform and one or more --editor NAME=PATH arguments; rows are
appended to --out with a header written only when the file is new.
"""

import argparse
import csv
import os
import subprocess
import sys


def measure(path):
    if not os.path.exists(path):
        raise SystemExit(f"missing path: {path}")
    du_kib = int(subprocess.check_output(["du", "-sk", path]).split()[0])
    file_bytes = 0
    files = 0
    for root, _dirs, names in os.walk(path):
        for name in names:
            full = os.path.join(root, name)
            if os.path.islink(full) or not os.path.isfile(full):
                continue
            file_bytes += os.path.getsize(full)
            files += 1
    return du_kib, file_bytes, files


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--platform", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--editor", action="append", required=True, help="NAME=PATH")
    args = ap.parse_args()

    header = ["platform", "editor", "du_kib", "file_bytes", "files", "path"]
    new = not os.path.exists(args.out) or os.path.getsize(args.out) == 0
    with open(args.out, "a", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        if new:
            w.writerow(header)
        for spec in args.editor:
            name, path = spec.split("=", 1)
            du_kib, file_bytes, files = measure(path)
            w.writerow([args.platform, name, du_kib, file_bytes, files, path])
            print(f"{args.platform},{name},{du_kib},{file_bytes},{files}", file=sys.stderr)


if __name__ == "__main__":
    main()
