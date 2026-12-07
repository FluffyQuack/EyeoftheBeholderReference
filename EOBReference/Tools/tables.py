"""The executable's tables (Tables.md): indexes every DGROUP definition in eob-decomp's src/ and finds it in the player's EOB.EXE.

    py -3 Tools/tables.py [--write]            check, or write Vectors/tables/tables.csv
    py -3 Tools/tables.py --dump NAME [EXE]    print a table's bytes from EOB.EXE (default: the port's final/Data/EOB/EOB.EXE)

A definition is a line of src/*.C that starts with a type and a g-name and carries its address, `/*@ ds:XXXX */`, and is not an
extern. Its size is the distance to the next definition's address (eob-decomp's data is contiguous, proven by its make match), so
it includes any pad byte and any unnamed data (string pools) up to the next definition; "declared" is the size the
definition's own type and dimensions give, where the element's size is plain (blank for structs). The last one runs to ds:8A56, where the file's initialised DGROUP ends (whitepaper 3.4.1).

ds:XXXX is file offset 0x2800 (the MZ header, 0x280 paragraphs) + 0x212E0 (DGROUP is paragraph 212E of the load module) + XXXX,
the same in v1.7 and 1.9 (the patch moved nothing). The CSV's crc32 column is of v1.7's bytes, so the port's tests can tell a table
was read from the right place; a 1.9 EOB.EXE differs in the tables the patch changed (GameLayout.md §2)."""

import csv
import os
import re
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, "eob-decomp", "src")
OUT = os.path.join(ROOT, "Vectors", "tables", "tables.csv")
EXE = os.path.normpath(os.path.join(ROOT, "..", "..", "final", "Data", "EOB", "EOB.EXE"))
DGROUP_FILE = 0x2800 + 0x212E0
INIT_END = 0x8A56

DEF = re.compile(r"^(?!extern\b)(?P<type>(?:const\s+)?(?:(?:unsigned|signed)(?:\s+(?:char|int|long|short))?|struct\s+\w+|char|int|long|short|void|\w+)"
                 r"(?:\s+far)?[\s*]*?)\s*(?P<far>far\s*)?\**\s*(?P<name>\bg\w+)\s*(?P<dims>(?:\[[^\]]*\])*)\s*(?:[=;].*?)?"
                 r"/\*@ ds:(?P<ds>[0-9A-F]{4}) \*/")


def index():
    rows = {}
    for fname in sorted(os.listdir(SRC)):
        if not fname.upper().endswith(".C"):
            continue
        with open(os.path.join(SRC, fname), encoding="latin-1") as f:
            for lineno, line in enumerate(f, 1):
                m = DEF.match(line)
                if not m:
                    continue
                ds = int(m.group("ds"), 16)
                if ds >= INIT_END or ds in rows:
                    continue
                typ = " ".join((m.group("type") + " " + (m.group("far") or "")).split())
                rows[ds] = {"name": m.group("name"), "ds": "ds:%04X" % ds, "type": typ, "dims": m.group("dims"),
                            "where": "%s:%d" % (fname, lineno)}
    sizes = {"char": 1, "signed char": 1, "unsigned char": 1, "int": 2, "unsigned int": 2, "long": 4, "unsigned long": 4, "unsigned": 2, "signed": 2}
    for row in rows.values():
        dims = [int(x, 0) for x in re.findall(r"\[(\w+)\]", row["dims"]) if re.fullmatch(r"\d+|0x[0-9A-Fa-f]+", x)]
        n = 4 if "far" in row["type"] else sizes.get(row["type"])
        if n is not None and dims and len(dims) == row["dims"].count("["):
            for x in dims:
                n *= x
            row["declared"] = n
        else:
            row["declared"] = ""
    addrs = sorted(rows)
    for i, ds in enumerate(addrs):
        end = addrs[i + 1] if i + 1 < len(addrs) else INIT_END
        rows[ds]["bytes"] = end - ds
        rows[ds]["file"] = "0x%05X" % (DGROUP_FILE + ds)
    return [rows[ds] for ds in addrs]


def main():
    exe = EXE
    if "--dump" in sys.argv:
        i = sys.argv.index("--dump")
        name = sys.argv[i + 1]
        if len(sys.argv) > i + 2:
            exe = sys.argv[i + 2]
        data = open(exe, "rb").read()
        for row in index():
            if row["name"] == name:
                off = DGROUP_FILE + int(row["ds"][3:], 16)
                b = data[off:off + row["bytes"]]
                print("%s %s %s%s, %d bytes at file %s (%s)" % (row["name"], row["ds"], row["type"], row["dims"], row["bytes"],
                                                                 row["file"], row["where"]))
                for o in range(0, len(b), 16):
                    print("  +%03X  %s" % (o, " ".join("%02X" % c for c in b[o:o + 16])))
                return 0
        print("no definition named " + name)
        return 1
    data = open(exe, "rb").read() if os.path.isfile(exe) else None
    rows = index()
    for row in rows:
        off = DGROUP_FILE + int(row["ds"][3:], 16)
        row["crc32"] = "%08x" % zlib.crc32(data[off:off + row["bytes"]]) if data else ""
    fields = ["name", "ds", "file", "bytes", "declared", "type", "dims", "crc32", "where"]
    if "--write" in sys.argv:
        os.makedirs(os.path.dirname(OUT), exist_ok=True)
        with open(OUT, "w", newline="\n") as f:
            w = csv.DictWriter(f, fields, lineterminator="\n", extrasaction="ignore")
            w.writeheader()
            w.writerows(rows)
        print("wrote %d tables (%d bytes of DGROUP) to %s" % (len(rows), sum(r["bytes"] for r in rows), os.path.relpath(OUT, ROOT)))
        return 0
    with open(OUT, newline="") as f:
        want = {r["name"]: r for r in csv.DictReader(f)}
    problems = 0
    for row in rows:
        w = want.get(row["name"])
        if not w or w["ds"] != row["ds"] or int(w["bytes"]) != row["bytes"] or (data and w["crc32"] != row["crc32"]):
            print("differs: %s %s" % (row["name"], row["ds"]))
            problems += 1
    print("%d tables, %d differ" % (len(rows), problems))
    return problems


if __name__ == "__main__":
    sys.exit(main())
