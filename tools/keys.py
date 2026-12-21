"""Tekstury kluczy skrzynek (tripwire_hook + CMD 3001-3005) i luckyblocka (podmienia teksture gabki).

Klucze 32x32: grot (obrecz) z kamieniem w kolorze skrzynki, trzon i zabki.
Uruchom: python3 tools/keys.py (potem ./build.sh).
"""
import math, pathlib
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
ITEM = ROOT / "pack/assets/flashcube/textures/item"
BLOCK = ROOT / "pack/assets/minecraft/textures/block"
ITEM.mkdir(parents=True, exist_ok=True)
BLOCK.mkdir(parents=True, exist_ok=True)
N = 32

def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))

def shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c)

def key(name, metal, gem, gem2, symbol):
    img = Image.new("RGBA", (N, N), (0, 0, 0, 0))
    px = img.load()
    dark = shade(metal, 0.45)
    hi = mix(metal, (255, 255, 255), 0.55)
    # Klucz po skosie: obrecz w lewym gornym rogu, trzon do prawego dolnego.
    cx, cy, r_out, r_in = 10.5, 10.5, 8.6, 4.6
    def put(x, y, c):
        if 0 <= x < N and 0 <= y < N:
            px[x, y] = c + (255,)
    # trzon (skos) z zabkami
    for t in range(0, 17):
        x, y = 15 + t, 15 + t
        for w in (-1, 0, 1):
            put(x + w, y - w, metal if w == 0 else (hi if w < 0 else dark))
        put(x + 2, y - 2, dark) if t % 2 == 0 else None
    for (tx, ty) in ((24, 26), (25, 27), (27, 23), (28, 24), (22, 28), (21, 29)):
        put(tx, ty, metal)
        put(tx + 1, ty + 1, dark)
    # obrecz
    for y in range(N):
        for x in range(N):
            d = math.hypot(x + 0.5 - cx, y + 0.5 - cy)
            if r_in <= d <= r_out:
                ang = math.atan2(y + 0.5 - cy, x + 0.5 - cx)
                light = 0.75 + 0.45 * math.cos(ang + 2.3)  # swiatlo z lewej gory
                c = shade(metal, light)
                if d > r_out - 1.0 or d < r_in + 0.8:
                    c = shade(c, 0.6)
                put(x, y, c)
            elif d < r_in:
                # kamien w srodku obreczy: gradient + odblask
                t = min(1.0, d / r_in)
                c = mix(gem2, gem, t)
                put(x, y, c)
    # symbol na kamieniu (5x5, wycentrowany)
    for j, row in enumerate(symbol):
        for i, ch in enumerate(row):
            if ch == "#":
                put(int(cx) - 2 + i, int(cy) - 2 + j, (255, 255, 255))
            elif ch == "+":
                put(int(cx) - 2 + i, int(cy) - 2 + j, mix(gem, (255, 255, 255), 0.5))
    # odblask
    put(int(cx) - 3, int(cy) - 3, mix(gem2, (255, 255, 255), 0.8))
    # obrys calego klucza (ciemny kontur)
    out = img.copy()
    op = out.load()
    for y in range(N):
        for x in range(N):
            if px[x, y][3] == 0:
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < N and 0 <= ny < N and px[nx, ny][3]:
                        op[x, y] = shade(metal, 0.25) + (255,)
                        break
    out.save(ITEM / f"key_{name}.png")
    return out

STAR = [".+#+.", "+###+", "#####", "+###+", ".+#+."]
BOLT = ["..##.", ".##..", "####.", "..##.", ".##.."]
DIAM = ["..#..", ".###.", "#####", ".###.", "..#.."]
MASK = [".....", "##.##", "#####", ".#.#.", "....."]
MOON = [".##..", "##...", "##...", "##...", ".##.."]

keys = {
    "epicbox": key("epicbox", rgb("B9B6C8"), rgb("9B30FF"), rgb("E3B5FF"), DIAM),
    "starbox": key("starbox", rgb("E8B830"), rgb("FFB000"), rgb("FFF3A0"), STAR),
    "flashbox": key("flashbox", rgb("3FE0FF"), rgb("FFE600"), rgb("FFFFFF"), BOLT),
    "kostiumy": key("kostiumy", rgb("F0A8C8"), rgb("FF3F8E"), rgb("FFD1E6"), MASK),
    "afk": key("afk", rgb("8FA8B8"), rgb("1FB86B"), rgb("B8FFD8"), MOON),
}

# Luckyblock: zolty blok z "?" i ramka (podmienia gabke - item i postawiony blok).
QM = [
    "..######..",
    ".########.",
    "###....###",
    "###....###",
    ".....####.",
    "....####..",
    "....###...",
    "..........",
    "....###...",
    "....###...",
]
img = Image.new("RGBA", (N, N))
px = img.load()
for y in range(N):
    for x in range(N):
        edge = min(x, y, N - 1 - x, N - 1 - y)
        t = (x + y) / (2 * N)
        base = mix(rgb("FFE259"), rgb("FFA200"), t)
        if edge == 0:
            c = rgb("7A4A00")
        elif edge == 1:
            c = mix(base, (255, 255, 255), 0.45) if x < N - 2 and y < N - 2 and (x == 1 or y == 1) else shade(base, 0.7)
        elif edge in (2, 3) and (x + y) % 6 == 0:
            c = mix(base, (255, 255, 255), 0.3)
        else:
            c = shade(base, 0.97 + 0.06 * (((x * 7 + y * 13) % 5) / 5.0))
        px[x, y] = c + (255,)
ox, oy = 11, 10
for j, row in enumerate(QM):
    for i, ch in enumerate(row):
        if ch == "#":
            px[ox + i, oy + j] = (255, 255, 255, 255)
            if px[ox + i + 1, oy + j + 1][:3] != (255, 255, 255):
                px[ox + i + 1, oy + j + 1] = rgb("B86A00") + (255,)
for (x, y) in ((4, 4), (27, 4), (4, 27), (27, 27)):
    for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1)):
        px[x + dx, y + dy] = rgb("FFFFFF") + (255,) if (dx, dy) == (0, 0) else rgb("D98C00") + (255,)
img.save(BLOCK / "sponge.png")

# podglad
sheet = Image.new("RGBA", (N * 6 * 4, N * 4), (60, 60, 70, 255))
for i, im in enumerate(list(keys.values()) + [img]):
    sheet.paste(im.resize((N * 4, N * 4), Image.NEAREST), (i * N * 4, 0), im.resize((N * 4, N * 4), Image.NEAREST))
sheet.save("/tmp/claude-0/s/456607821055/scratchpad/preview/keys.png")
print("klucze + luckyblock: ok")
