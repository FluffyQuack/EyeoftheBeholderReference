"""Copies the Sega CD version's files and CD audio into the port's data folder (Docs/SegaCD.md; the port's Docs/SegaCD-Plan.md, S1).

    py -3 -I Tools/install_segacd.py SOURCE [--dest DIR] [--check] [--chdman PATH] [--write-manifest]

SOURCE is the disc as a .cue sheet with its .bin tracks (one .bin a track, as Redump's sets and `chdman extractcd -sb` give), a .chd
(extracted through MAME's chdman: --chdman, else chdman on PATH), or a folder holding one of them. Track 1 (MODE1/2352) is read as
ISO 9660 and its files copied; tracks 2 to 56 (CD audio) are written as TrackNN.wav (16-bit stereo, 44.1 kHz), from their INDEX 01,
the two-second pregap left out, as the Sega CD's MSCPLAYR plays them.

Every file is checked against Vectors/segacd/manifest.csv (the owner's disc, Sega CD USA, "GM T-75014 -00"); an unknown copy is
reported, and installed. --dest defaults to the port's final/Data/EOB/SegaCD/. --check only reports, writing nothing.
--write-manifest writes the manifest from SOURCE instead (a known-good disc). Exit code: 0, or 1 when a file is missing or unreadable."""

import csv
import hashlib
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import wave

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
MANIFEST = os.path.join(ROOT, "Vectors", "segacd", "manifest.csv")
DEFAULT_DEST = os.path.normpath(os.path.join(ROOT, "..", "..", "final", "Data", "EOB", "SegaCD"))
RAW = 2352  # a raw CD sector
SKIP = {"WARNING"}  # 4.6 MB no code reads (Docs/SegaCD.md, Cutscenes)


def read_cue(path):
    """The cue's tracks: [(number, mode, bin path, INDEX 01 in sectors)]."""
    tracks, current = [], None
    folder = os.path.dirname(path)
    with open(path, encoding="latin-1") as f:
        for line in f:
            words = line.strip().split()
            if not words:
                continue
            if words[0] == "FILE":
                current = os.path.join(folder, line.split('"')[1])
            elif words[0] == "TRACK":
                tracks.append([int(words[1]), words[2], current, 0])
            elif words[0] == "INDEX" and words[1] == "01":
                m, s, fr = (int(x) for x in words[2].split(":"))
                tracks[-1][3] = (m * 60 + s) * 75 + fr
    return tracks


def iso_files(data_bin):
    """Track 1's ISO 9660 files: {name: bytes} (the disc has no folders)."""
    raw = open(data_bin, "rb").read()
    if len(raw) % RAW:
        raise SystemExit("%s is not raw 2352-byte sectors" % data_bin)
    iso = b"".join(raw[i + 16:i + 16 + 2048] for i in range(0, len(raw), RAW))
    pvd = iso[16 * 2048:17 * 2048]
    if pvd[1:6] != b"CD001":
        raise SystemExit("track 1 holds no ISO 9660 volume")
    files = {"BOOT.BIN": iso[:16 * 2048]}  # the boot area: the IP and SP
    root = pvd[156:190]
    extent, size = struct.unpack_from("<I", root, 2)[0], struct.unpack_from("<I", root, 10)[0]
    table = iso[extent * 2048:extent * 2048 + size]
    i = 0
    while i < len(table):
        n = table[i]
        if n == 0:
            i = (i // 2048 + 1) * 2048
            continue
        rec = table[i:i + n]
        i += n
        name = rec[33:33 + rec[32]]
        if name in (b"\x00", b"\x01") or rec[25] & 2:
            continue
        ext, length = struct.unpack_from("<I", rec, 2)[0], struct.unpack_from("<I", rec, 10)[0]
        files[name.decode("ascii").split(";")[0]] = iso[ext * 2048:ext * 2048 + length]
    return files


def find_cue(source, chdman, work):
    if os.path.isdir(source):
        for name in sorted(os.listdir(source)):
            if name.lower().endswith(".cue"):
                return os.path.join(source, name)
        for name in sorted(os.listdir(source)):
            if name.lower().endswith(".chd"):
                return find_cue(os.path.join(source, name), chdman, work)
        raise SystemExit("no .cue or .chd in %s" % source)
    if source.lower().endswith(".chd"):
        exe = chdman or shutil.which("chdman")
        if not exe:
            raise SystemExit("a .chd needs MAME's chdman: --chdman PATH")
        cue = os.path.join(work, "disc.cue")
        subprocess.run([exe, "extractcd", "-i", source, "-o", cue, "-sb", "-f"], check=True, stdout=subprocess.DEVNULL)
        return cue
    return source


def sha1(data):
    return hashlib.sha1(data).hexdigest()


def main():
    args = sys.argv[1:]
    def option(name):
        if name in args:
            value = args[args.index(name) + 1]
            del args[args.index(name):args.index(name) + 2]
            return value
        return None
    dest = option("--dest") or DEFAULT_DEST
    chdman = option("--chdman")
    check = "--check" in args
    write_manifest = "--write-manifest" in args
    args = [a for a in args if not a.startswith("--")]
    if len(args) != 1:
        print(__doc__)
        return 1
    with tempfile.TemporaryDirectory() as work:
        tracks = read_cue(find_cue(args[0], chdman, work))
        if not tracks or tracks[0][1] != "MODE1/2352":
            raise SystemExit("track 1 is not MODE1/2352")
        out = {}  # name -> bytes (for the audio, the PCM)
        for name, data in iso_files(tracks[0][2]).items():
            if name not in SKIP:
                out[name] = data
        for number, mode, path, index in tracks[1:]:
            if mode == "AUDIO":
                with open(path, "rb") as f:
                    out["Track%02d.wav" % number] = f.read()[index * RAW:]
    if write_manifest:
        os.makedirs(os.path.dirname(MANIFEST), exist_ok=True)
        with open(MANIFEST, "w", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["file", "size", "sha1"])  # a track's size and hash are its PCM's, without the WAV header
            for name in sorted(out):
                w.writerow([name, len(out[name]), sha1(out[name])])
        print("wrote", MANIFEST, len(out), "files")
        return 0
    known = {}
    with open(MANIFEST, newline="") as f:
        for row in csv.DictReader(f):
            known[row["file"]] = (int(row["size"]), row["sha1"])
    bad = 0
    for name in sorted(known):
        if name not in out:
            print("missing:", name)
            bad = 1
        elif sha1(out[name]) != known[name][1]:
            print("unknown copy (installed anyway):", name)
    if check:
        print("%d files, %d known" % (len(out), sum(1 for n in out if n in known and sha1(out[n]) == known[n][1])))
        return bad
    os.makedirs(dest, exist_ok=True)
    for name, data in sorted(out.items()):
        target = os.path.join(dest, name)
        if name.endswith(".wav"):
            w = wave.open(target, "wb")
            w.setnchannels(2)
            w.setsampwidth(2)
            w.setframerate(44100)
            w.writeframes(data)
            w.close()
        else:
            with open(target, "wb") as f:
                f.write(data)
    print("installed %d files into %s" % (len(out), dest))
    return bad


if __name__ == "__main__":
    sys.exit(main())
