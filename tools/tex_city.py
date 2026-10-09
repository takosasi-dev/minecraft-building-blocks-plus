# -*- coding: utf-8 -*-
"""都市・現代（街並み・工業系）のオリジナル素材。"""

from tex_common import DYES, rng, new, shade, mix, noise, save, custom

GROUP = "city"


def _lum(c):
    return 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]


def _dye(d):
    return f"minecraft:{d}_dye"


def _put(img, x, y, c, a=255):
    img.putpixel((x % 16, y % 16), (*c[:3], a))


def _fill(c):
    return new((*c, 255))


# ---- 色付きレンガ / 小口タイル --------------------------------------------

def _brick(r, base, widths=(8, 8, 8, 8), offs=(0, 4, 0, 4)):
    """widths/offs は段ごとのレンガ長（目地込み）とずらし。上面は長手と小口を交互に。"""
    base = base if _lum(base) > 40 else (48, 46, 52)
    mortar = mix(base, (110, 108, 102), 0.65) if _lum(base) > 150 else mix(base, (196, 192, 184), 0.7)
    img = _fill(mortar)
    for row in range(4):
        w, off = widths[row], offs[row]
        for bi in range(16 // w):
            f = r.uniform(0.86, 1.08)
            c = shade(base, f)
            for dy in range(3):
                for dx in range(w - 1):
                    x, y = off + bi * w + dx, row * 4 + dy
                    k = 1.08 if dy == 0 else (0.88 if dy == 2 else 1.0)
                    _put(img, x, y, shade(c, k * r.uniform(0.93, 1.06)))
    return img


def _small_tile(r, base):
    base = base if _lum(base) > 40 else (40, 40, 46)
    grout = (168, 166, 160) if _lum(base) > 170 else (214, 211, 204)
    img = _fill(grout)
    for row in range(4):
        for bi in range(2):
            c = shade(base, r.uniform(0.9, 1.06))  # 焼きムラ
            for dy in range(3):
                for dx in range(7):
                    x, y = bi * 8 + dx, row * 4 + dy
                    k = 1.0
                    if dy == 0:
                        k = 1.14
                    elif dy == 2:
                        k = 0.86
                    if dx == 0 and dy == 1:
                        k = 1.07
                    _put(img, x, y, shade(c, k * r.uniform(0.97, 1.03)))
            _put(img, bi * 8 + 1, row * 4, shade(c, 1.3))  # つや
    return img


def _tile_backing(r, base):
    """小口タイルの上下面: 下地モルタル。縁 1px だけタイルの小口が見える。"""
    base = base if _lum(base) > 40 else (40, 40, 46)
    img = noise(_fill((150, 148, 142)), r, 0.04)
    for _ in range(8):
        _put(img, r.randrange(16), r.randrange(16), (132, 130, 125))
    for i in range(16):
        for x, y in ((i, 0), (i, 15), (0, i), (15, i)):
            _put(img, x, y, shade(base, r.uniform(0.9, 1.0)))
    return img


# ---- 道路 ------------------------------------------------------------------

ASPHALT = (62, 62, 66)


def _asphalt(r):
    img = _fill(ASPHALT)
    for y in range(16):
        for x in range(16):
            v = r.random()
            if v < 0.14:
                _put(img, x, y, (92, 92, 95))
            elif v < 0.24:
                _put(img, x, y, (46, 46, 49))
    return noise(img, r, 0.04)


def _paint(img, r, cols, color):
    for y in range(16):
        for x in cols:
            c = color if r.random() > 0.12 else mix(color, ASPHALT, 0.35)
            _put(img, x, y, shade(c, r.uniform(0.95, 1.03)))
    return img


def _manhole(r):
    img = _asphalt(r)
    iron = (92, 88, 84)
    for y in range(16):
        for x in range(16):
            d = ((x - 7.5) ** 2 + (y - 7.5) ** 2) ** 0.5
            if d > 7.6:
                continue
            if d > 6.7:
                c = (120, 116, 110)
            elif d > 5.9:
                c = (60, 57, 54)
            elif x % 3 == 1 and y % 3 == 1:
                c = (128, 123, 116)  # 滑り止めの凸
            elif (x + y) % 3 == 0:
                c = (76, 72, 68)
            else:
                c = iron
            _put(img, x, y, shade(c, r.uniform(0.95, 1.05)))
    for x, y in ((7, 7), (8, 7), (7, 8), (8, 8)):
        _put(img, x, y, (140, 134, 124))
    return img


def _paver(r, palette):
    joint = (78, 74, 70)
    img = _fill(joint)
    # 8x8 の区画ごとに縦横を入れ替えるバスケット織り（8x4 のブロック 2枚）
    for cy in range(2):
        for cx in range(2):
            horiz = (cx + cy) % 2 == 0
            for k in range(2):
                c = shade(r.choice(palette), r.uniform(0.9, 1.06))
                for a in range(7):
                    for b in range(3):
                        x, y = (a, k * 4 + b) if horiz else (k * 4 + b, a)
                        kk = 1.1 if (y if horiz else x) == (k * 4) else 1.0
                        _put(img, cx * 8 + x, cy * 8 + y, shade(c, kk * r.uniform(0.95, 1.05)))
    return img


# ---- コンクリート・石 --------------------------------------------------------

def _exposed_concrete(r):
    img = noise(_fill((170, 170, 165)), r, 0.035)
    for _ in range(7):  # 気泡跡
        _put(img, r.randrange(16), r.randrange(16), (140, 140, 136))
    for i in range(16):  # 型枠の継ぎ目
        _put(img, i, 15, shade(img.getpixel((i, 15)), 0.9))
        _put(img, 15, i, shade(img.getpixel((15, i)), 0.93))
    for hx in (3, 11):  # Pコン穴
        for hy in (3, 11):
            for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1)):
                _put(img, hx + dx, hy + dy, (104, 104, 100))
            _put(img, hx, hy, (88, 88, 85))
            _put(img, hx + 2, hy + 1, (185, 185, 180))
            _put(img, hx + 1, hy + 2, (185, 185, 180))
    return img


def _cmu(r):
    joint = (98, 98, 96)
    img = _fill(joint)
    for row in range(2):
        off = 0 if row == 0 else 8
        c = shade((150, 150, 146), r.uniform(0.95, 1.04))
        for bi in range(1):
            for dy in range(7):
                for dx in range(15):
                    x, y = off + dx, row * 8 + dy
                    v = r.random()
                    cc = shade(c, 0.86) if v < 0.18 else (shade(c, 1.08) if v < 0.3 else c)
                    if dy == 0:
                        cc = shade(cc, 1.08)
                    elif dy == 6:
                        cc = shade(cc, 0.9)
                    _put(img, x, y, cc)
    return img


def _cmu_top(r):
    """上下面: 16x8 のブロック 2個（段ずらし）それぞれに空洞 2つ。"""
    img = _fill((98, 98, 96))
    for row in range(2):
        off = 0 if row == 0 else 8
        c = shade((150, 150, 146), r.uniform(0.95, 1.04))
        for dy in range(7):
            for dx in range(15):
                hole = dy in (2, 3, 4) and (dx in range(2, 6) or dx in range(9, 13))
                if hole:
                    cc = (44, 44, 44) if dy > 2 else (64, 64, 63)  # 空洞（奥ほど暗い）
                else:
                    cc = shade(c, r.uniform(0.9, 1.06))
                _put(img, off + dx, row * 8 + dy, cc)
    return img


def _vein(img, r, color, n, steps):
    for _ in range(n):
        x, y = r.randrange(16), r.randrange(16)
        dx = r.choice((-1, 1))
        for i in range(steps):
            t = 0.5 if i in (0, steps - 1) else 0.0
            old = img.getpixel((x % 16, y % 16))
            _put(img, x, y, mix(color, old, t))
            if r.random() < 0.6:
                y += 1
            if r.random() < 0.55:
                x += dx
            if r.random() < 0.12:
                dx = -dx


def _marble(r, base, vein):
    img = noise(_fill(base), r, 0.03)
    for _ in range(14):  # ぼんやりした雲
        cx, cy = r.randrange(16), r.randrange(16)
        _put(img, cx, cy, mix(img.getpixel((cx, cy)), vein, 0.15))
    _vein(img, r, vein, 3, 14)
    return img


def _terrazzo(r, base, chips):
    img = noise(_fill(base), r, 0.03)
    for i in range(34):
        c = shade(chips[i % len(chips)], r.uniform(0.9, 1.1))
        x, y = r.randrange(16), r.randrange(16)
        _put(img, x, y, c)
        if r.random() < 0.3:
            _put(img, x + 1, y, c)
    return img


# ---- 金属 --------------------------------------------------------------------

def _panel_edge(img, hi=1.12, lo=0.8):
    for i in range(16):
        for (x, y), k in (((i, 0), hi), ((0, i), hi), ((i, 15), lo), ((15, i), lo)):
            _put(img, x, y, shade(img.getpixel((x, y)), k))
    return img


def _steel(r, base=(138, 142, 146)):
    img = new()
    for y in range(16):
        rf = r.uniform(0.97, 1.03)  # 横方向のヘアライン
        for x in range(16):
            _put(img, x, y, shade(base, rf * r.uniform(0.98, 1.02)))
    return img


def _checker(r):
    img = _steel(r, (142, 145, 149))
    for cy in range(4):
        for cx in range(4):
            ox, oy = cx * 4, cy * 4
            pts = ((1, 1), (2, 2)) if (cx + cy) % 2 == 0 else ((2, 1), (1, 2))
            for x, y in pts:  # 影を先に、凸を後に
                _put(img, ox + x + 1, oy + y + 1, (96, 98, 102))
            for x, y in pts:
                _put(img, ox + x, oy + y, (196, 198, 202))
    return img


def _rust(r):
    img = _steel(r, (118, 116, 113))
    blobs = [(r.uniform(0, 16), r.uniform(0, 16), r.uniform(1.8, 3.4)) for _ in range(9)]
    px = img.load()
    for y in range(16):
        for x in range(16):
            s = 0.0
            for bx, by, br in blobs:
                dx = min(abs(x - bx), 16 - abs(x - bx))
                dy = min(abs(y - by), 16 - abs(y - by))
                s = max(s, 1 - ((dx * dx + dy * dy) ** 0.5) / br)
            s += r.uniform(-0.25, 0.25)
            if s > 0.55:
                px[x, y] = (*shade((150, 72, 34), r.uniform(0.9, 1.1)), 255)
            elif s > 0.25:
                px[x, y] = (*shade((150, 108, 78), r.uniform(0.9, 1.08)), 255)
    for bx, by, _ in blobs[:3]:  # 垂れ跡
        x, y = int(bx), int(by)
        for i in range(r.randrange(3, 7)):
            old = img.getpixel((x % 16, (y + i) % 16))
            _put(img, x, y + i, mix(old, (140, 70, 36), 0.5))
    return _panel_edge(img, 1.08, 0.78)


def _riveted(r):
    img = _panel_edge(_steel(r, (126, 130, 136)))
    spots = [(x, 2) for x in (2, 6, 10, 13)] + [(x, 13) for x in (2, 6, 10, 13)]
    spots += [(2, 6), (2, 10), (13, 6), (13, 10)]
    for x, y in spots:
        _put(img, x, y, (190, 194, 200))
        _put(img, x + 1, y + 1, (78, 80, 84))
        _put(img, x + 1, y, (150, 154, 160))
    return img


def _corrugated(r, base):
    img = new()
    ks = (1.18, 1.02, 0.76, 0.9)
    for y in range(16):
        for x in range(16):
            _put(img, x, y, shade(base, ks[x % 4] * r.uniform(0.97, 1.03)))
    return img


def _corrugated_end(r, base):
    """上下面: 重ねた波板の断面。側面の山谷と同じ 4px 周期の波線を 2段。"""
    img = noise(_fill(shade(base, 0.38)), r, 0.05)
    wave = (0, 1, 2, 1)
    for row in range(2):
        for x in range(16):
            y = row * 8 + 3 + wave[x % 4]
            _put(img, x, y, shade(base, 1.12 * r.uniform(0.96, 1.04)))
            _put(img, x, y + 1, shade(base, 0.7))
    return img


def _grating(r):
    img = new()
    for y in range(16):
        for x in range(16):
            bear, cross = x % 4 == 0, y % 8 == 0
            if bear and cross:
                _put(img, x, y, (150, 152, 154))
            elif bear:
                _put(img, x, y, shade((118, 120, 123), r.uniform(0.95, 1.05)))
            elif cross:
                _put(img, x, y, shade((92, 94, 97), r.uniform(0.95, 1.05)))
    return img


def _chain_link(r):
    img = new()
    for y in range(16):
        for x in range(16):
            a, b = (x + y) % 8 == 0, (x - y) % 8 == 0
            if a and b:
                c = (182, 186, 188)
            elif a:
                c = (150, 154, 157)
            elif b:
                c = (118, 122, 126)
            else:
                continue
            _put(img, x, y, c)
    return img


# ---- 照明・ガラス ------------------------------------------------------------

def _light_panel(base):
    img = _fill((150, 152, 156))
    for y in range(1, 15):
        for x in range(1, 15):
            k = 0.93 if x in (1, 14) or y in (1, 14) else (0.98 if (x + y) % 2 else 1.0)
            _put(img, x, y, shade(base, k))
    for i in range(16):
        _put(img, i, 15, (118, 120, 124))
        _put(img, 15, i, (118, 120, 124))
    return img


HOUSING = (150, 152, 156)


def _housing_side(r, glow):
    """照明の側面: 金属の筐体、下端に拡散板の縁が光る。"""
    img = _steel(r, HOUSING)
    for x in range(16):
        _put(img, x, 0, shade(HOUSING, 1.1))
        _put(img, x, 13, (104, 106, 110))
        _put(img, x, 14, shade(glow, 0.95))
        _put(img, x, 15, glow)
    return img


def _housing_back(r, base=HOUSING):
    """照明の背面・誘導灯の筐体: 縁取りした鋼板に取付ネジ 4つ。"""
    img = _panel_edge(_steel(r, base))
    for x, y in ((3, 3), (12, 3), (3, 12), (12, 12)):
        _put(img, x, y, shade(base, 0.55))
        _put(img, x - 1, y - 1, shade(base, 1.25))
    return img


EXIT = [
    "FFFFFFFFFFFFFFFF",
    "FggggggggggggggF",
    "FgggggggggWWWWgF",
    "FgggWWggggWggWgF",
    "FgggWWggggWggWgF",
    "FggWWWWgggWggWgF",
    "FgWgWWgWggWggWgF",
    "FgggWWggggWggWgF",
    "FgggWgWgggWggWgF",
    "FggWgggWggWggWgF",
    "FgWgggggWgWggWgF",
    "FggggggggggggWgF",
    "FgWWWWWWggWWWWgF",
    "FggggggWgggggggF",
    "FggggggggggggggF",
    "FFFFFFFFFFFFFFFF",
]


def _exit_sign():
    pal = {"F": (58, 60, 62), "g": (28, 160, 86), "W": (240, 250, 244)}
    img = new()
    for y, row in enumerate(EXIT):
        for x, ch in enumerate(row):
            _put(img, x, y, pal[ch])
    return img


def _frosted(r):
    img = new()
    for y in range(16):
        for x in range(16):
            _put(img, x, y, shade((222, 232, 236), r.uniform(0.96, 1.03)), r.randrange(140, 172))
    return img


def _window(r, frame, glass, ga):
    img = new()
    for y in range(16):
        for x in range(16):
            if x in (0, 15) or y in (0, 15):
                k = 1.1 if x == 0 or y == 0 else 0.82
                _put(img, x, y, shade(frame, k))
            elif (x + y) % 16 in (9, 10) or (x + y) % 16 == 13:  # 映り込みの斜め筋
                _put(img, x, y, shade(glass, 1.35), min(255, ga + 50))
            else:
                _put(img, x, y, shade(glass, r.uniform(0.97, 1.03)), ga)
    return img


def _window_sill(r, frame, glass, ga):
    """上下面: サッシの枠を上から見た形。中央の溝にガラスの小口。横向き＝壁の向き。"""
    img = new()
    prof = {0: 1.1, 1: 1.0, 2: 1.0, 3: 0.9, 4: 1.05, 5: 1.0, 6: 0.72, 9: 0.72, 10: 1.0, 11: 1.05,
            12: 0.9, 13: 1.0, 14: 1.0, 15: 0.82}
    for y in range(16):
        for x in range(16):
            if y in (7, 8):
                _put(img, x, y, shade(glass, 0.8), min(255, ga + 80))
            else:
                _put(img, x, y, shade(frame, prof[y] * r.uniform(0.98, 1.02)))
    return img


# ---- 外装など ----------------------------------------------------------------

def _sound_barrier(r):
    base = (116, 138, 128)
    img = new()
    for y in range(16):
        for x in range(16):
            m = y % 8
            if m == 0:
                c = shade(base, 0.62)
            elif m == 1:
                c = shade(base, 1.14)
            elif m in (3, 5) and x % 2 == 0:
                c = shade(base, 0.55)  # 吸音孔
            elif m == 7:
                c = shade(base, 0.88)
            else:
                c = shade(base, r.uniform(0.97, 1.03))
            _put(img, x, y, c)
    return img


def _siding(r, base):
    img = new()
    joints = {row: r.randrange(16) for row in range(4)}
    for y in range(16):
        row, m = divmod(y, 4)
        for x in range(16):
            k = (1.1, 1.0, 0.97, 0.7)[m] * r.uniform(0.98, 1.02)
            if x == joints[row] and m != 3:
                k = 0.78
            _put(img, x, y, shade(base, k))
    return img


def _panel_profile(r, face, core, face_rows):
    """防音壁・サイディングの上下面: 表裏の板（face_rows 行）と中の芯材。横向き＝壁の向き。"""
    img = noise(_fill(core), r, 0.06)
    for y in face_rows:
        edge = y in (face_rows[0], face_rows[-1])
        for x in range(16):
            _put(img, x, y, shade(face, (0.85 if edge else 1.05) * r.uniform(0.97, 1.03)))
            _put(img, x, 15 - y, shade(face, (0.85 if edge else 1.05) * r.uniform(0.97, 1.03)))
    return img


def _foam(r):
    img = noise(_fill((236, 152, 164)), r, 0.04)
    for _ in range(18):
        _put(img, r.randrange(16), r.randrange(16), (248, 182, 190))
    for i in range(16):
        _put(img, i, 15, (196, 118, 130))
    return img


# ---- 定義 --------------------------------------------------------------------

def build(out_dir: str) -> list[dict]:
    mats = []

    def add(id, ja, en, img, kind, craft, count=1, faces=None, **kw):
        """faces: {"up"/"down"/"front": Image}。同じ Image は 1枚だけ保存して使い回す。"""
        tex = {"side": save(img, out_dir, id)}
        done = []
        for face, im in (faces or {}).items():
            hit = [p for im2, p in done if im2 is im]
            tex[face] = hit[0] if hit else save(im, out_dir, f"{id}_{face}")
            done.append((im, tex[face]))
        mats.append(custom(id, ja, en, tex, kind, craft, count, group=GROUP, **kw))

    for d, ja, en, rgb in DYES:
        add(f"city_brick_{d}", f"{ja}のレンガ", f"{en} Bricks",
            _brick(rng(f"city_brick_{d}"), rgb), "stone", ["minecraft:brick"] * 4 + [_dye(d)],
            faces=dict.fromkeys(("up", "down"), _brick(rng(f"city_brick_{d}_top"), rgb, (8, 4, 8, 4), (0, 2, 4, 2))))
    for d, ja, en, rgb in DYES:
        add(f"city_small_tile_{d}", f"{ja}の小口タイル", f"{en} Facade Tiles",
            _small_tile(rng(f"city_small_tile_{d}"), rgb), "clay",
            ["minecraft:clay_ball"] * 4 + [_dye(d)], 2,
            faces=dict.fromkeys(("up", "down"), _tile_backing(rng(f"city_small_tile_{d}_top"), rgb)))

    # 道路: 側面・底面はアスファルト、上面だけ線を引く
    road = ["minecraft:gravel", "minecraft:gravel", "minecraft:coal"]
    add("city_asphalt", "アスファルト", "Asphalt", _asphalt(rng("city_asphalt")), "stone", road, 2)
    asphalt_tex = mats[-1]["tex"]["side"]
    lines = [
        ("city_road_white_line", "道路（白線）", "Road (White Line)", (7, 8), (226, 226, 218), ["white"]),
        ("city_road_yellow_line", "道路（黄色線）", "Road (Yellow Line)", (7, 8), (232, 178, 38), ["yellow"]),
        ("city_road_crosswalk", "道路（横断歩道）", "Road (Crosswalk)", range(4, 12), (226, 226, 218),
         ["white", "white"]),
    ]
    for id, ja, en, cols, color, dyes in lines:
        top = save(_paint(_asphalt(rng(id)), rng(id + "_p"), cols, color), out_dir, id + "_top")
        mats.append(custom(id, ja, en, {"side": asphalt_tex, "up": top}, "stone",
                           road + [_dye(d) for d in dyes], 2, group=GROUP, rotate=True))
    top = save(_manhole(rng("city_manhole")), out_dir, "city_manhole_top")
    mats.append(custom("city_manhole", "マンホールの蓋", "Manhole Cover", {"side": asphalt_tex, "up": top},
                       "metal", ["minecraft:iron_ingot", "minecraft:iron_ingot", "minecraft:gravel",
                                 "minecraft:coal"], group=GROUP))
    add("city_paver", "歩道タイル", "Sidewalk Pavers",
        _paver(rng("city_paver"), [(150, 84, 66), (170, 104, 80), (152, 148, 142)]), "stone",
        ["minecraft:brick", "minecraft:stone", "minecraft:gravel"], 4)
    add("city_paver_gray", "灰色の歩道タイル", "Gray Sidewalk Pavers",
        _paver(rng("city_paver_gray"), [(150, 148, 142), (132, 130, 126), (166, 163, 156)]), "stone",
        ["minecraft:smooth_stone", "minecraft:stone", "minecraft:gravel"], 4)

    add("city_exposed_concrete", "打ちっぱなしコンクリート", "Exposed Concrete",
        _exposed_concrete(rng("city_exposed_concrete")), "stone",
        ["minecraft:gravel", "minecraft:sand", "minecraft:smooth_stone"], 2)
    add("city_cmu", "コンクリートブロック", "Concrete Masonry Units", _cmu(rng("city_cmu")), "stone",
        ["minecraft:gravel", "minecraft:gravel", "minecraft:stone", "minecraft:stone"], 4,
        faces=dict.fromkeys(("up", "down"), _cmu_top(rng("city_cmu_top"))), rotate=True)
    add("city_marble_white", "白い大理石", "White Marble",
        _marble(rng("city_marble_white"), (228, 227, 222), (150, 152, 160)), "stone",
        ["minecraft:quartz", "minecraft:quartz", "minecraft:stone"], 2)
    add("city_marble_black", "黒い大理石", "Black Marble",
        _marble(rng("city_marble_black"), (36, 36, 42), (196, 196, 200)), "stone",
        ["minecraft:quartz", "minecraft:quartz", "minecraft:stone", "minecraft:coal"], 2)
    add("city_terrazzo", "テラゾー", "Terrazzo",
        _terrazzo(rng("city_terrazzo"), (208, 203, 192),
                  [(80, 80, 82), (40, 40, 42), (170, 84, 62), (104, 140, 110), (246, 246, 240)]), "stone",
        ["minecraft:quartz", "minecraft:gravel", "minecraft:sand"], 2)
    add("city_terrazzo_dark", "黒いテラゾー", "Dark Terrazzo",
        _terrazzo(rng("city_terrazzo_dark"), (70, 70, 74),
                  [(200, 200, 196), (150, 150, 148), (180, 96, 70), (230, 230, 226)]), "stone",
        ["minecraft:quartz", "minecraft:gravel", "minecraft:sand", "minecraft:coal"], 2)

    ingot, nug = "minecraft:iron_ingot", "minecraft:iron_nugget"
    add("city_steel_plate", "鉄板", "Steel Plate", _panel_edge(_steel(rng("city_steel_plate"))), "metal",
        [ingot, ingot, nug], 2)  # 鉄＋滑らかな石の組み合わせは統合駆動系アドオンの波板などと被る
    add("city_checker_plate", "縞鋼板", "Checker Plate", _checker(rng("city_checker_plate")), "metal",
        [ingot, ingot, nug, nug], 2)
    add("city_rusty_plate", "錆びた鉄板", "Rusty Steel Plate", _rust(rng("city_rusty_plate")), "metal",
        [ingot, ingot, "minecraft:smooth_stone", _dye("orange")], 2)
    add("city_riveted_plate", "リベット鋼板", "Riveted Steel Plate", _riveted(rng("city_riveted_plate")),
        "metal", [ingot, ingot, "minecraft:smooth_stone", nug], 2)
    for key, ja, en, rgb, extra in (
        ("silver", "", "", (168, 172, 175), []),
        ("red", "赤い", "Red ", (156, 54, 44), [_dye("red")]),
        ("blue", "青い", "Blue ", (58, 92, 150), [_dye("blue")]),
        ("green", "緑の", "Green ", (74, 120, 82), [_dye("green")]),
    ):
        id = "city_corrugated" if key == "silver" else f"city_corrugated_{key}"
        add(id, f"{ja}波板", f"{en}Corrugated Metal", _corrugated(rng(id), rgb), "metal",
            [ingot, nug, nug, nug] + extra, 2, rotate=True,
            faces=dict.fromkeys(("up", "down"), _corrugated_end(rng(id + "_top"), rgb)))
    add("city_grating", "グレーチング", "Steel Grating", _grating(rng("city_grating")), "metal",
        ["minecraft:iron_bars", "minecraft:iron_bars", nug], 2, render="alpha_test")
    add("city_chain_link", "金網", "Chain-Link Fence", _chain_link(rng("city_chain_link")), "metal",
        [nug, nug, nug, nug], 2, render="alpha_test")

    lamp = ["minecraft:glowstone_dust", "minecraft:glass", nug]
    for key, ja, en, rgb, extra in (
        ("white", "白色", "White", (246, 249, 252), []),
        ("warm", "電球色", "Warm", (255, 222, 164), [_dye("yellow")]),
        ("blue", "青白色", "Cool Blue", (184, 216, 255), [_dye("light_blue")]),
    ):
        id = f"city_light_panel_{key}"
        add(id, f"{ja}の照明パネル", f"{en} Light Panel", _housing_side(rng(id), rgb), "glass", lamp + extra,
            light=15, faces={"down": _light_panel(rgb), "up": _housing_back(rng(id + "_up"))})
    ex = _housing_back(rng("city_exit_sign"), (74, 76, 80))
    add("city_exit_sign", "誘導灯", "Exit Sign", ex, "glass", lamp + [_dye("green")], light=12,
        faces={"front": _exit_sign()}, rotate=True)

    add("city_frosted_glass", "すりガラス", "Frosted Glass", _frosted(rng("city_frosted_glass")), "glass",
        ["minecraft:glass", "minecraft:glass", "minecraft:sand"], 2, render="blend")
    for id, ja, en, frame, glass, ga, extra in (
        ("city_window", "窓", "Window", (176, 178, 182), (150, 192, 218), 110, []),
        ("city_window_dark", "スモークの窓", "Tinted Window", (52, 52, 58), (44, 54, 66), 175, [_dye("black")]),
    ):
        add(id, ja, en, _window(rng(id), frame, glass, ga), "glass",
            ["minecraft:glass", "minecraft:glass", nug, nug] + extra, 2, render="blend", rotate=True,
            faces=dict.fromkeys(("up", "down"), _window_sill(rng(id + "_top"), frame, glass, ga)))

    add("city_sound_barrier", "防音壁", "Sound Barrier Panel", _sound_barrier(rng("city_sound_barrier")),
        "metal", [ingot, nug, nug, "minecraft:smooth_stone"], 2, rotate=True,
        faces=dict.fromkeys(("up", "down"), _panel_profile(rng("city_sound_barrier_top"), (116, 138, 128),
                                                           (176, 170, 140), (0, 1))))
    for key, ja, en, rgb, craft in (
        ("white", "白い", "White", (226, 226, 218), ["minecraft:smooth_stone", "minecraft:sand", _dye("white")]),
        ("gray", "灰色の", "Gray", (116, 120, 124), ["minecraft:smooth_stone", "minecraft:sand", _dye("gray")]),
        ("beige", "ベージュの", "Beige", (204, 188, 156), ["minecraft:smooth_stone", "minecraft:sand",
                                                           "minecraft:sand"]),
    ):
        id = f"city_siding_{key}"
        add(id, f"{ja}外壁サイディング", f"{en} Siding", _siding(rng(id), rgb), "stone", craft, 4, rotate=True,
            faces=dict.fromkeys(("up", "down"), _panel_profile(rng(id + "_top"), rgb, (150, 132, 104), (0, 1, 2))))
    add("city_insulation", "断熱材", "Foam Insulation Board", _foam(rng("city_insulation")), "cloth",
        ["minecraft:string", "minecraft:string", "minecraft:paper", _dye("pink")], 2)
    return mats
