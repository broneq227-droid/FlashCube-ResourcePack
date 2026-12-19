"""Generuje modele przedmiotow z items.json dla wszystkich wersji gry.

- 1.21.4+: assets/minecraft/items/<item>.json (range_dispatch po custom_model_data)
- <=1.21.3: assets/minecraft/models/item/<item>.json (overrides custom_model_data)
- <=1.20.4: stare nazwy przedmiotow (LEGACY_NAMES), np. turtle_scute -> scute
Kazdy CMD dziala tylko dokladnie (N -> model, N+1 -> zwykly przedmiot).
"""
import json, pathlib, collections

ROOT = pathlib.Path(__file__).resolve().parent.parent
PACK = ROOT / "pack" / "assets"
HANDHELD = {"stick", "blaze_rod"}
TEXTURE = {"enchanted_golden_apple": "golden_apple"}
LEGACY_NAMES = {"turtle_scute": "scute"}

def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")

def vanilla(item, texture_item=None):
    parent = "handheld" if item in HANDHELD else "generated"
    return {"parent": f"minecraft:item/{parent}",
            "textures": {"layer0": f"minecraft:item/{TEXTURE.get(item, texture_item or item)}"}}

def model(id_):
    return {"type": "minecraft:model", "model": id_}

entries = {k: v for k, v in json.loads((ROOT / "items.json").read_text(encoding="utf-8")).items() if not k.startswith("_")}
by_item = collections.defaultdict(list)
for name, e in entries.items():
    write(PACK / "flashcube/models/item" / f"{name}.json",
          {"parent": f"minecraft:item/{e.get('parent', 'generated')}", "textures": {"layer0": f"flashcube:item/{name}"}})
    by_item[e["item"]].append((e["cmd"], f"flashcube:item/{name}"))

for item, models in by_item.items():
    models.sort()
    cmds = {cmd for cmd, _ in models}
    fallback = model(f"minecraft:item/{item}")
    dispatch = []
    for cmd, mid in models:
        dispatch.append({"threshold": cmd, "model": model(mid)})
        if cmd + 1 not in cmds:
            dispatch.append({"threshold": cmd + 1, "model": fallback})
    write(PACK / "minecraft/items" / f"{item}.json",
          {"model": {"type": "minecraft:range_dispatch", "property": "minecraft:custom_model_data",
                     "index": 0, "fallback": fallback, "entries": dispatch}})
    overrides = [{"predicate": {"custom_model_data": cmd}, "model": mid} for cmd, mid in models]
    for name in {item, LEGACY_NAMES.get(item, item)}:
        write(PACK / "minecraft/models/item" / f"{name}.json", {**vanilla(item, name), "overrides": overrides})
print(f"{len(entries)} modeli, {len(by_item)} przedmiotow")
