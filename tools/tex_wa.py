# -*- coding: utf-8 -*-
"""和風（日本の伝統建築）系のオリジナル素材。build(out_dir) だけを公開する。"""

import math

from tex_common import DYES, rng, new, mix, noise, save, custom

W, K = (255, 255, 255), (0, 0, 0)


def tone(c, t):
    """t>0 で白へ、t<0 で黒へ寄せる（暗い色でも効く明暗）。"""
    return mix(c, W, t) if t >= 0 else mix(c, K, -t)


def wave(r, n=3, fmax=2):
    """16px 周期で必ずつながる低周波のゆらぎ（-1..1）。"""
    terms = []
    while len(terms) < n:
        kx, ky = r.randint(-fmax, fmax), r.randint(-fmax, fmax)
        if kx or ky:
            terms.append((kx, ky, r.uniform(0, 6.283), r.uniform(0.5, 1)))
    tot = sum(t[3] for t in terms)
    return [[sum(a * math.sin(6.283 * (kx * x + ky * y) / 16 + p) for kx, ky, p, a in terms) / tot
             for x in range(16)] for y in range(16)]


def q3(v, lo=-0.33, hi=0.33):
    return -1 if v < lo else (1 if v > hi else 0)


def tdist(ax, ay, bx, by):
    dx, dy = abs(ax - bx) % 16, abs(ay - by) % 16
    return math.hypot(min(dx, 16 - dx), min(dy, 16 - dy))


# ---------------------------------------------------------------- 壁・土
def plaster(seed, base):
    r = rng(seed)
    img = new(base)
    px = img.load()
    f = wave(r, 3, 1)
    for y in range(16):
        for x in range(16):
            px[x, y] = (*tone(base, 0.035 * q3(f[y][x])), 255)
    for _ in range(5):  # 鏝むら：短い横の筋と、その下の薄い影
        x0, y0, ln = r.randrange(16), r.randrange(16), r.randint(3, 6)
        for i in range(ln):
            x = (x0 + i) % 16
            px[x, y0] = (*tone(base, 0.06), 255)
            if 0 < i < ln - 1:
                px[x, (y0 + 1) % 16] = (*tone(base, -0.05), 255)
    return noise(img, r, 0.015)


def tsuchi(seed, base):
    r = rng(seed)
    img = new(base)
    px = img.load()
    f = wave(r, 4, 2)
    for y in range(16):
        for x in range(16):
            px[x, y] = (*tone(base, 0.07 * q3(f[y][x])), 255)
    for _ in range(7):  # すさ（藁）
        x, y = r.randrange(16), r.randrange(16)
        dx, dy = r.choice([(1, 0), (1, 1), (1, -1), (0, 1)])
        for i in range(r.randint(2, 3)):
            px[(x + dx * i) % 16, (y + dy * i) % 16] = (*mix(base, (225, 200, 120), 0.55), 255)
    for _ in range(14):  # 砂粒
        x, y = r.randrange(16), r.randrange(16)
        px[x, y] = (*tone(base, r.choice([-0.22, -0.15, 0.12])), 255)
    return noise(img, r, 0.02)


def namako(seed):
    r = rng(seed)
    tile, white = (52, 54, 60), (236, 234, 226)
    img = new(tile)
    px = img.load()
    for y in range(16):
        for x in range(16):
            a, b = (x + y) % 8, (x - y) % 8
            if a == 0 or b == 0:
                c = white
            elif a == 1 or b == 7:
                c = tone(white, -0.18)
            else:
                c = tone(tile, 0.08 if (a < 4 and b > 4) else (-0.1 if a > 5 else 0))
            px[x, y] = (*c, 255)
    return noise(img, r, 0.03)


# ---------------------------------------------------------------- 畳
def tatami_top(seed, green, border=True, checker=False):
    r = rng(seed)
    img = new(green)
    px = img.load()
    for y in range(16):
        for x in range(16):
            vert = not checker or ((x // 8 + y // 8) % 2 == 0)
            u, v = (x, y) if vert else (y, x)
            t = (0.04 if u % 2 else -0.03) + (-0.09 if v % 4 == 3 else 0)
            if checker and (x % 8 in (0,) or y % 8 in (0,)):
                t -= 0.12
            px[x, y] = (*tone(green, t), 255)
    noise(img, r, 0.03)
    if border:
        heri = (38, 40, 62)  # 縁は片側の長辺だけ（並べると畳1枚ごとに1本）
        for y in range(16):
            px[0, y] = (*tone(heri, -0.1), 255)
            px[1, y] = (*tone(heri, 0.05 + (0.25 if y % 4 == 1 else 0)), 255)
            c = px[2, y]
            px[2, y] = (*tone(c, -0.15), 255)
    return img


def straw(seed, top=None):
    """畳床（藁）の断面。top があれば上2段を表の色にする。"""
    r = rng(seed)
    core = (196, 176, 118)
    img = new(core)
    px = img.load()
    for y in range(16):
        rt = r.choice([-0.07, -0.02, 0.03, 0.06])
        for x in range(16):
            px[x, y] = (*tone(core, rt), 255)
    for _ in range(10):
        x, y = r.randrange(16), r.randrange(16)
        for i in range(r.randint(2, 4)):
            px[(x + i) % 16, y] = (*tone(core, -0.16), 255)
    if top:
        for x in range(16):
            px[x, 0] = (*tone(top, 0.05), 255)
            px[x, 1] = (*tone(top, -0.1), 255)
            px[x, 15] = (*tone(core, -0.2), 255)
    return noise(img, r, 0.02)


# ---------------------------------------------------------------- 瓦
KAWARA_PROFILE = [-0.45, -0.2, 0.05, 0.18, 0.12, 0.0, -0.15, -0.32]


def kawara(seed, base):
    r = rng(seed)
    img = new(base)
    px = img.load()
    for y in range(16):
        yy = y % 8
        for x in range(16):
            t = KAWARA_PROFILE[x % 8]
            if yy == 0:
                t -= 0.3           # 上の瓦の影
            elif yy == 1:
                t -= 0.12
            elif yy == 7:
                t = 0.22 if x % 8 not in (0, 7) else -0.1  # 瓦尻の小口
            px[x, y] = (*tone(base, t), 255)
    return noise(img, r, 0.03)


def ridge(seed, base):
    r = rng(seed)
    img = new(base)
    px = img.load()
    mortar = (228, 226, 216)
    for y in range(16):
        layer, yy = y // 4, y % 4
        off = (layer * 5) % 8
        for x in range(16):
            if y == 15:
                c = mortar
            elif yy == 3:
                c = tone(base, -0.4)
            elif (x + off) % 8 == 0:
                c = tone(base, -0.25)
            else:
                c = tone(base, (0.15, 0.02, -0.08)[yy])
            px[x, y] = (*c, 255)
    return noise(img, r, 0.03)


# ---------------------------------------------------------------- 木・竹
def shoji(seed, torn=False):
    r = rng(seed)
    paper, wood = (238, 234, 218), (196, 160, 112)
    img = new(paper)
    px = img.load()
    f = wave(r, 2, 1)
    for y in range(16):
        for x in range(16):
            if x % 8 == 0 or y % 4 == 0:
                c = tone(wood, -0.12 if (x % 8 == 0 and y % 4 == 0) else 0)
            elif x % 8 == 1 or y % 4 == 1:
                c = tone(paper, -0.07)  # 桟の影
            else:
                c = tone(paper, 0.03 * q3(f[y][x]))
            px[x, y] = (*c, 255)
    noise(img, r, 0.015)
    if torn:
        for cx, cy in ((4, 2), (12, 10), (3, 14)):  # 破れ穴（縁は少し黄ばむ）
            for y in range(cy - 2, cy + 3):
                for x in range(cx - 3, cx + 4):
                    X, Y = x % 16, y % 16
                    if X % 8 == 0 or Y % 4 == 0:
                        continue
                    d = math.hypot((x - cx) / 2.2, (y - cy) / 1.3) + r.uniform(-0.35, 0.35)
                    if d < 1:
                        px[X, Y] = (0, 0, 0, 0)
                    elif d < 1.5:
                        px[X, Y] = (*tone((226, 214, 180), -0.05), 255)
    return img


def koshi(seed, base):
    r = rng(seed)
    img = new()
    px = img.load()
    grain = [r.choice([-0.05, 0, 0.04]) for _ in range(16)]
    for y in range(16):
        for x in range(16):
            if y in (12, 13):  # 貫
                c = tone(base, 0.12 if y == 12 else -0.2)
            elif x % 4 == 3:
                continue
            else:
                c = tone(base, (0.12, 0.0, -0.18)[x % 4] + grain[y] * 0.6)
            px[x, y] = (*c, 255)
    return img


def masugoshi(seed, base):
    r = rng(seed)
    img = new()
    px = img.load()
    for y in range(16):
        for x in range(16):
            hx, hy = x % 8 < 2, y % 8 < 2
            if not (hx or hy):
                continue
            if hx and hy:
                t = 0.05 if (x % 8 == 0 and y % 8 == 0) else -0.12  # 交点
            elif hx:
                t = 0.12 if x % 8 == 0 else -0.15
            else:
                t = 0.12 if y % 8 == 0 else -0.15
                if x % 8 == 5:
                    t -= 0.2  # 竹の節
            px[x, y] = (*tone(base, t + r.uniform(-0.03, 0.03)), 255)
    return img


def yakisugi(seed):
    r = rng(seed)
    crack, base, mid, sheen = (14, 12, 14), (32, 29, 31), (46, 43, 46), (84, 84, 96)
    img = new(base)
    px = img.load()
    for b in range(4):  # 幅4の板が4枚
        cuts = sorted(r.sample(range(16), 5))
        for y in range(16):
            # この行が鱗のどこに当たるか
            ds = [(y - c) % 16 for c in cuts]
            d = min(ds)
            for i in range(4):
                x = b * 4 + i
                if i == 3:
                    c = crack
                elif d == 0:
                    c = crack
                elif d == 1:
                    c = sheen if i in (0, 1) else mid
                elif d == 2:
                    c = mid if i == 0 else base
                else:
                    c = base
                px[x, y] = (*c, 255)
        # 縦のひび（鱗の中にたまに）
        for c0 in cuts[::2]:
            x = b * 4 + r.randint(0, 2)
            px[x, (c0 + 2) % 16] = (*crack, 255)
    return noise(img, r, 0.04)


def takekabe(seed, base):
    r = rng(seed)
    img = new(base)
    px = img.load()
    prof = (-0.35, 0.18, 0.05, -0.12)
    for cu in range(4):
        n1 = r.randrange(16)
        n2 = (n1 + 8 + r.randint(-2, 2)) % 16
        tint = r.uniform(-0.05, 0.05)
        for y in range(16):
            for i in range(4):
                t = prof[i] + tint
                if y in (n1, n2):
                    t = -0.28 if i else -0.4  # 節
                elif (y - 1) % 16 in (n1, n2):
                    t += 0.12
                px[cu * 4 + i, y] = (*tone(base, t), 255)
    return noise(img, r, 0.025)


def ajiro(seed, base):
    r = rng(seed)
    img = new(base)
    px = img.load()
    for y in range(16):
        for x in range(16):
            horiz = (x // 4 + y // 4) % 2 == 0
            u = y % 4 if horiz else x % 4  # 帯を横切る向きの位置
            t = (0.1, -0.02, 0.06, -0.22)[u]
            px[x, y] = (*tone(base, t + r.uniform(-0.03, 0.03)), 255)
    return img


def itabari(seed, base):
    r = rng(seed)
    img = new(base)
    px = img.load()
    for y in range(16):
        yy = y % 4
        g = r.choice([-0.04, 0, 0.03])
        for x in range(16):
            if x in (0, 1):  # 押縁
                c = tone(base, 0.12 if x == 0 else -0.2)
                if yy == 0:
                    c = tone(c, -0.1)
            else:
                c = tone(base, (-0.35, -0.05, 0.02, 0.12)[yy] + g)
            px[x, y] = (*c, 255)
    for _ in range(6):  # 木目の短い筋
        x, y = r.randint(2, 15), r.randrange(16)
        if y % 4 in (1, 2):
            for i in range(r.randint(2, 4)):
                if (x + i) % 16 > 1:
                    px[(x + i) % 16, y] = (*tone(base, -0.14), 255)
    return noise(img, r, 0.02)


# ---------------------------------------------------------------- 石
def ishidatami(seed):
    r = rng(seed)
    mortar = (72, 70, 66)
    pal = [(150, 148, 140), (128, 127, 122), (170, 166, 156), (138, 132, 120)]
    pts = []
    while len(pts) < 7:
        p = (r.uniform(0, 16), r.uniform(0, 16))
        if all(tdist(*p, *q) > 4.2 for q in pts):
            pts.append(p)
    cols = [pal[i % len(pal)] for i in range(len(pts))]
    img = new(mortar)
    px = img.load()
    for y in range(16):
        for x in range(16):
            ds = sorted((tdist(x + .5, y + .5, *p), i) for i, p in enumerate(pts))
            (d0, i0), (d1, _) = ds[0], ds[1]
            if d1 - d0 < 0.9:
                continue
            # 左上から光：石の中心より左上ほど明るい
            px0, py0 = pts[i0]
            dx = ((x + .5 - px0 + 8) % 16) - 8
            dy = ((y + .5 - py0 + 8) % 16) - 8
            t = -0.08 * (dx + dy) / 4
            if d1 - d0 < 1.8:
                t -= 0.12
            px[x, y] = (*tone(cols[i0], max(-0.2, min(0.15, t))), 255)
    return noise(img, r, 0.035)


def tamajari(seed):
    r = rng(seed)
    img = new((80, 78, 74))
    px = img.load()
    pal = [(214, 212, 204), (190, 188, 180), (165, 162, 155), (226, 222, 212)]
    for _ in range(26):
        cx, cy, rad = r.uniform(0, 16), r.uniform(0, 16), r.uniform(1.3, 2.0)
        c = r.choice(pal)
        for y in range(int(cy - 3), int(cy + 4)):
            for x in range(int(cx - 3), int(cx + 4)):
                d = math.hypot(x + .5 - cx, y + .5 - cy)
                if d < rad:
                    t = 0.12 if (x + .5 < cx and y + .5 < cy and d > rad * 0.4) else (-0.18 if d > rad * 0.7 and (x + .5 > cx or y + .5 > cy) else 0)
                    px[x % 16, y % 16] = (*tone(c, t), 255)
    return noise(img, r, 0.03)


def tobiishi(seed):
    r = rng(seed)
    moss = (86, 116, 52)
    img = new(moss)
    px = img.load()
    f = wave(r, 4, 2)
    for y in range(16):
        for x in range(16):
            px[x, y] = (*tone(moss, 0.1 * q3(f[y][x])), 255)
    noise(img, r, 0.06)
    stone = (150, 146, 136)
    for y in range(16):
        for x in range(16):
            d = math.hypot((x + .5 - 8) / 6.2, (y + .5 - 8.3) / 5.2) + 0.08 * math.sin(x * 1.7 + y)
            if d < 0.8:
                t = -0.1 * ((x - 8) + (y - 8)) / 6
                px[x, y] = (*tone(stone, t + r.uniform(-0.03, 0.03)), 255)
            elif d < 1:
                px[x, y] = (*tone(stone, -0.3 if (x + y) > 15 else 0.1), 255)
            elif d < 1.15:
                px[x, y] = (*tone(moss, -0.3), 255)
    return img


def mikage(seed):
    r = rng(seed)
    base = (170, 170, 167)
    img = new(base)
    px = img.load()
    for y in range(16):
        for x in range(16):
            v = r.random()
            c = (58, 58, 64) if v < 0.07 else ((212, 212, 208) if v < 0.22 else (tone(base, -0.08) if v < 0.5 else base))
            px[x, y] = (*c, 255)
    return img


def kiriishi(seed):
    img = mikage(seed)
    px = img.load()
    for y in range(16):
        for x in range(16):
            off = 0 if y < 8 else 8
            if y % 8 == 7 or (x + off) % 16 == 15:
                px[x, y] = (88, 88, 88, 255)
            elif y % 8 == 0 or (x + off) % 16 == 0:
                c = px[x, y]
                px[x, y] = (*tone(c, 0.2), 255)
    return img


# ---------------------------------------------------------------- 紙・金
def seigaiha(seed):
    r = rng(seed)
    navy, blue, cream = (38, 58, 108), (96, 136, 180), (228, 220, 196)
    img = new(cream)
    px = img.load()
    rad = 8
    for y in range(16):
        for x in range(16):
            best = None
            for j in range(-1, 4):
                yc = 8 * j
                if yc < y + .5:
                    continue
                for i in range(-1, 3):
                    xc = 16 * i + 8 * (j % 2)
                    d = math.hypot(x + .5 - xc, y + .5 - yc)
                    if d < rad and (best is None or yc > best[0]):
                        best = (yc, d)
            if best is None:
                continue
            d = best[1]
            band = int((rad - d) / 1.6)
            c = (navy, cream, blue, cream, blue, cream)[min(band, 5)]
            px[x, y] = (*c, 255)
    return noise(img, r, 0.02)


def shippo(seed):
    r = rng(seed)
    gold, paper = (196, 160, 72), (232, 224, 204)
    img = new(paper)
    px = img.load()
    R = 8 * math.sqrt(2)
    ctr = [(16 * i, 16 * j) for i in range(-1, 3) for j in range(-1, 3)]
    for y in range(16):
        for x in range(16):
            if any(abs(math.hypot(x + .5 - cx, y + .5 - cy) - R) < 0.55 for cx, cy in ctr):
                px[x, y] = (*gold, 255)
    return noise(img, r, 0.02)


def kinpaku(seed):
    r = rng(seed)
    gold = (214, 172, 66)
    img = new(gold)
    px = img.load()
    for by in range(2):
        for bx in range(2):
            t = r.choice([-0.06, 0, 0.05, 0.1])
            off = 4 * by
            for y in range(by * 8, by * 8 + 8):
                for x in range(16):
                    if (x - off) // 8 % 2 != bx:
                        continue
                    xx, yy = (x - off) % 8, y % 8
                    if xx == 7 or yy == 7:
                        c = tone(gold, -0.25)
                    elif xx == 0 or yy == 0:
                        c = tone(gold, t + 0.12)
                    else:
                        c = tone(gold, t)
                    px[x, y] = (*c, 255)
    for _ in range(6):
        x, y = r.randrange(16), r.randrange(16)
        if x % 8 not in (7,) and y % 8 != 7:
            px[x, y] = (*tone(gold, 0.35), 255)
    return noise(img, r, 0.03)


def andon(seed):
    r = rng(seed)
    wood, paper = (92, 58, 34), (252, 222, 150)
    img = new(paper)
    px = img.load()
    for y in range(16):
        for x in range(16):
            if x == 0 or y == 0:
                c = wood
            elif x == 15 or y == 15 or y == 8:
                c = tone(wood, 0.15) if y == 8 else tone(paper, -0.12)
            else:
                d = math.hypot(x - 7.5, (y - 8) * 0.8) / 8
                c = tone(paper, 0.12 - 0.18 * d)
            px[x, y] = (*c, 255)
    return noise(img, r, 0.015)


# ---------------------------------------------------------------- 上下・側面用の面
KAWARA_ARCH = [5, 3, 2, 1, 1, 2, 3, 5]


def kawara_end(seed, base):
    """瓦を小口（軒先）から見た断面：アーチ状の瓦の端が段に積み重なる。"""
    r = rng(seed)
    img = new(base)
    px = img.load()
    for y in range(16):
        yy = y % 8
        for x in range(16):
            h = KAWARA_ARCH[x % 8]
            if yy < h:
                t = -0.5            # 瓦の下のすき間
            elif yy == h:
                t = 0.2             # 瓦の縁
            elif yy == 7:
                t = -0.3
            else:
                t = -0.05 - 0.04 * (yy - h)
            px[x, y] = (*tone(base, t), 255)
    return noise(img, r, 0.03)


def ridge_cap(seed, base):
    """棟の上面：x 方向に通る丸瓦（中央が明るい筒形）と継ぎ目。"""
    r = rng(seed)
    img = new(base)
    px = img.load()
    prof = [-0.4, -0.25, -0.1, 0.02, 0.1, 0.16, 0.18, 0.15, 0.1, 0.04, -0.04, -0.12, -0.2, -0.28, -0.36, -0.45]
    for y in range(16):
        for x in range(16):
            t = prof[y]
            if x % 8 == 7:
                t -= 0.25
            elif x % 8 == 0:
                t += 0.08
            px[x, y] = (*tone(base, t), 255)
    return noise(img, r, 0.03)


def fired_clay(seed, base):
    """瓦の裏：素焼きの平らな面。"""
    r = rng(seed)
    img = new(tone(base, -0.12))
    px = img.load()
    f = wave(r, 3, 1)
    for y in range(16):
        for x in range(16):
            px[x, y] = (*tone(base, -0.12 + 0.04 * q3(f[y][x])), 255)
    return noise(img, r, 0.04)


def rail(seed, wood, grooves=True):
    """敷居・鴨居・笠木の木口ではない長手の面（x 方向の木目、溝2本）。"""
    r = rng(seed)
    img = new(wood)
    px = img.load()
    for y in range(16):
        g = r.choice([-0.05, 0, 0.03, 0.06])
        for x in range(16):
            if y in (0, 15):
                t = -0.25
            elif grooves and y in (5, 10):
                t = -0.4
            elif grooves and y in (6, 11):
                t = -0.15
            else:
                t = g
            px[x, y] = (*tone(wood, t), 255)
    for _ in range(5):
        x, y = r.randrange(16), r.randint(1, 14)
        if px[x, y][0] > 20:
            for i in range(r.randint(2, 4)):
                if (y not in (5, 10)) or not grooves:
                    px[(x + i) % 16, y] = (*tone(wood, -0.12), 255)
    return noise(img, r, 0.02)


def andon_cap(seed):
    r = rng(seed)
    wood, glow = (70, 44, 26), (255, 214, 130)
    img = new(wood)
    px = img.load()
    for y in range(16):
        for x in range(16):
            e = min(x, y, 15 - x, 15 - y)
            if e < 2:
                c = tone(wood, 0.1 if e == 1 else -0.1)
            elif e == 2:
                c = tone(glow, -0.3)
            else:
                c = tone(glow, 0.15 - 0.05 * (6 - min(e, 6)))
            px[x, y] = (*c, 255)
    return noise(img, r, 0.015)


def bamboo_ends(seed, base):
    """竹の切り口：8x8 ごとに輪（外皮・肉）と中の空洞。"""
    r = rng(seed)
    gap = tone(base, -0.65)
    img = new(gap)
    px = img.load()
    for y in range(16):
        for x in range(16):
            d = math.hypot(x % 8 - 3.5, y % 8 - 3.5)
            if d > 3.9:
                c = gap
            elif d > 3.0:
                c = tone(base, -0.1 if (x % 8 + y % 8) > 7 else 0.12)  # 外皮
            elif d > 1.9:
                c = mix(base, (230, 214, 160), 0.5)                    # 肉
            else:
                c = tone(base, -0.45)                                   # 空洞
            px[x, y] = (*c, 255)
    return noise(img, r, 0.03)


def endgrain(seed, wood, char=None, bw=4):
    """板の木口：幅 bw の板が並び、年輪の弧と板どうしのすき間。char で外周を焦がす。"""
    r = rng(seed)
    img = new(wood)
    px = img.load()
    for b in range(16 // bw):
        cx, cy = b * bw + r.uniform(0, bw), r.choice([-6, 22])
        for y in range(16):
            for x in range(b * bw, b * bw + bw):
                if x == b * bw + bw - 1:
                    c = tone(wood, -0.5)
                elif char and (x == b * bw or y in (0, 15)):
                    c = char
                else:
                    ring = int(math.hypot(x + .5 - cx, y + .5 - cy) / 1.6) % 2
                    c = tone(wood, 0.08 if ring else -0.08)
                px[x, y] = (*c, 255)
    return noise(img, r, 0.03)


def soil_side(seed, top_img=None, top_rows=0, stone=None):
    """地面の断面：上 top_rows 段は表面の絵、その下に（任意で石の厚み）締まった土。"""
    r = rng(seed)
    soil = (112, 84, 58)
    img = new(soil)
    px = img.load()
    f = wave(r, 3, 2)
    for y in range(16):
        for x in range(16):
            px[x, y] = (*tone(soil, 0.07 * q3(f[y][x])), 255)
    for _ in range(12):
        px[r.randrange(16), r.randrange(16)] = (*tone(soil, r.choice([-0.25, 0.2])), 255)
    noise(img, r, 0.03)
    if top_img is not None:
        tp = top_img.load()
        for y in range(top_rows):
            for x in range(16):
                px[x, y] = tp[x, y]
    if stone:
        for y in range(stone[0], stone[1]):
            for x in range(16):
                j = (x + (0 if y < 3 else 5)) % 8 == 0
                t = -0.35 if (j or y == stone[1] - 1) else (0.1 if y == stone[0] else -0.05)
                px[x, y] = (*tone((140, 138, 130), t + r.uniform(-0.03, 0.03)), 255)
    return img


# ---------------------------------------------------------------- 素材一覧
def build(out_dir):
    mats = []

    def add(id, ja, en, img, kind, craft, count=1, up=None, down=None, **kw):
        tex = {"side": save(img, out_dir, id)}
        if up is not None:
            tex["up"] = save(up, out_dir, id + "_top")
        if down is not None:
            tex["down"] = save(down, out_dir, id + "_bottom")
        mats.append(custom(id, ja, en, tex, kind, craft, count=count, group="wa", **kw))

    M = "minecraft:"
    for did, ja, en, rgb in DYES:
        base = mix(rgb, (240, 236, 224), 0.18)
        if did == "black":
            base = (34, 34, 38)
        add(f"wa_plaster_{did}", f"{ja}の漆喰", f"{en} Plaster", plaster("wa_plaster_" + did, base), "clay",
            [M + "clay_ball", M + "clay_ball", M + "sand", M + f"{did}_dye"], count=2)

    add("wa_tsuchikabe_juraku", "聚楽壁", "Juraku Earthen Wall", tsuchi("wa_juraku", (178, 150, 112)), "clay",
        [M + "dirt", M + "clay_ball", M + "wheat"], count=2)
    add("wa_tsuchikabe_oudo", "黄土壁", "Ochre Earthen Wall", tsuchi("wa_oudo", (196, 158, 82)), "clay",
        [M + "dirt", M + "clay_ball", M + "wheat", M + "yellow_dye"], count=2)
    add("wa_tsuchikabe_sabi", "錆土壁", "Rust Earthen Wall", tsuchi("wa_sabi", (146, 86, 54)), "clay",
        [M + "dirt", M + "clay_ball", M + "wheat", M + "iron_nugget"], count=2)
    add("wa_namakokabe", "海鼠壁", "Namako Wall", namako("wa_namako"), "clay",
        [M + "brick", M + "brick", M + "white_dye", M + "black_dye"], count=2)

    w3 = [M + "wheat"] * 3 + [M + "string"]
    add("wa_tatami", "畳", "Tatami", straw("wa_tatami_s", (140, 160, 80)), "cloth", w3 + [M + "green_dye"],
        up=tatami_top("wa_tatami", (140, 160, 80)), down=straw("wa_tatami_d"), rotate=True)
    add("wa_tatami_old", "古畳", "Old Tatami", straw("wa_tatami_old_s", (186, 166, 96)), "cloth", w3,
        up=tatami_top("wa_tatami_old", (186, 166, 96)), down=straw("wa_tatami_old_d"), rotate=True)
    add("wa_tatami_ryukyu", "琉球畳", "Ryukyu Tatami", straw("wa_ryukyu_s", (158, 164, 92)), "cloth",
        w3 + [M + "wheat"], up=tatami_top("wa_ryukyu", (158, 164, 92), border=False, checker=True),
        down=straw("wa_ryukyu_d"))

    b3 = [M + "brick"] * 3
    for kid, ja, en, rgb, extra in (
            ("ibushi", "燻し瓦", "Ibushi Roof Tiles", (112, 118, 126), "charcoal"),
            ("black", "黒瓦", "Black Roof Tiles", (58, 58, 64), "black_dye"),
            ("red", "赤瓦", "Red Roof Tiles", (176, 76, 48), "red_dye"),
            ("green", "緑釉瓦", "Green Glazed Roof Tiles", (62, 128, 112), "green_dye"),
            ("brown", "茶瓦", "Brown Roof Tiles", (126, 80, 48), "brown_dye")):
        add(f"wa_kawara_{kid}", ja, en, kawara_end("wa_kawara_end_" + kid, rgb), "clay", b3 + [M + extra],
            count=2, up=kawara("wa_kawara_" + kid, rgb), down=fired_clay("wa_kawara_d_" + kid, rgb), rotate=True)
    rg = (104, 110, 118)
    add("wa_kawara_ridge", "瓦の棟", "Roof Tile Ridge", ridge("wa_ridge", rg), "clay",
        b3 + [M + "charcoal", M + "charcoal"], count=2, up=ridge_cap("wa_ridge_top", rg),
        down=fired_clay("wa_ridge_d", rg), rotate=True)

    sw, fw = (196, 160, 112), (48, 36, 32)  # 障子は白木、襖は黒塗りの縁
    add("wa_shoji", "障子", "Shoji Screen", shoji("wa_shoji"), "wood",
        [M + "paper", M + "paper", M + "stick", M + "stick", M + "stick"],  # 棒2本だと統合駆動系アドオンの障子と被る
        up=rail("wa_shoji_top", sw), down=rail("wa_shoji_bottom", sw), rotate=True)
    add("wa_shoji_torn", "破れ障子", "Torn Shoji Screen", shoji("wa_shoji_torn", torn=True), "wood",
        [M + "paper", M + "stick", M + "stick"], render="alpha_test",
        up=rail("wa_shoji_torn_top", sw), down=rail("wa_shoji_torn_bottom", sw), rotate=True)
    cap = andon_cap("wa_andon_cap")
    add("wa_andon", "行灯", "Andon Lamp", andon("wa_andon"), "wood",
        [M + "paper", M + "paper", M + "stick", M + "stick", M + "torch"], light=15, up=cap, down=cap)
    add("wa_fusuma_seigaiha", "青海波の襖", "Seigaiha Fusuma", seigaiha("wa_seigaiha"), "wood",
        [M + "paper", M + "paper", M + "stick", M + "blue_dye"],
        up=rail("wa_seigaiha_top", fw), down=rail("wa_seigaiha_bottom", fw), rotate=True)
    add("wa_fusuma_shippo", "七宝の襖", "Shippo Fusuma", shippo("wa_shippo"), "wood",
        [M + "paper", M + "paper", M + "stick", M + "gold_nugget"],
        up=rail("wa_shippo_top", fw), down=rail("wa_shippo_bottom", fw), rotate=True)
    add("wa_kinpaku", "金箔壁", "Gold Leaf Wall", kinpaku("wa_kinpaku"), "clay",
        [M + "gold_nugget"] * 4 + [M + "clay_ball"])

    s4 = [M + "stick"] * 4
    for kid, ja, en, rgb, planks in (
            ("oak", "オークの格子", "Oak Lattice", (170, 132, 82), "oak_planks"),
            ("spruce", "トウヒの格子", "Spruce Lattice", (116, 82, 50), "spruce_planks"),
            ("dark_oak", "ダークオークの格子", "Dark Oak Lattice", (74, 50, 30), "dark_oak_planks")):
        kr = rail("wa_koshi_rail_" + kid, rgb, grooves=False)
        add(f"wa_koshi_{kid}", ja, en, koshi("wa_koshi_" + kid, rgb), "wood", s4 + [M + planks],
            count=4, render="alpha_test", up=kr, down=kr, rotate=True)
    add("wa_masugoshi", "竹の升格子", "Bamboo Grid Lattice", masugoshi("wa_masugoshi", (184, 170, 96)), "wood",
        [M + "bamboo"] * 4 + [M + "stick", M + "stick"], count=4, render="alpha_test")

    eg = endgrain("wa_yakisugi_end", (150, 104, 66), char=(24, 21, 23))
    add("wa_yakisugi", "焼杉板", "Charred Cedar Boards", yakisugi("wa_yakisugi"), "wood",
        [M + "spruce_planks", M + "charcoal"], up=eg, down=eg)
    for bid, ja, en, rgb, craft in (
            ("wa_takekabe", "竹壁", "Bamboo Wall", (164, 170, 88), [M + "bamboo"] * 4 + [M + "string"]),
            ("wa_takekabe_susu", "煤竹壁", "Smoked Bamboo Wall", (118, 80, 44),
             [M + "bamboo"] * 4 + [M + "string", M + "charcoal"])):
        be = bamboo_ends(bid + "_end", rgb)
        add(bid, ja, en, takekabe(bid.replace("wa_takekabe_susu", "wa_susudake"), rgb), "wood", craft, up=be, down=be)
    aj = endgrain("wa_ajiro_end", (186, 152, 104), bw=2)
    add("wa_ajiro", "網代", "Ajiro Weave", ajiro("wa_ajiro", (186, 152, 104)), "wood",
        s4 + [M + "string"], up=aj, down=aj)
    for bid, ja, en, rgb, pl in (
            ("wa_itabari", "下見板張り", "Clapboard Siding", (160, 112, 70), "spruce_planks"),
            ("wa_itabari_dark", "黒の下見板張り", "Dark Clapboard Siding", (62, 46, 36), "dark_oak_planks")):
        ie = endgrain(bid + "_end", tone(rgb, 0.1))
        add(bid, ja, en, itabari(bid, rgb), "wood", [M + pl, M + pl, M + "stick"], count=2, up=ie, down=ie)

    add("wa_ishidatami", "石畳", "Ishidatami Paving", soil_side("wa_ishidatami_side", stone=(0, 5)), "stone",
        [M + "cobblestone", M + "cobblestone", M + "gravel"], count=2,
        up=ishidatami("wa_ishidatami"), down=soil_side("wa_ishidatami_bottom"))
    add("wa_tamajari", "玉砂利", "Garden Pebbles", tamajari("wa_tamajari"), "dirt",
        [M + "gravel", M + "gravel", M + "bone_meal"], count=2)
    tb = tobiishi("wa_tobiishi")
    add("wa_tobiishi", "苔と飛び石", "Mossy Stepping Stone", soil_side("wa_tobiishi_side", tb, 3), "stone",
        [M + "moss_block", M + "moss_block", M + "cobblestone"], 2,  # 苔1＋丸石1はバニラの苔むした丸石と被る
        up=tb, down=soil_side("wa_tobiishi_bottom"))
    add("wa_mikageishi", "御影石", "Mikage Granite", mikage("wa_mikage"), "stone",
        [M + "stone", M + "diorite"], count=2)
    add("wa_mikageishi_cut", "御影石の切石", "Cut Mikage Granite", kiriishi("wa_mikage_cut"), "stone",
        [M + "stone", M + "stone", M + "diorite", M + "diorite"], count=4)
    return mats
