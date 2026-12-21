"""Tekstury kluczy skrzynek (tripwire_hook + CMD 3001-3005) i luckyblocka (podmienia teksture gabki).

Klucze 16x16 (pixel art jak w vanilli): pusta obrecz, trzon i zabki, kontur.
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

BOW = [
"................",
"...OOOOO........",
"..OHLLLMO.......",
".OHLOOOMDO......",
".OLO...OMO......",
".OLO...ODO......",
".OMO...ODO......",
".OMDOOODMO......",
"..OODDDMO.......",
]
def template():
    g=[[c for c in r] for r in BOW]+[['.']*16 for _ in range(16-len(BOW))]
    def put(x,y,c):
        if 0<=x<16 and 0<=y<16: g[y][x]=c
    for y in range(8,14):
        put(y-1,y,'D'); put(y,y,'M'); put(y+1,y,'L')
    put(13,14,'D'); put(14,14,'M')
    # zabki (w dol w lewo)
    for (x,y,c) in ((8,11,'M'),(7,12,'D'),(7,11,'L'),(10,13,'M'),(9,14,'D'),(9,13,'L')):
        put(x,y,c)
    # kontur
    src=[r[:] for r in g]
    for y in range(16):
        for x in range(16):
            if g[y][x]=='.' and any(0<=x+dx<16 and 0<=y+dy<16 and src[y+dy][x+dx] not in '.O' for dx,dy in ((1,0),(-1,0),(0,1),(0,-1))):
                g[y][x]='o'
    return [''.join(r).replace('o','O') for r in g]
T = template()
def key(name, metal, gem):
    N = 16
    m=rgb(metal); g=rgb(gem)
    pal={'O':shade(m,0.28),'D':shade(m,0.62),'M':m,'L':mix(m,(255,255,255),0.35),'H':mix(m,(255,255,255),0.7),
         'G':g,'g':mix(g,(255,255,255),0.35),'W':(255,255,255)}
    img=Image.new("RGBA",(N,N),(0,0,0,0)); px=img.load()
    for y,row in enumerate(T):
        for x,ch in enumerate(row):
            if ch in pal: px[x,y]=pal[ch]+(255,)
    img.save(ITEM/f"key_{name}.png"); return img
KEYS=[key("epicbox","FFB300","FFFFFF"), key("starbox","A64BFF","FF5CF0"), key("flashbox","1FC8FF","FFE600"),
    key("kostiumy","FF4F9A","FFFFFF"), key("afk","26C46E","D8FF4A")]

# Klucz FlashBox jako maly luckyblock (model 3D cube_all) z piorunem w srodku.
BOLT = [
"........##",
".......##.",
"......##..",
".....##...",
"....######",
"......##..",
".....##...",
"....##....",
"...##.....",
"...#......",
]
def flash_lucky():
    n = 16
    im = Image.new("RGBA", (n, n)); p = im.load()
    for y in range(n):
        for x in range(n):
            edge = min(x, y, n - 1 - x, n - 1 - y)
            base = mix(rgb("FFE259"), rgb("FFA200"), (x + y) / (2 * n))
            if edge == 0:
                c = rgb("7A4A00")
            elif edge == 1:
                c = mix(base, (255, 255, 255), 0.45) if (x == 1 or y == 1) and x < n - 2 and y < n - 2 else shade(base, 0.72)
            else:
                c = shade(base, 0.97 + 0.06 * (((x * 7 + y * 13) % 5) / 5.0))
            p[x, y] = c + (255,)
    ox, oy = 2, 2
    for j, row in enumerate(BOLT):
        for i, ch in enumerate(row):
            if ch == "#":
                p[ox + i, oy + j] = (255, 255, 255, 255)
    for j, row in enumerate(BOLT):
        for i, ch in enumerate(row):
            if ch == "#" and p[ox + i, oy + j + 1][:3] != (255, 255, 255):
                p[ox + i, oy + j + 1] = rgb("B86A00") + (255,)
    im.save(ITEM / "key_flashbox.png")
    im.save(BLOCK / "wet_sponge.png")  # postawiony FlashBox = mokra gabka
    return im
KEYS[2] = flash_lucky()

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
for i, im in enumerate(KEYS + [img]):
    big = im.resize((N * 4, N * 4), Image.NEAREST)
    sheet.paste(big, (i * N * 4, 0), big)
sheet.save("/tmp/claude-0/s/456607821055/scratchpad/preview/keys.png")
print("klucze + luckyblock: ok")
