"""The formats' vectors (GameLayout.md §4): every file of every PAK, and the fonts, with its raw and decoded size and CRC-32.

    py -3 Tools/formats.py [--write] [GAMEDIR]   check, or write Vectors/formats/files.csv
    py -3 Tools/formats.py --extract [GAMEDIR]   also write every file, raw and decoded, to Work/files/<PAK>/

GAMEDIR defaults to the port's final/Data/EOB/. The vectors are of the pristine v1.7 files; a 1.9 or modded set differs where its
files differ, which the check reports file by file.

Decoding is eob-decomp's (tools/re/pak.py, wwfmt.py, MIT): a file with the Westwood header (CPS, CMP, EGA, INF, VCN, ECN) is
unpacked (format 0 stored, 1 LZW-12, 4 LCW; whitepaper 4.2); `.VMP`/`.EMP` are a u16 count and that many words; every other file is
its own bytes. The port's step 2 reads this file to check its own readers.

Columns: pak, name, size, crc32 (the raw bytes), format (the packed header's, or "-"), unpacked (the decoded size), ucrc32 (the
decoded bytes' CRC; for an unpacked file, the palette that may follow the header is not included), note."""

import csv
import os
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "eob-decomp", "tools", "re"))
import pak  # noqa: E402
import wwfmt  # noqa: E402

OUT = os.path.join(ROOT, "Vectors", "formats", "files.csv")
GAMEDIR = os.path.normpath(os.path.join(ROOT, "..", "..", "final", "Data", "EOB"))
WORK = os.path.join(ROOT, "Work", "files")
FIELDS = ["pak", "name", "size", "crc32", "format", "unpacked", "ucrc32", "note"]


def crc(b):
    return "%08x" % zlib.crc32(b)


def files(gamedir):
    """(pak, name, bytes) of every file the port reads from the PAKs, then the fonts."""
    for n in range(1, 7):
        name = "EOBDATA%d.PAK" % n
        d = open(os.path.join(gamedir, name), "rb").read()
        for e in pak.read_pak(d)["entries"]:
            yield name, e["name"], e["data"]
    for name in ("FONT6.FNT", "FONT8.FNT"):
        yield "-", name, open(os.path.join(gamedir, name), "rb").read()


def decode(name, d):
    """(format, decoded bytes, note)"""
    ext = name.upper().rpartition(".")[2]
    if ext in wwfmt.COMPRESSED:
        h = wwfmt.header(d)
        if h is None:
            return "-", d, "no Westwood header"
        out, _ = wwfmt.unpack(d)
        note = wwfmt.KNOWN.get(name.upper(), "")
        if len(out) > h["unpacked"]:  # a last fill or copy that runs past the end: the game's decoder stops at the size
            note = (note + "; " if note else "") + "the stream runs to %d bytes, cut at its size" % len(out)
            out = out[:h["unpacked"]]
        elif len(out) < h["unpacked"]:
            note = (note + "; " if note else "") + "decodes to %d of %d bytes" % (len(out), h["unpacked"])
        return str(h["format"]), out, note
    return "-", d, ""


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    gamedir = args[0] if args else GAMEDIR
    rows = []
    for pk, name, d in files(gamedir):
        fmt, out, note = decode(name, d)
        rows.append({"pak": pk, "name": name, "size": len(d), "crc32": crc(d), "format": fmt, "unpacked": len(out),
                     "ucrc32": crc(out), "note": note})
        if "--extract" in sys.argv:
            folder = os.path.join(WORK, pk.replace(".PAK", "") if pk != "-" else "FONTS")
            os.makedirs(folder, exist_ok=True)
            open(os.path.join(folder, name), "wb").write(d)
            if fmt != "-":
                open(os.path.join(folder, name + ".unpacked"), "wb").write(out)
    if "--write" in sys.argv:
        os.makedirs(os.path.dirname(OUT), exist_ok=True)
        with open(OUT, "w", newline="\n") as f:
            w = csv.DictWriter(f, FIELDS, lineterminator="\n")
            w.writeheader()
            w.writerows(rows)
        print("wrote %d files to %s" % (len(rows), os.path.relpath(OUT, ROOT)))
        return 0
    with open(OUT, newline="") as f:
        want = {(r["pak"], r["name"]): r for r in csv.DictReader(f)}
    differ = 0
    for r in rows:
        w = want.get((r["pak"], r["name"]))
        if not w or w["crc32"] != r["crc32"] or w["ucrc32"] != r["ucrc32"]:
            print("differs: %s %s" % (r["pak"], r["name"]))
            differ += 1
    print("%d files, %d differ from the vectors" % (len(rows), differ))
    return differ


if __name__ == "__main__":
    sys.exit(main())
