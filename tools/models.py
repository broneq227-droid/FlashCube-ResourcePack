"""Generuje modele przedmiotow z items.json dla wszystkich wersji gry.

- 1.21.4+: assets/minecraft/items/<item>.json (range_dispatch po custom_model_data)
- <=1.21.3: assets/minecraft/models/item/<item>.json (overrides custom_model_data)
- <=1.20.4: stare nazwy przedmiotow (LEGACY_NAMES), np. turtle_scute -> scute
Wpis: "model": "custom" = gotowy model w flashcube/models/item/<nazwa>.json (np. miecze 3D),
"cast": <tekstura> = wygląd zarzuconej wędki, "texture": <nazwa> = inna tekstura (aliasy starych CMD).
Kazdy CMD dziala tylko dokladnie (N -> model, N+1 -> zwykly przedmiot).
"""
import json, pathlib, collections

ROOT = pathlib.Path(__file__).resolve().parent.parent
PACK = ROOT / "pack" / "assets"
PARENT = {"stick": "handheld", "blaze_rod": "handheld", "fishing_rod": "handheld_rod", "netherite_sword": "handheld"}
TEXTURE = {"enchanted_golden_apple": "golden_apple", "tripwire_hook": "minecraft:block/tripwire_hook"}
LEGACY_NAMES = {"turtle_scute": "scute"}
CAST = "minecraft:fishing_rod/cast"

def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")

def model(id_):
    return {"type": "minecraft:model", "model": id_}

def cast_switch(normal, cast):
    return {"type": "minecraft:condition", "property": CAST, "on_false": normal, "on_true": cast}

def custom_model(name, texture, parent="generated"):
    write(PACK / "flashcube/models/item" / f"{name}.json",
          {"parent": f"minecraft:item/{parent}", "textures": {"layer0": f"flashcube:item/{texture}"}})
    return f"flashcube:item/{name}"

entries = {k: v for k, v in json.loads((ROOT / "items.json").read_text(encoding="utf-8")).items() if not k.startswith("_")}
by_item = collections.defaultdict(list)
for name, e in entries.items():
    item = e["item"]
    mid = f"flashcube:item/{name}" if e.get("model") == "custom" \
        else custom_model(name, e.get("texture", name), e.get("parent", PARENT.get(item, "generated")))
    cast = custom_model(f"{name}_cast", e["cast"], PARENT.get(item, "generated")) if "cast" in e else None
    by_item[item].append((e["cmd"], mid, cast))

for item, models in by_item.items():
    models.sort()
    cmds = {cmd for cmd, _, _ in models}
    rod = any(cast for _, _, cast in models)
    fallback = cast_switch(model(f"minecraft:item/{item}"), model(f"minecraft:item/{item}_cast")) if rod \
        else model(f"minecraft:item/{item}")
    dispatch = []
    for cmd, mid, cast in models:
        dispatch.append({"threshold": cmd, "model": cast_switch(model(mid), model(cast)) if cast else model(mid)})
        if cmd + 1 not in cmds:
            dispatch.append({"threshold": cmd + 1, "model": fallback})
    write(PACK / "minecraft/items" / f"{item}.json",
          {"model": {"type": "minecraft:range_dispatch", "property": "minecraft:custom_model_data",
                     "index": 0, "fallback": fallback, "entries": dispatch}})
    overrides = [{"predicate": {"cast": 1}, "model": f"minecraft:item/{item}_cast"}] if rod else []
    for cmd, mid, cast in models:
        overrides.append({"predicate": {"custom_model_data": cmd}, "model": mid})
        if cast:
            overrides.append({"predicate": {"cast": 1, "custom_model_data": cmd}, "model": cast})
    for legacy in {item, LEGACY_NAMES.get(item, item)}:
        write(PACK / "minecraft/models/item" / f"{legacy}.json",
              {"parent": f"minecraft:item/{PARENT.get(item, 'generated')}",
               "textures": {"layer0": tex if ":" in (tex := TEXTURE.get(item, legacy)) else f"minecraft:item/{tex}"}, "overrides": overrides})
print(f"{len(entries)} modeli, {len(by_item)} przedmiotow")
