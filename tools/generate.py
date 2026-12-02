# -*- coding: utf-8 -*-
"""
materials.json × SHAPES から BP/RP の生成物を一括出力する。

    python tools/generate.py

生成物（毎回まるごと作り直す。手で編集しないこと）:
  BP: blocks/ recipes/ items/ item_catalog/ scripts/shapes.js manifest.json pack_icon.png
  RP: models/blocks/ blocks.json textures/terrain_texture.json textures/item_texture.json texts/ manifest.json pack_icon.png
手書きでない元の絵は tools/art/pack_icon.png（Blender で描いた立体の絵。BP・RP の pack_icon.png に写す）。
手書きなのは BP/scripts/ の main.js・rotate.js・reshape.js だけ。
"""

import glob
import importlib
import json
import os
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BP = os.path.join(ROOT, "BuildingBlocksBP")
RP = os.path.join(ROOT, "BuildingBlocksRP")
NS = "hqblock"
FMT = "1.26.20"
VERSION = [1, 5, 1]
MIN_ENGINE = [1, 26, 20]
UUID = {
    "bp": "679e142a-8da8-4fcd-98be-dcf899779e1b",
    "bp_data": "2ef0cf22-85f4-43c0-a60c-e831a796d4f4",
    "bp_script": "c5f39fe2-d77c-44ab-9955-4cb09c9d63d9",
    "rp": "de19dc20-6785-4b64-a4d6-37faa9730e06",
    "rp_res": "a182a098-5798-46f4-a5ce-958f9bccb6f5",
}

# 実機でジオメトリの X 軸が当たり判定と左右逆に出たら True にして再生成する。
# 影響するのは左右非対称な形（qcorner / dcorner / eighth / arch系 / round_big）だけ。
GEO_FLIP_X = False

# cardinal_direction → y回転。270 は無視されるので -90 で書く（-180〜180）。
ROT = {"north": 0, "west": 90, "south": 180, "east": -90}
DIRS = list(ROT)
HALVES = ["bottom", "top"]

TOOL_TAG = {
    "pickaxe": "minecraft:is_pickaxe_item_destructible",
    "axe": "minecraft:is_axe_item_destructible",
    "shovel": "minecraft:is_shovel_item_destructible",
    "hoe": "minecraft:is_hoe_item_destructible",
}


# ---- 形状定義 -------------------------------------------------------------
# 箱は (x0, y0, z0, x1, y1, z1)、ピクセル単位 0..16。x=東, y=上, z=南。
# 基準姿勢は「プレイヤーが北を向いて置いたとき」。他の向きは transformation の回転で作る
# （transformation は当たり判定・選択枠も一緒に回す）。

def flip_y(boxes):
    return [(x0, 16 - y1, z0, x1, 16 - y0, z1) for x0, y0, z0, x1, y1, z1 in boxes]


def dir4(boxes, gv=""):
    return [({"minecraft:cardinal_direction": d}, boxes, ROT[d], gv) for d in DIRS]


def dir4_half(bottom):
    top = flip_y(bottom)
    return [({"minecraft:cardinal_direction": d, "minecraft:vertical_half": h},
             bottom if h == "bottom" else top, ROT[d], h) for h in HALVES for d in DIRS]


def half(bottom):
    top = flip_y(bottom)
    return [({"minecraft:vertical_half": h}, bottom if h == "bottom" else top, 0, h) for h in HALVES]


def single(boxes):
    return [({}, boxes, 0, "")]


def diagonal():
    # 北西側の直角三角柱（x+z<16）を 2px 幅の 8 段で近似。見た目も当たり判定も同じ段なので
    # 「見えているのに乗れない／見えないのに当たる」は起きない。
    return [(0, 0, 2 * i, 15 - 2 * i, 16, 2 * i + 2) for i in range(8)]


def slope():
    # 北が高い斜面（屋根用）。2px 刻みの 8 段。
    return [(0, 0, 2 * j, 16, 16 - 2 * j, 2 * j + 2) for j in range(8)]


def arch(radius, bu=0, bv=0):
    """
    半径 radius px のアーチ（中心は東の下端）を 2px 幅の縦列で近似し、
    (bu, bv) ブロック目を切り出す。bu は西（外壁）から、bv は下から数える。
    円の外側が中身。空の列は出さない。
    """
    boxes = []
    for i in range(8):
        u = bu * 16 + 2 * i + 1
        y0 = int((max(0, radius ** 2 - (u - radius) ** 2)) ** 0.5 + 0.5) - bv * 16
        y0 = max(0, y0)
        if y0 < 16:
            boxes.append((2 * i, y0, 0, 2 * i + 2, 16, 16))
    return boxes


def slope_corner(inner):
    """
    斜面の角。北西が高い。高さ = 16 - 2*min(列,行)（内角）/ 16 - 2*max(列,行)（外角）。
    重ならない L 字の段に分けて 15〜16 箱（当たり判定の上限 16 に収まる）。
    """
    boxes = []
    for k in range(8):
        h = 16 - 2 * k
        if inner:  # 行 k の東側と、列 k の南側
            boxes += [(2 * k, 0, 2 * k, 16, h, 2 * k + 2), (2 * k, 0, 2 * k + 2, 2 * k + 2, h, 16)]
        else:  # 行 k の西側と、列 k の北側
            boxes.append((0, 0, 2 * k, 2 * k + 2, h, 2 * k + 2))
            if k:
                boxes.append((2 * k, 0, 0, 2 * k + 2, h, 2 * k))
    return [b for b in boxes if b[2] < b[5] and b[0] < b[3]]


def openable(closed_bottom, opened, halves=True):
    """開閉ブロック（トラップドア・引き戸）。hqblock:open で開いた形に切り替わる。"""
    out = []
    for d in DIRS:
        for h in (HALVES if halves else [None]):
            for o in (False, True):
                s = {"minecraft:cardinal_direction": d, f"{NS}:open": o}
                if h:
                    s["minecraft:vertical_half"] = h
                boxes = opened if o else (closed_bottom if h != "top" else flip_y(closed_bottom))
                out.append((s, boxes, ROT[d], "open" if o else (h or "")))
    return out


def disc(cx, cz, radius):
    """中心 (cx, cz)・半径 radius px の円柱のうちブロック内の部分を 2px 幅の列で近似。"""
    boxes = []
    for i in range(8):
        dx = 2 * i + 1 - cx
        if abs(dx) >= radius:
            continue
        w = (radius ** 2 - dx ** 2) ** 0.5
        z0, z1 = max(0, int(cz - w + 0.5)), min(16, int(cz + w + 0.5))
        if z1 > z0:
            boxes.append((2 * i, 0, z0, 2 * i + 2, 16, z1))
    return boxes


def pyramid():
    """四角錐。2px 上がるごとに四方が 1px ずつ細る 8 段（頂上は 2×2）。"""
    return [(k, 2 * k, k, 16 - k, 2 * k + 2, 16 - k) for k in range(8)]


# key: (日本語名, 英語名, 石切台1個あたりの個数, バリアント一覧, 対象)
# 「〜パーツ」は複数ブロックを並べて1つの形にする部品（向きを変えて置き分ける）
# バリアント = (ステート条件, 箱, y回転, ジオメトリ区別名)。トレイト・ステートは条件のキーから決まる
# 対象: None=全素材（基本の6形）/ "custom"=オリジナル素材だけ / "extra"=構造材と原木（柱・梁・1/8・薄床）/
#       "big"=構造材だけ（角・アーチ・大型パーツなど）/ "door"=扉向き素材。構造材は is_structural()。
# v1.4.0 で「全素材×全形状」をやめた（アイテム数が多すぎた）。壁紙の四角錐のような使わない組み合わせを作らない。
# v1.5.0 でさらに絞った（インベントリを開くのが重い）: 細柱・太柱・1/8・薄床を基本から外し、角は原木から外した
SHAPES = {
    # オリジナル素材（custom）だけのフルブロック。バニラ素材には元のブロックがあるので作らない
    "full": ("", "", 1, single([(0, 0, 0, 16, 16, 16)]), "custom"),
    "vhalf": ("縦ハーフ", "Vertical Slab", 2, dir4([(0, 0, 0, 16, 16, 8)]), None),
    "qlayer": ("1/4高さ", "Quarter Layer", 4,
               [({f"{NS}:layer": n}, [(0, 0, 0, 16, 4 * n, 16)], 0, str(n)) for n in (1, 2, 3, 4)], None),
    "qcorner": ("1/4コーナー", "Quarter Corner", 4, dir4([(0, 0, 0, 8, 16, 8)]), "big"),
    "post": ("細柱", "Post", 4, single([(6, 0, 6, 10, 16, 10)]), "extra"),
    "dcorner": ("斜めコーナー", "Diagonal Corner", 4, dir4(diagonal()), "big"),
    "slab": ("ハーフ", "Slab", 2, half([(0, 0, 0, 16, 8, 16)]), None),
    "stairs": ("階段", "Stairs", 1, dir4_half([(0, 0, 0, 16, 8, 16), (0, 8, 0, 16, 16, 8)]), None),
    "panel": ("薄板", "Panel", 8, dir4([(0, 0, 0, 16, 16, 2)]), None),
    "plate": ("薄床", "Plate", 8, half([(0, 0, 0, 16, 2, 16)]), "extra"),
    "pillar": ("太柱", "Pillar", 2, single([(4, 0, 4, 12, 16, 12)]), "extra"),
    "beam": ("梁", "Beam", 4,
             [({"minecraft:cardinal_direction": d}, [(5, 5, 0, 11, 11, 16)], 0 if d in ("north", "south") else 90, "")
              for d in DIRS], "extra"),
    "eighth": ("1/8ブロック", "Eighth Block", 8, dir4_half([(0, 0, 0, 8, 8, 8)]), "extra"),
    "slope": ("斜面", "Slope", 2, dir4(slope()), None),
    "round": ("丸柱", "Round Pillar", 2, single(disc(8, 8, 8)), "extra"),
    "round_big": ("大丸柱パーツ", "Large Round Pillar Part", 1, dir4(disc(16, 16, 16)), "big"),
    "arch": ("アーチ", "Arch", 2, dir4(arch(16)), "big"),
    "arch_big_low": ("大アーチ下パーツ", "Large Arch Lower Part", 1, dir4(arch(32, 0, 0)), "big"),
    "arch_big_top_out": ("大アーチ上外パーツ", "Large Arch Upper Outer Part", 1, dir4(arch(32, 0, 1)), "big"),
    "arch_big_top_in": ("大アーチ上内パーツ", "Large Arch Upper Inner Part", 1, dir4(arch(32, 1, 1)), "big"),
    "slope2_low": ("緩斜面下パーツ", "Gentle Slope Lower Part", 2,
                   dir4([(0, 0, 2 * j, 16, 8 - j, 2 * j + 2) for j in range(8)]), "big"),
    "slope2_high": ("緩斜面上パーツ", "Gentle Slope Upper Part", 2,
                    dir4([(0, 0, 2 * j, 16, 16 - j, 2 * j + 2) for j in range(8)]), "big"),
    # ---- v1.3.0 追加: 塔の屋根・尖塔の先に。向きが無いので状態数は1素材1
    "pyramid": ("四角錐", "Pyramid", 2, single(pyramid()), "big"),
    # ---- v1.2.0 追加形状
    "slope_in": ("斜面の内角", "Slope Inner Corner", 1, dir4(slope_corner(True)), "big"),
    "slope_out": ("斜面の外角", "Slope Outer Corner", 2, dir4(slope_corner(False)), "big"),
    "stairs_in": ("階段の内角", "Stairs Inner Corner", 1,
                  dir4_half([(0, 0, 0, 16, 8, 16), (0, 8, 0, 16, 16, 8), (0, 8, 8, 8, 16, 16)]), "big"),
    "stairs_out": ("階段の外角", "Stairs Outer Corner", 1,
                   dir4_half([(0, 0, 0, 16, 8, 16), (0, 8, 0, 8, 16, 8)]), "big"),
    "vhalf_l": ("縦ハーフの角", "Vertical Slab Corner", 1, dir4([(0, 0, 0, 16, 16, 8), (0, 0, 8, 8, 16, 16)]), "big"),
    "panel_l": ("薄板の角", "Panel Corner", 4, dir4([(0, 0, 0, 16, 16, 2), (0, 0, 2, 2, 16, 16)]), "big"),
    "rail": ("手すり", "Handrail", 4,
             dir4([(0, 13, 0, 16, 16, 4)] + [(1 + 4 * k, 0, 1, 3 + 4 * k, 13, 3) for k in range(4)]), "big"),
    "capital": ("柱頭", "Column Capital", 1, single([(4, 0, 4, 12, 10, 12), (2, 10, 2, 14, 12, 14), (1, 12, 1, 15, 16, 15)]), "big"),
    "column_base": ("柱礎", "Column Base", 1,
                    single(flip_y([(4, 0, 4, 12, 10, 12), (2, 10, 2, 14, 12, 14), (1, 12, 1, 15, 16, 15)])), "big"),
    "frame": ("窓枠", "Window Frame", 2,
              dir4([(0, 0, 6, 16, 2, 10), (0, 14, 6, 16, 16, 10), (0, 2, 6, 2, 14, 10), (14, 2, 6, 16, 14, 10)]), "big"),
    # ---- 開閉（右クリック）。扉向きの素材だけ
    "trapdoor": ("トラップドア", "Trapdoor", 2, openable([(0, 0, 0, 16, 3, 16)], [(0, 0, 13, 16, 16, 16)]), "door"),
    # 引き戸: 開くと東の戸袋へ引き込まれて端の 2px だけ残る。縦に積めば上下まとめて開閉
    "slidedoor": ("引き戸", "Sliding Door", 2,
                  openable([(0, 0, 7, 16, 16, 9)], [(14, 0, 7, 16, 16, 9)], halves=False), "door"),
}

# 扉向き（トラップドア・引き戸を作る）素材。オリジナル素材は custom(door=True) でも指定できる
DOOR_IDS = {
    "oak_planks", "spruce_planks", "birch_planks", "jungle_planks", "acacia_planks", "dark_oak_planks",
    "mangrove_planks", "cherry_planks", "pale_oak_planks", "poplar_planks", "bamboo_planks", "crimson_planks",
    "warped_planks", "iron_block", "copper_block", "glass",
    "wa_shoji", "wa_fusuma_seigaiha", "wa_fusuma_shippo", "wa_koshi_oak", "wa_koshi_spruce", "wa_koshi_dark_oak",
    "wa_masugoshi", "wa_itabari", "wa_itabari_dark", "wa_takekabe", "wa_yakisugi",
    "city_frosted_glass", "city_steel_plate", "city_corrugated", "city_grating", "city_chain_link",
    "deco_window_leaded_clear", "deco_wainscot_oak", "deco_wainscot_spruce", "deco_wainscot_dark_oak",
}
# 構造材（角・アーチ・大型パーツまで全部作る）= バニラの石材・レンガ・木材 ＋ ここに挙げた素材。
# 壁・屋根・柱に積む石や瓦だけ。床柄・壁紙・窓・色違い一揃いは基本の10形で足りる
STRUCT_GROUPS = {"stone", "brick", "wood"}
STRUCT_IDS = {
    "quartz_block", "smooth_quartz", "quartz_bricks",
    "wa_kawara_ibushi", "wa_kawara_black", "wa_kawara_red", "wa_kawara_green", "wa_kawara_brown",
    "wa_mikageishi", "wa_mikageishi_cut",
    "china_liuli_yellow", "china_liuli_green", "china_liuli_gray", "china_qingzhuan", "china_jinzhuan",
    "china_hanbaiyu", "china_gongqiang",
    "west_brick_flemish", "west_brick_yellow", "west_brick_stoneband", "west_slate_roof", "west_slate_fishscale",
    "west_castle_ashlar", "west_castle_rubble",
    "nat_mossy_rock", "nat_ruin_stone", "nat_ruin_pillar", "nat_leaf_thatch", "nat_fairy_planks",
    "city_exposed_concrete", "city_cmu", "city_marble_white", "city_marble_black",
    "deco_marble_green", "deco_marble_rose", "deco_marble_blue",
}
# 石材・レンガでも構造材にしない（基本の形だけ）。ひび割れ・磨く前の原石など、似た構造材が別にあるもの（v1.5.0）
STRUCT_SKIP = {
    "cracked_stone_bricks", "cracked_deepslate_bricks", "cracked_deepslate_tiles",
    "cracked_polished_blackstone_bricks", "cracked_nether_bricks",
    "granite", "diorite", "andesite", "deepslate", "tuff", "blackstone", "basalt", "cinnabar", "sulfur",
    "dripstone_block", "obsidian", "packed_mud", "end_stone", "prismarine",
}
# 発光素材（点灯切替で状態数が倍）に作る形。提灯のアーチのような使わない形で上限を食わないよう絞る
LIGHT_SHAPES = {"full", "vhalf", "qlayer", "slab", "panel", "plate", "post", "pillar", "round", "eighth", "beam"}
# 水没（水と同じマスに置ける）。流れてくる水は止める＝バニラのハーフと同じで、水はバケツか水中に置いたときだけ入る。
# use_liquid_clipping は形式 1.26.0 以降だと既定 false なので明示する（ハーフなら空いた上半分にだけ水が見える）
WATERLOG = {"detection_rules": [{"liquid_type": "water", "can_contain_liquid": True,
                                 "on_liquid_touches": "blocking", "use_liquid_clipping": True}]}
TINTS = {"default_foliage", "birch_foliage", "evergreen_foliage", "dry_foliage", "grass", "water"}


# ---- ジオメトリ -------------------------------------------------------------

def cube(box):
    x0, y0, z0, x1, y1, z1 = box
    ox = (8 - x1) if GEO_FLIP_X else (x0 - 8)
    w, h, d = x1 - x0, y1 - y0, z1 - z0
    # 面ごとに元テクスチャの対応位置を切り出す（引き伸ばさない）
    uv = {
        "north": {"uv": [16 - x1, 16 - y1], "uv_size": [w, h]},
        "south": {"uv": [x0, 16 - y1], "uv_size": [w, h]},
        "east": {"uv": [16 - z1, 16 - y1], "uv_size": [d, h]},
        "west": {"uv": [z0, 16 - y1], "uv_size": [d, h]},
        "up": {"uv": [x0, z0], "uv_size": [w, d]},
        "down": {"uv": [x0, 16 - z1], "uv_size": [w, d]},
    }
    return {"origin": [ox, y0, z0 - 8], "size": [w, h, d], "uv": uv}


def geo_id(shape, variant):
    return f"geometry.{NS}.{shape}" + (f"_{variant}" if variant else "")


def geometry_file(shape):
    seen, geos = set(), []
    for _, boxes, _, gv in SHAPES[shape][3]:
        if shape == "full":
            break
        gid = geo_id(shape, gv)
        if gid in seen:
            continue
        seen.add(gid)
        geos.append({
            "description": {"identifier": gid, "texture_width": 16, "texture_height": 16,
                            "visible_bounds_width": 2, "visible_bounds_height": 2,
                            "visible_bounds_offset": [0, 0.5, 0]},
            "bones": [{"name": "body", "pivot": [0, 0, 0], "cubes": [cube(b) for b in boxes]}],
        })
    return {"format_version": "1.16.0", "minecraft:geometry": geos}


# ---- ブロック ---------------------------------------------------------------

def mc_box(box):
    x0, y0, z0, x1, y1, z1 = box
    return {"origin": [x0 - 8, y0, z0 - 8], "size": [x1 - x0, y1 - y0, z1 - z0]}


def shape_components(shape, boxes, rot, gv):
    if shape == "full":
        return {"minecraft:geometry": "minecraft:geometry.full_block",
                "minecraft:transformation": {"rotation": [0, rot, 0]}}
    xs0, ys0, zs0 = (min(b[i] for b in boxes) for i in range(3))
    xs1, ys1, zs1 = (max(b[i] for b in boxes) for i in range(3, 6))
    return {
        "minecraft:geometry": geo_id(shape, gv),
        "minecraft:collision_box": mc_box(boxes[0]) if len(boxes) == 1 else [mc_box(b) for b in boxes],
        "minecraft:selection_box": mc_box((xs0, ys0, zs0, xs1, ys1, zs1)),
        "minecraft:transformation": {"rotation": [0, rot, 0]},
    }


def molang(v):
    if isinstance(v, bool):  # str(True) は "True" になり Molang では通らない
        return "true" if v else "false"
    return f"'{v}'" if isinstance(v, str) else str(v)


def cond(states):
    return " && ".join(f"q.block_state('{k}') == {molang(v)}" for k, v in states.items())


def tex_key(path):
    return f"{NS}_" + path.replace("textures/blocks/", "").replace("/", "_")


def material_instances(m, suffix=""):
    t, r = m["tex"], m["render"]
    tint, mask = m.get("tint") or {}, m.get("tint_mask") or []
    assert set(tint.values()) <= TINTS and set(mask) <= set(tint), f"{m['id']}: tint / tint_mask の指定が変"

    def face(key):
        mi = {"texture": tex_key(t[key]) + suffix, "render_method": r}
        if key in tint:  # バイオームの色（草ブロック）
            mi["tint_method"] = tint[key]
        if key in mask:  # アルファを透明度でなく色の濃さに使う（草の側面は縁だけ緑）
            mi["alpha_masked_tint"] = True
        return mi

    mi = {"*": face("side")}
    for key in ("up", "down"):
        if key in t:
            mi[key] = face(key)
    if "front" in t:
        # 基準姿勢（北向きに置いた）でプレイヤー側を向くのは南面。向きは transformation が回す
        assert m.get("rotate"), f"{m['id']}: front には rotate=True が要る"
        mi["south"] = face("front")
    return mi


def variants_for(m, shape):
    """バリアント一覧。上面に向きのある素材（道路の線など）はフルブロックも回せる。"""
    if shape == "full" and m.get("rotate"):
        return dir4([(0, 0, 0, 16, 16, 16)])
    return SHAPES[shape][3]


def state_count(m, shape):
    """このブロックの状態の組み合わせ数（ワールド上限 65536 の計算用）。"""
    return len(variants_for(m, shape)) * (2 if m.get("light") else 1)


def block_json(m, shape):
    variants = variants_for(m, shape)
    ident = f"{NS}:{m['id']}_{shape}"
    # group はカタログ（crafting_item_catalog.json）と同じにする。違うと全ブロック分の警告がコンテンツログに出る
    desc = {"identifier": ident,
            "menu_category": {"category": "construction", "group": f"{NS}:itemGroup.name.{m['group']}"}}
    keys = variants[0][0]
    traits, states = {}, {}
    if "minecraft:cardinal_direction" in keys:
        traits["minecraft:placement_direction"] = {"enabled_states": ["minecraft:cardinal_direction"]}
    if "minecraft:vertical_half" in keys:
        traits["minecraft:placement_position"] = {"enabled_states": ["minecraft:vertical_half"]}
    for k in keys:
        if k.startswith(NS + ":"):  # 値は出てきた順（先頭が既定値）
            states[k] = list(dict.fromkeys(v[0][k] for v in variants))
    if m.get("light"):
        states[f"{NS}:lit"] = [True, False]
    if traits:
        desc["traits"] = traits
    if states:
        desc["states"] = states

    comps = {
        "minecraft:display_name": f"tile.{ident}.name",
        "minecraft:material_instances": material_instances(m),
        "minecraft:destructible_by_mining": {"seconds_to_destroy": m["hardness"]},
        "minecraft:destructible_by_explosion": {"explosion_resistance": m["blast"]},
        "minecraft:light_dampening": 15 if shape == "full" and m["render"] == "opaque" else 0,
    }
    comps.update(shape_components(shape, *variants[0][1:]))
    if shape != "full":
        comps["minecraft:liquid_detection"] = WATERLOG
    if m.get("light"):
        comps["minecraft:light_emission"] = m["light"]
    if m.get("glow"):  # バニラの光源（グロウストーン等）。点灯切替なしの常時点灯
        comps["minecraft:light_emission"] = m["glow"]
    if m.get("tool") in TOOL_TAG:
        comps["minecraft:tags"] = [TOOL_TAG[m["tool"]]]
    if m.get("flammable"):
        comps["minecraft:flammable"] = {"catch_chance_modifier": m["flammable"]["catch"],
                                        "destroy_chance_modifier": m["flammable"]["destroy"]}
    if shape == "qlayer":
        comps[f"{NS}:qlayer"] = {}
    if f"{NS}:open" in states or f"{NS}:lit" in states:
        comps[f"{NS}:toggle"] = {}  # 右クリックで開閉・点灯（scripts/main.js）

    block = {"description": desc, "components": comps}
    perms = []
    if len(variants) > 1:
        perms = [{"condition": cond(s), "components": shape_components(shape, b, r, gv)} for s, b, r, gv in variants]
    if m.get("light"):  # 後ろの permutation が優先されるので、形の指定と重ねがけになる
        perms.append({"condition": f"!q.block_state('{NS}:lit')",
                      "components": {"minecraft:light_emission": 0,
                                     "minecraft:material_instances": material_instances(m, "_off")}})
    if perms:
        block["permutations"] = perms
    return {"format_version": FMT, "minecraft:block": block}


def recipe_json(m, shape):
    ident = f"{NS}:{m['id']}_{shape}"
    if shape == "full":  # オリジナル素材の元ブロックは作業台で作る
        c = m["craft"]
        return {"format_version": "1.20.10", "minecraft:recipe_shapeless": {
            "description": {"identifier": f"{ident}_crafting"},
            "tags": ["crafting_table"],
            "ingredients": [{"item": i} for i in c["ingredients"]],
            "result": {"item": ident, "count": c["count"]},
            "unlock": [{"item": c["ingredients"][0]}],
        }}
    return {"format_version": "1.20.10", "minecraft:recipe_shapeless": {
        "description": {"identifier": f"{ident}_stonecutter"},
        "tags": ["stonecutter"],
        "ingredients": [{"item": m["item"]}],
        "result": {"item": ident, "count": SHAPES[shape][2]},
        "unlock": [{"item": m["item"]}],
    }}


# ---- 出力 -------------------------------------------------------------------

def write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        if isinstance(data, str):
            f.write(data)
        else:
            json.dump(data, f, ensure_ascii=False, indent=2)
            f.write("\n")


def manifests():
    v = VERSION
    write(os.path.join(BP, "manifest.json"), {
        "format_version": 2,
        "header": {"name": "pack.name", "description": "pack.description", "uuid": UUID["bp"],
                   "version": v, "min_engine_version": MIN_ENGINE},
        "modules": [{"type": "data", "uuid": UUID["bp_data"], "version": v},
                    {"type": "script", "language": "javascript", "entry": "scripts/main.js",
                     "uuid": UUID["bp_script"], "version": v}],
        "dependencies": [{"uuid": UUID["rp"], "version": v},
                         {"module_name": "@minecraft/server", "version": "2.0.0"}],
    })
    write(os.path.join(RP, "manifest.json"), {
        "format_version": 2,
        "header": {"name": "pack.name", "description": "pack.description", "uuid": UUID["rp"],
                   "version": v, "min_engine_version": MIN_ENGINE},
        "modules": [{"type": "resources", "uuid": UUID["rp_res"], "version": v}],
        "dependencies": [{"uuid": UUID["bp"], "version": v}],
    })


TOOLS = ("wrench", "shape_changer")  # 道具アイテム。処理は scripts/main.js の同名カスタムコンポーネント


def tool_item(name, draw):
    """道具アイテムの定義とアイコン（draw(px) で 16x16 に描く）を書く。"""
    from PIL import Image
    ident = f"{NS}:{name}"
    write(os.path.join(BP, "items", f"{name}.json"), {
        "format_version": FMT,
        "minecraft:item": {
            "description": {"identifier": ident, "menu_category": {"category": "equipment"}},
            "components": {
                "minecraft:icon": f"{NS}_{name}",
                "minecraft:display_name": {"value": f"item.{ident}.name"},
                "minecraft:max_stack_size": 1,
                "minecraft:hand_equipped": True,
                ident: {},
            },
        },
    })
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    draw(img.load())
    os.makedirs(os.path.join(RP, "textures", "items"), exist_ok=True)
    img.save(os.path.join(RP, "textures", "items", f"{NS}_{name}.png"))
    return ident


STEEL, DARK, LIGHT = (170, 176, 184, 255), (92, 98, 108, 255), (220, 224, 230, 255)


def shape_changer():
    """形状チェンジャー。サバイバルで使うと石切台の個数差で増殖できるのでクリエイティブ専用、レシピも無し。"""
    def draw(px):  # ノミ: 左下に木の柄、口金をはさんで右上へ刃
        wood, wood_dark = (156, 108, 62, 255), (104, 70, 38, 255)
        for i in range(2, 13):
            px[i, 15 - i], px[i + 1, 15 - i], px[i, 14 - i] = (
                (wood, wood_dark, wood) if i < 8 else (DARK, DARK, DARK) if i == 8 else (STEEL, DARK, LIGHT))
        px[13, 2] = px[14, 1] = LIGHT  # 刃先
    return tool_item("shape_changer", draw)


def wrench():
    """向き変えレンチ。"""
    def draw(px):  # 斜めのスパナ: 右上に口の開いた頭、左下へ柄
        for i in range(2, 11):  # 柄
            px[i, 15 - i] = STEEL
            px[i + 1, 15 - i] = DARK
            px[i, 14 - i] = LIGHT
        for x, y in [(10, 2), (11, 2), (13, 2), (14, 2), (10, 3), (14, 3), (10, 4), (11, 4), (13, 4),
                     (14, 4), (11, 5), (12, 5), (13, 5), (9, 4), (9, 3), (14, 5), (12, 6)]:
            px[x, y] = STEEL
        for x, y in [(11, 3), (13, 3)]:
            px[x, y] = LIGHT
        for x, y in [(12, 4), (12, 3)]:
            px[x, y] = (0, 0, 0, 0)
    ident = tool_item("wrench", draw)
    write(os.path.join(BP, "recipes", "wrench.json"), {
        "format_version": "1.20.10",
        "minecraft:recipe_shaped": {
            "description": {"identifier": f"{ident}_crafting"},
            "tags": ["crafting_table"],
            "pattern": ["I I", " I ", " S "],
            "key": {"I": {"item": "minecraft:iron_ingot"}, "S": {"item": "minecraft:stick"}},
            "result": {"item": ident},
            "unlock": [{"item": "minecraft:iron_ingot"}],
        },
    })
    return ident


# クリエイティブ「建築」タブのフォルダ（素材の group ごと、この順に並ぶ）
GROUPS = {
    "stone": ("石材", "Stone"), "brick": ("レンガ", "Bricks"), "wood": ("木材", "Planks"),
    "log": ("原木", "Logs"), "terrain": ("土・砂", "Soil & Sand"),
    "mineral": ("鉱物・金属", "Minerals & Metals"), "light": ("光源", "Light Sources"), "misc": ("その他の素材", "Misc"),
    "glass": ("ガラス", "Glass"), "concrete": ("コンクリート", "Concrete"), "terracotta": ("テラコッタ", "Terracotta"),
    "wool": ("羊毛", "Wool"), "wa": ("和風", "Japanese"), "china": ("中華", "Chinese"), "west": ("洋館", "Western Manor"),
    "city": ("都市", "City"), "sf": ("SF・工場", "Sci-Fi & Factory"), "nature": ("自然・ファンタジー", "Nature & Fantasy"),
    "deco": ("装飾", "Decorative"),
}


def custom_materials():
    """tools/tex_*.py（tex_common 以外）の build() を呼んでテクスチャを書き、素材定義を集める。"""
    tools = os.path.join(ROOT, "tools")
    if tools not in sys.path:
        sys.path.insert(0, tools)
    out = os.path.join(RP, "textures", "blocks", NS)
    mats = []
    for p in sorted(glob.glob(os.path.join(tools, "tex_*.py"))):
        name = os.path.splitext(os.path.basename(p))[0]
        if name != "tex_common":
            mats += importlib.import_module(name).build(out)
    return mats


def is_structural(m):
    return (m.get("group") in STRUCT_GROUPS and m["id"] not in STRUCT_SKIP) or m["id"] in STRUCT_IDS


def shapes_for(m):
    # 発光素材も extra を通すのは LIGHT_SHAPES の柱・梁・1/8・薄床のため（big は構造材だけなので通らない）
    ok = {None: True, "custom": bool(m.get("custom")),
          "extra": is_structural(m) or m.get("group") == "log" or bool(m.get("light")),
          "big": is_structural(m), "door": bool(m.get("door")) or m["id"] in DOOR_IDS}
    return [s for s in SHAPES if ok[SHAPES[s][4]] and (not m.get("light") or s in LIGHT_SHAPES)]


def off_textures(mats):
    """発光素材の消灯版テクスチャ（暗くしたもの）を書き、tex パスを返す。"""
    from PIL import Image, ImageEnhance
    out = []
    for m in mats:
        if not m.get("light"):
            continue
        for path in m["tex"].values():
            assert path.startswith(f"textures/blocks/{NS}/"), f"{m['id']}: 発光はオリジナル素材だけ"
            src = os.path.join(RP, path + ".png")
            img = Image.open(src).convert("RGBA")
            rgb = ImageEnhance.Brightness(img.convert("RGB")).enhance(0.45)
            rgb.putalpha(img.getchannel("A"))
            rgb.save(os.path.join(RP, path + "_off.png"))
            out.append(path + "_off")
    return out


def main():
    with open(os.path.join(ROOT, "tools", "materials.json"), encoding="utf-8") as f:
        mats = json.load(f)
    ver = ".".join(map(str, VERSION))

    for d in (os.path.join(BP, "blocks"), os.path.join(BP, "recipes"), os.path.join(RP, "models"),
              os.path.join(RP, "textures", "blocks", NS)):
        shutil.rmtree(d, ignore_errors=True)
    mats += custom_materials()
    all_ids = {m["id"] for m in mats}
    assert len(all_ids) == len(mats), "素材 id が重複している"
    assert STRUCT_IDS | STRUCT_SKIP <= all_ids, f"STRUCT_IDS / STRUCT_SKIP に無い素材: {(STRUCT_IDS | STRUCT_SKIP) - all_ids}"
    extra_tex = off_textures(mats)
    manifests()
    for pack in (BP, RP):
        shutil.copyfile(os.path.join(ROOT, "tools", "art", "pack_icon.png"), os.path.join(pack, "pack_icon.png"))
    w, sc = wrench(), shape_changer()
    write(os.path.join(RP, "textures", "item_texture.json"), {
        "resource_pack_name": NS, "texture_name": "atlas.items",
        "texture_data": {f"{NS}_{n}": {"textures": f"textures/items/{NS}_{n}"} for n in TOOLS}})
    write(os.path.join(BP, "scripts", "shapes.js"),
          "// 生成物（tools/generate.py の SHAPES）。形状チェンジャーはこの順に形を巡る\n"
          f"export const SHAPES = {json.dumps(list(SHAPES))};\n")

    blocks_json = {"format_version": [1, 1, 0]}
    terrain = {}
    lang = {"en": [f"pack.name=Building Blocks Plus v{ver}",
                   "pack.description=Half, quarter and many more shapes for vanilla building blocks"],
            "ja": [f"pack.name=建材ブロック追加 v{ver}",
                   "pack.description=バニラ建材の縦ハーフ・1/4・階段など多数の形状を追加"]}
    groups = []
    lang["en"] += [f"item.{w}.name=Rotation Wrench", f"item.{sc}.name=Shape Changer"]
    lang["ja"] += [f"item.{w}.name=向き変えレンチ", f"item.{sc}.name=形状チェンジャー"]

    states = 0
    by_mat = {m["id"]: [] for m in mats}  # クリエイティブは素材の系統ごとのフォルダに、素材順×形状順で並べる
    for shape, (ja, en, *_rest) in SHAPES.items():
        if shape != "full":
            write(os.path.join(RP, "models", "blocks", f"{shape}.geo.json"), geometry_file(shape))
        for m in mats:
            if shape not in shapes_for(m):
                continue
            ident = f"{NS}:{m['id']}_{shape}"
            by_mat[m["id"]].append(ident)
            states += state_count(m, shape)
            write(os.path.join(BP, "blocks", shape, f"{m['id']}_{shape}.json"), block_json(m, shape))
            write(os.path.join(BP, "recipes", shape, f"{m['id']}_{shape}.json"), recipe_json(m, shape))
            blocks_json[ident] = {"sound": m["sound"]}
            lang["en"].append(f"tile.{ident}.name={m['name_en']}" + (f" {en}" if en else ""))
            lang["ja"].append(f"tile.{ident}.name={m['name_ja']}" + (f"の{ja}" if ja else ""))

    for gid, (ja, en) in GROUPS.items():
        items = [i for m in mats if m.get("group") == gid for i in by_mat[m["id"]]]
        if not items:
            continue
        gname = f"{NS}:itemGroup.name.{gid}"
        lang["en"].append(f"{gname}={en}")
        lang["ja"].append(f"{gname}={ja}")
        groups.append({"group_identifier": {"icon": items[0], "name": gname}, "items": items})
    assert {m.get("group") for m in mats} <= set(GROUPS), "GROUPS に無い素材 group がある"

    for m in mats:
        for path in m["tex"].values():
            terrain[tex_key(path)] = {"textures": path}
    for path in extra_tex:
        terrain[tex_key(path)] = {"textures": path}

    write(os.path.join(BP, "item_catalog", "crafting_item_catalog.json"), {
        "format_version": FMT,
        "minecraft:crafting_items_catalog": {"categories": [{"category_name": "construction", "groups": groups}]},
    })
    write(os.path.join(RP, "blocks.json"), blocks_json)
    write(os.path.join(RP, "textures", "terrain_texture.json"), {
        "resource_pack_name": NS, "texture_name": "atlas.terrain", "padding": 8, "num_mip_levels": 4,
        "texture_data": terrain})
    for pack in (BP, RP):
        write(os.path.join(pack, "texts", "en_US.lang"), "\n".join(lang["en"][:2]) + "\n")
        write(os.path.join(pack, "texts", "ja_JP.lang"), "\n".join(lang["ja"][:2]) + "\n")
        write(os.path.join(pack, "texts", "languages.json"), ["en_US", "ja_JP"])
    write(os.path.join(RP, "texts", "en_US.lang"), "\n".join(lang["en"]) + "\n")
    write(os.path.join(RP, "texts", "ja_JP.lang"), "\n".join(lang["ja"]) + "\n")

    print(f"materials={len(mats)} (custom {sum(1 for m in mats if m.get('custom'))}) shapes={len(SHAPES)} "
          f"blocks={len(blocks_json) - 1} states={states} (world limit 65536)")


if __name__ == "__main__":
    main()
