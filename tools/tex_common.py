# -*- coding: utf-8 -*-
"""
オリジナル素材（バニラに無いフルブロック）のテクスチャ生成で共通に使う道具。

各系統は tools/tex_<系統>.py に置き、次の関数を1つだけ公開する:

    def build(out_dir: str) -> list[dict]

- out_dir に 16x16 RGBA の PNG を save() で書き出す
- 戻り値は materials.json と同じ形の素材定義（下の custom() で作る）
generate.py が tex_*.py を自動で拾うので、登録作業は要らない。
"""

import os
import random

from PIL import Image

# バニラの染料16色（クリエイティブの並び順）: (id, 和名, 英名, RGB)
DYES = [
    ("white", "白色", "White", (233, 236, 236)),
    ("light_gray", "薄灰色", "Light Gray", (142, 142, 134)),
    ("gray", "灰色", "Gray", (62, 68, 71)),
    ("black", "黒色", "Black", (21, 21, 26)),
    ("brown", "茶色", "Brown", (114, 71, 40)),
    ("red", "赤色", "Red", (161, 39, 34)),
    ("orange", "橙色", "Orange", (240, 118, 19)),
    ("yellow", "黄色", "Yellow", (248, 197, 39)),
    ("lime", "黄緑色", "Lime", (112, 185, 25)),
    ("green", "緑色", "Green", (84, 109, 27)),
    ("cyan", "青緑色", "Cyan", (21, 137, 145)),
    ("light_blue", "空色", "Light Blue", (58, 175, 217)),
    ("blue", "青色", "Blue", (53, 57, 157)),
    ("purple", "紫色", "Purple", (121, 42, 172)),
    ("magenta", "赤紫色", "Magenta", (189, 68, 179)),
    ("pink", "桃色", "Pink", (237, 141, 172)),
]

_MIN = {  # custom() が必須にする物性の目安（バニラの近い素材に合わせる）
    "stone": dict(hardness=1.5, blast=6, sound="stone", tool="pickaxe", flammable=None),
    "wood": dict(hardness=2, blast=3, sound="wood", tool="axe", flammable={"catch": 5, "destroy": 20}),
    "metal": dict(hardness=5, blast=6, sound="metal", tool="pickaxe", flammable=None),
    "cloth": dict(hardness=0.8, blast=0.8, sound="cloth", tool=None, flammable={"catch": 30, "destroy": 60}),
    "glass": dict(hardness=0.3, blast=0.3, sound="glass", tool=None, flammable=None),
    "clay": dict(hardness=1.25, blast=4.2, sound="stone", tool="pickaxe", flammable=None),
    "dirt": dict(hardness=0.5, blast=0.5, sound="gravel", tool="shovel", flammable=None),
    "plant": dict(hardness=1, blast=1, sound="grass", tool="hoe", flammable={"catch": 60, "destroy": 20}),
}


def rng(seed):
    """素材ごとに固定の乱数。再生成しても同じ絵になる。"""
    return random.Random(seed)


def new(color=(0, 0, 0, 0)):
    return Image.new("RGBA", (16, 16), color if len(color) == 4 else (*color, 255))


def shade(rgb, f):
    """f>1 で明るく、f<1 で暗く。"""
    return tuple(max(0, min(255, int(c * f))) for c in rgb[:3])


def mix(a, b, t):
    return tuple(int(a[i] * (1 - t) + b[i] * t) for i in range(3))


def noise(img, r, amount=0.08, mask=None):
    """各ピクセルの明るさを ±amount でばらつかせる（バニラっぽいザラつき）。"""
    px = img.load()
    for y in range(16):
        for x in range(16):
            if mask and not mask(x, y):
                continue
            c = px[x, y]
            if c[3] == 0:
                continue
            f = 1 + r.uniform(-amount, amount)
            px[x, y] = (*shade(c, f), c[3])
    return img


def save(img, out_dir, name):
    """out_dir/name.png に保存し、materials.json 用の tex パスを返す。"""
    os.makedirs(out_dir, exist_ok=True)
    img.save(os.path.join(out_dir, name + ".png"))
    return "textures/blocks/hqblock/" + name


def custom(id, name_ja, name_en, tex, kind, craft, count=1, render="opaque", light=0, group="custom", **over):
    """
    オリジナル素材の定義を作る。
      tex:   {"side": path} ＋任意で "up" / "down" / "front"（front は rotate=True 必須、置いた人の側を向く面）
      kind:  _MIN のキー（硬さ・音・適正ツール・燃えるかのひな型）
      craft: 作業台の不定形レシピの材料 item id のリスト（最大9個、重複可）。count 個できる
      render: "opaque" / "alpha_test"（穴あき）/ "blend"（半透明）
      light: 0〜15 の発光（発光素材は右クリックで点灯/消灯できる）
      door=True: 扉向きの素材（木・紙・ガラス・金属板など）。トラップドアと引き戸も作られる
    角・アーチなどまで作る構造材にするには generate.py の STRUCT_IDS に id を足す
    """
    assert 1 <= len(craft) <= 9, id
    m = dict(_MIN[kind])
    m.update(over)
    m.update(id=id, name_ja=name_ja, name_en=name_en, tex=tex, render=render, group=group,
             custom=True, craft={"ingredients": list(craft), "count": count}, light=light,
             item=f"hqblock:{id}_full")
    return m
