"""Generuje bogatszy model skrzyni pirackiej (CMD 2010 calosc, 2011 podstawa, 2012 wieko) i jej tekstury.

Wieko musi zostac w y 9..14 i miec tyl na z=13 - tam jest zawias animacji w PirateChestsEvent.
Uruchom: python3 tools/pirate_chest.py (potem ./build.sh).
"""
import json, pathlib, random
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
TEX = ROOT / "pack/assets/flashcube/textures/block"
MODELS = ROOT / "pack/assets/flashcube/models/item"
TEX.mkdir(parents=True, exist_ok=True)
rnd = random.Random(2010)

def save(name, pixels):
    """Tekstura 32x32: wzor z 16x16 + drobne cieniowanie (ladniej przy powiekszonej skrzyni)."""
    img = Image.new("RGBA", (32, 32))
    for y in range(32):
        for x in range(32):
            c = pixels(x // 2, y // 2)
            k = 1.0 + 0.06 * ((x + y) % 2 == 0) - 0.08 * (y % 2 == 1 and x % 2 == 1) + rnd.uniform(-0.04, 0.04)
            img.putpixel((x, y), tuple(max(0, min(255, int(v * k))) for v in c[:3]) + (255,))
    img.save(TEX / f"{name}.png")

def shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c[:3]) + (255,)

# Ciemne, stare deski z sloje i szczelinami.
WOOD = (110, 70, 38)
grain = [[rnd.uniform(0.82, 1.08) for _ in range(16)] for _ in range(16)]
def wood(x, y):
    if y % 4 == 3:
        return shade(WOOD, 0.45)
    k = grain[y][x] * (0.92 if (x + (y // 4) * 5) % 7 == 0 else 1.0)
    if (x * 3 + y * 7) % 23 == 0:
        k *= 0.7  # sek
    return shade(WOOD, k)
save("pirate_wood", wood)

# Okute zelazo z nitami.
IRON = (70, 72, 80)
def band(x, y):
    k = 0.9 + 0.15 * ((x + y) % 3 == 0)
    if x % 8 == 3 and y % 8 == 3:
        return (190, 190, 200, 255)
    if x % 8 == 4 and y % 8 == 4:
        return shade(IRON, 0.5)
    if y in (0, 15) or x in (0, 15):
        return shade(IRON, 0.7)
    return shade(IRON, k)
save("pirate_band", band)

GOLD = (232, 180, 40)
def gold(x, y):
    k = 1.15 if (x + y) % 5 == 0 else 0.95 if (x * y) % 7 == 0 else 1.0
    if x in (0, 15) or y in (0, 15):
        k = 0.7
    return shade(GOLD, k)
save("pirate_gold", gold)

# Zloto i monety w srodku skrzyni.
coins = [(rnd.randrange(16), rnd.randrange(16)) for _ in range(26)]
def coin(x, y):
    for cx, cy in coins:
        d = (x - cx) ** 2 + (y - cy) ** 2
        if d <= 1:
            return (255, 226, 90, 255) if d == 0 else (214, 160, 30, 255)
    return shade(GOLD, 0.6 + 0.25 * ((x * 5 + y * 3) % 4 == 0))
save("pirate_coins", coin)

# Czaszka ze skrzyzowanymi piszczelami na ciemnym tle.
SKULL = [
    "................",
    "................",
    ".....######.....",
    "....########....",
    "....#..##..#....",
    "....#..##..#....",
    "....###..###....",
    ".....######.....",
    ".....#.##.#.....",
    "..##........##..",
    "...##......##...",
    ".....##..##.....",
    ".......##.......",
    ".....##..##.....",
    "...##......##...",
    "..##........##..",
]
def skull(x, y):
    if SKULL[y][x] == "#":
        return (232, 228, 210, 255)
    return shade((30, 24, 20), 1.0)
save("pirate_skull", skull)

T = {
    "wood": "flashcube:block/pirate_wood",
    "band": "flashcube:block/pirate_band",
    "gold": "flashcube:block/pirate_gold",
    "coins": "flashcube:block/pirate_coins",
    "skull": "flashcube:block/pirate_skull",
    "dark": "minecraft:block/black_concrete",
    "gem": "minecraft:block/emerald_block",
    "ruby": "minecraft:block/redstone_block",
    "particle": "flashcube:block/pirate_wood",
}

def box(a, b, tex, faces=None):
    faces = faces or {}
    return {"from": a, "to": b,
            "faces": {f: {"texture": "#" + faces.get(f, tex)} for f in ("north", "south", "east", "west", "up", "down")}}

BASE = [
    box([2, 0, 3], [14, 9, 13], "wood", {"up": "coins"}),
    # skarb wystajacy ze srodka (widac po otwarciu)
    box([4, 9, 5], [6.5, 9.8, 7.5], "gold"),
    box([9, 9, 7], [11, 10.2, 9], "gold"),
    box([6.5, 9, 9], [7.7, 10, 10.2], "gem"),
    box([10.5, 9, 4.5], [11.5, 9.8, 5.5], "ruby"),
    # nozki
    box([1.5, 0, 2.5], [3.5, 1.2, 4.5], "band"),
    box([12.5, 0, 2.5], [14.5, 1.2, 4.5], "band"),
    box([1.5, 0, 11.5], [3.5, 1.2, 13.5], "band"),
    box([12.5, 0, 11.5], [14.5, 1.2, 13.5], "band"),
    # obramowania
    box([1.8, 1, 2.8], [14.2, 2, 13.2], "band"),
    box([1.8, 8.2, 2.8], [14.2, 9, 13.2], "band"),
    # pionowe okucia
    box([3.5, 1, 2.6], [4.6, 8.2, 13.4], "band"),
    box([11.4, 1, 2.6], [12.5, 8.2, 13.4], "band"),
    # zlote narozniki
    box([1.7, 2, 2.7], [2.6, 8.2, 3.6], "gold"),
    box([13.4, 2, 2.7], [14.3, 8.2, 3.6], "gold"),
    box([1.7, 2, 12.4], [2.6, 8.2, 13.3], "gold"),
    box([13.4, 2, 12.4], [14.3, 8.2, 13.3], "gold"),
    # zamek z dziurka
    box([6.4, 4.6, 2.4], [9.6, 8.4, 3], "gold"),
    box([7.6, 5.4, 2.3], [8.4, 7, 2.4], "dark"),
    # czaszki po bokach
    box([14, 2.5, 5.5], [14.3, 7.5, 10.5], "skull"),
    box([1.7, 2.5, 5.5], [2, 7.5, 10.5], "skull"),
    # uchwyty
    box([14.3, 6.6, 6.5], [15.1, 7.2, 9.5], "band"),
    box([0.9, 6.6, 6.5], [1.7, 7.2, 9.5], "band"),
]

LID = [
    box([2, 9, 3], [14, 11.5, 13], "wood"),
    box([2.5, 11.5, 3.5], [13.5, 12.8, 12.5], "wood"),
    box([3.5, 12.8, 4.5], [12.5, 13.6, 11.5], "wood"),
    # okucia na wieku (luk)
    box([3.5, 9, 2.7], [4.6, 11.6, 13.3], "band"),
    box([3.5, 11.5, 3.2], [4.6, 12.9, 12.8], "band"),
    box([3.5, 12.8, 4.2], [4.6, 13.8, 11.8], "band"),
    box([11.4, 9, 2.7], [12.5, 11.6, 13.3], "band"),
    box([11.4, 11.5, 3.2], [12.5, 12.9, 12.8], "band"),
    box([11.4, 12.8, 4.2], [12.5, 13.8, 11.8], "band"),
    box([1.8, 9, 2.8], [14.2, 9.7, 13.2], "band"),
    # zlota klamra zamka i emblemat na gorze
    box([7.1, 7.8, 2.2], [8.9, 10.6, 2.8], "gold"),
    box([6.5, 13.6, 6.5], [9.5, 14, 9.5], "gold"),
    box([7.4, 14, 7.4], [8.6, 14.3, 8.6], "ruby"),
]

DISPLAY = {
    "fixed": {"scale": [1, 1, 1]},
    "ground": {"scale": [0.5, 0.5, 0.5]},
    "gui": {"rotation": [30, 225, 0], "scale": [0.625, 0.625, 0.625]},
    "thirdperson_righthand": {"rotation": [75, 45, 0], "translation": [0, 2.5, 0], "scale": [0.375, 0.375, 0.375]},
    "firstperson_righthand": {"rotation": [0, 45, 0], "scale": [0.4, 0.4, 0.4]},
}

def write(name, elements):
    (MODELS / f"{name}.json").write_text(json.dumps(
        {"textures": T, "elements": elements, "display": DISPLAY}, indent=2) + "\n", encoding="utf-8")

write("pirate_chest", BASE + LID)
write("pirate_chest_base", BASE)
write("pirate_chest_lid", LID)
print("pirate chest: ok")
