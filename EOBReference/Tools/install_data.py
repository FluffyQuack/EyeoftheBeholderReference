"""Copies the game's files into the port's data folder, naming each by hash (GameLayout.md §1, Clone_Decisions.md row 17).

    py -3 Tools/install_data.py SOURCE [SOURCE ...] [--dest DIR] [--check]

A SOURCE is the game's folder (the one holding EOB.EXE), or an install above it (Steam's or GOG's: GAME\\EYE\\ is looked for).
With several sources, a file is taken from the first source that has it, unless that copy is not a known version and a later
source holds a known one: so a modded install and its backup folder of pristine files give the pristine files, and the
unknown (modded) ones are used only where no pristine copy is given. The saved game (EOBDATA.SAV, LEVELS.TMP) is taken from
the first source that has it.

--dest defaults to the port's final/Data/EOB/ (three folders above this reference). --check only reports, copying nothing.
Exit code: 0, or 1 when a needed file is missing."""

import csv
import hashlib
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MANIFEST = os.path.join(ROOT, "Vectors", "install", "manifest.csv")
DEFAULT_DEST = os.path.normpath(os.path.join(ROOT, "..", "..", "final", "Data", "EOB"))
SAVES = ["EOBDATA.SAV", "LEVELS.TMP"]


def sha1(path):
    h = hashlib.sha1()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 16), b""):
            h.update(block)
    return h.hexdigest()


def load_manifest():
    known = {}  # name -> {sha1: (size, version)}
    needed = {}  # name -> bool
    with open(MANIFEST, newline="") as f:
        for row in csv.DictReader(f):
            known.setdefault(row["file"], {})[row["sha1"]] = (int(row["size"]), row["version"])
            needed[row["file"]] = row["needed"] == "yes"
    return known, needed


def game_folder(path):
    """The folder holding EOB.EXE: the path itself, or GAME/EYE below it (Steam's and GOG's layouts)."""
    for cand in (path, os.path.join(path, "GAME", "EYE"), os.path.join(path, "EYE")):
        if os.path.isfile(os.path.join(cand, "EOB.EXE")) or os.path.isfile(os.path.join(cand, "EOBDATA1.PAK")):
            return cand
    return path


def find_file(folder, name):
    """name in folder, case-insensitively (the files are upper case in every known install)."""
    try:
        for entry in os.listdir(folder):
            if entry.upper() == name and os.path.isfile(os.path.join(folder, entry)):
                return os.path.join(folder, entry)
    except OSError:
        pass
    return None


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    check = "--check" in sys.argv
    dest = DEFAULT_DEST
    if "--dest" in sys.argv:
        dest = sys.argv[sys.argv.index("--dest") + 1]
        args.remove(dest)
    if not args:
        print(__doc__)
        return 1
    sources = [game_folder(a) for a in args]
    known, needed = load_manifest()
    missing = 0
    plan = []
    for name in list(known) + SAVES:
        chosen = None
        for src in sources:
            path = find_file(src, name)
            if not path:
                continue
            digest = sha1(path)
            version = known.get(name, {}).get(digest)
            if chosen is None:
                chosen = (path, digest, version)
            if version is not None:
                if chosen[2] is None and name not in SAVES:
                    chosen = (path, digest, version)
                break
            if name in SAVES:
                break
        if chosen is None:
            if needed.get(name, False):
                print("MISSING  %-13s" % name)
                missing += 1
            continue
        path, digest, version = chosen
        label = version[1] if version else ("saved game" if name in SAVES else "UNKNOWN (modded?)")
        print("%-8s %-13s %s  %s  (%s)" % ("copy" if needed.get(name, True) else "skip", name, digest[:12], label, path))
        if needed.get(name, True):
            plan.append((path, name))
    if check:
        return 1 if missing else 0
    os.makedirs(dest, exist_ok=True)
    for path, name in plan:
        shutil.copyfile(path, os.path.join(dest, name))
    print("copied %d files to %s" % (len(plan), dest))
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())
