"""The art dumps (Art.md, the gate of the port's step 3): the game's pictures as PNG, in Work/art/ (git-ignored, derived from the game).

    py -3 Tools/art.py [GAMEDIR]

Writes, for each wall set (BRICK, BLUE, DROW, GREEN, XANATHA):
  walls/<SET>_background.png          the floor and ceiling, 22 x 15 blocks (176 x 120), and its mirror (..._mirror.png)
  walls/<SET>_set<k>_<piece>.png      the nine pieces of .VMP wall set k (1 to 6), named by what BuildViewBlockMap places them as
  walls/<SET>_sets.png                all six sets' nine pieces on one sheet, with the background
  decor/<SHEET>.png                   each decoration record of the set's .DAT, one row each, its ten entries cut from the sheet
and pictures/<NAME>.png for every .CPS and .CMP (320 x 200), through EOBPAL.COL, and for the PAKs with a level palette also through
it (<NAME>_<PAL>.png). Colour 0 of a wall block marked transparent, and empty blocks, are drawn as magenta in the pieces.

The formats: whitepaper 5.12.3 (VCN: u16 count, two 16-byte colour tables, 32-byte blocks of 8 x 8 4-bit pixels, high nibble on the
left; VMP: a u16 count, a 330-word background and six sets of 431 words; a block word is bits 0-13 the block, 14 mirrored, 15 drawn
over the background with colour 0 transparent), 5.12.4 (the pieces), 5.12.6 (decorations). Palettes are 6-bit VGA DAC values."""

import os
import struct
import sys

import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "eob-decomp", "tools", "re"))
import eobfmt  # noqa: E402
import pak  # noqa: E402
import wwfmt  # noqa: E402

GAMEDIR = os.path.normpath(os.path.join(ROOT, "..", "..", "final", "Data", "EOB"))
OUT = os.path.join(ROOT, "Work", "art")
WALL_SETS = ["BRICK", "BLUE", "DROW", "GREEN", "XANATHA"]
MAGENTA = (255, 0, 255)

# The nine pieces of a .VMP wall set: (word offset into the set, width, height in blocks, name). From the 25 placements of
# BuildViewBlockMap (src/EOV4.C, ovl4:044B); "left side" pieces are drawn as they are on the left and mirrored on the right.
PIECES = [
    (0x00, 3, 15, "side0"),        # the side wall of the party's own row, at the view's edge (slots 15, 17)
    (0x2D, 3, 12, "side1"),        # the side wall one row ahead (slots 12, 14)
    (0x51, 2, 8, "side2"),         # the side wall two rows ahead, inner (slots 8, 10)
    (0x61, 1, 5, "side3"),         # the side wall three rows ahead, inner (slots 2, 4)
    (0x66, 3, 5, "side3out"),      # the side wall three rows ahead, outer (slots 0, 6, 1, 5; and the doorway jamb)
    (0x75, 2, 6, "side2out"),      # the side wall two rows ahead, outer (slots 7, 11)
    (0x81, 6, 5, "front3"),        # the front wall three rows ahead (slots 1 to 5)
    (0x9F, 10, 8, "front2"),       # the front wall two rows ahead (slots 8 to 10)
    (0xEF, 16, 12, "front1"),      # the front wall one row ahead (slots 12 to 14)
]


def palette(d):
    p = np.frombuffer(d[:768], dtype=np.uint8).reshape(256, 3) & 0x3F
    return ((p << 2) | (p >> 4)).astype(np.uint8)


def load_paks(gamedir):
    files, where = {}, {}
    for n in range(1, 7):
        name = "EOBDATA%d.PAK" % n
        for e in pak.read_pak(open(os.path.join(gamedir, name), "rb").read())["entries"]:
            files.setdefault(e["name"].upper(), e["data"])
            where.setdefault(e["name"].upper(), name)
    return files, where


def unpacked(files, name):
    return wwfmt.unpack(files[name])[0]


class Vcn:
    def __init__(self, d):
        self.count = struct.unpack_from("<H", d)[0]
        self.table_a = d[2:18]
        self.table_b = d[18:34]
        blocks = np.frombuffer(d[34:34 + 32 * self.count], dtype=np.uint8).reshape(self.count, 8, 4)
        pix = np.zeros((self.count, 8, 8), dtype=np.uint8)
        pix[:, :, 0::2] = blocks >> 4
        pix[:, :, 1::2] = blocks & 0x0F
        self.pix = pix  # 4-bit codes

    def block(self, n, table, mirror):
        """8 x 8 palette indexes, and a mask of the pixels whose code is 0."""
        codes = self.pix[n]
        if mirror:
            codes = codes[:, ::-1]
        return np.frombuffer(table, dtype=np.uint8)[codes], codes == 0


def render_words(vcn, words, w, h, table, pal, mirror_all=False):
    """An RGB image of w x h block words; 0 and a transparent block's colour 0 are magenta (nothing behind them here)."""
    img = np.zeros((h * 8, w * 8, 3), dtype=np.uint8)
    img[:] = MAGENTA
    for row in range(h):
        for col in range(w):
            word = words[row * w + (w - 1 - col if mirror_all else col)]
            if mirror_all:
                word ^= 0x4000
            n = word & 0x3FFF
            if n == 0 or n >= vcn.count:
                continue
            idx, clear = vcn.block(n, table, word & 0x4000)
            rgb = pal[idx]
            if word & 0x8000:
                rgb[clear] = MAGENTA
            img[row * 8:row * 8 + 8, col * 8:col * 8 + 8] = rgb
    return img


def save(img, *path):
    full = os.path.join(OUT, *path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    Image.fromarray(img).save(full)
    return full


def sheet_of(images, cols, pad=4, bg=(40, 40, 40)):
    rows = (len(images) + cols - 1) // cols
    cw = max(i.shape[1] for i in images) + pad
    ch = max(i.shape[0] for i in images) + pad
    out = np.zeros((rows * ch + pad, cols * cw + pad, 3), dtype=np.uint8)
    out[:] = bg
    for k, im in enumerate(images):
        r, c = divmod(k, cols)
        out[pad + r * ch:pad + r * ch + im.shape[0], pad + c * cw:pad + c * cw + im.shape[1]] = im
    return out


def dump_walls(files, ws):
    pal = palette(files[ws + ".PAL"])
    vcn = Vcn(unpacked(files, ws + ".VCN"))
    words = wwfmt.words(files[ws + ".VMP"])
    bg = words[:330]
    save(render_words(vcn, bg, 22, 15, vcn.table_a, pal), "walls", ws + "_background.png")
    save(render_words(vcn, bg, 22, 15, vcn.table_a, pal, mirror_all=True), "walls", ws + "_background_mirror.png")
    all_pieces = []
    for k in range(6):
        base = 330 + k * 431
        for off, w, h, name in PIECES:
            img = render_words(vcn, words[base + off:base + off + w * h], w, h, vcn.table_b, pal)
            save(img, "walls", "%s_set%d_%s.png" % (ws, k + 1, name))
            all_pieces.append(img)
    save(sheet_of(all_pieces, len(PIECES)), "walls", ws + "_sets.png")
    return pal


def picture(files, name):
    d = unpacked(files, name)
    return np.frombuffer(d[:64000], dtype=np.uint8).reshape(200, 320)


def cut(pic, rect, pal):
    x, y, w, h = rect
    part = pic[y:y + h, x * 8:(x + w) * 8]
    rgb = pal[part]
    rgb[part == 0] = MAGENTA
    return rgb


def dump_decorations(files, ws, pal):
    dat = eobfmt.decorations(files[ws + ".DAT"])
    sheets = sorted(n[:-4] for n in files if n.endswith(".CPS") and n.startswith(ws) and n[len(ws):-4] in ("", "1", "2", "3"))
    for sheet in sheets:
        pic = picture(files, sheet + ".CPS")
        rows = []
        for rec in dat["decorations"]:
            cells = []
            for e in range(10):
                r = rec[e]
                if r == 0xFF:
                    cells.append(np.full((8, 8, 3), 40, dtype=np.uint8))
                else:
                    cells.append(cut(pic, dat["rects"][r], pal))
            rows.append(cells)
        flat = [c for row in rows for c in row]
        save(sheet_of(flat, 10), "decor", sheet + ".png")


def dump_pictures(files, where):
    base_pal = palette(files["EOBPAL.COL"])
    level_pals = {}
    for ws in WALL_SETS:
        level_pals.setdefault(where[ws + ".PAL"], []).append(ws)
    for name in sorted(files):
        if not (name.endswith(".CPS") or name.endswith(".CMP")):
            continue
        try:
            pic = picture(files, name)
        except Exception as e:  # noqa: BLE001
            print("skipped %s: %s" % (name, e))
            continue
        if pic.size != 64000:
            continue
        stem = name.rsplit(".", 1)[0]
        save(base_pal[pic], "pictures", stem + ".png")
        for ws in level_pals.get(where[name], []):
            save(palette(files[ws + ".PAL"])[pic], "pictures", "%s_%s.png" % (stem, ws))


def main():
    gamedir = sys.argv[1] if len(sys.argv) > 1 else GAMEDIR
    files, where = load_paks(gamedir)
    for ws in WALL_SETS:
        pal = dump_walls(files, ws)
        dump_decorations(files, ws, pal)
    dump_pictures(files, where)
    count = sum(len(f) for _, _, f in os.walk(OUT))
    print("wrote %d pictures to %s" % (count, os.path.relpath(OUT, ROOT)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
