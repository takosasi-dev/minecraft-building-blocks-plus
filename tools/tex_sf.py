# -*- coding: utf-8 -*-
"""SF・工場（宇宙船・研究施設・工場）のオリジナル素材。build(out_dir) だけを公開する。"""

from tex_common import rng, new, shade, mix, noise, save, custom

GROUP = "sf"
M = "minecraft:"

HULL = (196, 200, 206)
DARK = (62, 66, 74)
CYAN = (90, 244, 240)
ORANGE = (255, 152, 44)
YELLOW = (236, 190, 36)
BLACK = (34, 34, 38)


def _put(img, x, y, c, a=255):
    img.putpixel((x % 16, y % 16), (*c[:3], a))


def _plate(r, base, amount=0.025):
    """横ヘアラインの入った金属板。"""
    img = new()
    for y in range(16):
        rf = r.uniform(0.98, 1.02)
        for x in range(16):
            _put(img, x, y, shade(base, rf * r.uniform(1 - amount, 1 + amount)))
    return img


def _edge(img, hi=1.12, lo=0.8):
    for i in range(16):
        for (x, y), k in (((i, 0), hi), ((0, i), hi), ((i, 15), lo), ((15, i), lo)):
            _put(img, x, y, shade(img.getpixel((x, y)), k))
    return img


def _hseam(img, y, x0=0, x1=16, lo=0.62, hi=1.15):
    for x in range(x0, x1):
        _put(img, x, y, shade(img.getpixel((x % 16, y % 16)), lo))
        _put(img, x, y + 1, shade(img.getpixel((x % 16, (y + 1) % 16)), hi))


def _vseam(img, x, y0=0, y1=16, lo=0.62, hi=1.15):
    for y in range(y0, y1):
        _put(img, x, y, shade(img.getpixel((x % 16, y % 16)), lo))
        _put(img, x + 1, y, shade(img.getpixel(((x + 1) % 16, y % 16)), hi))


def _screw(img, x, y, base):
    _put(img, x, y, shade(base, 1.3))
    _put(img, x + 1, y + 1, shade(base, 0.55))


def _stripes(img, x0, y0, x1, y1, a=YELLOW, b=BLACK, period=8, r=None):
    """斜めの警告ストライプ（16px 周期でつながる）。"""
    for y in range(y0, y1):
        for x in range(x0, x1):
            c = a if ((x + y) // (period // 2)) % 2 == 0 else b
            _put(img, x, y, shade(c, r.uniform(0.92, 1.05) if r else 1))


# ---- 外板 --------------------------------------------------------------------

def _hull(r, base, dark=False):
    """宇宙船の外板: 段ずらしの継ぎ目とパネル四隅のネジ。"""
    img = _plate(r, base)
    _hseam(img, 7)
    _hseam(img, 15)
    _vseam(img, 5, 0, 7)
    _vseam(img, 11, 8, 15)
    for x, y in ((1, 1), (3, 5), (7, 1), (13, 5), (1, 9), (9, 9), (13, 13), (3, 13)):
        _screw(img, x, y, base)
    # 塗装の違うパネルを1枚
    tint = mix(base, (70, 110, 170), 0.25) if not dark else mix(base, (170, 70, 50), 0.3)
    for y in range(9, 15):
        for x in range(12, 16):
            if (x, y) != (13, 13):
                _put(img, x, y, shade(tint, r.uniform(0.97, 1.03)))
    return img


def _glow_line(r, glow):
    """暗色の外板に横一本の発光ライン。どの面もつながる。"""
    img = _plate(r, DARK)
    for x in range(16):
        _put(img, x, 5, shade(DARK, 0.6))
        _put(img, x, 6, mix(DARK, glow, 0.45))
        _put(img, x, 7, mix(glow, (255, 255, 255), 0.45))
        _put(img, x, 8, mix(glow, (255, 255, 255), 0.3))
        _put(img, x, 9, mix(DARK, glow, 0.45))
        _put(img, x, 10, shade(DARK, 1.2))
        _put(img, x, 0, shade(DARK, 1.12))
        _put(img, x, 15, shade(DARK, 0.75))
    for x in (2, 13):
        _screw(img, x, 2, DARK)
        _screw(img, x, 12, DARK)
    return img


def _hex(r, base):
    """装甲の六角プレート（16px 周期のずらし格子のボロノイ）。"""
    centers = [(3.5, 3.5), (11.5, 3.5), (7.5, 11.5), (15.5, 11.5)]

    def cell(x, y):
        best = []
        for i, (cx, cy) in enumerate(centers):
            dx, dy = abs(x % 16 - cx), abs(y % 16 - cy)
            dx, dy = min(dx, 16 - dx), min(dy, 16 - dy)
            best.append((dx * dx + dy * dy * 1.3, i))
        return min(best)

    img = new()
    shades = [r.uniform(0.9, 1.08) for _ in centers]
    for y in range(16):
        for x in range(16):
            d, i = cell(x, y)
            if cell(x + 1, y)[1] != i or cell(x, y + 1)[1] != i:
                c = shade(base, 0.52)  # 境目は右・下側の1px
            elif cell(x - 1, y)[1] != i or cell(x, y - 1)[1] != i:
                c = shade(base, shades[i] * 1.18)  # 面取りのハイライト
            else:
                c = shade(base, shades[i] * r.uniform(0.97, 1.03))
            _put(img, x, y, c)
    return img


def _heat_tile(r):
    """耐熱タイル: 黒いタイルを段ずらしで並べ、焦げムラ。"""
    grout = (104, 104, 108)
    img = new((*grout, 255))
    for row in range(4):
        off = 0 if row % 2 == 0 else 2
        for bi in range(4):
            c = (30, 30, 34) if r.random() > 0.2 else (62, 60, 58)
            c = shade(c, r.uniform(0.9, 1.15))
            for dy in range(3):
                for dx in range(3):
                    _put(img, off + bi * 4 + dx, row * 4 + dy, shade(c, (1.2 if dy == 0 else 1.0) * r.uniform(0.94, 1.06)))
    return img


# ---- 扉 ----------------------------------------------------------------------

def _hatch(r):
    """ハッチ: 警告ストライプの縁取り、中央に十字の補強とハンドル。"""
    img = _plate(r, (150, 154, 160))
    _stripes(img, 0, 0, 16, 16, r=r)
    inner = (150, 154, 160)
    for y in range(3, 13):
        for x in range(3, 13):
            _put(img, x, y, shade(inner, r.uniform(0.97, 1.03)))
    for i in range(16):
        for x, y in ((i, 0), (0, i), (i, 15), (15, i)):
            _put(img, x, y, (70, 72, 78))
    for i in range(3, 13):  # ストライプと中板の段差
        _put(img, i, 3, shade(inner, 1.2))
        _put(img, 3, i, shade(inner, 1.2))
        _put(img, i, 12, shade(inner, 0.7))
        _put(img, 12, i, shade(inner, 0.7))
    for i in range(4, 12):  # 補強の十字
        _put(img, i, 7, shade(inner, 0.82))
        _put(img, 7, i, shade(inner, 0.82))
    for x, y in ((6, 6), (7, 6), (8, 6), (6, 8), (7, 8), (8, 8), (6, 7), (8, 7)):  # 回転ハンドル
        _put(img, x, y, (58, 60, 66))
    _put(img, 7, 7, (200, 60, 50))
    return img


def _bulkhead(r):
    """隔壁の扉板: 中央の合わせ目、補強リブ、下端の警告ストライプ、上の状態灯。"""
    base = (116, 122, 132)
    img = _plate(r, base)
    _stripes(img, 0, 13, 16, 16, r=r)
    for x in range(16):
        for y, k in ((3, 1.15), (4, 0.72), (10, 1.15), (11, 0.72), (12, 0.6)):
            _put(img, x, y, shade(base, k))
    for y in range(0, 13):
        _put(img, 7, y, shade(base, 0.5))
        _put(img, 8, y, shade(base, 1.2))
    for x, y in ((2, 6), (12, 6)):
        _screw(img, x, y, base)
    _put(img, 5, 1, (80, 230, 110))
    _put(img, 10, 1, (230, 60, 50))
    return img


def _shutter(r):
    """シャッター: 3px 周期の横スラット。"""
    base = (160, 166, 170)
    img = new()
    for y in range(16):
        k = (1.14, 1.0, 0.7)[y % 3]
        for x in range(16):
            _put(img, x, y, shade(base, k * r.uniform(0.97, 1.03)))
    for x in range(16):  # 下端の座板
        _put(img, x, 15, (72, 74, 78))
    for y in range(15):  # 両端のガイドレール
        _put(img, 0, y, shade(base, 0.6))
        _put(img, 15, y, shade(base, 0.6))
    return img


def _porthole(r):
    """丸窓ハッチ: 厚い鋼板に丸窓と4本のボルト。"""
    base = (120, 126, 136)
    img = _edge(_plate(r, base))
    for y in range(16):
        for x in range(16):
            d = ((x - 7.5) ** 2 + (y - 7.5) ** 2) ** 0.5
            if d < 4.2:
                g = (40, 70, 104)
                if 1 < (x - y + 16) % 16 < 4 and x + y < 16:
                    g = (150, 196, 226)  # 映り込み
                _put(img, x, y, shade(g, r.uniform(0.95, 1.05)))
            elif d < 5.4:
                _put(img, x, y, shade(base, 1.3 if x + y < 15 else 0.75))
            elif d < 6.1:
                _put(img, x, y, shade(base, 0.6))
    for x, y in ((2, 2), (12, 2), (2, 12), (12, 12)):
        _screw(img, x, y, base)
    return img


# ---- 壁 ----------------------------------------------------------------------

def _pipe_wall(r):
    """配管壁: 暗い壁に縦の配管3本（銀・銅・太い灰）。"""
    img = _plate(r, (52, 54, 60))
    pipes = ((1, 4, (190, 194, 200), 4), (6, 3, (196, 116, 72), None), (10, 5, (132, 136, 142), 11))
    for x0, w, c, flange in pipes:
        prof = {3: [1.25, 1.0, 0.7], 4: [1.3, 1.08, 0.88, 0.62], 5: [1.3, 1.1, 0.95, 0.8, 0.62]}[w]
        for y in range(16):
            for i in range(w):
                _put(img, x0 + i, y, shade(c, prof[i] * r.uniform(0.97, 1.03)))
        if flange is not None:  # 継手のフランジ
            for i in range(-1, w + 1):
                _put(img, x0 + i, flange, shade(c, 1.2))
                _put(img, x0 + i, flange + 1, shade(c, 0.7))
    for y in range(16):  # 影
        _put(img, 5, y, (30, 30, 34))
        _put(img, 9, y, (30, 30, 34))
    return img


def _pipe_ends(r):
    """配管壁の上下面: 管の断面。"""
    img = _plate(r, (52, 54, 60))
    for cx, cy, rad, c in ((3, 3.5, 2.2, (190, 194, 200)), (7.5, 11, 1.8, (196, 116, 72)),
                           (12, 5, 2.7, (132, 136, 142))):
        for y in range(16):
            for x in range(16):
                d = ((x + 0.5 - cx) ** 2 + (y + 0.5 - cy) ** 2) ** 0.5
                if d < rad - 1:
                    _put(img, x, y, shade(c, 0.35))
                elif d < rad:
                    _put(img, x, y, shade(c, 1.15 if x + 0.5 < cx else 0.85))
    return img


def _server_front(r):
    """サーバーラック前面: 3px のユニットが4段、左に LED、右に吸気スリット。"""
    frame = (40, 42, 48)
    img = new((*frame, 255))
    leds = [(80, 230, 110), (80, 230, 110), (255, 170, 40), (80, 170, 255)]
    for u in range(4):
        y0 = u * 4
        for dy in range(3):
            for x in range(1, 15):
                k = 1.25 if dy == 0 else (0.85 if dy == 2 else 1.0)
                _put(img, x, y0 + dy, shade((74, 78, 88), k))
        for i, x in enumerate((2, 4)):
            _put(img, x, y0 + 1, leds[(u + i * 2 + r.randrange(2)) % 4])
        for x in range(7, 14):
            if x % 2 == 1:
                _put(img, x, y0 + 1, (22, 22, 26))
    for y in range(16):
        _put(img, 0, y, (60, 62, 70))
        _put(img, 15, y, (26, 26, 30))
    return img


def _perforated(r, base):
    """サーバー側面・天板: パンチングメタル。"""
    img = _edge(_plate(r, base))
    for y in range(2, 14, 2):
        for x in range(2 + (y // 2) % 2, 14, 2):
            _put(img, x, y, shade(base, 0.35))
    return img


def _vent(r):
    """通気口パネル: 枠付きのルーバー。"""
    base = (140, 146, 152)
    img = _edge(_plate(r, base), 1.18, 0.7)
    for y in range(2, 14):
        m = (y - 2) % 3
        for x in range(2, 14):
            _put(img, x, y, shade(base, (1.2, 0.3, 0.55)[m]))
    for y in range(2, 14):
        _put(img, 1, y, shade(base, 0.8))
        _put(img, 14, y, shade(base, 1.1))
    return img


def _circuit(r):
    """回路パネル: 緑の基板に銅の配線、パッド、黒いチップ。"""
    img = noise(new((30, 92, 56, 255)), r, 0.05)
    trace = (204, 160, 70)
    for _ in range(7):  # 直交するだけの配線（端はパッド）
        x, y = r.randrange(16), r.randrange(16)
        horiz = r.random() < 0.5
        for i in range(r.randrange(6, 13)):
            _put(img, x, y, trace)
            if r.random() < 0.18:
                horiz = not horiz
            if horiz:
                x += 1
            else:
                y += 1
        _put(img, x, y, (236, 210, 130))
    for y in range(5, 11):  # チップ
        for x in range(5, 11):
            _put(img, x, y, (28, 28, 32) if 5 < x < 10 and 5 < y < 10 else (170, 172, 176))
    for i in range(6, 10):
        _put(img, i, 5, (28, 28, 32))
    _put(img, 6, 6, (70, 70, 76))
    return img


def _hazard(r, a, b):
    img = new()
    _stripes(img, 0, 0, 16, 16, a, b, r=r)
    for _ in range(10):  # 擦れ
        x, y = r.randrange(16), r.randrange(16)
        _put(img, x, y, mix(img.getpixel((x, y)), (150, 150, 150), 0.45))
    return img


def _holo(r):
    """ホログラム風ガラス: 薄い青緑に走査線と縁。"""
    img = new()
    for y in range(16):
        for x in range(16):
            if x in (0, 15) or y in (0, 15):
                _put(img, x, y, (150, 255, 250), 200)
            elif y % 3 == 1:
                _put(img, x, y, shade(CYAN, r.uniform(0.95, 1.05)), 130)
            else:
                _put(img, x, y, shade((60, 200, 220), r.uniform(0.95, 1.05)), 70)
    for x, y in ((4, 4), (11, 4), (4, 11), (11, 11)):
        _put(img, x, y, (220, 255, 255), 220)
    return img


def _control_front(r):
    """計器盤の前面: 上に画面（波形）、下にボタンとメーター。"""
    case = (92, 98, 108)
    img = _edge(_plate(r, case))
    for y in range(2, 8):
        for x in range(2, 14):
            _put(img, x, y, (18, 42, 40))
    wave_y = (5, 4, 4, 3, 4, 5, 6, 6, 5, 4, 3, 3)
    for i, x in enumerate(range(2, 14)):
        _put(img, x, wave_y[i], (110, 250, 170))
    for x in range(2, 14):
        _put(img, x, 1, shade(case, 0.6))
    cols = [(220, 60, 50), (240, 190, 40), (80, 200, 90), (70, 140, 230)]
    for i, x in enumerate((2, 4, 6, 8)):
        _put(img, x, 10, cols[i])
        _put(img, x, 11, shade(cols[i], 0.6))
        _put(img, x, 13, (40, 40, 44))
    for y in range(9, 14):  # メーター
        for x in range(10, 14):
            _put(img, x, y, (226, 226, 214))
    _put(img, 11, 12, (200, 40, 40))
    _put(img, 12, 11, (200, 40, 40))
    return img


def _control_top(r):
    """計器盤の天板: 手前側にキーボード列。"""
    case = (92, 98, 108)
    img = _edge(_plate(r, case))
    for y in (10, 12, 14):
        for x in range(2, 14):
            _put(img, x, y, (190, 194, 200) if x % 2 == 0 else shade(case, 0.6))
    return img


# ---- 床 ----------------------------------------------------------------------

CONCRETE = (140, 140, 138)


def _concrete(r):
    img = noise(new((*CONCRETE, 255)), r, 0.05)
    for _ in range(6):
        _put(img, r.randrange(16), r.randrange(16), shade(CONCRETE, 0.85))
    return img


def _floor_tile(r):
    """工場のタイル床（上面）: 8x8 の鋳鉄調タイル4枚、滑り止めの粒。"""
    img = new((70, 72, 74, 255))
    for ty in range(2):
        for tx in range(2):
            c = shade((118, 122, 126), r.uniform(0.94, 1.05))
            for dy in range(7):
                for dx in range(7):
                    k = 1.1 if dy == 0 or dx == 0 else (0.88 if dy == 6 or dx == 6 else 1.0)
                    if dx in (2, 4) and dy in (2, 4) or (dx, dy) == (3, 3):
                        k = 1.35
                    _put(img, tx * 8 + dx, ty * 8 + dy, shade(c, k * r.uniform(0.97, 1.03)))
    return img


def _coat_side(r, coat, rows):
    """床材の側面: 上に表層、その下はコンクリート。"""
    img = _concrete(r)
    for y in range(rows):
        for x in range(16):
            _put(img, x, y, shade(coat, (1.1 if y == 0 else 0.95) * r.uniform(0.97, 1.03)))
    for x in range(16):
        _put(img, x, rows, shade(CONCRETE, 0.7))
    return img


EPOXY = (72, 138, 96)


def _epoxy(r):
    """塗り床（上面）: つやのある緑、片側に黄色の通路線。"""
    img = new()
    for y in range(16):
        for x in range(16):
            _put(img, x, y, shade(EPOXY, r.uniform(0.98, 1.02)))
    for x, y in ((3, 4), (4, 4), (9, 10), (10, 10), (6, 13)):  # つや
        _put(img, x, y, shade(EPOXY, 1.18))
    for y in range(16):
        for x in (13, 14):
            c = YELLOW if r.random() > 0.08 else mix(YELLOW, EPOXY, 0.4)
            _put(img, x, y, shade(c, r.uniform(0.96, 1.03)))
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

    ingot, nug = M + "iron_ingot", M + "iron_nugget"

    # 外板・装甲
    add("sf_hull_panel", "宇宙船の外板", "Starship Hull Plating", _hull(rng("sf_hull_panel"), HULL), "metal",
        [ingot, ingot, M + "quartz", M + "white_dye"], 4)
    add("sf_hull_panel_dark", "暗色の宇宙船外板", "Dark Starship Hull Plating",
        _hull(rng("sf_hull_panel_dark"), DARK, True), "metal", [ingot, ingot, M + "quartz", M + "coal"], 4)
    add("sf_hex_armor", "六角装甲板", "Hexagonal Armor Plate", _hex(rng("sf_hex_armor"), (104, 110, 120)),
        "metal", [ingot, ingot, ingot, M + "obsidian"], 4, blast=12)
    add("sf_heat_tile", "耐熱タイル", "Heat Shield Tiles", _heat_tile(rng("sf_heat_tile")), "clay",
        [M + "clay_ball", M + "clay_ball", M + "black_dye", M + "flint"], 4)

    # 発光
    dark_top = _edge(_plate(rng("sf_glow_top"), DARK))
    add("sf_glow_line_cyan", "青緑の発光ラインパネル", "Cyan Light-Strip Panel",
        _glow_line(rng("sf_glow_line_cyan"), CYAN), "metal", [ingot, M + "glowstone_dust", M + "prismarine_crystals"],
        2, light=10, faces=dict.fromkeys(("up", "down"), dark_top))
    add("sf_glow_line_orange", "橙の発光ラインパネル", "Orange Light-Strip Panel",
        _glow_line(rng("sf_glow_line_orange"), ORANGE), "metal", [ingot, M + "glowstone_dust", M + "blaze_powder"],
        2, light=10, faces=dict.fromkeys(("up", "down"), dark_top))
    add("sf_holo_glass", "ホログラムガラス", "Holographic Glass", _holo(rng("sf_holo_glass")), "glass",
        [M + "glass", M + "glass", M + "prismarine_crystals", M + "amethyst_shard"], 2, render="blend", light=5)

    # 扉
    add("sf_hatch", "ハッチ", "Hatch", _hatch(rng("sf_hatch")), "metal",
        [M + "iron_trapdoor", ingot, M + "yellow_dye", M + "black_dye"], 2, door=True)
    edge_top = _edge(_plate(rng("sf_door_top"), (96, 100, 108)))
    add("sf_bulkhead_door", "隔壁の扉板", "Bulkhead Door Panel", _bulkhead(rng("sf_bulkhead_door")), "metal",
        [M + "iron_door", ingot, ingot, M + "yellow_dye"], 2, door=True,
        faces=dict.fromkeys(("up", "down"), edge_top))
    add("sf_shutter", "シャッター", "Roller Shutter", _shutter(rng("sf_shutter")), "metal",
        [ingot, ingot, nug, nug, M + "string"], 4, door=True,
        faces=dict.fromkeys(("up", "down"), edge_top))
    add("sf_porthole_hatch", "丸窓ハッチ", "Porthole Hatch", _porthole(rng("sf_porthole_hatch")), "metal",
        [ingot, ingot, M + "glass_pane"], 2, door=True)

    # 壁
    ends = _pipe_ends(rng("sf_pipe_wall_top"))
    add("sf_pipe_wall", "配管壁", "Pipework Wall", _pipe_wall(rng("sf_pipe_wall")), "metal",
        [M + "copper_ingot", M + "copper_ingot", ingot, nug], 4, faces=dict.fromkeys(("up", "down"), ends))
    rack = (54, 56, 64)
    perf = _perforated(rng("sf_server_side"), rack)
    add("sf_server_rack", "サーバーラック", "Server Rack", perf, "metal",
        [ingot, ingot, M + "redstone", M + "comparator"], 1, light=6, rotate=True,
        faces={"front": _server_front(rng("sf_server_front")), "up": perf, "down": perf})
    add("sf_control_panel", "計器盤", "Control Console", _edge(_plate(rng("sf_control_side"), (92, 98, 108))),
        "metal", [ingot, M + "redstone", M + "glass_pane", M + "stone_button"], 1, rotate=True,
        faces={"front": _control_front(rng("sf_control_front")), "up": _control_top(rng("sf_control_top")),
               "down": _edge(_plate(rng("sf_control_down"), (70, 74, 82)))})
    add("sf_vent_panel", "通気口パネル", "Ventilation Panel", _vent(rng("sf_vent_panel")), "metal",
        [ingot, M + "iron_bars", nug], 2, faces=dict.fromkeys(("up", "down"), edge_top))
    add("sf_circuit_panel", "回路パネル", "Circuit Board Panel", _circuit(rng("sf_circuit_panel")), "metal",
        [M + "redstone", M + "redstone", M + "gold_nugget", M + "green_dye"], 2)
    add("sf_hazard_stripe", "警告ストライプ", "Hazard Stripes", _hazard(rng("sf_hazard_stripe"), YELLOW, BLACK),
        "metal", [ingot, ingot, M + "yellow_dye", M + "black_dye"], 8)  # 鉄1個だと統合駆動系アドオンの看板と被る
    add("sf_hazard_stripe_red", "紅白の警告ストライプ", "Red Hazard Stripes",
        _hazard(rng("sf_hazard_stripe_red"), (228, 228, 224), (190, 44, 38)), "metal",
        [ingot, ingot, M + "red_dye", M + "white_dye"], 8)  # 鉄1個だと統合駆動系アドオンの車止めと被る

    # 床
    conc = _concrete(rng("sf_floor_down"))
    add("sf_factory_floor", "工場の床タイル", "Factory Floor Tiles",
        _coat_side(rng("sf_factory_floor"), (118, 122, 126), 2), "metal",
        [M + "smooth_stone", M + "smooth_stone", nug, M + "gray_dye"], 4,
        faces={"up": _floor_tile(rng("sf_factory_floor_top")), "down": conc})
    add("sf_epoxy_floor", "塗り床", "Epoxy Floor", _coat_side(rng("sf_epoxy_floor"), EPOXY, 1), "stone",
        [M + "smooth_stone", M + "slime_ball", M + "green_dye"], 4, rotate=True,
        faces={"up": _epoxy(rng("sf_epoxy_floor_top")), "down": conc})
    return mats
