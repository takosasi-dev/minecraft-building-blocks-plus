# -*- coding: utf-8 -*-
"""
生成物の参照整合性とエンジン制約を検査する（実機で1ブロックでも読めないと
コンテンツログを掘ることになるので、機械で見られるものは先に落とす）。

    python tools/check.py
"""

import glob
import json
import os
import re
import sys

import generate as g


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def lang_keys(path):
    with open(path, encoding="utf-8") as f:
        return {line.split("=", 1)[0] for line in f if "=" in line}


def main():
    errors = []
    err = errors.append

    terrain = load(os.path.join(g.RP, "textures", "terrain_texture.json"))["texture_data"]
    sounds = load(os.path.join(g.RP, "blocks.json"))
    geos = set()
    for p in glob.glob(os.path.join(g.RP, "models", "blocks", "*.geo.json")):
        for geo in load(p)["minecraft:geometry"]:
            geos.add(geo["description"]["identifier"])
            for c in geo["bones"][0]["cubes"]:
                (x, y, z), (w, h, d) = c["origin"], c["size"]
                if not (-8 <= x and x + w <= 8 and 0 <= y and y + h <= 16 and -8 <= z and z + d <= 8 and min(w, h, d) > 0):
                    err(f"{p}: cube out of block {c['origin']} {c['size']}")
    langs = {n: lang_keys(os.path.join(g.RP, "texts", n)) for n in ("en_US.lang", "ja_JP.lang")}

    blocks, states, menu = set(), 0, {}
    for p in glob.glob(os.path.join(g.BP, "blocks", "**", "*.json"), recursive=True):
        b = load(p)["minecraft:block"]
        ident = b["description"]["identifier"]
        if ident in blocks:
            err(f"duplicate block {ident}")
        blocks.add(ident)
        menu[ident] = b["description"]["menu_category"].get("group")
        if not re.fullmatch(r"hqblock:[a-z0-9_]+", ident):
            err(f"bad identifier {ident}")
        perms = b.get("permutations", [])
        # 状態の組み合わせ数 = トレイトと自前ステートの値の数の積
        traits = b["description"].get("traits", {})
        own = b["description"].get("states", {})
        known = set(own)
        n = 1
        if "minecraft:placement_direction" in traits:
            n, known = n * 4, known | {"minecraft:cardinal_direction"}
        if "minecraft:placement_position" in traits:
            n, known = n * 2, known | {"minecraft:vertical_half"}
        for vals in own.values():
            n *= len(vals)
        states += n
        for x in perms:
            if re.search(r"\b(True|False)\b", x["condition"]):
                err(f"{ident}: 条件に Python の True/False がある（Molang は true/false）")
            for k in re.findall(r"q\.block_state\('([^']+)'\)", x["condition"]):
                if k not in known:
                    err(f"{ident}: 条件のステート {k} が宣言されていない")
        for comps in [b["components"]] + [x["components"] for x in perms]:
            for face in comps.get("minecraft:material_instances", {}).values():
                if face["texture"] not in terrain:
                    err(f"{ident}: texture key {face['texture']} not in terrain_texture")
            if comps.get("minecraft:geometry", "minecraft:geometry.full_block") not in geos | {"minecraft:geometry.full_block"}:
                err(f"{ident}: unknown geometry {comps['minecraft:geometry']}")
            cb = comps.get("minecraft:collision_box")
            if isinstance(cb, list) and not 1 <= len(cb) <= 16:
                err(f"{ident}: collision boxes {len(cb)} (max 16)")
            r = comps.get("minecraft:transformation", {}).get("rotation", [0, 0, 0])
            if any(v % 90 or not -180 <= v <= 180 for v in r):
                err(f"{ident}: rotation {r} (90刻み・-180〜180)")
        if ident not in sounds:
            err(f"{ident}: no sound in blocks.json")
        for n, keys in langs.items():
            if f"tile.{ident}.name" not in keys:
                err(f"{ident}: missing name in {n}")

    for key, v in terrain.items():
        path = v["textures"]
        if path.startswith(f"textures/blocks/{g.NS}/") and not os.path.exists(os.path.join(g.RP, path + ".png")):
            err(f"{key}: {path}.png が無い")

    with open(os.path.join(g.ROOT, "tools", "vanilla_items.txt"), encoding="utf-8") as f:
        vanilla = {line.strip() for line in f if line.startswith("minecraft:")}
    crafts = {}
    for p in glob.glob(os.path.join(g.BP, "recipes", "**", "*.json"), recursive=True):
        r = load(p).get("minecraft:recipe_shapeless")
        if r is None:  # 形ありはレンチだけ
            continue
        res = r["result"]["item"]
        if res not in blocks:
            err(f"{p}: result {res} is not a generated block")
        for i in r["ingredients"]:
            if i["item"].startswith("minecraft:") and i["item"] not in vanilla:
                err(f"{res}: 材料 {i['item']} はバニラに無い")
            elif not i["item"].startswith("minecraft:") and i["item"] not in blocks:
                err(f"{res}: 材料 {i['item']} が生成されていない")
        if "crafting_table" in r["tags"]:
            # 作業台の不定形レシピは材料の組み合わせが同じだと片方しか作れない
            sig = tuple(sorted(i["item"] for i in r["ingredients"]))
            if sig in crafts:
                err(f"レシピ衝突: {res} と {crafts[sig]} が同じ材料 {sig}")
            crafts[sig] = res
            if len(sig) == 1 or any(not i.startswith("minecraft:") for i in sig):
                err(f"{res}: 材料 {sig} （バニラ素材2個以上で作ること）")

    cat = load(os.path.join(g.BP, "item_catalog", "crafting_item_catalog.json"))
    groups = cat["minecraft:crafting_items_catalog"]["categories"][0]["groups"]
    listed = [i for grp in groups for i in grp["items"]]
    if sorted(listed) != sorted(blocks):
        err("item_catalog と blocks が一致しない")
    for grp in groups:  # 食い違うと実機でブロックごとに「group を上書きした」警告が出る
        for i in grp["items"]:
            if menu.get(i) != grp["group_identifier"]["name"]:
                err(f"{i}: menu_category の group {menu.get(i)} がカタログの {grp['group_identifier']['name']} と違う")

    for e in errors[:50]:
        print("NG", e)
    print(f"check: blocks={len(blocks)} states={states} errors={len(errors)}")
    if states > 65536:
        print("NG 状態数がワールド上限 65536 を超える")
        sys.exit(1)
    if errors:
        sys.exit(1)


if __name__ == "__main__":
    main()
