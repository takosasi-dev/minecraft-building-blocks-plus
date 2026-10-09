# -*- coding: utf-8 -*-
"""
装飾・パターン系のオリジナル素材（市松・寄木・タイル・ステンドグラス・壁紙・大理石・ファンタジー・布）。
すべて 16px 周期で描くので、並べても継ぎ目が出ない。
"""

import math

from tex_common import DYES, rng, new, shade, mix, noise, save, custom

DYE = {d[0]: d[3] for d in DYES}
TAU = 2 * math.pi


def dye(name):
    return "minecraft:%s_dye" % name


def planks(w):
    return "minecraft:%s_planks" % w


def fill(fn):
    """fn(x, y) -> RGB or RGBA で 16x16 を塗る。"""
    img = new()
    px = img.load()
    for y in range(16):
        for x in range(16):
            c = fn(x, y)
            px[x, y] = c if len(c) == 4 else (*c, 255)
    return img


# ---------------------------------------------------------------- 市松模様
def checker(a, b, r):
    def f(x, y):
        c = a if ((x // 8) + (y // 8)) % 2 == 0 else b
        lx, ly = x % 8, y % 8
        if lx == 0 or ly == 0:
            return shade(c, 1.07)
        if lx == 7 or ly == 7:
            return shade(c, 0.88)
        return c
    return noise(fill(f), r, 0.03)


# ---------------------------------------------------------------- 木の床
def plank_field(rects):
    """トーラス上に長方形を敷き詰め、各画素の (板番号, 長さ方向位置, 長さ, 幅方向位置) を返す。"""
    grid = [[None] * 16 for _ in range(16)]
    for i, (ox, oy, w, h) in enumerate(rects):
        horiz = w >= h
        for dy in range(h):
            for dx in range(w):
                x, y = (ox + dx) % 16, (oy + dy) % 16
                u, v = (dx, dy) if horiz else (dy, dx)
                cell = (i, u, max(w, h), v, horiz)
                assert grid[y][x] is None or grid[y][x][0] == i, "planks overlap"
                grid[y][x] = cell
    assert all(c is not None for row in grid for c in row), "planks leave gaps"
    return grid


def herringbone_rects():
    rects, seen = [], set()
    for a in range(8):
        for b in range(2):
            ox, oy = (2 * a + 8 * b) % 16, (2 * a - 8 * b) % 16
            if (ox, oy) in seen:
                continue
            seen.add((ox, oy))
            rects.append((ox, oy, 8, 2))
            rects.append((ox, oy + 2, 2, 8))
    return rects


def basket_rects():
    rects = []
    for cy in range(2):
        for cx in range(2):
            for k in range(4):
                if (cx + cy) % 2 == 0:
                    rects.append((cx * 8, cy * 8 + 2 * k, 8, 2))
                else:
                    rects.append((cx * 8 + 2 * k, cy * 8, 2, 8))
    return rects


def wood_floor(grid, tones, r):
    tone_of = {}

    def f(x, y):
        i, u, length, v, horiz = grid[y][x]
        if i not in tone_of:
            base = tones[0] if len(tones) == 1 else tones[0 if horiz else 1]
            tone_of[i] = shade(base, r.uniform(0.9, 1.08))
        c = tone_of[i]
        if u == length - 1:
            return shade(c, 0.72)
        if v == 1:
            c = shade(c, 0.9)
        if (u * 5 + i) % 7 == 0:
            c = shade(c, 0.93)
        return c
    return noise(fill(f), r, 0.03)


WOOD = {
    "oak": ((184, 148, 90), "オーク", "Oak"),
    "spruce": ((122, 90, 52), "トウヒ", "Spruce"),
    "birch": ((210, 192, 130), "シラカバ", "Birch"),
    "dark_oak": ((78, 52, 26), "ダークオーク", "Dark Oak"),
    "cherry": ((226, 172, 160), "サクラ", "Cherry"),
    "acacia": ((176, 94, 52), "アカシア", "Acacia"),
    "mangrove": ((124, 54, 48), "マングローブ", "Mangrove"),
}


def wainscot(c, r):
    def f(x, y):
        if y == 0:
            return shade(c, 0.6)
        if y == 1:
            return shade(c, 1.15)
        frame = x < 2 or x > 13 or y < 3 or y > 14
        if frame:
            k = 0.97 if (y * 3 + x // 4) % 5 else 0.9
            return shade(c, k * (0.8 if x == 15 or y == 15 else 1))
        if x == 2 or y == 3:
            return shade(c, 0.7)
        if x == 13 or y == 14:
            return shade(c, 1.18)
        if x == 3 or y == 4:
            return shade(c, 1.1)
        return shade(c, 1.03 if (x + y // 3) % 4 else 0.96)
    return noise(fill(f), r, 0.03)


# ---------------------------------------------------------------- タイル
GROUT = (196, 190, 176)


def mosaic(pal, r):
    cols = [[r.choice(pal) for _ in range(4)] for _ in range(4)]

    def f(x, y):
        if x % 4 == 3 or y % 4 == 3:
            return GROUT
        c = cols[y // 4][x // 4]
        if x % 4 == 0 and y % 4 == 0:
            return shade(c, 1.15)
        return c
    return noise(fill(f), r, 0.05)


def azulejo(dark, mid, r):
    white = (234, 236, 238)

    def f(x, y):
        cx, cy = x - 7.5, y - 7.5
        rc = math.hypot(cx, cy)
        qx, qy = min(x, 15 - x) + 0.5, min(y, 15 - y) + 0.5
        rk = math.hypot(qx, qy)                    # 最寄りの角から
        rm = min(math.hypot(qx, 8 - qy), math.hypot(8 - qx, qy))  # 辺の中点から（4 方向）
        diag = abs(abs(cx) - abs(cy)) < 0.6
        if rc < 1.3:
            return dark
        if 2.0 < rc < 3.0:
            return mid
        if diag and 3.0 <= rc < 5.5:
            return dark
        if rk < 2.6:
            return dark
        if 3.2 < rk < 4.2:
            return mid
        if rm < 1.6:
            return mid
        return white
    return noise(fill(f), r, 0.025)


# ---------------------------------------------------------------- ステンドグラス
LEAD = (44, 42, 48, 255)


def pane(c, a=175, k=1.0):
    return (*shade(c, k), a)


def win_harlequin(a, b, r):
    def f(x, y):
        s, d = x + y, (x - y) % 16
        if s % 8 == 0 or d % 8 == 0:
            return LEAD
        c = a if (s // 8 + d // 8) % 2 == 0 else b
        return pane(c, k=1.2 if s % 8 == 1 else 1.0)
    return noise(fill(f), r, 0.04)


def win_grid(pal, r):
    cols = [[r.choice(pal) for _ in range(4)] for _ in range(4)]

    def f(x, y):
        if x % 4 == 0 or y % 4 == 0:
            return LEAD
        c = cols[y // 4][x // 4]
        return pane(c, k=1.2 if (x % 4 == 1 and y % 4 == 1) else 1.0)
    return noise(fill(f), r, 0.04)


def win_rose(inner, outer, gold, r):
    def f(x, y):
        if x == 0 or y == 0:
            return LEAD
        cx, cy = x - 8, y - 8
        rc = math.hypot(cx, cy)
        if rc < 1.5:
            return pane(gold, 200)
        if abs(rc - 6.5) < 0.6 or abs(rc - 2.5) < 0.5:
            return LEAD
        if rc < 6.5:
            ang = (math.atan2(cy, cx) / TAU * 8) % 1
            if 2.5 < rc and (ang < 0.12 or ang > 0.88):
                return LEAD
            return pane(inner if rc > 3 else gold, k=1.15 if ang < 0.5 else 1.0)
        return pane(outer)
    return noise(fill(f), r, 0.04)


def win_lattice(tint, r):
    def f(x, y):
        s, d = x + y, (x - y) % 16
        if s % 8 == 0 or d % 8 == 0:
            return (70, 70, 76, 255)
        return pane(tint, 110, 1.15 if s % 8 == 1 else 1.0)
    return fill(f)


def win_round(frame, glass, r):
    def f(x, y):
        rc = math.hypot(x - 7.5, y - 7.5)
        if rc > 7.4:
            k = 1.1 if x + y < 15 else 0.85
            return shade(frame, k * (0.92 if (x * 7 + y) % 5 == 0 else 1))
        if rc > 6.3:
            return shade(frame, 0.65)
        if x in (7, 8) or y in (7, 8):
            return shade(frame, 0.95)
        return pane(glass, 90, 1.25 if x + y < 11 else 1.0)
    return noise(fill(f), r, 0.03)


# ---------------------------------------------------------------- 壁紙
def paper_stripe(a, b, line, r):
    def f(x, y):
        m = x % 8
        if m in (3, 7):
            return line
        return a if m < 3 else b
    return noise(fill(f), r, 0.025)


DAMASK = [  # 8x8 モチーフ（1=柄）
    "...#....",
    "..###...",
    ".#.#.#..",
    "#.###.#.",
    ".#.#.#..",
    "..###...",
    "...#....",
    "...#....",
]


def damask(base, motif, r):
    def f(x, y):
        oy = y + (4 if (x // 8) % 2 else 0)
        if DAMASK[oy % 8][x % 8] == "#":
            return motif
        return base
    return noise(fill(f), r, 0.03)


def floral(base, petal, r):
    leaf = (104, 150, 80)
    center = (246, 214, 90)
    spots = [(3, 3), (11, 11)]  # 8 マス間隔の半ずらし

    def f(x, y):
        for sx, sy in spots:
            dx, dy = (x - sx + 8) % 16 - 8, (y - sy + 8) % 16 - 8
            if dx == 0 and dy == 0:
                return center
            if abs(dx) + abs(dy) == 1:
                return petal
            if (dx, dy) == (2, 2):
                return leaf
        return base
    return noise(fill(f), r, 0.03)


# ---------------------------------------------------------------- 石材
def marble(base, vein, r):
    p1, p2 = r.uniform(0, TAU), r.uniform(0, TAU)

    def f(x, y):
        t = math.sin(TAU * (x + y) / 16 + 1.6 * math.sin(TAU * y / 16 + p1) + p2)
        t2 = math.sin(TAU * (2 * x - y) / 16 + 1.2 * math.sin(TAU * x / 16 + p2))
        c = base
        if abs(t) < 0.22:
            c = mix(base, vein, 0.8)
        elif abs(t) < 0.45:
            c = mix(base, vein, 0.3)
        if abs(t2) < 0.1:
            c = mix(c, vein, 0.45)
        return c
    return noise(fill(f), r, 0.03)


GOLD = (232, 188, 62)


def gold_trim(stone, r):
    def f(x, y):
        e = min(x, y, 15 - x, 15 - y)
        if e == 0:
            return shade(stone, 0.7)
        if e == 1:
            return shade(GOLD, 1.12 if x < 8 and y < 8 else 0.92)
        if abs(x - 7.5) + abs(y - 7.5) <= 2:
            return shade(GOLD, 1.1 if x + y < 15 else 0.9)
        return shade(stone, 1.04 if e == 2 else 1.0)
    return noise(fill(f), r, 0.03, mask=lambda x, y: min(x, y, 15 - x, 15 - y) != 1)


def relief(stone, r):
    def f(x, y):
        e = min(x, y, 15 - x, 15 - y)
        if e == 0:
            return shade(stone, 0.65)
        if e <= 2:  # 盛り上がった枠
            return shade(stone, 1.15 if (x < 15 - y) else 0.85) if e == 1 else stone
        if e == 3:  # 彫り込みの段差
            return shade(stone, 0.7 if (x == 3 or y == 3) else 1.1)
        cx, cy = x - 7.5, y - 7.5
        if abs(cx) < 1 and abs(cy) < 1:
            return shade(stone, 1.2)
        if (abs(cx) < 1 and abs(cy) < 3.5) or (abs(cy) < 1 and abs(cx) < 3.5):
            return shade(stone, 1.08 if cx + cy < 0 else 0.9)
        return shade(stone, 0.9)
    return noise(fill(f), r, 0.04)


# ---------------------------------------------------------------- ファンタジー
def crystal(c, r):
    sparkle = {(r.randrange(16), r.randrange(16)) for _ in range(4)}

    def f(x, y):
        u, v = (x + y) % 8, (x - y) % 8
        if u == 0 or v == 0:
            return mix(c, (255, 255, 255), 0.55)
        k = [1.15, 0.95, 0.8, 1.0][(u > 4) * 2 + (v > 4)]
        if (x, y) in sparkle:
            return (255, 255, 255)
        return shade(c, k)
    return noise(fill(f), r, 0.03)


GLYPHS = [
    ["#.#", "###", ".#.", ".#.", ".#."],
    ["##.", "#.#", "##.", "#..", "#.."],
    [".#.", "#.#", ".#.", "#.#", ".#."],
    ["#..", "#.#", "###", "..#", "..#"],
    ["###", ".#.", "#.#", ".#.", "###"],
    ["#.#", "#.#", ".#.", "#.#", "#.#"],
]


def rune_base(r):
    base = (58, 60, 70)
    img = noise(new(base), r, 0.06)
    px = img.load()
    for x in range(16):  # 石積みの目地
        px[x, 8] = (*shade(base, 0.7), 255)
    for y in range(16):
        px[0 if y < 8 else 8, y] = (*shade(base, 0.7), 255)
    return img


def rune_stone(glow, r):
    img = rune_base(r)
    px = img.load()
    lit = set()
    for gx, gy in [(3, 1), (11, 2), (2, 10), (11, 10)]:
        g = r.choice(GLYPHS)
        for j, row in enumerate(g):
            for i, ch in enumerate(row):
                if ch == "#":
                    lit.add(((gx + i) % 16, (gy + j) % 16))
    halo = {((x + dx) % 16, (y + dy) % 16) for x, y in lit
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))} - lit
    for x, y in halo:
        px[x, y] = (*mix(px[x, y][:3], glow, 0.25), 255)
    for x, y in lit:
        px[x, y] = (*mix(glow, (255, 255, 255), 0.2 * r.random()), 255)
    return img


def starry(dark, cloud, r):
    p = r.uniform(0, TAU)

    def f(x, y):
        t = 0.5 + 0.3 * math.sin(TAU * (x + 2 * y) / 16 + p) + 0.2 * math.sin(TAU * (3 * x - y) / 16)
        return mix(dark, cloud, max(0, min(1, t)) * 0.6)
    img = noise(fill(f), r, 0.03)
    px = img.load()
    for _ in range(9):
        x, y = r.randrange(16), r.randrange(16)
        px[x, y] = (*mix(px[x, y][:3], (255, 250, 220), r.uniform(0.5, 1)), 255)
    for cx, cy in [(r.randrange(16), r.randrange(16)) for _ in range(2)]:
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            x, y = (cx + dx) % 16, (cy + dy) % 16
            px[x, y] = (*mix(px[x, y][:3], (200, 210, 255), 0.55), 255)
        px[cx, cy] = (255, 255, 255, 255)
    return img


# ---------------------------------------------------------------- 布
def felt(c, r):
    img = fill(lambda x, y: shade(c, 0.92 if (x + y) % 4 == 0 else 1.0))
    return noise(img, r, 0.07)


def quilt(a, b, r):
    white = (236, 232, 222)

    def f(x, y):
        lx, ly = x % 8, y % 8
        if (lx == 0 or ly == 0) and (x + y) % 2 == 0:
            return shade(white, 0.85)
        sq = (x // 8 + y // 8) % 2
        tri = (lx + ly < 8) if sq == 0 else (lx > ly)
        return (a if tri else white) if sq == 0 else (b if tri else white)
    return noise(fill(f), r, 0.04)


# ---------------------------------------------------------------- 面ごとの補助テクスチャ
def plain(c, r, amount=0.05):
    return noise(new(c), r, amount)


def layered(top, sub):
    """床材の側面: 上端だけ表面材の断面、その下は下地。"""
    img = sub.copy()
    px, tp = img.load(), top.load()
    for x in range(16):
        c = tp[x, 0][:3]
        px[x, 0] = (*c, 255)
        px[x, 1] = (*shade(c, 0.78), 255)
        px[x, 2] = (*shade(px[x, 2][:3], 0.7), 255)
    return img


def plank_side(c, r):
    """板を横に張った素地（床下地・腰壁の底など）。"""
    def f(x, y):
        if y % 4 == 3:
            return shade(c, 0.7)
        if (x + (y // 4) * 5) % 16 == 0:
            return shade(c, 0.75)
        return shade(c, 1.0 if (y // 4) % 2 else 0.94)
    return noise(fill(f), r, 0.04)


TILE_BED = (156, 152, 144)


def plaster(edge, r):
    """壁紙の天面・底面: 漆喰の芯。外周 1px にだけ紙の色がのぞく。"""
    def f(x, y):
        c = (224, 218, 204)
        return mix(c, edge, 0.45) if min(x, y, 15 - x, 15 - y) == 0 else c
    return noise(fill(f), r, 0.04)


def cap_rail(c, r):
    """腰壁の天面: 笠木。"""
    def f(x, y):
        m = y % 8
        if m == 7:
            return shade(c, 0.68)
        if m == 0:
            return shade(c, 1.15)
        return shade(c, 1.05 if (x * 3 + y) % 11 else 0.92)
    return noise(fill(f), r, 0.03)


def sill(c, r):
    """窓の天面・底面: 額縁／窓台。"""
    def f(x, y):
        e = min(x, y, 15 - x, 15 - y)
        if e == 0:
            return shade(c, 0.72)
        if e == 1:
            return shade(c, 1.1 if x < 8 else 0.95)
        return c
    return noise(fill(f), r, 0.04)


def quilt_edge(a, r):
    """キルトの側面: 縁取りの布と中綿のステッチ。"""
    cream = (236, 232, 222)

    def f(x, y):
        if y in (0, 15):
            return a
        if y in (1, 14):
            return shade(a, 0.82)
        if y in (4, 11) and x % 2 == 0:
            return shade(cream, 0.78)
        return shade(cream, 0.93 if x % 8 in (0, 7) else 1.0)
    return noise(fill(f), r, 0.04)


# ---------------------------------------------------------------- 定義一覧
def build(out_dir: str) -> list[dict]:
    out = []

    def add(id, ja, en, img, kind, craft, count=1, render="opaque", light=0, **over):
        faces = img if isinstance(img, dict) else {"side": img}
        tex = {f: save(im, out_dir, id if f == "side" else "%s_%s" % (id, f)) for f, im in faces.items()}
        if "front" in faces:
            over["rotate"] = True
        out.append(custom(id, ja, en, tex, kind, craft, count, render, light, group="deco", **over))

    def R(id):
        return rng(id)

    def floor(top, bed):  # 床: 天面=柄、側面=薄い表面材＋下地、底面=下地
        return {"up": top, "side": layered(top, bed), "down": bed}

    def wall(paper, edge, id):  # 壁紙: 側面だけ紙、天面・底面は漆喰の芯
        core = plaster(edge, R(id + "_core"))
        return {"side": paper, "up": core, "down": core}

    def window(glass, frame, id):  # 窓: 天面・底面は窓台
        s_ = sill(frame, R(id + "_sill"))
        return {"side": glass, "up": s_, "down": s_}

    def framed(face, stone, id):  # 枠付き石: 天面・底面は無地の同じ石
        p = plain(stone, R(id + "_plain"), 0.04)
        return {"side": face, "up": p, "down": p}

    # 市松模様
    W = DYE["white"]
    for a, b in [("black", "white"), ("red", "white"), ("blue", "white"),
                 ("green", "white"), ("gray", "white"), ("black", "yellow")]:
        id = "deco_checker_%s_%s" % (a, b)
        ca = (44, 44, 50) if a == "black" else DYE[a]
        ja_a = dict((d[0], d[1]) for d in DYES)
        en_a = dict((d[0], d[2]) for d in DYES)
        add(id, "%s・%sの市松タイル" % (ja_a[a][:-1], ja_a[b][:-1]),
            "%s and %s Checkered Tiles" % (en_a[a], en_a[b]),
            floor(checker(ca, DYE[b] if b != "white" else W, R(id)), plain(TILE_BED, R(id + "_bed"), 0.06)), "clay",
            [dye(a), dye(b), "minecraft:calcite", "minecraft:calcite"], 4)

    # ヘリンボーン床 / 寄木（バスケット織り）
    hb = plank_field(herringbone_rects())
    for w in ["oak", "spruce", "birch", "dark_oak", "cherry"]:
        c, ja, en = WOOD[w]
        id = "deco_herringbone_%s" % w
        add(id, "%sのヘリンボーン床" % ja, "%s Herringbone Floor" % en,
            floor(wood_floor(hb, [c, shade(c, 0.84)], R(id)), plank_side(shade(c, 0.9), R(id + "_bed"))), "wood", [planks(w)] * 4 + ["minecraft:stick"], 4)
    bw = plank_field(basket_rects())
    for w1, w2 in [("oak", "dark_oak"), ("birch", "spruce"), ("acacia", "mangrove")]:
        (c1, ja1, en1), (c2, ja2, en2) = WOOD[w1], WOOD[w2]
        id = "deco_parquet_%s_%s" % (w1, w2)
        add(id, "%sと%sの寄木床" % (ja1, ja2), "%s and %s Parquet" % (en1, en2),
            floor(wood_floor(bw, [c1, c2], R(id)), plank_side(c2, R(id + "_bed"))), "wood",
            [planks(w1)] * 2 + [planks(w2)] * 2 + ["minecraft:stick"], 4)

    # 腰壁
    for w in ["oak", "spruce", "dark_oak"]:
        c, ja, en = WOOD[w]
        id = "deco_wainscot_%s" % w
        add(id, "%sの腰壁パネル" % ja, "%s Wainscot Panel" % en, {"side": wainscot(c, R(id)), "up": cap_rail(c, R(id + "_up")),
             "down": plank_side(shade(c, 0.9), R(id + "_down"))}, "wood",
            [planks(w)] * 3 + ["minecraft:stick"] * 3, 4)

    # モザイク
    mosaics = [
        ("ocean", "海", "Ocean", ["blue", "cyan"],
         [(40, 70, 160), (60, 140, 200), (40, 150, 150), (200, 225, 230), (90, 180, 220)]),
        ("sunset", "夕焼け", "Sunset", ["orange", "red"],
         [(220, 110, 40), (180, 50, 40), (240, 190, 70), (240, 150, 90), (140, 40, 50)]),
        ("garden", "庭園", "Garden", ["green", "lime"],
         [(80, 130, 60), (130, 180, 70), (220, 210, 110), (50, 100, 70), (170, 200, 140)]),
        ("royal", "宮殿", "Royal", ["purple", "yellow"],
         [(110, 50, 150), (160, 80, 180), (230, 190, 70), (70, 40, 110), (200, 150, 210)]),
    ]
    for key, ja, en, dyes_, pal in mosaics:
        id = "deco_mosaic_%s" % key
        add(id, "%sのモザイクタイル" % ja, "%s Mosaic Tiles" % en, mosaic(pal, R(id)), "clay",
            [dye(dyes_[0]), dye(dyes_[1]), "minecraft:clay_ball", "minecraft:glass"], 4)

    # 青白タイル（アズレージョ風）
    azs = [
        ("blue", "青白", "Blue", (32, 58, 150), (80, 120, 205), [dye("blue")]),
        ("yellow", "黄と青", "Yellow and Blue", (32, 58, 150), (230, 170, 50), [dye("blue"), dye("yellow")]),
        ("green", "緑白", "Green", (40, 100, 60), (110, 170, 110), [dye("green")]),
    ]
    for key, ja, en, dk, md, ds in azs:
        id = "deco_azulejo_%s" % key
        add(id, "%sの絵付けタイル" % ja, "%s Painted Tile" % en, azulejo(dk, md, R(id)), "clay",
            ds + ["minecraft:clay_ball", "minecraft:clay_ball", "minecraft:bone_meal"], 4)

    # ステンドグラス
    nug = "minecraft:iron_nugget"
    gl = ["minecraft:glass", "minecraft:glass"]
    id = "deco_window_harlequin_red_blue"
    add(id, "赤と青の菱形ステンドグラス", "Red and Blue Harlequin Stained Window",
        window(win_harlequin((200, 40, 40), (40, 70, 200), R(id)), (150, 150, 152), id), "glass",
        gl + [dye("red"), dye("blue"), nug], 2, "blend")
    id = "deco_window_harlequin_green_yellow"
    add(id, "緑と黄の菱形ステンドグラス", "Green and Yellow Harlequin Stained Window",
        window(win_harlequin((50, 160, 60), (240, 200, 50), R(id)), (150, 150, 152), id), "glass",
        gl + [dye("green"), dye("yellow"), nug], 2, "blend")
    id = "deco_window_patchwork"
    add(id, "色とりどりのステンドグラス", "Patchwork Stained Window",
        window(win_grid([(200, 40, 40), (40, 70, 200), (240, 200, 50), (50, 160, 60), (140, 60, 190)], R(id)), (150, 150, 152), id),
        "glass", gl + [dye("red"), dye("yellow"), dye("blue"), nug], 2, "blend")
    id = "deco_window_rose"
    add(id, "バラ窓のステンドグラス", "Rose Stained Window",
        window(win_rose((190, 40, 60), (40, 60, 170), (250, 200, 70), R(id)), (150, 150, 152), id), "glass",
        gl + [dye("red"), dye("blue"), "minecraft:gold_nugget", nug], 2, "blend")
    id = "deco_window_leaded_clear"
    add(id, "鉛枠の菱格子窓", "Leaded Lattice Window",
        window(win_lattice((200, 225, 230), R(id)), (150, 150, 152), id), "glass", gl + [nug, nug, "minecraft:copper_ingot"], 2, "blend")
    id = "deco_window_round"
    add(id, "丸窓", "Round Window", window(win_round((110, 80, 48), (190, 220, 235), R(id)), (110, 80, 48), id), "wood",
        ["minecraft:glass", planks("spruce"), nug], 1, "blend")

    # 壁紙
    cream = (232, 222, 196)
    for key, ja, en, a, b, line, ds in [
        ("red", "赤", "Red", (170, 50, 50), cream, (200, 160, 80), ["red", "white"]),
        ("green", "緑", "Green", (80, 120, 70), cream, (200, 180, 120), ["green", "white"]),
        ("blue", "水色", "Light Blue", (120, 170, 210), (236, 240, 242), (90, 130, 180), ["light_blue", "white"]),
    ]:
        id = "deco_wallpaper_stripe_%s" % key
        add(id, "%sのストライプ壁紙" % ja, "%s Striped Wallpaper" % en, wall(paper_stripe(a, b, line, R(id)), a, id),
            "cloth", ["minecraft:paper"] * 2 + [dye(ds[0]), dye(ds[1])], 4)
    for key, ja, en, base, motif, ds, extra in [
        ("red", "臙脂", "Crimson", (120, 30, 40), (190, 140, 70), ["red", "yellow"], "minecraft:gold_nugget"),
        ("blue", "紺", "Navy", (36, 44, 90), (140, 150, 180), ["blue", "light_gray"], nug),
    ]:
        id = "deco_wallpaper_damask_%s" % key
        add(id, "%sのダマスク柄壁紙" % ja, "%s Damask Wallpaper" % en, wall(damask(base, motif, R(id)), base, id),
            "cloth", ["minecraft:paper"] * 2 + [dye(ds[0]), dye(ds[1]), extra], 4)
    for key, ja, en, base, petal, ds in [
        ("pink", "桃色", "Pink", cream, (230, 120, 150), ["pink", "green"]),
        ("blue", "青", "Blue", (238, 240, 240), (90, 130, 210), ["light_blue", "green"]),
    ]:
        id = "deco_wallpaper_floral_%s" % key
        add(id, "%sの小花柄壁紙" % ja, "%s Floral Wallpaper" % en, wall(floral(base, petal, R(id)), petal, id),
            "cloth", ["minecraft:paper"] * 3 + [dye(ds[0]), dye(ds[1])], 4)

    # 大理石
    for key, ja, en, base, vein, d in [
        ("green", "緑", "Green", (46, 96, 70), (210, 232, 214), "green"),
        ("rose", "薔薇色", "Rose", (222, 170, 170), (150, 70, 80), "pink"),
        ("blue", "青", "Blue", (70, 100, 160), (225, 232, 245), "blue"),
    ]:
        id = "deco_marble_%s" % key
        add(id, "%sの大理石" % ja, "%s Marble" % en, marble(base, vein, R(id)), "stone",
            ["minecraft:calcite", "minecraft:quartz", dye(d)], 2)

    # 金の縁取り石
    for key, ja, en, stone, base in [
        ("stone", "石", "Stone", (150, 150, 150), "minecraft:smooth_stone"),
        ("blackstone", "黒石", "Blackstone", (52, 46, 56), "minecraft:polished_blackstone"),
        ("quartz", "クォーツ", "Quartz", (232, 226, 218), "minecraft:quartz_block"),
    ]:
        id = "deco_gold_trim_%s" % key
        add(id, "金縁の%s" % ja, "Gold Trimmed %s" % en, framed(gold_trim(stone, R(id)), stone, id), "stone",
            [base, "minecraft:gold_nugget", "minecraft:gold_nugget"])

    # 石のレリーフ枠
    for key, ja, en, stone, base in [
        ("stone", "石", "Stone", (140, 140, 138), "minecraft:stone"),
        ("sandstone", "砂岩", "Sandstone", (216, 200, 150), "minecraft:sandstone"),
    ]:
        id = "deco_relief_%s" % key
        add(id, "%sのレリーフ枠" % ja, "%s Relief Panel" % en, framed(relief(stone, R(id)), stone, id), "stone",
            [base, base, "minecraft:flint"])

    # 光る結晶
    sh = ["minecraft:amethyst_shard", "minecraft:amethyst_shard", "minecraft:glowstone_dust"]
    for key, ja, en, c, extra in [
        ("amethyst", "紫水晶", "Amethyst", (160, 100, 220), []),
        ("aqua", "水色", "Aqua", (80, 210, 225), [dye("cyan")]),
        ("rose", "薔薇色", "Rose", (240, 130, 180), [dye("pink")]),
        ("citrine", "黄水晶", "Citrine", (245, 195, 70), [dye("yellow")]),
    ]:
        id = "deco_crystal_%s" % key
        add(id, "%sの光る結晶ブロック" % ja, "Glowing %s Crystal Block" % en, crystal(c, R(id)),
            "glass", sh + extra, 1, light=12, hardness=1.5, blast=1.5, tool="pickaxe")

    # ルーン石
    for key, ja, en, glow, d in [
        ("blue", "青", "Blue", (90, 200, 255), "light_blue"),
        ("green", "緑", "Green", (110, 240, 140), "lime"),
        ("purple", "紫", "Purple", (200, 120, 255), "purple"),
    ]:
        id = "deco_rune_stone_%s" % key
        add(id, "%sのルーン石" % ja, "%s Rune Stone" % en, {"front": rune_stone(glow, R(id)), "side": rune_base(R(id + "_plain"))}, "stone",
            ["minecraft:polished_deepslate", "minecraft:polished_deepslate", "minecraft:glowstone_dust", dye(d)],
            2, light=7)

    # 星空
    id = "deco_starry_night"
    add(id, "星空ブロック", "Starry Night Block", starry((10, 14, 40), (40, 50, 110), R(id)), "stone",
        ["minecraft:blackstone", dye("blue"), "minecraft:glowstone_dust"], 1, light=3)
    id = "deco_starry_nebula"
    add(id, "星雲ブロック", "Nebula Block", starry((20, 8, 34), (120, 40, 130), R(id)), "stone",
        ["minecraft:blackstone", dye("purple"), dye("magenta"), "minecraft:glowstone_dust"], 1, light=3)

    # 布
    for key, ja, en, c in [
        ("red", "赤", "Red", (150, 36, 40)),
        ("green", "緑", "Green", (50, 100, 50)),
        ("blue", "紺", "Navy", (40, 50, 110)),
    ]:
        id = "deco_felt_%s" % key
        add(id, "%sのフェルト" % ja, "%s Felt" % en, felt(c, R(id)), "cloth",
            ["minecraft:string"] * 3 + [dye({"blue": "blue"}.get(key, key))])
    for key, ja, en, a, b, ds in [
        ("red_white", "赤白", "Red and White", (180, 50, 50), (220, 140, 150), ["red", "pink"]),
        ("blue_yellow", "青黄", "Blue and Yellow", (60, 80, 170), (230, 190, 70), ["blue", "yellow"]),
        ("green_pink", "緑桃", "Green and Pink", (80, 140, 70), (230, 140, 170), ["green", "pink"]),
    ]:
        id = "deco_quilt_%s" % key
        add(id, "%sのキルト" % ja, "%s Quilt" % en, {"up": quilt(a, b, R(id)), "side": quilt_edge(a, R(id + "_side")),
                                              "down": plain((226, 222, 212), R(id + "_down"), 0.04)}, "cloth",
            ["minecraft:white_wool", "minecraft:string", dye(ds[0]), dye(ds[1])])

    return out
