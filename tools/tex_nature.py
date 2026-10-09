# -*- coding: utf-8 -*-
"""自然・ファンタジー系のオリジナル素材。build(out_dir) だけを公開する。"""

import math

from tex_common import rng, new, mix, noise, save, custom

W, K = (255, 255, 255), (0, 0, 0)
CLEAR = (0, 0, 0, 0)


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


def mottled(seed, base, amt=0.07, fmax=2, specks=10):
    """ゆらぎ＋点々の地（岩・土・苔の下地）。"""
    r = rng(seed)
    img = new(base)
    px = img.load()
    f = wave(r, 4, fmax)
    for y in range(16):
        for x in range(16):
            px[x, y] = (*tone(base, amt * q3(f[y][x])), 255)
    for _ in range(specks):
        px[r.randrange(16), r.randrange(16)] = (*tone(base, r.choice([-0.22, -0.14, 0.12])), 255)
    return noise(img, r, 0.03)


def paste_rows(dst, src, rows):
    """src の上 rows 段を dst に写す（面の上端に表面の絵を回り込ませる）。"""
    d, s = dst.load(), src.load()
    for y in range(rows):
        for x in range(16):
            d[x, y] = s[x, y]
    return dst


def fringe(img, seed, color, top=2, drip=4, amt=0.1):
    """上端から color が垂れ下がる（苔・草の縁）。"""
    r = rng(seed)
    px = img.load()
    for x in range(16):
        ln = top + r.randint(0, drip)
        for y in range(ln):
            t = amt if y < top else (-0.1 if y == ln - 1 else 0)
            px[x, y] = (*tone(color, t + r.uniform(-0.06, 0.06)), 255)
    return img


# ---------------------------------------------------------------- 岩・苔・土
ROCK = (122, 124, 118)
MOSS = (86, 120, 46)
SOIL = (116, 84, 56)


def rock(seed, base=ROCK):
    """丸みのある自然石：ゆらぎに加えてひび。"""
    r = rng(seed)
    img = mottled(seed, base, 0.08, 2, 14)
    px = img.load()
    for _ in range(2):
        x, y = r.randrange(16), r.randrange(16)
        for _ in range(r.randint(4, 7)):
            px[x % 16, y % 16] = (*tone(base, -0.35), 255)
            px[(x + 1) % 16, y % 16] = (*tone(base, 0.1), 255)
            x += r.choice([0, 1])
            y += 1
    return img


def moss(seed):
    r = rng(seed)
    img = mottled(seed, MOSS, 0.1, 2, 0)
    px = img.load()
    for _ in range(18):  # 小さな房
        x, y = r.randrange(16), r.randrange(16)
        px[x, y] = (*tone(MOSS, 0.22), 255)
        px[x, (y + 1) % 16] = (*tone(MOSS, -0.18), 255)
    return img


def roots(seed):
    """根の張った土：土の中を太い根が曲がりながら下へ伸び、枝分かれする。"""
    r = rng(seed)
    img = mottled(seed + "_soil", SOIL, 0.08, 2, 14)
    px = img.load()
    root = (150, 116, 76)

    def grow(x, y, n, thick):
        for _ in range(n):
            px[x % 16, y % 16] = (*tone(root, 0.08), 255)
            if thick:
                px[(x + 1) % 16, y % 16] = (*tone(root, -0.2), 255)
            if r.random() < 0.1 and thick:
                grow(x + r.choice([-1, 2]), y + 1, r.randint(3, 5), False)
            x += r.choice([-1, 0, 0, 1])
            y += 1

    for x0 in (1, 7, 12):
        grow(x0 + r.randint(-1, 1), r.randrange(16), 16, True)
    return img


def grass_top(seed):
    r = rng(seed)
    g = (98, 148, 56)
    img = mottled(seed, g, 0.08, 2, 0)
    px = img.load()
    for _ in range(26):  # 葉先の明るい点と根元の影
        x, y = r.randrange(16), r.randrange(16)
        px[x, y] = (*tone(g, 0.2), 255)
        px[x, (y + 1) % 16] = (*tone(g, -0.15), 255)
    return img


def river_stones(seed):
    """丸い川石を土と苔の目地に敷き詰めた床（玉砂利より大粒で、1つずつ色が違う）。"""
    r = rng(seed)
    joint = (88, 82, 60)
    img = mottled(seed + "_j", joint, 0.08, 2, 6)
    px = img.load()
    cols = [(150, 148, 140), (170, 158, 132), (118, 122, 124), (140, 126, 110), (182, 178, 170)]
    stones = [(2.5, 3, 3.1, 2.4), (9, 2.5, 2.8, 2.3), (14, 8, 2.6, 2.9), (5.5, 9, 3.2, 2.6),
              (11, 13.5, 2.9, 2.2), (1, 14, 2.3, 2.1), (9.5, 8, 1.6, 1.6)]
    for i, (cx, cy, rx, ry) in enumerate(stones):
        c = cols[i % len(cols)]
        for y in range(16):
            for x in range(16):
                dx = ((x + .5 - cx + 8) % 16) - 8
                dy = ((y + .5 - cy + 8) % 16) - 8
                d = (dx / rx) ** 2 + (dy / ry) ** 2
                if d < 1:
                    t = 0.18 if (dx + dy < -rx * 0.6) else (-0.2 if d > 0.6 and dx + dy > 0 else 0.02)
                    px[x, y] = (*tone(c, t + r.uniform(-0.03, 0.03)), 255)
    for _ in range(8):  # 目地の苔
        x, y = r.randrange(16), r.randrange(16)
        if sum(px[x, y][:3]) < 300:  # 石の上には乗せない
            px[x, y] = (*tone(MOSS, r.uniform(-0.1, 0.1)), 255)
    return img


# ---------------------------------------------------------------- ツタ
IVY = (60, 112, 40)


def vine_paths(r, n=4):
    """上から下へ蛇行するつるの座標列（上下にループするよう終点を始点に寄せる）。"""
    paths = []
    for i in range(n):
        x = i * (16 // n) + r.randint(0, 2)
        pts = []
        for y in range(16):
            pts.append((x % 16, y))
            if y < 14:
                x += r.choice([-1, 0, 0, 1])
            else:
                x += (1 if x < pts[0][0] else -1 if x > pts[0][0] else 0)
        paths.append(pts)
    return paths


def ivy_leaves(px, r, paths, density=0.55):
    for pts in paths:
        for x, y in pts:
            px[x, y] = (*tone((84, 70, 40), r.uniform(-0.1, 0.1)), 255)  # つる
        for x, y in pts:
            if r.random() < density:
                side = r.choice([-1, 1])
                c = tone(IVY, r.choice([-0.15, 0, 0.1, 0.2]))
                for dx, dy in ((side, 0), (side * 2, 0), (side, -1), (side * 2, 1)):
                    if r.random() < 0.85:
                        px[(x + dx) % 16, (y + dy) % 16] = (*tone(c, 0.12 if dy < 0 else 0), 255)


def stone_bricks(seed, base=(128, 128, 124)):
    r = rng(seed)
    img = new(base)
    px = img.load()
    for y in range(16):
        off = 0 if (y // 4) % 2 == 0 else 4
        for x in range(16):
            if y % 4 == 3 or (x + off) % 8 == 7:
                c = tone(base, -0.32)
            elif y % 4 == 0 or (x + off) % 8 == 0:
                c = tone(base, 0.08)
            else:
                c = base
            px[x, y] = (*c, 255)
    return noise(img, r, 0.05)


def ivy_wall(seed):
    r = rng(seed)
    img = stone_bricks(seed + "_b")
    ivy_leaves(img.load(), r, vine_paths(r, 3), 0.6)
    return img


def ivy_screen(seed):
    """ツタだけの垣（隙間は透ける）。横木が2本通る。"""
    r = rng(seed)
    img = new(CLEAR)
    px = img.load()
    for y in (3, 11):
        for x in range(16):
            px[x, y] = (*tone((110, 80, 48), 0.05 if x % 5 else -0.15), 255)
    ivy_leaves(px, r, vine_paths(r, 4), 0.7)
    return img


# ---------------------------------------------------------------- 樹皮・木
def bark(seed, base, furrow=0.45):
    """縦に深い溝が走る樹皮。溝は緩く蛇行して上下でつながる。"""
    r = rng(seed)
    img = new(base)
    px = img.load()
    f = wave(r, 3, 2)
    offs = [int(round(1.2 * math.sin(6.283 * y / 16 + r.uniform(0, 1)))) for y in range(16)]
    cols = sorted(r.sample(range(16), 5))
    for y in range(16):
        for x in range(16):
            t = 0.06 * q3(f[y][x])
            for c in cols:
                d = (x - (c + offs[(y + c) % 16])) % 16
                if d == 0:
                    t = -furrow
                elif d == 1:
                    t = min(t, -furrow * 0.4)
                elif d == 15:
                    t = 0.12
            px[x, y] = (*tone(base, t), 255)
    return noise(img, r, 0.04)


def rings(seed, wood, bark_c):
    """丸太の木口：外周の樹皮と同心の年輪。"""
    r = rng(seed)
    img = new(wood)
    px = img.load()
    for y in range(16):
        for x in range(16):
            e = min(x, y, 15 - x, 15 - y)
            d = math.hypot(x - 7.5, y - 7.5)
            if e == 0:
                c = tone(bark_c, -0.1)
            else:
                c = tone(wood, 0.08 if int(d / 1.5) % 2 else -0.08)
                if d < 1:
                    c = tone(wood, -0.2)
            px[x, y] = (*c, 255)
    return noise(img, r, 0.03)


def moss_patches(img, seed, amount=0.35):
    """ゆらぎの高い所に苔を乗せる。"""
    r = rng(seed)
    f = wave(r, 3, 2)
    px = img.load()
    for y in range(16):
        for x in range(16):
            v = f[y][x] - 0.25 * (y / 15)  # 下の方ほど苔が多い
            if v > 1 - amount * 2.2:
                px[x, y] = (*tone(MOSS, 0.1 * q3(f[y][x] * 3) + r.uniform(-0.06, 0.06)), 255)
    return img


def wicker(seed, base=(168, 128, 78), stake=(110, 78, 44)):
    """枝編み：縦の芯に細枝を上下交互に編む（3段ごとに編み目がずれる）。"""
    r = rng(seed)
    img = new(tone(base, -0.55))
    px = img.load()
    for y in range(16):
        band, yy = y // 3, y % 3
        if y == 15:
            continue  # 最下段は隙間（上下につなぐと1段ずれて見えるので影にする）
        for x in range(16):
            over = ((x // 4) + band) % 2 == 0
            xx = x % 4
            if not over and xx == 2:
                c = tone(stake, 0.05 if yy == 0 else -0.15)  # 芯が表に出る
            elif not over and xx in (1, 3):
                c = tone(base, -0.4)  # 枝が芯の裏へ潜る影
            else:
                c = tone(base, (0.16, 0.02, -0.22)[yy] + (0.06 if over and xx in (1, 2) else 0))
            px[x, y] = (*c, 255)
    return noise(img, r, 0.04)


def wattle_daub(seed):
    """泥塗りの枝編み：泥壁がところどころ剥げて中の枝編みがのぞく。"""
    r = rng(seed)
    mud = (140, 112, 80)
    img = mottled(seed + "_m", mud, 0.07, 1, 8)
    px = img.load()
    wk = wicker(seed + "_w").load()
    f = wave(r, 3, 2)
    for y in range(16):
        for x in range(16):
            if f[y][x] > 0.5:
                px[x, y] = wk[x, y]
            elif f[y][x] > 0.38:
                px[x, y] = (*tone(mud, -0.22), 255)  # 剥がれの縁
    return img


def leaf_thatch(seed, base=(78, 116, 44)):
    """葉葺き：大きな葉を鱗状に重ねた屋根。"""
    r = rng(seed)
    img = new(tone(base, -0.4))
    px = img.load()
    for y in range(16):
        row, yy = y // 4, y % 4
        off = 0 if row % 2 == 0 else 2
        for x in range(16):
            xx = (x + off) % 4
            if yy == 3 and xx in (0, 3):
                c = tone(base, -0.35)
            elif xx == 1 and yy < 3:
                c = tone(base, 0.18)  # 葉脈
            else:
                c = tone(base, (0.08, 0.0, -0.12, -0.2)[yy] + r.choice([-0.04, 0, 0.04]))
            px[x, y] = (*c, 255)
    for _ in range(4):  # 枯れた葉を少し
        x, y = r.randrange(16), r.randrange(16)
        px[x, y] = (*mix(px[x, y][:3], (170, 130, 60), 0.6), 255)
    return noise(img, r, 0.03)


def leaf_thatch_top(seed, base=(78, 116, 44)):
    img = mottled(seed, base, 0.1, 2, 0)
    r = rng(seed)
    px = img.load()
    for _ in range(10):  # 重なった葉先
        x, y = r.randrange(16), r.randrange(16)
        for i in range(3):
            px[(x + i) % 16, y] = (*tone(base, 0.16 - 0.1 * i), 255)
        px[(x + 1) % 16, (y + 1) % 16] = (*tone(base, -0.3), 255)
    return img


# ---------------------------------------------------------------- 魔法陣
DARK = (46, 44, 56)


def circle_floor(seed, glow):
    """魔法陣：外円と内接する三角形、中心に光の核。1ブロックで1つの陣。"""
    r = rng(seed)
    img = mottled(seed + "_s", DARK, 0.06, 2, 6)
    px = img.load()
    cx = cy = 7.5
    hi, mid = tone(glow, 0.35), glow

    def on(x, y, c):
        px[x, y] = (*c, 255)

    for y in range(16):
        for x in range(16):
            d = math.hypot(x - cx, y - cy)
            if abs(d - 7.1) < 0.45:
                on(x, y, mid)
    for k in range(1):  # 16px では六芒星は潰れるので三角形1つ
        pts = [(cx + 6.6 * math.cos(math.pi / 2 + k * math.pi + i * 2 * math.pi / 3),
                cy + 6.6 * math.sin(math.pi / 2 + k * math.pi + i * 2 * math.pi / 3)) for i in range(3)]
        for i in range(3):
            (ax, ay), (bx, by) = pts[i], pts[(i + 1) % 3]
            for s in range(24):
                t = s / 23
                on(int(ax + (bx - ax) * t + .5), int(ay + (by - ay) * t + .5), tone(glow, -0.15))
    for x, y in ((7, 7), (8, 7), (7, 8), (8, 8)):
        on(x, y, W)
    for x, y in ((7, 6), (8, 6), (7, 9), (8, 9), (6, 7), (6, 8), (9, 7), (9, 8)):
        on(x, y, hi)
    return noise(img, r, 0.02, mask=lambda x, y: math.hypot(x - cx, y - cy) > 7.6)


def circle_side(seed, glow):
    """魔法陣の側面：暗い石に、上端近くを1本の光る線が回る。"""
    img = mottled(seed, DARK, 0.06, 2, 6)
    px = img.load()
    for x in range(16):
        px[x, 1] = (*(glow if x % 4 else tone(glow, 0.35)), 255)
        px[x, 2] = (*tone(glow, -0.55), 255)
    return img


# ---------------------------------------------------------------- 古代遺跡
RUIN = (184, 170, 132)


def ruin(seed, base=RUIN):
    """風化した大きな切石（8x8）。角が欠け、ひびと小さな穴がある。"""
    r = rng(seed)
    img = mottled(seed + "_b", base, 0.06, 2, 12)
    px = img.load()
    for y in range(16):
        off = 0 if y < 8 else 4
        for x in range(16):
            xx, yy = (x + off) % 8, y % 8
            if yy == 7 or xx == 7:
                px[x, y] = (*tone(base, -0.42), 255)
            elif yy == 0 or xx == 0:
                px[x, y] = (*tone(base, 0.1), 255)
            if (xx, yy) in ((6, 6), (0, 0), (6, 0)) and r.random() < 0.6:
                px[x, y] = (*tone(base, -0.3), 255)  # 欠けた角
    for _ in range(6):  # 風化の穴
        x, y = r.randrange(16), r.randrange(16)
        px[x, y] = (*tone(base, -0.25), 255)
    x, y = r.randrange(16), r.randrange(16)
    for _ in range(5):  # ひび
        px[x % 16, y % 16] = (*tone(base, -0.38), 255)
        x += r.choice([1, 1, 0])
        y += r.choice([1, 0])
    return img


def ruin_relief(seed):
    """遺跡の浮き彫り：枠の中に太陽の紋（光らない、彫っただけ）。"""
    r = rng(seed)
    img = mottled(seed + "_b", RUIN, 0.05, 2, 8)
    px = img.load()
    for y in range(16):
        for x in range(16):
            e = min(x, y, 15 - x, 15 - y)
            d = math.hypot(x - 7.5, y - 7.5)
            a = math.atan2(y - 7.5, x - 7.5)
            if e == 0:
                t = -0.4
            elif e == 1:
                t = 0.12
            elif e == 2:
                t = -0.2
            elif d < 2.2:
                t = 0.12 if x + y < 15 else -0.05  # 円盤（左上が明るい）
            elif abs(d - 2.7) < 0.5:
                t = -0.3
            elif d < 5.8 and int((a + math.pi) / (2 * math.pi) * 16) % 2 == 0:
                t = 0.16 if x + y < 15 else -0.24  # 光条
            else:
                t = None
            if t is not None:
                px[x, y] = (*tone(RUIN, t + r.uniform(-0.03, 0.03)), 255)
    return img


def pillar(seed, base=RUIN):
    """円柱の側面：縦の溝（フルート）。上下端に帯。"""
    r = rng(seed)
    img = new(base)
    px = img.load()
    prof = [0.1, 0.04, -0.1, -0.28, -0.1, 0.04]
    for y in range(16):
        for x in range(16):
            if y in (0, 15):
                t = -0.3
            elif y in (1, 14):
                t = 0.12
            else:
                t = prof[(x + 1) % 6] if 1 <= x <= 14 else -0.18
            px[x, y] = (*tone(base, t), 255)
    return noise(img, r, 0.04)


def pillar_top(seed, base=RUIN):
    r = rng(seed)
    img = new(base)
    px = img.load()
    for y in range(16):
        for x in range(16):
            d = math.hypot(x - 7.5, y - 7.5)
            t = -0.3 if abs(d - 6.6) < 0.5 else (0.1 if d < 6.1 else -0.08)
            if abs(d - 3) < 0.45:
                t = -0.15
            px[x, y] = (*tone(base, t), 255)
    return noise(img, r, 0.04)


# ---------------------------------------------------------------- きのこ
def cap(seed, base, spot, spot_t=0.0):
    """きのこの傘：地色にまだらな斑点（斑点は縁が少し暗い）。"""
    r = rng(seed)
    img = mottled(seed + "_c", base, 0.06, 1, 0)
    px = img.load()
    spots = [(3, 3, 1.8), (11, 5, 2.2), (6, 11, 1.6), (13, 13, 1.3), (0, 8, 1.2), (8, 0, 1.0)]
    for sx, sy, rad in spots:
        for y in range(16):
            for x in range(16):
                d = tdist(x + .5, y + .5, sx + .5 + r.random() * 0.2, sy + .5)
                if d < rad:
                    px[x, y] = (*tone(spot, spot_t + (0.1 if x < sx else -0.05)), 255)
                elif d < rad + 0.7:
                    px[x, y] = (*tone(base, -0.18), 255)
    return img


def gills(seed, base=(214, 196, 164)):
    """傘の裏：中心から放射状のひだ、真ん中に柄の断面。"""
    r = rng(seed)
    img = new(base)
    px = img.load()
    for y in range(16):
        for x in range(16):
            d = math.hypot(x - 7.5, y - 7.5)
            a = math.atan2(y - 7.5, x - 7.5)
            if d < 2.3:
                t = 0.15
            elif d < 2.9:
                t = -0.1
            else:
                t = -0.22 if int((a + math.pi) / (2 * math.pi) * 28) % 2 else 0.04
            px[x, y] = (*tone(base, t), 255)
    return noise(img, r, 0.03)


# ---------------------------------------------------------------- 妖精の木
FAIRY_BARK = (196, 192, 214)
FAIRY_WOOD = (236, 220, 232)
SPARK = (180, 255, 236)


def sparkle(img, seed, n=5, color=SPARK):
    r = rng(seed)
    px = img.load()
    for _ in range(n):
        x, y = r.randrange(16), r.randrange(16)
        px[x, y] = (*color, 255)
    return img


def fairy_bark(seed):
    """妖精の木の樹皮：白銀の地に、斜めにねじれる淡い紫の筋と光の粒。"""
    r = rng(seed)
    img = new(FAIRY_BARK)
    px = img.load()
    for y in range(16):
        for x in range(16):
            s = (x + y // 2) % 8  # 螺旋（2段で1つずれる → 16段で8ずれて上下がつながる）
            t = -0.3 if s == 0 else (-0.12 if s == 1 else (0.1 if s == 4 else 0))
            px[x, y] = (*tone(FAIRY_BARK, t), 255)
            if s == 0:
                px[x, y] = (*mix(px[x, y][:3], (150, 110, 190), 0.4), 255)
    noise(img, r, 0.03)
    return sparkle(img, seed + "_sp", 4)


def fairy_planks(seed):
    """妖精の木の板：淡い桜色の板4枚、銀の木目と小さな光。"""
    r = rng(seed)
    img = new(FAIRY_WOOD)
    px = img.load()
    for y in range(16):
        yy = y % 4
        off = r.randrange(16)
        for x in range(16):
            if yy == 3:
                c = tone(FAIRY_WOOD, -0.3)
            elif (x + off) % 16 == 0:
                c = tone(FAIRY_WOOD, -0.22)  # 板の継ぎ目
            else:
                c = tone(FAIRY_WOOD, (0.06, 0.0, -0.08)[yy])
            px[x, y] = (*c, 255)
    for _ in range(8):  # 銀の木目
        x, y = r.randrange(16), r.randrange(16)
        if y % 4 != 3:
            for i in range(r.randint(2, 4)):
                px[(x + i) % 16, y] = (*mix(FAIRY_WOOD, (170, 170, 200), 0.5), 255)
    noise(img, r, 0.02)
    return sparkle(img, seed + "_sp", 3)


def fairy_leaves(seed):
    """妖精の木の葉：桜色と若草色が混じる葉、隙間は透ける、ところどころ光る。"""
    r = rng(seed)
    img = new(CLEAR)
    px = img.load()
    f = wave(r, 3, 2)
    for y in range(16):
        for x in range(16):
            if r.random() < 0.18:
                continue  # 隙間
            c = (238, 170, 210) if f[y][x] > 0.1 else (150, 206, 160)
            px[x, y] = (*tone(c, r.choice([-0.18, -0.06, 0.04, 0.14])), 255)
    return sparkle(img, seed + "_sp", 6, (255, 250, 200))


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
        mats.append(custom(id, ja, en, tex, kind, craft, count=count, group="nature", **kw))

    M = "minecraft:"

    # 岩・土
    mt = moss("nat_mossy_rock_top")
    add("nat_mossy_rock", "苔むした岩", "Mossy Rock", fringe(rock("nat_mossy_rock"), "nat_mr_f", MOSS), "stone",
        [M + "stone", M + "stone", M + "moss_carpet"], count=2, up=mt, down=rock("nat_mossy_rock_d"))
    add("nat_rooted_earth", "根の張った土壁", "Rooted Earth Wall", roots("nat_roots"), "dirt",
        [M + "dirt", M + "dirt", M + "hanging_roots"], count=2)
    gt = grass_top("nat_grass_top")
    add("nat_grassy_earth", "草の生えた土壁", "Grassy Earth Wall",
        fringe(mottled("nat_grassy_s", SOIL, 0.08, 2, 14), "nat_ge_f", (98, 148, 56), 2, 3), "dirt",
        [M + "dirt", M + "dirt", M + "short_grass"], count=2, up=gt, down=mottled("nat_grassy_d", SOIL))
    rs = river_stones("nat_river_stones")
    add("nat_river_stones", "川石の敷石", "River Stone Paving",
        paste_rows(mottled("nat_rs_s", SOIL, 0.08, 2, 12), rs, 3), "stone",
        [M + "cobblestone", M + "gravel", M + "gravel", M + "clay_ball"], count=2,
        up=rs, down=mottled("nat_rs_d", SOIL))

    # ツタ
    add("nat_ivy_wall", "ツタの這う石壁", "Ivy-Covered Stone Wall", ivy_wall("nat_ivy_wall"), "stone",
        [M + "stone_bricks", M + "stone_bricks", M + "vine", M + "vine"], count=2)
    add("nat_ivy_screen", "ツタの垣", "Ivy Screen", ivy_screen("nat_ivy_screen"), "plant",
        [M + "vine", M + "vine", M + "vine", M + "stick", M + "stick"], count=2, render="alpha_test", door=True)

    # 樹皮・枝編み・葉
    ab = (84, 66, 50)
    add("nat_bark_ancient", "古木の樹皮", "Ancient Bark", bark("nat_bark_ancient", ab, 0.55), "wood",
        [M + "dark_oak_wood", M + "spruce_wood"], count=2,
        up=rings("nat_ancient_rings", (150, 116, 78), ab), down=rings("nat_ancient_rings_d", (150, 116, 78), ab))
    mb = (104, 84, 58)
    add("nat_bark_mossy", "苔むした樹皮", "Mossy Bark", moss_patches(bark("nat_bark_mossy", mb, 0.4), "nat_bm_m"),
        "wood", [M + "oak_wood", M + "moss_carpet"],
        up=rings("nat_mossy_rings", (176, 142, 92), mb), down=rings("nat_mossy_rings_d", (176, 142, 92), mb))
    add("nat_wicker", "枝編み", "Wicker", wicker("nat_wicker"), "wood",
        [M + "stick", M + "stick", M + "stick", M + "sugar_cane", M + "sugar_cane"], count=2, door=True)
    add("nat_wattle_daub", "泥塗りの枝編み", "Wattle and Daub", wattle_daub("nat_wattle"), "clay",
        [M + "mud", M + "mud", M + "stick", M + "stick", M + "wheat"], count=2)
    add("nat_leaf_thatch", "葉葺き", "Leaf Thatch", leaf_thatch("nat_leaf_thatch"), "plant",
        [M + "oak_leaves", M + "oak_leaves", M + "oak_leaves", M + "wheat"], count=2,
        up=leaf_thatch_top("nat_leaf_thatch_top"))

    # 魔法陣（色は2つだけ）
    for cid, ja, en, glow, gem in (("azure", "蒼の魔法陣", "Azure Magic Circle", (90, 170, 255), "lapis_lazuli"),
                                   ("violet", "紫の魔法陣", "Violet Magic Circle", (196, 110, 255), "amethyst_shard")):
        add(f"nat_magic_circle_{cid}", ja, en, circle_side(f"nat_mc_side_{cid}", glow), "stone",
            [M + "stone", M + "stone", M + gem, M + "glowstone_dust"], count=2,
            up=circle_floor(f"nat_mc_{cid}", glow), down=mottled(f"nat_mc_d_{cid}", DARK, 0.06), light=7)

    # 古代遺跡
    add("nat_ruin_stone", "古代遺跡の石", "Ancient Ruin Stone", ruin("nat_ruin"), "stone",
        [M + "sandstone", M + "cracked_stone_bricks"], count=2)
    add("nat_ruin_relief", "遺跡の浮き彫り", "Ancient Ruin Relief", ruin("nat_ruin_relief_s"), "stone",
        [M + "chiseled_sandstone", M + "cracked_stone_bricks"], count=2,
        front=ruin_relief("nat_ruin_relief"), rotate=True)
    pt = pillar_top("nat_ruin_pillar_top")
    add("nat_ruin_pillar", "遺跡の円柱", "Ancient Ruin Pillar", pillar("nat_ruin_pillar"), "stone",
        [M + "sandstone", M + "sandstone", M + "cracked_stone_bricks"], count=2, up=pt, down=pt)

    # きのこ（hoe ではなく斧で割る木質）
    add("nat_mushroom_cap_red", "赤いきのこの傘", "Red Mushroom Cap",
        cap("nat_cap_red", (186, 44, 40), (240, 234, 220)), "plant",
        [M + "red_mushroom", M + "red_mushroom", M + "bone_meal"],
        up=cap("nat_cap_red_top", (186, 44, 40), (240, 234, 220)), down=gills("nat_cap_red_gills"),
        sound="wood", tool="axe", hardness=0.8)
    add("nat_mushroom_cap_glow", "光るきのこの傘", "Glowing Mushroom Cap",
        cap("nat_cap_glow", (40, 52, 104), (120, 250, 230), 0.1), "plant",
        [M + "brown_mushroom", M + "brown_mushroom", M + "glow_lichen", M + "glowstone_dust"],
        up=cap("nat_cap_glow_top", (40, 52, 104), (120, 250, 230), 0.1),
        down=gills("nat_cap_glow_gills", (150, 170, 196)), light=10, sound="wood", tool="axe", hardness=0.8)

    # 妖精の木
    fr = rings("nat_fairy_rings", FAIRY_WOOD, FAIRY_BARK)
    add("nat_fairy_wood", "妖精の木", "Fairy Wood", fairy_bark("nat_fairy_bark"), "wood",
        [M + "birch_log", M + "birch_log", M + "glow_berries"], count=2, up=fr, down=fr)
    add("nat_fairy_planks", "妖精の木の板", "Fairy Planks", fairy_planks("nat_fairy_planks"), "wood",
        [M + "birch_planks", M + "birch_planks", M + "birch_planks", M + "glow_berries"], count=4, door=True)
    add("nat_fairy_leaves", "妖精の木の葉", "Fairy Leaves", fairy_leaves("nat_fairy_leaves"), "plant",
        [M + "birch_leaves", M + "birch_leaves", M + "glow_berries"], count=2, render="alpha_test", light=4)
    return mats
