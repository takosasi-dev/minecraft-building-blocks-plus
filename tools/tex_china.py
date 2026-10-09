# -*- coding: utf-8 -*-
"""中華風（中国の伝統建築）系のオリジナル素材。build(out_dir) だけを公開する。"""

import math

from PIL import ImageDraw

from tex_common import rng, new, mix, noise, save, custom
from tex_wa import tone, wave, q3, rail, endgrain, fired_clay

GOLD = (218, 170, 60)
VERMILION = (178, 44, 34)


# ---------------------------------------------------------------- 瓦
TUBE = [-0.35, 0.05, 0.22, 0.12, -0.2]          # 筒瓦（丸く盛り上がる、幅5）
PAN = [-0.3, -0.15, -0.08]                         # 板瓦（凹んだ谷、幅3）


def liuli(seed, base):
    """瓦の上面：筒瓦と板瓦が交互に縦へ流れ、8段ごとに重なり目。釉薬の照り。"""
    r = rng(seed)
    img = new(base)
    px = img.load()
    prof = TUBE + PAN
    for y in range(16):
        yy = y % 8
        for x in range(16):
            t = prof[x % 8]
            if yy == 0:
                t -= 0.3
            elif yy == 7 and x % 8 < 5:
                t += 0.1
            if x % 8 == 2 and yy in (2, 3):
                t = 0.45  # 釉の照り
            px[x, y] = (*tone(base, t), 255)
    return noise(img, r, 0.025)


def wadang(seed, base):
    """軒先から見た面：丸い瓦当（筒瓦の端）と三角の滴水（板瓦の端）が2段。"""
    r = rng(seed)
    img = new(tone(base, -0.55))
    px = img.load()
    for y in range(16):
        yy = y % 8
        for x in range(16):
            xx = x % 8
            d = math.hypot(xx - 2, yy - 3.5)
            if d < 2.6:
                t = 0.3 if d < 0.9 else (0.1 if d < 1.7 else 0.25)  # 中心の珠・地・外縁
                if xx + yy < 5:
                    t += 0.08
            elif xx >= 5 and yy >= 2 and yy - 2 <= 7 - abs(xx - 6) * 2 - 3:
                t = 0.0 if xx == 5 else -0.1  # 滴水
            elif yy == 7:
                t = -0.35
            else:
                continue
            px[x, y] = (*tone(base, t), 255)
    return noise(img, r, 0.025)


def tile_courses(seed, base):
    """瓦の側面：段に重なった瓦の切り口。"""
    r = rng(seed)
    img = new(base)
    px = img.load()
    for y in range(16):
        yy = y % 4
        for x in range(16):
            t = (0.2, 0.05, -0.1, -0.45)[yy]
            if (x + (y // 4) * 3) % 8 == 0 and yy < 3:
                t -= 0.2
            px[x, y] = (*tone(base, t), 255)
    return noise(img, r, 0.03)


# ---------------------------------------------------------------- 磚・石・土
def bricks(seed, base, mortar):
    r = rng(seed)
    img = new(mortar)
    px = img.load()
    for row in range(4):
        off = 4 if row % 2 else 0
        for b in range(2):
            t0 = r.uniform(-0.08, 0.08)
            for y in range(row * 4, row * 4 + 3):
                for i in range(7):
                    x = (b * 8 + off + i) % 16
                    t = t0 + (0.08 if y == row * 4 else 0) + (-0.08 if i == 6 else 0)
                    px[x, y] = (*tone(base, t), 255)
    return noise(img, r, 0.04)


def jinzhuan(seed):
    """金磚：黒灰色の大判の床磚が 8x8 で4枚、磨かれた照り。"""
    r = rng(seed)
    base = (66, 68, 72)
    img = new(base)
    px = img.load()
    for by in range(2):
        for bx in range(2):
            t0 = r.uniform(-0.05, 0.05)
            for y in range(by * 8, by * 8 + 8):
                for x in range(bx * 8, bx * 8 + 8):
                    xx, yy = x % 8, y % 8
                    if xx == 7 or yy == 7:
                        t = -0.35
                    elif xx == 0 or yy == 0:
                        t = t0 + 0.12
                    elif xx + yy in (6, 7) and 1 < xx < 6:
                        t = t0 + 0.2  # 斜めの照り
                    else:
                        t = t0
                    px[x, y] = (*tone(base, t), 255)
    return noise(img, r, 0.02)


def marble(seed):
    r = rng(seed)
    base = (234, 232, 224)
    img = new(base)
    px = img.load()
    f = wave(r, 3, 2)
    for y in range(16):
        for x in range(16):
            t = 0.03 * q3(f[y][x])
            if abs(f[y][x] - 0.4) < 0.05:
                t = -0.1  # 薄い石目
            px[x, y] = (*tone(base, t), 255)
    return noise(img, r, 0.015)


def yunwen(seed):
    """漢白玉の雲紋彫り：縁取りの中に渦巻く雲を浮き彫り（左上から光）。"""
    img = marble(seed)
    px = img.load()
    base = (234, 232, 224)
    for y in range(16):
        for x in range(16):
            e = min(x, y, 15 - x, 15 - y)
            if e == 0:
                px[x, y] = (*tone(base, 0.05), 255)
            elif e == 1:
                px[x, y] = (*tone(base, -0.2), 255)
    swirls = [(5.5, 6.5, 2.6), (10.5, 9.5, 2.6), (8, 11.5, 1.6)]
    for y in range(2, 14):
        for x in range(2, 14):
            for cx, cy, rad in swirls:
                d = math.hypot(x + .5 - cx, y + .5 - cy)
                a = math.atan2(y + .5 - cy, x + .5 - cx)
                # 渦：半径が角度とともに縮む帯
                on = abs(d - (rad * (0.55 + 0.45 * ((a + math.pi) / (2 * math.pi))))) < 0.5 and d < rad + 0.3
                if on:  # 彫り溝（暗）と、その右下の縁の照り
                    px[x, y] = (*tone(base, -0.3), 255)
                    if px[x + 1, y + 1][0] > 190:
                        px[x + 1, y + 1] = (*tone(base, 0.12), 255)
    return img


def hangtu(seed, top=False):
    """版築：突き固めた土の層が横縞に重なる。top なら上面（層の無い土）。"""
    r = rng(seed)
    base = (168, 132, 86)
    img = new(base)
    px = img.load()
    f = wave(r, 3, 2)
    lt = [r.choice([-0.08, -0.03, 0.03, 0.07]) for _ in range(4)]
    for y in range(16):
        for x in range(16):
            t = 0.05 * q3(f[y][x])
            if not top:
                t += lt[y // 4] + (-0.15 if y % 4 == 3 else 0)
            px[x, y] = (*tone(base, t), 255)
    for _ in range(10):
        px[r.randrange(16), r.randrange(16)] = (*tone(base, r.choice([-0.25, 0.18])), 255)
    return noise(img, r, 0.03)


def red_wall(seed):
    """宮墻の朱壁：赤い漆喰、雨だれのような縦の薄い筋。"""
    r = rng(seed)
    base = (152, 42, 34)
    img = new(base)
    px = img.load()
    f = wave(r, 3, 1)
    for y in range(16):
        for x in range(16):
            px[x, y] = (*tone(base, 0.05 * q3(f[y][x])), 255)
    for _ in range(4):
        x, y0 = r.randrange(16), r.randrange(16)
        for i in range(r.randint(3, 7)):
            px[x, (y0 + i) % 16] = (*tone(base, -0.1), 255)
    return noise(img, r, 0.02)


# ---------------------------------------------------------------- 木・格子・扉
def lacquer(seed, studs=False):
    """朱塗りの板（縦板2枚）。studs で門釘（金の鋲）を4x4 並べる。"""
    r = rng(seed)
    img = new(VERMILION)
    px = img.load()
    for y in range(16):
        for x in range(16):
            t = -0.35 if x % 8 == 7 else (0.1 if x % 8 == 0 else 0)
            if x % 8 == 3 and not studs:
                t += 0.08  # 漆の照り
            px[x, y] = (*tone(VERMILION, t), 255)
    noise(img, r, 0.02)
    if studs:
        for sy in (1, 5, 9, 13):
            for sx in (1, 5, 9, 13):
                px[sx, sy] = (*tone(GOLD, 0.35), 255)
                px[sx + 1, sy] = (*GOLD, 255)
                px[sx, sy + 1] = (*GOLD, 255)
                px[sx + 1, sy + 1] = (*tone(GOLD, -0.35), 255)
                px[sx + 2, sy + 2] = (*tone(VERMILION, -0.3), 255)  # 鋲の影
    else:
        for _ in range(3):  # 漆の断文（細かいひび）
            x, y = r.randrange(16), r.randrange(16)
            for i in range(r.randint(2, 3)):
                if (x + i) % 8 != 7:
                    px[(x + i) % 16, y] = (*tone(VERMILION, -0.18), 255)
    return img


def paint_mask(img, mask, base, r):
    """mask の画素を木の桟として塗る（左上が明るく、右下が暗い）。"""
    px = img.load()
    for y in range(16):
        for x in range(16):
            if not mask[y][x]:
                continue
            t = r.uniform(-0.03, 0.03)
            if not mask[(y + 1) % 16][x] or not mask[y][(x + 1) % 16]:
                t -= 0.15
            elif not mask[(y - 1) % 16][x] or not mask[y][(x - 1) % 16]:
                t += 0.12
            px[x, y] = (*tone(base, t), 255)
    return img


# 氷裂紋：上下・左右で必ずつながる不規則な多角形の桟
ICE_SEGS = [((5, 0), (7, 6)), ((7, 6), (3, 11)), ((3, 11), (0, 10)), ((3, 11), (5, 16)),
            ((7, 6), (12, 4)), ((11, 0), (12, 4)), ((12, 4), (13, 10)), ((13, 10), (16, 10)),
            ((13, 10), (11, 16)), ((3, 11), (13, 10)), ((12, 4), (16, 1)), ((0, 1), (2, 4)), ((2, 4), (6, 3))]


def bingliewen(seed, base):
    r = rng(seed)
    m = new()
    d = ImageDraw.Draw(m)
    for (x0, y0), (x1, y1) in ICE_SEGS:
        for ox in (-16, 0, 16):
            for oy in (-16, 0, 16):
                d.line((x0 + ox, y0 + oy, x1 + ox, y1 + oy), fill=(255, 255, 255, 255), width=2)
    mp = m.load()
    mask = [[mp[x, y][3] > 0 for x in range(16)] for y in range(16)]
    return paint_mask(new(), mask, base, r)


# 回紋（8x8 を敷き詰めると鉤の字がつながる）
HUIWEN = ["#######.",
          "......#.",
          "#####.#.",
          "#...#.#.",
          "#.#.#.#.",
          "#.#...#.",
          "#.#####.",
          "#......."]


def huiwen(seed, base):
    r = rng(seed)
    mask = [[HUIWEN[y % 8][x % 8] == "#" for x in range(16)] for y in range(16)]
    return paint_mask(new(), mask, base, r)


def huachuang(seed):
    """花窓：朱の桟（升目と菱）に紙を張り、中央に赤い切り絵。"""
    r = rng(seed)
    paper, wood, cut = (240, 230, 204), (150, 40, 32), (200, 40, 40)
    img = new(paper)
    px = img.load()
    f = wave(r, 2, 1)
    for y in range(16):
        for x in range(16):
            xx, yy = x % 8, y % 8
            if xx == 0 or yy == 0 or abs(xx - 4) + abs(yy - 4) == 3:
                c = tone(wood, 0.1 if (xx == 0 or yy == 0) else -0.05)
            elif xx == 1 or yy == 1:
                c = tone(paper, -0.07)
            else:
                c = tone(paper, 0.03 * q3(f[y][x]))
            px[x, y] = (*c, 255)
    for x, y in ((4, 4), (12, 12), (12, 4), (4, 12)):  # 菱の中に小さな赤い花
        for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            px[x + dx, y + dy] = (*(cut if (dx or dy) else GOLD), 255)
    return noise(img, r, 0.015)


def caihua(seed):
    """旋子彩画：青緑の地に白い輪の旋花、上下に墨と白の線。"""
    r = rng(seed)
    blue, green, white, ink = (44, 84, 150), (46, 124, 96), (236, 236, 228), (30, 30, 34)
    img = new(green)
    px = img.load()
    for y in range(16):
        for x in range(16):
            if y in (0, 15):
                c = ink
            elif y in (1, 14):
                c = white
            else:
                d = math.hypot((x % 8) - 3.5, y - 7.5)
                if d < 1.2:
                    c = VERMILION
                elif d < 2.2:
                    c = GOLD
                elif d < 3.0:
                    c = white
                elif d < 4.4:
                    c = blue
                elif d < 5.0:
                    c = white
                else:
                    c = green
            px[x, y] = (*c, 255)
    return noise(img, r, 0.02)


def dougong(seed):
    """斗栱：青と緑に塗られた斗（ます）と栱（腕木）が積み重なり、奥は朱の暗がり。"""
    r = rng(seed)
    blue, green, gap = (48, 90, 150), (52, 128, 98), (70, 24, 20)
    img = new(gap)
    px = img.load()
    parts = [(0, 3, 0, 16, green), (4, 7, 2, 6, blue), (4, 7, 10, 14, blue),
             (8, 11, 0, 16, blue), (12, 15, 6, 10, green)]
    for y0, y1, x0, x1, c in parts:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1):
                if y == y0:
                    t = 0.5  # 白い縁取り
                elif y == y1 or x == x1 - 1:
                    t = -0.3
                else:
                    t = 0
                px[x % 16, y] = (*(tone(c, t) if t != 0.5 else (230, 228, 216)), 255)
    return noise(img, r, 0.025)


# ---------------------------------------------------------------- 灯・看板・布・磁器
def denglong(seed):
    """紅提灯：赤い胴に縦の骨、上下に黒と金の口、中心ほど明るい。"""
    r = rng(seed)
    red, black = (214, 36, 30), (30, 24, 22)
    img = new(red)
    px = img.load()
    for y in range(16):
        for x in range(16):
            if y in (0, 15):
                c = black
            elif y in (1, 14):
                c = GOLD
            else:
                d = math.hypot(x - 7.5, (y - 7.5) * 0.9) / 8
                c = tone(mix(red, (255, 170, 60), max(0, 0.55 - d)), -0.25 if x % 4 == 0 else 0)
            px[x, y] = (*c, 255)
    return noise(img, r, 0.015)


def lamp_cap(seed, glow):
    r = rng(seed)
    black = (34, 26, 22)
    img = new(black)
    px = img.load()
    for y in range(16):
        for x in range(16):
            d = math.hypot(x - 7.5, y - 7.5)
            if d < 3.5:
                c = tone(glow, 0.1 - 0.05 * d)
            elif d < 4.5:
                c = GOLD
            elif min(x, y, 15 - x, 15 - y) == 0:
                c = tone(GOLD, -0.3)
            else:
                c = black
            px[x, y] = (*c, 255)
    return noise(img, r, 0.015)


def gongdeng(seed):
    """宮灯：黒檀の枠に絹張りの窓、赤い花の絵付け、四隅に金具。"""
    r = rng(seed)
    wood, silk = (52, 30, 22), (252, 234, 180)
    img = new(silk)
    px = img.load()
    for y in range(16):
        for x in range(16):
            if x in (0, 15) or y in (0, 1, 14, 15):
                c = tone(wood, 0.12 if y in (1, 14) else 0)
            elif x in (1, 14) or y in (2, 13):
                c = tone(silk, -0.2)
            else:
                d = math.hypot(x - 7.5, y - 7.5) / 8
                c = tone(silk, 0.1 - 0.15 * d)
            px[x, y] = (*c, 255)
    for x, y in ((0, 0), (15, 0), (0, 15), (15, 15), (7, 0), (8, 15)):
        px[x, y] = (*GOLD, 255)
    for x, y in ((6, 6), (8, 6), (7, 5), (7, 7), (9, 9), (10, 10), (8, 10)):  # 花と枝
        px[x, y] = (*((190, 40, 40) if y < 8 else (90, 110, 50)), 255)
    px[7, 6] = (*GOLD, 255)
    return noise(img, r, 0.015)


def biane(seed):
    """扁額：金の縁取りに紺地、金文字（二文字）。"""
    r = rng(seed)
    navy = (30, 46, 104)
    img = new(navy)
    px = img.load()
    for y in range(16):
        for x in range(16):
            e = min(x, y, 15 - x, 15 - y)
            if e == 0:
                c = tone(GOLD, -0.35)
            elif e == 1:
                c = tone(GOLD, 0.1)
            elif e == 2:
                c = tone(navy, -0.3)
            else:
                c = navy
            px[x, y] = (*c, 255)
    glyphs = [  # 縦書きの2文字（それらしい画）
        "######", "..#...", "#####.", "..#.#.", ".#..#.",
        "######", "#.##.#", "######", "#.##.#", "######"]
    for i, row in enumerate(glyphs):
        y = 3 + i + (1 if i >= 5 else 0)
        for j, ch in enumerate(row):
            if ch == "#":
                px[5 + j, y] = (*tone(GOLD, 0.1 if (i + j) % 3 else -0.05), 255)
    return noise(img, r, 0.015)


def jin(seed):
    """錦：赤地に金の菱の地紋と花。織り目の横筋。"""
    r = rng(seed)
    red = (158, 30, 36)
    img = new(red)
    px = img.load()
    for y in range(16):
        for x in range(16):
            a, b = (x + y) % 8, (x - y) % 8
            if a == 0 or b == 0:
                c = GOLD if (x + y) % 2 == 0 else tone(GOLD, -0.2)
            else:
                c = tone(red, 0.05 if y % 2 else -0.04)
            px[x, y] = (*c, 255)
    for cx, cy in ((4, 0), (12, 8), (4, 8), (12, 0)):  # 菱の中の金の花
        for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            px[(cx + dx) % 16, (cy + 4 + dy) % 16] = (*(tone(GOLD, 0.25) if dx or dy else VERMILION), 255)
    return noise(img, r, 0.02)


def qinghua(seed):
    """青花磁のタイル：白磁に藍の唐草（波打つ蔓と葉）、上下に藍の帯と白い点。"""
    r = rng(seed)
    white, blue = (236, 238, 240), (40, 64, 150)
    img = new(white)
    px = img.load()
    for y in range(16):
        for x in range(16):
            if y in (0, 15):
                c = tone(blue, -0.15)
            elif y in (1, 14):
                c = white if x % 4 == 1 else blue
            else:
                vy = 7.5 + 3 * math.sin(2 * math.pi * x / 16)
                d = abs(y - vy)
                if d < 0.7:
                    c = blue
                else:
                    c = tone(white, 0.03 if (x + y) % 11 == 0 else 0)
            px[x, y] = (*c, 255)
    for lx, ly in ((4, 7), (12, 8)):  # 蔓の山と谷に葉
        for dx, dy in ((0, 0), (1, 0), (0, 1), (1, 1), (-1, 0)):
            px[lx + dx, ly + dy] = (*tone(blue, 0.15), 255)
    px[2, 3] = px[10, 12] = (*tone(white, 0.1), 255)  # 釉の照り
    return noise(img, r, 0.01)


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
        mats.append(custom(id, ja, en, tex, kind, craft, count=count, group="china", **kw))

    M = "minecraft:"

    # 瓦（色違いは3色まで）
    b3 = [M + "brick"] * 3
    for kid, ja, en, rgb, extra in (
            ("yellow", "黄琉璃瓦", "Yellow Glazed Roof Tiles", (224, 168, 40), [M + "yellow_dye", M + "glass"]),
            ("green", "緑琉璃瓦", "Green Glazed Roof Tiles (Chinese)", (48, 138, 84), [M + "green_dye", M + "glass"]),
            ("gray", "灰筒瓦", "Gray Tube Roof Tiles", (104, 108, 114), [M + "gray_dye", M + "clay_ball"])):
        add(f"china_liuli_{kid}", ja, en, tile_courses("china_liuli_s_" + kid, rgb), "clay", b3 + extra,
            count=2, up=liuli("china_liuli_" + kid, rgb), down=fired_clay("china_liuli_d_" + kid, rgb),
            front=wadang("china_liuli_f_" + kid, rgb), rotate=True)

    # 磚・石・土
    add("china_qingzhuan", "青磚", "Chinese Gray Bricks", bricks("china_qingzhuan", (104, 112, 118), (168, 168, 160)),
        "stone", [M + "brick_block", M + "gray_dye", M + "charcoal"], count=2)
    add("china_jinzhuan", "金磚", "Golden Floor Bricks",
        bricks("china_jinzhuan_s", (72, 74, 78), (120, 120, 116)), "stone",
        [M + "brick_block", M + "brick_block", M + "gray_dye", M + "flint"], count=2,
        up=jinzhuan("china_jinzhuan"), down=fired_clay("china_jinzhuan_d", (96, 98, 104)))
    add("china_hanbaiyu", "漢白玉", "Han White Marble", marble("china_hanbaiyu"), "stone",
        [M + "quartz_block", M + "calcite"], count=2)
    add("china_hanbaiyu_yunwen", "漢白玉の雲紋彫り", "Carved Cloud Marble", marble("china_yunwen_s"), "stone",
        [M + "quartz_block", M + "calcite", M + "white_dye"], count=2, front=yunwen("china_yunwen"), rotate=True)
    add("china_hangtu", "版築", "Rammed Earth", hangtu("china_hangtu"), "dirt",
        [M + "dirt", M + "gravel", M + "clay_ball", M + "stick"], count=2,
        up=hangtu("china_hangtu_top", top=True), down=hangtu("china_hangtu_bottom", top=True))
    add("china_gongqiang", "朱壁", "Vermilion Palace Wall", red_wall("china_gongqiang"), "clay",
        [M + "red_sand", M + "red_sand", M + "clay_ball", M + "red_dye"], count=2)

    # 扉向きの木
    eg = endgrain("china_zhuqi_end", (150, 96, 60), char=VERMILION, bw=8)
    add("china_zhuqi", "朱塗りの板", "Vermilion Lacquered Boards", lacquer("china_zhuqi"), "wood",
        [M + "acacia_planks", M + "acacia_planks", M + "red_dye", M + "honeycomb"], count=2, up=eg, down=eg, door=True)
    add("china_menting", "門釘の扉板", "Studded Gate Boards", lacquer("china_menting", studs=True), "wood",
        [M + "acacia_planks", M + "acacia_planks", M + "red_dye", M + "gold_nugget", M + "gold_nugget"],
        count=2, up=eg, down=eg, door=True)
    s4 = [M + "stick"] * 4
    ice_w, hui_w = (132, 92, 58), (120, 36, 30)
    ir = rail("china_bingliewen_rail", ice_w, grooves=False)
    add("china_bingliewen", "氷裂紋の格子", "Ice-Crack Lattice", bingliewen("china_bingliewen", ice_w), "wood",
        s4 + [M + "spruce_planks", M + "ice"], count=4, render="alpha_test", up=ir, down=ir, rotate=True, door=True)
    hr = rail("china_huiwen_rail", hui_w, grooves=False)
    add("china_huiwen", "回紋の格子", "Fret Lattice", huiwen("china_huiwen", hui_w), "wood",
        s4 + [M + "dark_oak_planks", M + "red_dye"], count=4, render="alpha_test", up=hr, down=hr,
        rotate=True, door=True)
    add("china_huachuang", "花窓", "Chinese Paper Window", huachuang("china_huachuang"), "wood",
        [M + "paper", M + "paper", M + "stick", M + "stick", M + "red_dye"],
        up=hr, down=hr, rotate=True, door=True)

    # 装飾の木
    pw = (120, 84, 56)
    add("china_caihua", "彩画の梁", "Painted Beam", caihua("china_caihua"), "wood",
        [M + "spruce_planks", M + "blue_dye", M + "green_dye", M + "white_dye"], count=2,
        up=rail("china_caihua_top", (46, 124, 96), grooves=False),
        down=rail("china_caihua_bottom", (46, 124, 96), grooves=False), rotate=True)
    de = endgrain("china_dougong_end", pw, char=(70, 24, 20))
    add("china_dougong", "斗栱", "Dougong Brackets", dougong("china_dougong"), "wood",
        [M + "spruce_planks", M + "spruce_planks", M + "stick", M + "stick", M + "blue_dye", M + "green_dye"],
        count=2, up=de, down=de)
    bw = rail("china_biane_side", (54, 34, 26), grooves=False)
    add("china_biane", "扁額", "Chinese Name Plaque", bw, "wood",
        [M + "dark_oak_planks", M + "dark_oak_planks", M + "blue_dye", M + "gold_ingot"],
        front=biane("china_biane"), rotate=True)

    # 灯
    add("china_denglong", "紅提灯", "Red Chinese Lantern", denglong("china_denglong"), "cloth",
        [M + "paper", M + "paper", M + "red_dye", M + "torch", M + "string"], light=15,
        up=lamp_cap("china_denglong_top", (255, 190, 90)), down=lamp_cap("china_denglong_bottom", (255, 170, 70)))
    gc = lamp_cap("china_gongdeng_cap", (255, 226, 150))
    add("china_gongdeng", "宮灯", "Palace Lantern", gongdeng("china_gongdeng"), "wood",
        [M + "glass_pane", M + "glass_pane", M + "gold_nugget", M + "torch", M + "stick", M + "stick"],
        light=14, up=gc, down=gc)

    # 布・磁器
    add("china_jin", "錦", "Chinese Brocade", jin("china_jin"), "cloth",
        [M + "red_wool", M + "red_wool", M + "gold_nugget", M + "string"], count=2)
    add("china_qinghua", "青花磁の壁", "Blue-and-White Porcelain Wall", qinghua("china_qinghua"), "clay",
        [M + "clay_ball", M + "clay_ball", M + "quartz", M + "blue_dye"], count=2)
    return mats
