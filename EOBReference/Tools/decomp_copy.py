"""The one-time copy of eob-decomp (Docs/eob-decomp_Import.md): writes or checks its file list.

    py -3 Tools/decomp_copy.py          check ../eob-decomp/ against ../Vectors/decomp/files.csv
    py -3 Tools/decomp_copy.py --write  write the list (only when the copy is made or re-copied)

Every file's SHA-1 is taken with CRLF turned into LF, so a checkout with core.autocrlf gives the same hashes.
Exit code: the number of problems (missing, added, changed files)."""

import csv
import hashlib
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
COPY = os.path.join(ROOT, "eob-decomp")
LIST = os.path.join(ROOT, "Vectors", "decomp", "files.csv")


def file_sha1(path):
    data = open(path, "rb").read()
    if b"\0" not in data[:8192]:  # text: hash as LF
        data = data.replace(b"\r\n", b"\n")
    return hashlib.sha1(data).hexdigest()


def scan():
    rows = {}
    for base, dirs, files in os.walk(COPY):
        dirs[:] = [d for d in dirs if d != "__pycache__"]
        for name in files:
            path = os.path.join(base, name)
            rel = os.path.relpath(path, COPY).replace("\\", "/")
            rows[rel] = file_sha1(path)
    return rows


def main():
    rows = scan()
    if "--write" in sys.argv:
        os.makedirs(os.path.dirname(LIST), exist_ok=True)
        with open(LIST, "w", newline="\n") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["path", "sha1"])
            for rel in sorted(rows):
                w.writerow([rel, rows[rel]])
        print("wrote %d files to %s" % (len(rows), os.path.relpath(LIST, ROOT)))
        return 0
    want = {}
    with open(LIST, newline="") as f:
        for row in csv.DictReader(f):
            want[row["path"]] = row["sha1"]
    problems = 0
    for rel in sorted(want):
        if rel not in rows:
            print("missing: " + rel)
            problems += 1
        elif rows[rel] != want[rel]:
            print("changed: " + rel)
            problems += 1
    for rel in sorted(rows):
        if rel not in want:
            print("added: " + rel)
            problems += 1
    print("%d files, %d problems" % (len(want), problems))
    return problems


if __name__ == "__main__":
    sys.exit(main())
