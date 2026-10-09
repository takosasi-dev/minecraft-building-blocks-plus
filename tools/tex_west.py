# -*- coding: utf-8 -*-
"""洋館・西洋建築系のオリジナル素材。build(out_dir) だけを公開する。"""

import math

from tex_common import rng, new, mix, noise, save, custom

W, K = (255, 255, 255), (0, 0, 0)
MORTAR = (196, 190, 178)
PLASTER = (234, 228, 212)
TIMBER = (66, 46, 32)
SLATE = (72, 78, 90)


def tone(c, t):
    """t>0 で白へ、t<0 で黒へ寄せる。"""
    return mix(c, W, t) if t >= 0 else mix(c, K, -t)


# ---------------------------------------------------------------- レンガ
def brick(seed, base, flemish=False, header=None, band=None):
    """行高4（3段＋目地）。flemish は長手2px目地1・小口4px目地1…ではなく 小口2+長手4 の周期8。
    band=(y0, y1) の行は石帯（明るい切石）にする。"""
    r = rng(seed)
    img = new(MORTAR)
    px = img.load()
    for row in range(4):
        off = (row % 2) * 4
        tints = [r.uniform(-0.1, 0.08) for _ in range(4)]
        for y in range(row * 4, row * 4 + 4):
            yy = y % 4
            for x in range(16):
                u = (x + off) % 16
                if yy == 3:
                    c = tone(MORTAR, -0.05)
                elif flemish:
                    k = u % 8
                    if k in (2, 7):
                        c = MORTAR
                    else:
                        hd = k < 2
                        c = tone(header if hd else base, tints[u // 8 * 2 + (0 if hd else 1)] * (0.5 if hd else 1))
                        if yy == 0:
                            c = tone(c, 0.08)
                else:
                    if u % 8 == 7:
                        c = MORTAR
                    else:
                        c = tone(base, tints[u // 8] + (0.07 if yy == 0 else (-0.06 if yy == 2 else 0)))
                px[x, y] = (*c, 255)
    noise(img, r, 0.05)
    if header is None and not flemish:  # 黄色いレンガは焼きむらの黒い粒
        for _ in range(14):
            x, y = r.randrange(16), r.randrange(16)
            if y % 4 != 3 and (x + (y // 4 % 2) * 4) % 8 != 7:
                px[x, y] = (*tone(base, -0.35), 255)
    if band:
        stone = (206, 200, 184)
        for y in range(band[0], band[1]):
            for x in range(16):
                if y == band[1] - 1 or x % 16 == 15:
                    c = tone(stone, -0.3)
                elif y == band[0]:
                    c = tone(stone, 0.2)
                else:
                    c = tone(stone, r.uniform(-0.04, 0.04))
                px[x, y] = (*c, 255)
    return img


# ---------------------------------------------------------------- ハーフティンバー
def _timber(px, r, x, y, t=0.0):
    px[x % 16, y % 16] = (*tone(TIMBER, t + r.uniform(-0.06, 0.06)), 255)


def halftimber(seed, kind):
    r = rng(seed)
    img = new(PLASTER)
    px = img.load()
    for y in range(16):
        for x in range(16):
            px[x, y] = (*tone(PLASTER, r.uniform(-0.03, 0.02)), 255)
    if kind == "brick":  # 詰めレンガ（小さなレンガの長手積み）
        for y in range(2, 16):
            for x in range(16):
                off = 2 if ((y - 2) // 3) % 2 else 0
                if (y - 2) % 3 == 2 or (x + off) % 4 == 3:
                    c = tone(MORTAR, -0.05)
                else:
                    c = tone((158, 70, 50), r.uniform(-0.1, 0.06))
                px[x, y] = (*c, 255)
    # 横架材（上2段）と柱（左2列）: 並べると格子になる
    for x in range(16):
        _timber(px, r, x, 0, 0.12)
        _timber(px, r, x, 1, -0.1)
    posts = (0, 8) if kind in ("post", "brick") else (0,)
    for y in range(16):
        for p in posts:
            _timber(px, r, p, y, 0.1)
            _timber(px, r, p + 1, y, -0.12)
    if kind == "cross":  # X 字の筋交い
        for i in range(14):
            for dx in (0, 1):
                _timber(px, r, 2 + i + dx, 2 + i, 0.02)
                _timber(px, r, 15 - i - dx + 0, 2 + i, -0.05)
    elif kind == "post":  # 左右の区画に逆向きの方杖
        for i in range(6):
            _timber(px, r, 2 + i, 7 - i, 0.02)
            _timber(px, r, 3 + i, 7 - i, -0.08)
            _timber(px, r, 15 - i, 7 - i, 0.02)
            _timber(px, r, 14 - i, 7 - i, -0.08)
    return img


# ---------------------------------------------------------------- スレート屋根
def slate_top(seed, base=SLATE):
    """長方形スレートの一文字葺き：行高4、幅4、行ごとに2ずらす。"""
    r = rng(seed)
    img = new(base)
    px = img.load()
    for row in range(4):
        off = (row % 2) * 2
        tints = [r.uniform(-0.12, 0.1) for _ in range(4)]
        hue = [r.choice([(0, 0, 0), (6, 0, 10), (-4, 4, 6)]) for _ in range(4)]
        for y in range(row * 4, row * 4 + 4):
            yy = y % 4
            for x in range(16):
                u = (x + off) % 16
                i = u // 4
                c = tuple(max(0, min(255, a + b)) for a, b in zip(base, hue[i]))
                if u % 4 == 3:
                    t = -0.35
                elif yy == 0:
                    t = -0.3          # 上の段の影
                elif yy == 3:
                    t = 0.18          # 下端（尻）の小口
                else:
                    t = tints[i] - 0.03 * yy
                px[x, y] = (*tone(c, t), 255)
    return noise(img, r, 0.03)


def fishscale_top(seed, base=SLATE):
    """うろこ形スレート：幅8の丸尻が行ごとに半分ずれて重なる（行高4）。"""
    r = rng(seed)
    img = new(base)
    px = img.load()
    scales = [(8 * i + 4 * (j % 2), 4 * j) for j in range(0, 7) for i in range(-1, 3)]
    tint = {s: r.uniform(-0.12, 0.1) for s in scales}
    for y in range(16):
        for x in range(16):
            best = None
            for xc, yb in scales:  # yb: うろこの下端
                dx, dy = x + .5 - xc, y + .5 - (yb - 4)
                if abs(dx) < 4 and -4 < dy and (dy < 0 or dx * dx + dy * dy < 16):
                    if best is None or yb < best[1]:  # 丸尻が下の段の上に見える
                        best = (xc, yb, dx, dy)
            if best is None:
                continue
            xc, yb, dx, dy = best
            d = math.hypot(dx, max(dy, 0))
            if d > 3.1 and dy > -1:
                t = -0.45                      # 丸尻の輪郭
            else:
                t = tint[(xc, yb)] + 0.1 - 0.04 * dx - 0.03 * max(dy, 0)
            px[x, y] = (*tone(base, t), 255)
    return noise(img, r, 0.03)


def slate_layers(seed, base=SLATE, butts=False):
    """屋根の断面：薄い板が2段ごとに重なる。butts で軒先の板尻の区切りも描く。"""
    r = rng(seed)
    img = new(base)
    px = img.load()
    for y in range(16):
        yy = y % 4
        for x in range(16):
            if yy == 0:
                t = 0.15
            elif yy == 1:
                t = -0.05
            elif yy == 2:
                t = -0.2
            else:
                t = -0.55  # 板と板のすき間
            if butts and yy in (0, 1, 2) and (x + (y // 4 % 2) * 2) % 4 == 3:
                t -= 0.25
            px[x, y] = (*tone(base, t + r.uniform(-0.03, 0.03)), 255)
    return img


def battens(seed, wood=(112, 80, 50)):
    """屋根裏：横の野地板（桟木）。"""
    r = rng(seed)
    img = new(wood)
    px = img.load()
    for y in range(16):
        g = r.choice([-0.06, 0, 0.04])
        for x in range(16):
            t = -0.45 if y % 4 == 3 else (0.08 if y % 4 == 0 else g)
            if y % 4 != 3 and x == (y // 4 * 5 + 3) % 16:
                t -= 0.3  # 板の継ぎ目
            px[x, y] = (*tone(wood, t), 255)
    return noise(img, r, 0.03)


# ---------------------------------------------------------------- 漆喰装飾
def plaster(seed, base=(236, 232, 222)):
    r = rng(seed)
    img = new(base)
    return noise(img, r, 0.025)


def cornice(seed):
    """蛇腹（コーニス）：上から繰形・歯飾り・玉縁・平らな帯の断面が横に通る。"""
    r = rng(seed)
    base = (236, 232, 222)
    prof = [0.1, -0.05, -0.25, 0.14, 0.1, -0.02, -0.3, None, None, None, -0.35, 0.12, -0.18, 0.02, 0.0, -0.25]
    img = new(base)
    px = img.load()
    for y in range(16):
        for x in range(16):
            t = prof[y]
            if t is None:  # 歯飾り（デンティル）
                k = x % 4
                t = -0.45 if k == 3 else (0.1 if y == 7 else (-0.05 if k else 0.05))
                if k != 3 and y == 9:
                    t = -0.15
            px[x, y] = (*tone(base, t), 255)
    return noise(img, r, 0.02)


def medallion(seed):
    """天井のメダリオン：花弁8枚の円形浮き彫りと金の中心。"""
    r = rng(seed)
    base, gold = (236, 232, 222), (206, 170, 80)
    img = plaster(seed + "_base", base)
    px = img.load()
    for y in range(16):
        for x in range(16):
            dx, dy = x + .5 - 8, y + .5 - 8
            d, a = math.hypot(dx, dy), math.atan2(dy, dx)
            petal = 4.2 + 1.6 * abs(math.cos(4 * a))
            if d < 1.6:
                c = tone(gold, 0.2 if dx + dy < 0 else -0.1)
            elif d < 2.3:
                c = tone(base, -0.3)
            elif d < petal:
                c = tone(base, 0.06 - 0.05 * (dx + dy) / 4)
                if abs(d - petal) < 0.7:
                    c = tone(base, -0.3 if dx + dy > 0 else 0.1)
            elif d < 6.6:
                c = tone(base, -0.14)                  # 花弁のあいだの彫り込み
            elif d < 7.4:
                c = tone(base, -0.22 if dx + dy > 0 else 0.08)
            elif 7.4 <= d < 7.9:
                c = tone(gold, -0.05)
            else:
                continue
            px[x, y] = (*c, 255)
    return noise(img, r, 0.015)


# ---------------------------------------------------------------- 石造り
def ashlar(seed, base=(150, 148, 140)):
    """城壁の切石：行高 6/5/5、行ごとに継ぎ目をずらす。苔と汚れを少し。"""
    r = rng(seed)
    img = new(base)
    px = img.load()
    rows = [(0, 6, 0), (6, 11, 5), (11, 16, 10)]
    for y0, y1, off in rows:
        tints = [r.uniform(-0.1, 0.08) for _ in range(2)]
        for y in range(y0, y1):
            for x in range(16):
                u = (x + off) % 16
                if y == y1 - 1 or u % 8 == 7:
                    c = tone(base, -0.42)
                elif y == y0 or u % 8 == 0:
                    c = tone(base, tints[u // 8] + 0.12)
                else:
                    c = tone(base, tints[u // 8])
                px[x, y] = (*c, 255)
    noise(img, r, 0.06)
    for _ in range(5):  # 地衣の斑点
        x, y = r.randrange(16), r.randrange(16)
        px[x, y] = (*mix(px[x, y][:3], (120, 132, 80), 0.5), 255)
    return img


def rubble(seed):
    """乱石積み：大小の石（色むら大）と明るい目地。"""
    r = rng(seed)
    mortar = (170, 164, 150)
    pal = [(128, 122, 112), (150, 140, 124), (112, 110, 108), (160, 150, 130), (136, 118, 100)]
    pts = []
    while len(pts) < 9:
        p = (r.uniform(0, 16), r.uniform(0, 16))
        if all(_tdist(*p, *q) > 3.4 for q in pts):
            pts.append(p)
    img = new(mortar)
    px = img.load()
    for y in range(16):
        for x in range(16):
            ds = sorted((_tdist(x + .5, y + .5, *p), i) for i, p in enumerate(pts))
            (d0, i0), (d1, _) = ds[0], ds[1]
            if d1 - d0 < 0.8:
                px[x, y] = (*tone(mortar, r.uniform(-0.05, 0.05)), 255)
                continue
            dx = ((x + .5 - pts[i0][0] + 8) % 16) - 8
            dy = ((y + .5 - pts[i0][1] + 8) % 16) - 8
            t = max(-0.2, min(0.15, -0.07 * (dx + dy) / 3))
            if d1 - d0 < 1.6:
                t -= 0.15
            px[x, y] = (*tone(pal[i0 % len(pal)], t), 255)
    return noise(img, r, 0.05)


def _tdist(ax, ay, bx, by):
    dx, dy = abs(ax - bx) % 16, abs(ay - by) % 16
    return math.hypot(min(dx, 16 - dx), min(dy, 16 - dy))


def arrowslit(seed):
    """十字の矢狭間：切石の中央に細い縦の穴と横の穴。"""
    img = ashlar(seed)
    px = img.load()
    hole = (18, 16, 20)
    for y in range(1, 15):
        for x in range(6, 10):
            slit = (x in (7, 8)) or (y in (7, 8) and 4 <= x <= 11)
            if slit:
                px[x, y] = (*hole, 255)
            elif x == 6 or y in (1, 14):
                px[x, y] = (*tone(px[x, y][:3], 0.2), 255)
    for x in range(4, 12):  # 横の穴
        for y in (7, 8):
            px[x, y] = (*hole, 255)
        c = px[x, 6][:3]
        if x not in (7, 8):
            px[x, 6] = (*tone(c, 0.2), 255)
            px[x, 9] = (*tone(c, -0.25), 255)
    for y in range(1, 15):
        if y not in (7, 8):
            px[9, y] = (*tone(px[9, y][:3], -0.25), 255)
    return img


def flagstone(seed):
    """城の石床：大きさの違う長方形の敷石。"""
    r = rng(seed)
    base = (140, 136, 128)
    img = new(base)
    px = img.load()
    for x0, y0, w, h in ((0, 0, 9, 7), (9, 0, 7, 5), (9, 5, 7, 6), (0, 7, 5, 9), (5, 7, 4, 9), (9, 11, 7, 5)):
        t0 = r.uniform(-0.12, 0.1)
        for y in range(y0, y0 + h):
            for x in range(x0, x0 + w):
                if x == x0 + w - 1 or y == y0 + h - 1:
                    t = -0.45
                elif x == x0 or y == y0:
                    t = t0 + 0.1
                else:
                    t = t0
                px[x, y] = (*tone(base, t), 255)
    noise(img, r, 0.06)
    for _ in range(2):  # ひび
        x, y = r.randint(1, 12), r.randint(1, 12)
        for i in range(r.randint(2, 4)):
            px[(x + i) % 16, (y + (i + 1) // 2) % 16] = (*tone(base, -0.3), 255)
    return img


def slab_side(seed, base=(140, 136, 128)):
    """敷石の厚み（上3段）と下の粗い砕石層。"""
    r = rng(seed)
    img = new(base)
    px = img.load()
    for y in range(16):
        for x in range(16):
            if y < 4:
                t = 0.1 if y == 0 else (-0.45 if y == 3 or x in (8,) else 0)
            else:
                t = r.choice([-0.3, -0.15, -0.05, 0.05])
            px[x, y] = (*tone(base, t), 255)
    return noise(img, r, 0.04)


# ---------------------------------------------------------------- 窓・扉
def window(seed, frame, cols, rows, glass=(196, 222, 232)):
    """枠と格子のガラス窓（半透明）。cols/rows は格子の位置。"""
    r = rng(seed)
    img = new()
    px = img.load()
    for y in range(16):
        for x in range(16):
            if x in (0, 15) or y in (0, 15) or x in cols or y in rows:
                c, a = tone(frame, 0.08 if (x in (0,) or y in (0,)) else (-0.12 if x == 15 or y == 15 else 0)), 255
            else:
                hl = (x + y) % 11 in (0, 1) and (x + y) < 20
                c, a = tone(glass, 0.3 if hl else r.uniform(-0.03, 0.03)), (200 if hl else 140)
            px[x, y] = (*c, a)
    return img


def sill(seed, frame):
    r = rng(seed)
    img = new(frame)
    px = img.load()
    for y in range(16):
        for x in range(16):
            t = -0.3 if y in (0, 15) else (0.1 if y in (1, 2) else -0.04)
            px[x, y] = (*tone(frame, t), 255)
    return noise(img, r, 0.02)


def panel_door(seed, paint, knob=False):
    """四枚鏡板の扉：框・中桟・鏡板（浮き彫りの面取り）。knob で真鍮の取っ手とノッカー。"""
    r = rng(seed)
    img = new(paint)
    px = img.load()
    for y in range(16):
        for x in range(16):
            frame = x in (0, 1, 7, 8, 14, 15) or y in (0, 1, 7, 8, 14, 15)
            if frame:
                t = 0.05 if x in (0, 7) or y in (0, 7) else (-0.12 if x in (15, 8) or y in (15, 8) else 0)
            else:
                lx, ly = (x - 2) % 7 if x < 7 else x - 9, (y - 2) if y < 7 else y - 9
                if lx == 0 or ly == 0:
                    t = -0.25            # 鏡板の溝（影側）
                elif lx == 4 or ly == 4:
                    t = 0.12
                elif lx == 1 or ly == 1:
                    t = 0.15             # 面取り（光側）
                elif lx == 3 or ly == 3:
                    t = -0.12
                else:
                    t = 0.03
            px[x, y] = (*tone(paint, t + r.uniform(-0.02, 0.02)), 255)
    if knob:
        brass = (214, 176, 80)
        px[12, 9] = (*tone(brass, 0.3), 255)
        px[12, 10] = (*tone(brass, -0.25), 255)
        for x, y, t in ((7, 3, 0.1), (8, 3, 0.1), (6, 4, 0.0), (9, 4, -0.2), (7, 5, -0.2), (8, 5, -0.25)):
            px[x, y] = (*tone(brass, t), 255)  # 輪のノッカー
    return img


def plank_door(seed, wood=(122, 86, 52), ring=False):
    """城の板扉：幅4の縦板を鉄帯2本と鋲で留める。ring で鉄輪の取っ手。"""
    r = rng(seed)
    iron = (58, 58, 62)
    img = new(wood)
    px = img.load()
    for b in range(4):
        tint = r.uniform(-0.1, 0.06)
        for y in range(16):
            for i in range(4):
                x = b * 4 + i
                t = -0.4 if i == 3 else (0.1 if i == 0 else tint + r.choice([-0.04, 0, 0.03]))
                px[x, y] = (*tone(wood, t), 255)
    for yb in (3, 11):
        for x in range(16):
            px[x, yb] = (*tone(iron, 0.15), 255)
            px[x, yb + 1] = (*tone(iron, -0.15), 255)
        for x in (1, 5, 9, 13):
            px[x, yb] = (*tone(iron, 0.5), 255)  # 鋲
    if ring:
        for x, y in ((10, 6), (11, 6), (9, 7), (12, 7), (9, 8), (12, 8), (10, 9), (11, 9)):
            px[x, y] = (*tone(iron, 0.25 if y < 8 else -0.1), 255)
    return noise(img, r, 0.02)


def end_grain(seed, wood):
    r = rng(seed)
    img = new(wood)
    px = img.load()
    for y in range(16):
        for x in range(16):
            ring = int(math.hypot(x + .5 - 8, y + .5 - 20) / 1.5) % 2
            px[x, y] = (*tone(wood, 0.06 if ring else -0.08), 255)
    return noise(img, r, 0.03)


def shutter(seed, paint):
    """鎧戸：左右の框と、斜めに並ぶ羽板（明・暗の2段で1枚）。"""
    r = rng(seed)
    img = new(paint)
    px = img.load()
    for y in range(16):
        for x in range(16):
            if x in (0, 1, 14, 15) or y in (0, 15):
                t = 0.1 if x in (0,) or y == 0 else (-0.2 if x == 15 or y == 15 else 0)
            else:
                t = (0.15, -0.05, -0.35)[(y - 1) % 3]
            px[x, y] = (*tone(paint, t + r.uniform(-0.02, 0.02)), 255)
    return img


# ---------------------------------------------------------------- 灯り
def lantern(seed):
    """鉄枠のランタン：黒い鉄の枠と十字の桟、中は暖かく光るガラス。"""
    r = rng(seed)
    iron, glow = (38, 38, 44), (255, 214, 140)
    img = new(glow)
    px = img.load()
    for y in range(16):
        for x in range(16):
            if x in (0, 15) or y in (0, 1, 15) or x in (7, 8) or y == 8:
                c = tone(iron, 0.15 if (x in (0, 7) or y in (0, 8)) else -0.1)
            else:
                d = math.hypot(x + .5 - 8, y + .5 - 9) / 8
                c = tone(glow, 0.2 - 0.3 * d)
            px[x, y] = (*c, 255)
    return noise(img, r, 0.015)


def lantern_cap(seed):
    r = rng(seed)
    iron = (38, 38, 44)
    img = new(iron)
    px = img.load()
    for y in range(16):
        for x in range(16):
            e = min(x, y, 15 - x, 15 - y)
            t = 0.15 if e == 0 else (-0.1 if e == 1 else 0.02)
            if 5 <= x <= 10 and 5 <= y <= 10 and (x + y) % 2 == 0:
                t = -0.6  # 通気穴
            px[x, y] = (*tone(iron, t), 255)
    return noise(img, r, 0.03)


def fireplace(seed, wall):
    """暖炉の正面：石のマントル、レンガの囲い、アーチの中の火。"""
    r = rng(seed)
    img = wall.copy()
    px = img.load()
    stone = (214, 206, 190)
    for y in range(3):
        for x in range(16):
            px[x, y] = (*tone(stone, (0.18, 0.02, -0.3)[y] + r.uniform(-0.03, 0.03)), 255)
    for y in range(4, 16):
        for x in range(2, 14):
            dx = x + .5 - 8
            top = 9 - math.sqrt(max(0, 36 - dx * dx)) * 0.7  # アーチの上端
            if y + .5 < top:
                continue
            if y + .5 < top + 1 or x in (2, 13):
                px[x, y] = (*tone(stone, -0.1), 255)  # アーチの縁石
                continue
            h = 15 - y
            flame = h < 4 + 2 * math.cos(dx * 1.3) and abs(dx) < 4.5
            if y == 15 and abs(dx) < 5:
                c = (92, 54, 30)                       # 薪
            elif flame:
                c = mix((255, 236, 120), (230, 90, 30), min(1, h / 5 + abs(dx) / 8))
            else:
                c = tone((24, 18, 16), r.uniform(-0.1, 0.1))
            px[x, y] = (*c, 255)
    return img


# ---------------------------------------------------------------- 素材一覧
def build(out_dir):
    mats = []

    def add(id, ja, en, img, kind, craft, count=1, up=None, down=None, front=None, **kw):
        tex = {"side": save(img, out_dir, id)}
        if up is not None:
            tex["up"] = save(up, out_dir, id + "_top")
        if down is not None:
            tex["down"] = save(down, out_dir, id + "_bottom")
        if front is not None:
            tex["front"] = save(front, out_dir, id + "_front")
            kw["rotate"] = True
        mats.append(custom(id, ja, en, tex, kind, craft, count=count, group="west", **kw))

    M = "minecraft:"
    red, header = (150, 62, 44), (86, 52, 48)
    flem = brick("west_brick_flemish", red, flemish=True, header=header)
    add("west_brick_flemish", "フランドル積みのレンガ", "Flemish Bond Bricks", flem, "stone",
        [M + "brick"] * 4 + [M + "coal"], count=2, hardness=2)
    add("west_brick_yellow", "黄色いロンドンレンガ", "London Stock Bricks",
        brick("west_brick_yellow", (206, 176, 112)), "stone",
        [M + "brick", M + "brick", M + "sand", M + "yellow_dye"], count=2, hardness=2)
    add("west_brick_stoneband", "石帯入りのレンガ", "Stone-Banded Bricks",
        brick("west_brick_stoneband", red, band=(0, 4)), "stone",
        [M + "brick", M + "brick", M + "smooth_stone"], count=2, hardness=2)

    tw = [M + "dark_oak_planks", M + "stick"]
    add("west_halftimber_cross", "筋交いのハーフティンバー", "Cross-Braced Half-Timbering",
        halftimber("west_ht_cross", "cross"), "wood", tw + [M + "stick", M + "clay_ball", M + "white_dye"], count=2)
    add("west_halftimber_post", "方杖のハーフティンバー", "Post-and-Brace Half-Timbering",
        halftimber("west_ht_post", "post"), "wood", tw + [M + "clay_ball", M + "white_dye"], count=2)
    add("west_halftimber_brick", "レンガ詰めのハーフティンバー", "Brick-Nogged Half-Timbering",
        halftimber("west_ht_brick", "brick"), "wood", tw + [M + "stick", M + "brick", M + "brick"], count=2)

    bt = battens("west_slate_battens")
    add("west_slate_roof", "スレート屋根", "Slate Roofing", slate_layers("west_slate_side"), "stone",
        [M + "cobbled_deepslate"] * 3 + [M + "iron_nugget"], count=4,
        up=slate_top("west_slate_top"), down=bt, front=slate_layers("west_slate_front", butts=True))
    add("west_slate_fishscale", "うろこ葺きのスレート屋根", "Fish-Scale Slate Roofing",
        slate_layers("west_fish_side", (80, 84, 100)), "stone",
        [M + "cobbled_deepslate", M + "cobbled_deepslate", M + "flint", M + "iron_nugget"], count=2,
        up=fishscale_top("west_fish_top", (80, 84, 100)), down=bt,
        front=slate_layers("west_fish_front", (80, 84, 100), butts=True))

    pl = plaster("west_stucco_plain")
    add("west_stucco_cornice", "漆喰の蛇腹", "Plaster Cornice", cornice("west_cornice"), "clay",
        [M + "calcite", M + "clay_ball", M + "bone_meal"], count=2, up=pl, down=pl)
    add("west_stucco_medallion", "漆喰の天井メダリオン", "Plaster Ceiling Medallion", pl, "clay",
        [M + "calcite", M + "clay_ball", M + "bone_meal", M + "gold_nugget"], down=medallion("west_medallion"))

    add("west_castle_ashlar", "城壁の切石", "Castle Ashlar", ashlar("west_ashlar"), "stone",
        [M + "stone_bricks", M + "stone_bricks", M + "andesite"], count=2)
    add("west_castle_rubble", "乱石積み", "Rubble Masonry", rubble("west_rubble"), "stone",
        [M + "cobblestone", M + "cobblestone", M + "andesite", M + "clay_ball"], count=2)
    add("west_castle_arrowslit", "十字の矢狭間", "Cross Arrow Slit", ashlar("west_slit_side"), "stone",
        [M + "stone_bricks", M + "stone_bricks", M + "arrow"], front=arrowslit("west_slit"))
    fs = flagstone("west_flagstone")
    add("west_flagstone", "城の敷石", "Castle Flagstones", slab_side("west_flagstone_side"), "stone",
        [M + "stone", M + "stone", M + "gravel", M + "andesite"], count=2, up=fs, down=slab_side("west_flag_d"))

    white, green = (232, 230, 222), (44, 80, 60)
    sw = sill("west_sash_sill", white)
    add("west_window_sash", "上げ下げ窓", "Sash Window", window("west_sash", white, (5, 10), (7, 8)), "glass",
        [M + "glass_pane", M + "glass_pane", M + "stick", M + "stick", M + "white_dye"], count=2,
        render="blend", up=sw, down=sw, door=True)
    sg = sill("west_casement_sill", green)
    add("west_window_casement", "格子の開き窓", "Grid Casement Window",
        window("west_casement", green, (4, 7, 8, 11), (4, 8, 12)), "glass",
        [M + "glass_pane", M + "glass_pane", M + "stick", M + "stick", M + "green_dye"], count=2,
        render="blend", up=sg, down=sg, door=True)

    dg = (40, 76, 56)
    de = end_grain("west_door_panel_end", (110, 80, 50))
    add("west_door_panel", "鏡板の玄関扉", "Paneled Front Door", panel_door("west_door_panel", dg), "wood",
        [M + "spruce_planks", M + "spruce_planks", M + "green_dye", M + "gold_nugget"],
        up=de, down=de, front=panel_door("west_door_panel_f", dg, knob=True), door=True)
    pe = end_grain("west_door_plank_end", (122, 86, 52))
    add("west_door_plank", "鋲打ちの板扉", "Studded Plank Door", plank_door("west_door_plank"), "wood",
        [M + "spruce_planks"] * 3 + [M + "iron_nugget", M + "iron_nugget"],
        up=pe, down=pe, front=plank_door("west_door_plank_f", ring=True), door=True)
    add("west_shutter", "鎧戸", "Louvered Shutter", shutter("west_shutter", (84, 104, 128)), "wood",
        [M + "oak_planks", M + "stick", M + "stick", M + "stick", M + "blue_dye"], count=2, door=True)

    cap = lantern_cap("west_lantern_cap")
    add("west_lantern", "鉄枠のランタン", "Iron-Framed Lantern", lantern("west_lantern"), "metal",
        [M + "lantern", M + "glass_pane", M + "iron_nugget"], light=15, up=cap, down=cap, hardness=3.5)
    add("west_fireplace", "レンガの暖炉", "Brick Fireplace", flem, "stone",
        [M + "brick_block", M + "campfire", M + "iron_bars"], light=13, hardness=2,
        front=fireplace("west_fireplace", flem))
    return mats
