"""Renders the art of Eye of the Beholder for the Sega CD (FCI/Sega 1994) to PNG: the CREDIT logo screens, the MAP file's
dungeon map pictures, and the VISUAL file's cutscenes (a scene's first frame, or a sequence of frames played from its script).

Reference work for the port: it shows how the Sega CD's formats are read, from its two programs (SPROG, the sub CPU's, runs at
8000h; MPROG, the main CPU's, at FF1000h), and the addresses in the comments are theirs. It reads the disc's files from
`final/Data/EOB/SegaCD/` (or the folder given) and writes under the reference's git-ignored `Work/segacd/`:

    py -3 -I Tools/segacd_art.py [--data DIR] [--out DIR] [what ...]

`what` is any of `credit`, `map`, `scenes` (each scene's first frame, and a text dump of its script), `frames:N` (scene N's frames,
N decimal or 0x hex; `frames:N:STEP:MAX` takes a frame every STEP 60 Hz frames, at most MAX of them; changed frames only). The
default is `credit map scenes frames:1 frames:0x35:10:600 frames:0x36` (the intro is 35h, then 36h: 17024h).

What is not drawn: the subtitles' text (the font), the map screen's labels and party marker, scene 0x36's zoom (opcode 22h, the
graphics ASIC), and the main CPU's command 6 (opcode 13h). Standard library only (the PNG is written with zlib).
"""

import os
import random
import unicodedata
import struct
import sys
import zlib

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, '..', '..', '..'))  # Tools -> EOBReference -> Reference -> the repository
DEFAULT_DATA = os.path.join(ROOT, 'final', 'Data', 'EOB', 'SegaCD')
DEFAULT_OUT = os.path.normpath(os.path.join(HERE, '..', 'Work', 'segacd'))

SPROG_BASE = 0x8000      # SPROG's load address (sub CPU program RAM)
MPROG_BASE = 0xFF1000    # MPROG's run address (main CPU work RAM)


# ---------------------------------------------------------------------------------------------------------------------------
# PNG

def write_png(path, width, height, rows):
    """rows: `height` sequences of width*3 RGB bytes."""
    raw = b''.join(b'\0' + bytes(r) for r in rows)

    def chunk(kind, data):
        return struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data) & 0xFFFFFFFF)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'wb') as f:
        f.write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', width, height, 8, 2, 0, 0, 0)) +
                chunk(b'IDAT', zlib.compress(raw, 6)) + chunk(b'IEND', b''))


def scale_rows(rows, width, factor):
    out = []
    for r in rows:
        s = bytearray()
        for x in range(width):
            s += r[x * 3:x * 3 + 3] * factor
        out.extend([s] * factor)
    return out


# ---------------------------------------------------------------------------------------------------------------------------
# The decompressor: SPROG 9FCCh (the block header) and A1C8h (the decoder). Used for CREDIT's screens (A960h) and MAP's pictures
# (28BB8h); VISUAL's scenes are not compressed.
#
# A block: +0 a little-endian word (always the length + 2; not read), +2 the little-endian length of the code that follows, +4
# the code, read until that length is used up. Each code byte b:
#   b < 80h        a copy from the output: offset = b << 4 | next >> 4 (11 bits), count = (next & 0Fh) + 2 bytes, from
#                  out - offset. Before the output's start, zeros are written instead. When the source overlaps the bytes
#                  being written (count > offset), the decoder copies `offset` bytes, then goes on from 800h bytes before the
#                  point where the copy started (A2B4h: lea -$800(a2),a2): reproduced as is.
#   80h-BFh        (b & 3Fh) + 1 literal bytes follow.
#   C0h-FFh        a fill: n = b & 7, or with bit 5 set (b & 7) << 8 | next; then a pattern of ((b >> 3) & 3) + 1 bytes,
#                  written n + 2 times.

def decompress(data, pos):
    clen = data[pos + 2] | data[pos + 3] << 8
    src = pos + 4
    end = src + clen
    out = bytearray()

    def at(a):  # a read before the output's start (only after the 800h step back) gives 0
        return out[a] if 0 <= a < len(out) else 0
    while src < end:
        b = data[src]
        src += 1
        if b & 0x80:
            if not b & 0x40:                                    # A1FCh: literals
                n = (b & 0x3F) + 1
                out += data[src:src + n]
                src += n
            else:                                               # A208h: fill with a 1- to 4-byte pattern
                n = b & 7
                if b & 0x20:
                    n = n << 8 | data[src]
                    src += 1
                k = ((b >> 3) & 3) + 1
                out += data[src:src + k] * (n + 2)
                src += k
        else:                                                   # A270h: a copy from the output
            nb = data[src]
            src += 1
            off = b << 4 | nb >> 4
            cnt = (nb & 0x0F) + 1                               # d2: the loop copies d2 + 1 bytes
            a2 = len(out) - off
            if a2 < 0:                                          # A294h: zeros while the source is before the start
                while True:
                    out.append(0)
                    a2 += 1
                    if a2 >= 0:
                        break
                    cnt -= 1
                    if cnt == 0:
                        break
            if len(out) < a2 + cnt + 1:                         # A2A6h: the source overlaps the destination
                cnt = (cnt - off) & 0xFFFF
                for _ in range(off):
                    out.append(at(a2))
                    a2 += 1
                a2 -= 0x800
            for _ in range(cnt + 1):
                out.append(at(a2))
                a2 += 1
    return bytes(out)


# ---------------------------------------------------------------------------------------------------------------------------
# Colours and tiles. A colour is a CRAM word, 0000 BBB0 GGG0 RRR0. A tile is 8 x 8 pixels at 4 bits, 32 bytes, rows of 4
# bytes, the high nibble the left pixel.

def rgb(word, level=0):
    """The colour of a CRAM word, faded by `level` (-8 black .. 0 .. +8 white) as MPROG FF209Ch/FF20CCh does."""
    out = []
    for shift in (1, 5, 9):
        c = ((word >> shift) & 7) + level
        c = 0 if c < 0 else 7 if c > 7 else c
        out.append(c * 255 // 7)
    return tuple(out)


class Programs:
    """The tables the art needs from SPROG and MPROG, read from the disc's files."""

    def __init__(self, folder):
        self.sprog = read(folder, 'SPROG')
        self.mprog = read(folder, 'MPROG')

    def sword(self, addr):
        return struct.unpack_from('>h', self.sprog, addr - SPROG_BASE)[0]

    def slong(self, addr):
        return struct.unpack_from('>I', self.sprog, addr - SPROG_BASE)[0]

    def mprog_palettes(self):
        """MPROG's palette table at FF4E2Ch: 16 CRAM words a palette. A palette line is loaded from it by number (display
        list opcode 1 and command 1, FF125Eh -> FF1ECEh); a scene puts its own palettes at numbers 1Fh-26h (opcode 14h)."""
        o = 0xFF4E2C - MPROG_BASE
        n = (0xFF55B0 - 0xFF4E2C) // 32
        return [list(struct.unpack_from('>16H', self.mprog, o + i * 32)) for i in range(n)]


def read(folder, name):
    with open(os.path.join(folder, name), 'rb') as f:
        return f.read()


def tile_pixels(data, offset):
    """The 64 colour indices of the tile at data[offset:offset+32], rows top to bottom."""
    t = data[offset:offset + 32]
    if len(t) < 32:
        t = t + bytes(32 - len(t))
    px = []
    for b in t:
        px.append(b >> 4)
        px.append(b & 15)
    return px


def tiles_to_rows(data, tw, th, palette, offset=0, transparent=None):
    """A picture of tw x th tiles stored row by row (tile index = ty * tw + tx), as RGB rows."""
    cols = [rgb(c) for c in palette]
    rows = [bytearray(tw * 8 * 3) for _ in range(th * 8)]
    for ty in range(th):
        for tx in range(tw):
            px = tile_pixels(data, offset + (ty * tw + tx) * 32)
            for y in range(8):
                r = rows[ty * 8 + y]
                for x in range(8):
                    c = px[y * 8 + x]
                    if transparent is not None and c == 0:
                        c3 = transparent
                    else:
                        c3 = cols[c]
                    i = (tx * 8 + x) * 3
                    r[i:i + 3] = bytes(c3)
    return rows


# ---------------------------------------------------------------------------------------------------------------------------
# CREDIT: the logos before the title (SPROG A9AEh). The file is loaded to A0000h, its first 10 longs are offsets (relocated,
# 8FA8h), entries 0-8 compressed blocks, entry 9 zero. A960h(n) decompresses entry n to 90000h and DMAs 8C00h bytes to VRAM 20h
# (tile 1): 1120 tiles, 40 x 28, a 320 x 224 picture in row-major tile order, shown on a plane whose name table counts the tiles
# row by row from 1 (display list opcode 4, (0,0,40,28) from tile 1). Palette line 0 is MPROG palette table[404B6h + 2n]
# (entries 1-7; entry 8, the title card, gets palette 0, A9AEh's end). The order shown: 1 to 7 (or 8 first, when A9AEh's
# argument is 0), each sliding in with alternate lines scrolled left and right (AE0Ch), then 8. Entry 0 is never shown by A9AEh.

def do_credit(folder, out, progs):
    data = read(folder, 'CREDIT')
    pals = progs.mprog_palettes()
    written = []
    for n in range(9):
        off = struct.unpack_from('>I', data, n * 4)[0]
        pic = decompress(data, off)
        assert len(pic) == 0x8C00, (n, len(pic))
        pal_index = 0 if n == 8 else progs.sword(0x404B6 + 2 * n)
        rows = tiles_to_rows(pic, 40, 28, pals[pal_index])
        path = os.path.join(out, 'credit', 'credit_%d.png' % n)
        write_png(path, 320, 224, rows)
        written.append(path)
    return written


# ---------------------------------------------------------------------------------------------------------------------------
# MAP: the map screen (SPROG 289B6h). The file is loaded to 86E00h; its first 20 longs are offsets (relocated), entries 15-19 zero.
#   entry 0 (40h)        uncompressed tiles DMA'd with entry 1's as one block: 5500h bytes from entry 0 to VRAM 20h (tile 1).
#                        Entry 0's three tiles (1-3) are the party and map item markers, sprites of one tile (2883Ch).
#   entry 1 (A0h)        the parchment, 26 x 26 tiles (208 x 208) from tile 4, plane B at cell (3,0), palette line 1 (MPROG
#                        palette 37h); name table row-major from 2004h.
#   entry 2              compressed: the picture shown for a floor whose map is not found (all walls hidden).
#   entries 3-14         compressed: the 12 levels' pictures. Each decompresses to 2420h bytes, 17 x 17 tiles (136 x 136),
#                        DMA'd to VRAM 5500h (tile 2A8h), plane A at cell (5,6), palette line 2 (MPROG palette 38h); name
#                        table row-major from 42A8h (28BB8h). Colour 0 is transparent: the parchment shows through.
# A cell (x, y) of the level is at picture pixel (8 + 4x, 8 + 4y), screen (48 + 4x, 56 + 4y): the markers' sprites are put at
# x*4+30h, y*4+38h (2883Ch), the main CPU adding the hardware's 128 (FF21C8h).

def do_map(folder, out, progs):
    data = read(folder, 'MAP')
    ptr = [struct.unpack_from('>I', data, i * 4)[0] for i in range(20)]
    pals = progs.mprog_palettes()
    p1 = [rgb(c) for c in pals[0x37]]
    p2 = [rgb(c) for c in pals[0x38]]
    written = []

    def indices(tiles, tw, th):
        g = [[0] * (tw * 8) for _ in range(th * 8)]
        for t in range(tw * th):
            px = tile_pixels(tiles, t * 32)
            ty, tx = divmod(t, tw)
            for y in range(8):
                g[ty * 8 + y][tx * 8:tx * 8 + 8] = px[y * 8:y * 8 + 8]
        return g

    # the markers (tiles 1-3) and the parchment
    marks = tiles_to_rows(data, 3, 1, pals[0x37], offset=ptr[0])
    write_png(os.path.join(out, 'map', 'map_markers.png'), 96, 32, scale_rows(marks, 24, 4))
    written.append(os.path.join(out, 'map', 'map_markers.png'))
    frame = indices(data[ptr[1]:], 26, 26)
    rows = [bytearray(b''.join(bytes(p1[c]) for c in r)) for r in frame]
    write_png(os.path.join(out, 'map', 'map_parchment.png'), 208, 208, rows)
    written.append(os.path.join(out, 'map', 'map_parchment.png'))

    for entry in range(2, 15):
        pic = decompress(data, ptr[entry])
        assert len(pic) == 0x2420, (entry, len(pic))
        name = 'blank' if entry == 2 else 'level%02d' % (entry - 2)
        g = indices(pic, 17, 17)
        # the picture alone, colour 0 shown black
        rows = [bytearray(b''.join(bytes(p2[c] if c else (0, 0, 0)) for c in r)) for r in g]
        path = os.path.join(out, 'map', 'map_%s.png' % name)
        write_png(path, 136, 136, rows)
        written.append(path)
        # the screen as shown: 320 x 224, parchment (plane B) at (24,0), the picture (plane A) over it at (40,48)
        scr = [[(0, 0, 0)] * 320 for _ in range(224)]
        for y in range(208):
            for x in range(208):
                c = frame[y][x]
                if c:
                    scr[y][24 + x] = p1[c]
        for y in range(136):
            for x in range(136):
                c = g[y][x]
                if c:
                    scr[48 + y][40 + x] = p2[c]
        rows = [bytearray(b''.join(bytes(p) for p in r)) for r in scr]
        path = os.path.join(out, 'map', 'mapscreen_%s.png' % name)
        write_png(path, 640, 448, scale_rows(rows, 320, 2))
        written.append(path)
    return written


# ---------------------------------------------------------------------------------------------------------------------------
# VISUAL: the cutscenes. 56 slots, numbered 1-38h; slot n's size is the long at 42B94h + 4n (3C000h, but 35h: 34000h and
# 36h: 24000h), its offset the sum of the earlier sizes (16FF8h). A scene is loaded to Word RAM (80000h, the main CPU's 200000h).
# Its header, four longs relative to its start (175A6h relocates them):
#   +0  the palettes: CRAM words, 16 a palette, up to +4; opcode 14h (display list) copies 8 of them (100h bytes) into MPROG's
#       palette table at numbers 1Fh-26h, clearing each one's colour 0 (FF2C3Ah)
#   +4  the cel table, 8 bytes a cel until a word FFFFh: a long offset from +8's block, a word width and a word height in
#       tiles; copied to 2DA34h (800 bytes) and relocated (8FBEh)
#   +8  the cels' tiles, uncompressed, row-major (a name table counts them row by row; a sprite reads them column by column)
#   +C  the script.
# The script: records of words, (length in bytes, tick, opcode, arguments...), until a length of 0; run by 17260h, which takes
# each tick's records together once the timer (SP 6046h: the word 763Eh, counted by the level 2 interrupt, each of the main
# CPU's vertical blanks, so 60 Hz) reaches the tick, through the 40 handlers at 42AF4h.

SCENE_SIZES_ADDR = 0x42B94
HANDLERS_ADDR = 0x42AF4
VOICE_TRACKS_ADDR = 0x42C78   # word per scene number: the CD track opcode 24h seeks (0: none)
TALK_SEQ_ADDR = 0x42CF0       # 7 rows of 12 words: (frame, frames to hold) pairs, ended by frame -1 (18126h)
TWINKLE_ADDR = (0x42D98, 0x42DD6, 0x42DF2)

OPNAMES = {
    0x00: 'define cel (slot=cel, flag, tile, x, y, plane|sprite size)',
    0x01: 'name table: cel',
    0x02: 'DMA: cel tiles',
    0x03: 'name table: rect row-major (x,y,w,h,plane,tile)',
    0x04: 'name table: rect column-major (x,y,w,h,plane,tile)',
    0x05: 'name table: fill (x,y,w,h,plane,entry)',
    0x06: 'nothing',
    0x07: 'sprite at cel (sprite, cel)',
    0x08: 'sprite hide',
    0x09: 'subtitle (Japanese)',
    0x0A: 'fade in all (speed), waits',
    0x0B: 'fade out all (speed), waits',
    0x0C: 'fade in all (speed), waits (DL 16h)',
    0x0D: 'fade to white all (speed), waits (DL 17h)',
    0x0E: 'palette line <- scene palette (line, n)',
    0x0F: 'V scroll A,B (target,step,delay)x2',
    0x10: 'H scroll A,B (target,step,delay)x2',
    0x11: 'fade one line (line, level, speed)',
    0x12: 'sprite cel at (sprite, cel, x, y)',
    0x13: 'main command 6 (name table from a list)',
    0x14: 'DMA: cels (first, count)',
    0x15: 'name table: cels (first, count)',
    0x16: 'sprites at cels (sprite, cel, count)',
    0x17: 'sprite (n, tile, x, y, size)',
    0x18: 'name table: cel at (cel, x, y)',
    0x19: 'wait for the fades',
    0x1A: 'sprites: hide all',
    0x1B: 'sprites: group to (n, count, x, y)',
    0x1C: 'sprites: group by (n, count, dx, dy)',
    0x1D: 'sprite: tile and move (n, tile, dx, dy)',
    0x1E: 'voice: start (CD pause off)',
    0x1F: 'twinkle sprites on/off',
    0x20: 'talk frame (n, cel, mode) / 100: set',
    0x21: 'talk animation on/off',
    0x22: 'zoom effect (graphics ASIC)',
    0x23: 'CD audio fade out',
    0x24: 'voice: seek track, paused; timer = 0',
    0x25: 'subtitle (English)',
    0x26: 'palettes: reload from scene palette n',
    0x27: 'sound effect',
}


def scene_offset(progs, n):
    return sum(progs.slong(SCENE_SIZES_ADDR + 4 * k) for k in range(n))


def load_scene(visual, progs, n):
    start = scene_offset(progs, n)
    size = progs.slong(SCENE_SIZES_ADDR + 4 * n)
    blob = visual[start:start + size]
    hdr = struct.unpack_from('>4I', blob, 0)
    cels = []
    t = hdr[1]
    while struct.unpack_from('>H', blob, t)[0] != 0xFFFF:
        off, w, h = struct.unpack_from('>IHH', blob, t)
        cels.append((hdr[2] + off, w, h))
        t += 8
    script = []
    p = hdr[3]
    while True:
        ln = struct.unpack_from('>H', blob, p)[0]
        if ln == 0:
            break
        words = struct.unpack_from('>%dH' % (ln // 2), blob, p)
        script.append((p, words[1], words[2], words[3:]))
        p += ln
    return {'n': n, 'offset': start, 'blob': blob, 'hdr': hdr, 'cels': cels, 'script': script, 'end': p + 2}


def sjis_text(args):
    b = b''.join(struct.pack('>H', a) for a in args)
    b = b.split(b'\0')[0]
    # the English is in full-width letters (8260h..): shown here as ASCII
    return unicodedata.normalize('NFKC', b.decode('shift_jis', 'replace'))


def s16(v):
    return v - 0x10000 if v & 0x8000 else v


def dump_script(scene, path, progs):
    lines = ['VISUAL scene %02Xh (%d): offset %06Xh, header %s; %d palettes, %d cels; voice track %d' % (
        scene['n'], scene['n'], scene['offset'], ' '.join('%X' % h for h in scene['hdr']),
        (scene['hdr'][1] - scene['hdr'][0]) // 32, len(scene['cels']), progs.sword(VOICE_TRACKS_ADDR + 2 * scene['n']))]
    for i, (off, w, h) in enumerate(scene['cels']):
        lines.append('  cel %2d: data %05Xh, %2d x %2d tiles' % (i, off, w, h))
    lines.append('script (offset, tick, opcode, arguments):')
    for off, tick, op, args in scene['script']:
        if op in (0x09, 0x25):
            a = sjis_text(args)
        else:
            a = ' '.join(str(s16(x)) if -16 <= s16(x) < 0 else '%X' % x for x in args)
        lines.append('  %05X %6d  %02X  %-44s %s' % (off, tick, op, OPNAMES.get(op, '?'), a))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines) + '\n')


class VDP:
    """The screen as MPROG keeps it: VRAM, 4 palette lines with a fade level each, the scroll channels, the sprite list.
    Planes as MPROG's init sets them (FF1966h, table FF3F44h): A at C000h, B at E000h, window F000h, 64 x 64 cells, H40, sprites
    at DC00h, full-screen scrolling; a name table write's `plane` 0 is C000h, 1 E000h, 2 F000h (FF1622h)."""

    PLANE_BASE = (0xC000, 0xE000, 0xF000)

    def __init__(self, palettes):
        self.vram = bytearray(0x10000)
        self.pal_table = [list(p) for p in palettes]      # MPROG's palette table (FF4E2Ch)
        self.lines = [[0] * 16 for _ in range(4)]           # base palette lines (FF55B0h)
        # fade channels per line (FF56B0h, 10 bytes each): level, target, step, delay, counter
        self.fade = [[-8, -8, 0, 0, 0] for _ in range(4)]
        # scroll channels (FF4D20h): V A, V B, H A, H B; cur, target, step, delay, counter
        self.scroll = [[0, 0, 0, 0, 0] for _ in range(4)]
        self.sprites = [[0x4000, 0, 0, 0] for _ in range(80)]   # FF5B22h: x, y, tile, size; x 4000h hidden
        self.window_top = 224
        self.cache = {}

    # -- display list operations (MPROG's table FF5E42h) --
    def name_rect(self, x, y, w, h, plane, tile, mode):
        """Opcode 4 (row-major counting, FF15FEh), 0Eh (column-major counting, FF160Ah), 5 (one entry, FF1616h)."""
        if y & 0x8000:                                     # FF12E8h: bit 15 of y selects plane 1
            y &= 0x7FFF
            plane = 1
        base = self.PLANE_BASE[2 if plane == 2 else 1 if plane else 0]
        for j in range(h):
            for i in range(w):
                if mode == 'row':
                    e = tile + j * w + i
                elif mode == 'col':
                    e = tile + i * h + j
                else:
                    e = tile
                a = (base + ((y + j) * 64 + (x + i)) * 2) & 0xFFFF
                struct.pack_into('>H', self.vram, a, e & 0xFFFF)

    def dma(self, src, src_off, dest, length):
        for k in range(0, length, 2):
            a = (dest + k) & 0xFFFF
            self.vram[a:a + 2] = src[src_off + k:src_off + k + 2].ljust(2, b'\0')
        self.cache.clear()

    def set_line(self, line, index):                       # command 1 / opcode 1: FF1ECEh
        self.lines[line] = list(self.pal_table[index])

    def start_fade(self, line, target, speed):              # FF1F6Ch
        f = self.fade[line]
        f[2] = 1 if target > f[0] else -1
        f[1] = target
        f[3] = speed
        f[4] = speed

    def fades_done(self):
        return all(f[0] == f[1] for f in self.fade)

    def set_scroll(self, ch, target, step, delay):          # FF2AF8h / FF2B56h
        if step:
            c = self.scroll[ch]
            c[1] = s16(target)
            c[2] = s16(step)
            c[3] = delay
            c[4] = delay

    def frame(self):
        """The vertical blank's steps: scroll channels (FF1B5Ah) and fades (FF1E94h)."""
        for c in self.scroll + self.fade:
            if c[0] == c[1]:
                continue
            if c[3] == 0:
                c[0] = c[1]
                continue
            c[4] -= 1
            if c[4] == 0:
                c[0] += c[2]
                c[4] = c[3]

    # -- drawing --
    def tile(self, t):
        px = self.cache.get(t)
        if px is None:
            px = self.cache[t] = tile_pixels(self.vram, (t & 0x7FF) * 32)
        return px

    def plane_row(self, base, y, hs, vs, out):
        """One screen row of a plane: out[x] = (priority, line*16 + colour) or None for transparent."""
        py = (y + vs) & 511                                 # a plane is 64 x 64 cells, 512 x 512 pixels
        row = (py >> 3) & 63
        ty = py & 7
        left = (-hs) & 511                                  # the plane's x at screen x 0
        for cx in range(41):
            px0 = cx * 8 - (left & 7)
            col = ((left >> 3) + cx) & 63
            e = struct.unpack_from('>H', self.vram, base + (row * 64 + col) * 2)[0]
            pix = self.tile(e & 0x7FF)
            r = 7 - ty if e & 0x1000 else ty
            pr = e >> 15
            pl = (e >> 13) & 3
            for k in range(8):
                x = px0 + k
                if 0 <= x < 320:
                    c = pix[r * 8 + (7 - k if e & 0x0800 else k)]
                    out[x] = (pr, pl * 16 + c) if c else None

    def render(self):
        cram = [rgb(self.lines[l][c], self.fade[l][0]) for l in range(4) for c in range(16)]
        backdrop = cram[0]
        vA, vB, hA, hB = (c[0] for c in self.scroll)
        # the sprites, first in the list drawn on top (FF2C68h adds them in order)
        spr_rows = [[None] * 320 for _ in range(224)]
        for x, y, t, size in self.sprites:
            if x == 0x4000:
                continue
            x, y = s16(x), s16(y)
            w = ((size >> 2) & 3) + 1
            h = (size & 3) + 1
            pr = t >> 15
            pl = (t >> 13) & 3
            for sx in range(w):
                for sy in range(h):
                    cx = w - 1 - sx if t & 0x0800 else sx
                    cy = h - 1 - sy if t & 0x1000 else sy
                    pix = self.tile(((t & 0x7FF) + cx * h + cy) & 0x7FF)
                    for yy in range(8):
                        Y = y + sy * 8 + yy
                        if not 0 <= Y < 224:
                            continue
                        rr = 7 - yy if t & 0x1000 else yy
                        srow = spr_rows[Y]
                        for xx in range(8):
                            X = x + sx * 8 + xx
                            if 0 <= X < 320 and srow[X] is None:
                                c = pix[rr * 8 + (7 - xx if t & 0x0800 else xx)]
                                if c:
                                    srow[X] = (pr, pl * 16 + c)
        rows = []
        a = [None] * 320
        b = [None] * 320
        for y in range(224):
            self.plane_row(0xE000, y, hB, vB, b)
            if y >= self.window_top:
                self.plane_row(0xF000, y, 0, 0, a)
            else:
                self.plane_row(0xC000, y, hA, vA, a)
            s = spr_rows[y]
            out = bytearray(320 * 3)
            for x in range(320):
                pa, pb, ps = a[x], b[x], s[x]
                c = None
                # priority: high sprite, high A, high B, low sprite, low A, low B, backdrop
                for want in (1, 0):
                    if ps and ps[0] == want:
                        c = ps[1]
                    elif pa and pa[0] == want:
                        c = pa[1]
                    elif pb and pb[0] == want:
                        c = pb[1]
                    if c is not None:
                        break
                out[x * 3:x * 3 + 3] = bytes(cram[c] if c is not None else backdrop)
            rows.append(out)
        return rows


class ScenePlayer:
    """Plays a scene's script as 17260h does, on a VDP, frame by frame."""

    def __init__(self, scene, progs, seed=1):
        self.s = scene
        self.p = progs
        self.blob = scene['blob']
        self.vdp = VDP(progs.mprog_palettes())
        self.rand = random.Random(seed)       # FUN_9114 (the game's random numbers) stands in for this
        self.slots = {}
        self.pc = 0
        self.timer = 0
        self.frame_no = 0
        self.blocked = False                  # the main CPU busy in a fade that waits (FF1F92h)
        self.talk = False
        self.talk_frames = {}
        self.talk_mode = 0
        self.talk_seq = 0
        self.talk_pos = 0
        self.talk_wait = 0
        self.twinkle = False
        self.twinkle_wait = 0
        self.events = []
        self.setup()

    def setup(self):
        v = self.vdp
        n = self.s['n']
        # 1735Ch: window from row 18 (y 144), or row 23 (y 184) for the intro (35h, 36h); FF2BD0h fills tiles 6C2h-6D1h
        # with colour 14 for its background
        v.window_top = 184 if n in (0x35, 0x36) else 144
        for k in range(0x200):
            v.vram[0xD840 + k] = 0xEE
        # 17024h: the window filled with 6C2h (priority, line 3), planes A and B cleared, the subtitle box (38 x 6, from
        # tile 51Ch, priority, line 3) at row 20 (22 for the intro), its tiles cleared to colour 14 (257A2h, 44258h)
        v.name_rect(0, 0, 40, 28, 2, 0xE6C2, 'fill')
        v.name_rect(0, 0, 64, 42, 0, 0, 'fill')
        v.name_rect(0, 0, 64, 28, 1, 0, 'fill')
        v.name_rect(1, 0x16 if n in (0x35, 0x36) else 0x14, 38, 6, 2, 0xE51C, 'row')
        for k in range(38 * 6 * 32):
            v.vram[0x51C * 32 + k] = 0xEE
        # 175A6h: the scene's palettes into MPROG's table at 1Fh-26h (opcode 14h)
        self.load_palettes(0)
        # 17024h: lines 0, 1 and 3 from palettes 1Fh, 20h and 1Eh (1Eh is MPROG's own, the subtitles')
        v.set_line(0, 0x1F)
        v.set_line(1, 0x20)
        v.set_line(3, 0x1E)
        v.cache.clear()

    def load_palettes(self, first):                          # opcode 14h, FF2C3Ah
        base = self.s['hdr'][0] + first * 32
        for i in range(8):
            words = list(struct.unpack_from('>16H', self.blob, base + i * 32))
            words[0] = 0
            self.vdp.pal_table[0x1F + i] = words

    # -- the cels (slots at 39ED0h, 12h bytes each) --
    def slot(self, i):
        return self.slots.get(i, {'tile': 0, 'x': 0, 'y': 0, 'plane': 0, 'w': 0, 'h': 0, 'src': 0})

    def draw_slot(self, i, x=None, y=None):                 # 17724h, 17794h
        c = self.slot(i)
        self.vdp.name_rect(c['x'] if x is None else x, c['y'] if y is None else y, c['w'], c['h'], c['plane'], c['tile'],
                           'row')

    def dma_slot(self, i):                                  # 1787Eh
        c = self.slot(i)
        self.vdp.dma(self.blob, c['src'], (c['tile'] & 0x7FF) << 5, c['w'] * c['h'] * 32)

    def sprite(self, n, x, y, tile, size):                  # display list opcode 13h, FF2C98h
        if 0 <= n < 80:
            self.vdp.sprites[n] = [x & 0xFFFF, y & 0xFFFF, tile, size]

    def run_op(self, op, a):
        v = self.vdp
        A = list(a) + [0] * 8
        if op == 0x00:                                      # 17616h
            i = A[0]
            cel = self.s['cels'][i] if i < len(self.s['cels']) else (0, 0, 0)
            t = s16(A[2])
            if t == -1:
                p = self.slot(i - 1)
                t = p['tile'] + p['w'] * p['h']
            elif t == -2:
                t = self.slot(i - 1)['tile']
            self.slots[i] = {'tile': t & 0xFFFF, 'x': A[3], 'y': A[4], 'plane': A[5], 'src': cel[0], 'w': cel[1],
                             'h': cel[2]}
        elif op == 0x01:
            self.draw_slot(A[0])
        elif op == 0x02:
            self.dma_slot(A[0])
        elif op == 0x03:
            v.name_rect(A[0], A[1], A[2], A[3], A[4], A[5], 'row')
        elif op == 0x04:
            v.name_rect(A[0], A[1], A[2], A[3], A[4], A[5], 'col')
        elif op == 0x05:
            v.name_rect(A[0], A[1], A[2], A[3], A[4], A[5], 'fill')
        elif op == 0x07:                                    # 17A6Eh
            c = self.slot(A[1])
            self.sprite(A[0], c['x'] << 3, c['y'] << 3, c['tile'], c['plane'])
        elif op == 0x08:                                    # 17BD2h
            self.sprite(A[0], 0x4000, 0, 0, 0)
        elif op in (0x0A, 0x0C):                            # 17D7Ah (command 2), 17DC2h (opcode 16h): FF1F08h
            for l in range(4):
                v.start_fade(l, 0, A[0])
            self.blocked = True
        elif op == 0x0B:                                    # 17D9Eh (command 3): FF1F16h
            for l in range(4):
                v.start_fade(l, -8, A[0])
            self.blocked = True
        elif op == 0x0D:                                    # 17DD6h (opcode 17h): FF1F24h
            for l in range(4):
                v.start_fade(l, 8, A[0])
            self.blocked = True
        elif op == 0x0E:                                    # 17DEAh (command 1)
            v.set_line(A[0] & 3, (A[1] + 0x1F) & 0xFF)
        elif op == 0x0F:                                    # 17E1Ah: opcode 18h, vertical scroll of A and B
            v.set_scroll(0, A[0], A[1], A[2])
            v.set_scroll(1, A[3], A[4], A[5])
        elif op == 0x10:                                    # 17E58h: opcode 19h, horizontal scroll of A and B
            v.set_scroll(2, A[0], A[1], A[2])
            v.set_scroll(3, A[3], A[4], A[5])
        elif op == 0x11:                                    # 17E96h: opcode 1Ah, FF2AA0h
            if A[0] < 4:
                v.start_fade(A[0], s16(A[1]), A[2])
        elif op == 0x12:                                    # 17B48h
            c = self.slot(A[1])
            self.sprite(A[0], s16(A[2]), s16(A[3]), c['tile'], c['plane'])
        elif op == 0x14:                                    # 178E2h
            for k in range(A[1]):
                self.dma_slot(A[0] + k)
        elif op == 0x15:                                    # 177FCh
            for k in range(A[1]):
                self.draw_slot(A[0] + k)
        elif op == 0x16:                                    # 17AD2h
            for k in range(A[2]):
                c = self.slot(A[1] + k)
                self.sprite(A[0] + k, c['x'] << 3, c['y'] << 3, c['tile'], c['plane'])
        elif op == 0x17:                                    # 17B9Ch
            self.sprite(A[0], s16(A[2]), s16(A[3]), A[1], A[4])
        elif op == 0x18:                                    # 17794h
            self.draw_slot(A[0], A[1], A[2])
        elif op == 0x19:                                    # 17EBCh: opcode 1Fh, FF1F92h
            self.blocked = True
        elif op == 0x1A:                                    # 17BF2h: opcode 12h, FF2CF6h
            for k in range(80):
                v.sprites[k] = [0x4000, 0, 0, 0]
        elif op == 0x1B:                                    # 17BFEh: opcode 20h, FF2D1Ah
            n, cnt = A[0], A[1]
            x0, y0 = v.sprites[n][0], v.sprites[n][1]
            for k in range(n, min(80, n + cnt)):
                v.sprites[k][0] = (v.sprites[k][0] - x0 + A[2]) & 0xFFFF
                v.sprites[k][1] = (v.sprites[k][1] - y0 + A[3]) & 0xFFFF
        elif op == 0x1C:                                    # 17C2Ch: opcode 21h, FF2D62h
            for k in range(A[0], min(80, A[0] + A[1])):
                v.sprites[k][0] = (v.sprites[k][0] + A[2]) & 0xFFFF
                v.sprites[k][1] = (v.sprites[k][1] + A[3]) & 0xFFFF
        elif op == 0x1D:                                    # 17C5Ah: opcode 22h, FF2CC4h
            sp = v.sprites[A[0]]
            sp[2] = A[1]
            sp[0] = (sp[0] + A[2]) & 0xFFFF
            sp[1] = (sp[1] + A[3]) & 0xFFFF
        elif op == 0x1F:                                    # 182A8h
            self.twinkle = bool(A[0])
            self.twinkle_wait = 0
        elif op == 0x20:                                    # 182BAh
            if A[0] == 100:
                self.talk_mode = A[1]
            else:
                self.talk_frames[A[0]] = (A[1], A[2])
        elif op == 0x21:                                    # 182F0h
            self.talk = bool(A[0])
            self.talk_wait = 0
            if not self.talk:
                self.talk_show(0)
        elif op == 0x24:                                    # 17EE4h: seek, then the timer is reset (914Eh)
            self.timer = 0
        elif op == 0x26:                                    # 18314h
            self.load_palettes(A[0])
        elif op in (0x09, 0x25):
            self.events.append((self.frame_no, op, sjis_text(a)))
        # 06h nothing; 13h, 22h not drawn; 1Eh, 23h, 27h sound

    def talk_show(self, frame):                             # 181C8h
        cel, mode = self.talk_frames.get(frame, (None, 0))
        if cel is None:
            return
        if mode == 0:
            self.draw_slot(cel)
        else:
            self.dma_slot(cel)

    def talk_step(self):                                    # 18126h, once a frame
        self.talk_wait -= 1
        if self.talk_wait > 0:
            return
        for _ in range(64):
            if self.talk_wait != -1:
                row = TALK_SEQ_ADDR + self.talk_seq * 0x18 + self.talk_pos * 2
                self.talk_wait = self.p.sword(row + 2)
                frame = self.p.sword(row)
                self.talk_pos += 2
                if frame != -1:
                    self.talk_show(frame)
                    return
            else:
                self.talk_wait = 0
            self.talk_seq = self.rand.randrange(3) + 4 if self.talk_mode == 2 else self.rand.randrange(4)
            self.talk_pos = 0

    def twinkle_step(self):                                 # 1805Eh: every 5 frames, 5 sprites at random places
        self.twinkle_wait -= 1
        if self.twinkle_wait >= 1:
            return
        self.twinkle_wait = 5
        for _ in range(5):
            r = self.rand.randrange(0x1F)
            k = self.p.sword(TWINKLE_ADDR[0] + 2 * r)
            c = self.slot(r + 10)
            self.sprite(k + 3, self.p.sword(TWINKLE_ADDR[1] + 2 * k) - 0x50, self.p.sword(TWINKLE_ADDR[2] + 2 * k) + 0x20,
                        c['tile'], c['plane'])

    def done(self):
        return self.pc >= len(self.s['script'])

    def step(self):
        """One 60 Hz frame: the script's due records (unless the main CPU is in a waiting fade), the per-frame animations,
        then the vertical blank."""
        sc = self.s['script']
        if self.blocked and self.vdp.fades_done():
            self.blocked = False
        ran = False
        # A fade that waits holds the rest until it ends, those of its own tick too: the main CPU's wait is inside the record's
        # routine (17D9Eh). The intro's 0Bh at tick 900 fades the picture out before its tick's next records put up the next one
        while not self.blocked and self.pc < len(sc) and sc[self.pc][1] <= self.timer:
            self.run_op(sc[self.pc][2], sc[self.pc][3])
            self.pc += 1
            ran = True
        if self.twinkle:
            self.twinkle_step()
        if self.talk:
            self.talk_step()
        self.vdp.frame()
        self.timer += 1
        self.frame_no += 1
        return ran


def first_frame(scene, progs):
    """The scene's first picture: the first frame, in its first 15 seconds, at which no fade is under way and the most of
    palette lines 0-2 are at full brightness."""
    pl = ScenePlayer(scene, progs)
    best, best_frame = -1, 0
    for _ in range(900):
        pl.step()
        if pl.blocked or not pl.vdp.fades_done():
            continue
        lit = sum(1 for f in pl.vdp.fade[:3] if f[0] == 0)
        if lit > best:
            best, best_frame = lit, pl.frame_no
            if lit == 3:
                break
    pl = ScenePlayer(scene, progs)
    while pl.frame_no < best_frame:
        pl.step()
    return pl.vdp.render()


def do_scenes(folder, out, progs):
    visual = read(folder, 'VISUAL')
    written = []
    first = {}
    for n in range(1, 0x39):
        sc = load_scene(visual, progs, n)
        key = sc['blob'][:sc['end']]
        path_txt = os.path.join(out, 'scenes', 'scene_%02X.txt' % n)
        dump_script(sc, path_txt, progs)
        written.append(path_txt)
        if key in first:
            continue                                        # a copy of an earlier slot (17, 26, 29-31, 45-52: scene 3)
        first[key] = n
        rows = first_frame(sc, progs)
        path = os.path.join(out, 'scenes', 'scene_%02X.png' % n)
        write_png(path, 320, 224, rows)
        written.append(path)
    return written


def do_frames(folder, out, progs, n, step=6, limit=300):
    visual = read(folder, 'VISUAL')
    sc = load_scene(visual, progs, n)
    pl = ScenePlayer(sc, progs)
    written = []
    last = None
    folder_out = os.path.join(out, 'frames_%02X' % n)
    while not pl.done() and len(written) < limit and pl.frame_no < 60 * 60 * 3:
        pl.step()
        if pl.frame_no % step:
            continue
        rows = pl.vdp.render()
        h = zlib.crc32(b''.join(rows))
        if h == last:
            continue
        last = h
        path = os.path.join(folder_out, 'f%05d.png' % pl.frame_no)
        write_png(path, 320, 224, rows)
        written.append(path)
    os.makedirs(folder_out, exist_ok=True)
    os.makedirs(folder_out, exist_ok=True)
    with open(os.path.join(folder_out, 'subtitles.txt'), 'w', encoding='utf-8') as f:
        for fr, op, text in pl.events:
            f.write('%6d %s %s\n' % (fr, 'EN' if op == 0x25 else 'JP', text))
    return written


def main(argv):
    data, out, what = DEFAULT_DATA, DEFAULT_OUT, []
    it = iter(argv)
    for a in it:
        if a == '--data':
            data = next(it)
        elif a == '--out':
            out = next(it)
        else:
            what.append(a)
    if not what:
        what = ['credit', 'map', 'scenes', 'frames:1', 'frames:0x35:10:600', 'frames:0x36']
    progs = Programs(data)
    total = 0
    for w in what:
        if w == 'credit':
            r = do_credit(data, out, progs)
        elif w == 'map':
            r = do_map(data, out, progs)
        elif w == 'scenes':
            r = do_scenes(data, out, progs)
        elif w.startswith('frames:'):
            parts = w.split(':')[1:]
            n = int(parts[0], 0)
            step = int(parts[1]) if len(parts) > 1 else 6
            limit = int(parts[2]) if len(parts) > 2 else 300
            r = do_frames(data, out, progs, n, step, limit)
        else:
            print('unknown:', w)
            return 1
        print('%s: %d files' % (w, len(r)))
        total += len(r)
    print('written under', out)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
