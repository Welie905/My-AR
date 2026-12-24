"""產生泡泡裡收集物的 OBJ 模型（自製，無第三方素材）。

用法：python Tools/make_item_models.py
輸出：Assets/_Project/Art/Models/Items/*.obj，改完回到 Unity 會自動重新匯入。
座標：Unity 軸向，泡泡直徑 = 1，玩家從 +Y 往下看，畫面上方是 +Z；物品要放在半徑 0.45 內。
"""
import math
import os
from collections import defaultdict

OUT = os.path.join(os.path.dirname(__file__), "..", "Assets", "_Project", "Art", "Models", "Items")
TAU = math.tau

# 顏色只供 Blender 等軟體預覽；Unity 內改用 Art/Materials/Item_*.mat
COLORS = {
    "Gold": (.95, .75, .25), "Yellow": (1, .8, .1), "Bottle": (.35, .75, .95), "White": (.96, .96, .92),
    "Dark": (.13, .15, .2), "Brown": (.5, .27, .13), "Wood": (.95, .78, .55), "Red": (.9, .25, .25),
    "Metal": (.72, .76, .8), "Green": (.3, .7, .4), "Tea": (.82, .6, .4), "Orange": (1, .55, .15),
    "Glass": (.2, .55, .35), "Pink": (.95, .55, .6), "Fur": (.9, .89, .87),
}


# ---------- 向量 ----------
def sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def norm(a):
    l = math.sqrt(dot(a, a)) or 1
    return (a[0] / l, a[1] / l, a[2] / l)


def rot(faces, axis, deg):
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    i, j = {"x": (1, 2), "y": (2, 0), "z": (0, 1)}[axis]
    def f(p):
        q = list(p); q[i] = p[i] * c - p[j] * s; q[j] = p[i] * s + p[j] * c
        return tuple(q)
    return [[f(p) for p in fc] for fc in faces]


def move(faces, x=0, y=0, z=0):
    return [[(p[0] + x, p[1] + y, p[2] + z) for p in fc] for fc in faces]


# ---------- 造型（面的頂點順序以外側為正） ----------
def lathe(profile, n=32):
    """沿 Z 軸旋轉成形。profile = [(z, r)]，z、r 可為角度的函式。"""
    val = lambda v, a: v(a) if callable(v) else v
    rings = [[(val(r, a) * math.cos(a), val(r, a) * math.sin(a), val(z, a))
              for a in (TAU * k / n for k in range(n))] for z, r in profile]
    return [[lo[k], lo[(k + 1) % n], hi[(k + 1) % n], hi[k]] for lo, hi in zip(rings, rings[1:]) for k in range(n)]


def sphere(r, n=12):
    return lathe([(-r * math.cos(math.pi * i / (n // 2)), r * math.sin(math.pi * i / (n // 2))) for i in range(n // 2 + 1)], n)


def torus(big, small, n=32, m=10):
    """環面平躺在 XZ 平面。"""
    pt = lambda i, j: ((big + small * math.cos(TAU * j / m)) * math.cos(TAU * i / n), small * math.sin(TAU * j / m),
                       (big + small * math.cos(TAU * j / m)) * math.sin(TAU * i / n))
    return [[pt(i, j), pt(i, j + 1), pt(i + 1, j + 1), pt(i + 1, j)] for i in range(n) for j in range(m)]


def slab(outline, y0, y1, bevel=.006, hole=None):
    """把 XZ 平面上的凸外形擠出成有倒角的板子。hole 為點數相同、方向相同的內圈。"""
    n = len(outline)
    if sum(outline[k][0] * outline[(k + 1) % n][1] - outline[(k + 1) % n][0] * outline[k][1] for k in range(n)) < 0:
        outline = outline[::-1]
        hole = hole[::-1] if hole else None

    def inset(loop, d):
        out = []
        for k in range(n):
            a, b, c = loop[k - 1], loop[k], loop[(k + 1) % n]
            e1, e2 = norm((b[0] - a[0], b[1] - a[1], 0)), norm((c[0] - b[0], c[1] - b[1], 0))
            m = norm((-e1[1] - e2[1], e1[0] + e2[0], 0))
            out.append((b[0] + m[0] * d, b[1] + m[1] * d))
        return out
    at = lambda loop, y: [(x, y, z) for x, z in loop]

    def walls(loop, b, flip):
        rings = [at(inset(loop, b), y0), at(loop, y0 + abs(b)), at(loop, y1 - abs(b)), at(inset(loop, b), y1)]
        fs = [[lo[k], hi[k], hi[(k + 1) % n], lo[(k + 1) % n]] for lo, hi in zip(rings, rings[1:]) for k in range(n)]
        return [f[::-1] for f in fs] if flip else fs, rings[0], rings[-1]
    faces, bot, top = walls(outline, bevel, False)
    if hole:
        inner, ib, it = walls(hole, -bevel, True)
        faces += inner
        faces += [[top[k], it[k], it[(k + 1) % n], top[(k + 1) % n]] for k in range(n)]
        faces += [[bot[(k + 1) % n], ib[(k + 1) % n], ib[k], bot[k]] for k in range(n)]
    else:
        faces += [top[::-1], bot]
    return faces


def rect(w, h, x=0, z=0): return [(x - w / 2, z - h / 2), (x + w / 2, z - h / 2), (x + w / 2, z + h / 2), (x - w / 2, z + h / 2)]
def circle(r, n=32, x=0, z=0): return [(x + r * math.cos(TAU * k / n), z + r * math.sin(TAU * k / n)) for k in range(n)]
def round_rect(w, h, r, k=5):
    return [(sx * (w / 2 - r) + r * math.cos(a0 + math.pi / 2 * i / k), sz * (h / 2 - r) + r * math.sin(a0 + math.pi / 2 * i / k))
            for sx, sz, a0 in ((1, 1, 0), (-1, 1, math.pi / 2), (-1, -1, math.pi), (1, -1, math.pi * 1.5)) for i in range(k + 1)]


def ribbon(path, width, thick):
    """沿 YZ 平面路徑的帶子（錶帶）。width 為路徑比例 0..1 的函式。"""
    rings = []
    for i, (y, z) in enumerate(path):
        a, b = path[max(i - 1, 0)], path[min(i + 1, len(path) - 1)]
        t = norm((0, b[0] - a[0], b[1] - a[1])); up = (0, t[2], -t[1])
        if up[1] < 0: up = (0, -up[1], -up[2])
        w, h, b2 = width(i / (len(path) - 1)) / 2, thick / 2, thick * .3
        sec = [(-w, -h + b2), (-w + b2, -h), (w - b2, -h), (w, -h + b2), (w, h - b2), (w - b2, h), (-w + b2, h), (-w, h - b2)]
        rings.append([(x, y + up[1] * u, z + up[2] * u) for x, u in sec])
    m = 8
    fs = [[lo[k], lo[(k + 1) % m], hi[(k + 1) % m], hi[k]] for lo, hi in zip(rings, rings[1:]) for k in range(m)] + [rings[0][::-1], rings[-1]]
    return fs if path[-1][1] > path[0][1] else [f[::-1] for f in fs]


# ---------- 物品 ----------
def bottle():
    foot = lambda r: (lambda a: r * (1 - .1 * max(0, math.cos(5 * a)) ** 3))
    body = [(-.36, 0), (-.375, .05), (-.4, foot(.095)), (-.395, foot(.118)), (-.37, foot(.134)), (-.33, .139)]
    body += [(-.32 + .01 * i, .1375 + .0045 * math.cos(TAU * i / 5)) for i in range(16)]
    body += [(-.165, .134), (.035, .134)]
    body += [(.045 + .01 * i, .1375 - .0045 * math.cos(TAU * i / 5)) for i in range(6)]
    body += [(.105 + .165 * t, .05 + .088 * (math.cos(math.pi * t) + 1) / 2) for t in (i / 8 for i in range(9))]
    body += [(.292, .049), (.296, .066), (.306, .066), (.31, .049), (.33, .047)]
    knurl = lambda r: (lambda a: r + .0025 * math.cos(24 * a))
    cap = [(.316, .05), (.316, .062), (.323, .062), (.326, .058), (.329, knurl(.061)), (.378, knurl(.06)), (.388, .053), (.388, 0)]
    wave = lambda z: (lambda a: z + .016 * math.sin(3 * a))
    return {"Bottle": lathe(body, 40), "Red": lathe(cap, 72),
            "White": lathe([(-.16, .134), (-.16, .1375), (.03, .1375), (.03, .134)], 40),
            "Green": lathe([(wave(-.115), .137), (wave(-.113), .1392), (wave(-.062), .1392), (wave(-.06), .137)], 40)}


def pencil():
    R, tip, k = .078, .41, .42
    hexa = lambda a: R * math.cos(math.pi / 6) / math.cos((a % (math.pi / 3)) - math.pi / 6)
    edge = lambda a: tip - hexa(a) / k            # 圓錐削過六角柱，漆的邊緣自然呈波浪
    lead = .07
    ferrule = [(-.33, .06), (-.33, .079)] + [(-.33 + .0085 * i, .079 - (.006 if i % 3 == 1 else 0)) for i in range(1, 11)] + [(-.24, .079), (-.24, .06)]
    rubber = [(-.405, 0), (-.405, .05), (-.398, .063), (-.385, .07), (-.325, .07)]
    return {"Yellow": lathe([(-.25, hexa), (edge, hexa)], 48), "Wood": lathe([(edge, hexa), (tip - lead, k * lead)], 48),
            "Dark": lathe([(tip - lead, k * lead), (tip - .008, k * .012), (tip, 0)], 48),
            "Metal": lathe(ferrule, 36), "Red": lathe(rubber, 36)}


def watch():
    up = lambda faces: rot(faces, "x", -90)       # Z 軸轉到 +Y
    p = defaultdict(list)
    p["Gold"] += up(lathe([(-.045, 0), (-.045, .17), (-.03, .2), (.02, .205), (.04, .2), (.052, .188), (.052, .174), (.036, .168)], 48))
    p["White"] += up(lathe([(.036, .17), (.036, 0)], 48))
    for h in range(12):
        big = h % 3 == 0
        p["Dark"] += rot(slab(rect(.02 if big else .01, .038 if big else .02, 0, .142), .034, .042, .001), "y", h * 30)
    p["Dark"] += rot(slab(rect(.022, .1, 0, .035), .044, .05, .001), "y", 305)      # 10 點 10 分
    p["Dark"] += rot(slab(rect(.015, .14, 0, .052), .051, .056, .001), "y", 60)
    p["Red"] += rot(slab(rect(.006, .17, 0, .045), .057, .06, .001), "y", 180) + move(up(lathe([(0, .013), (.012, .012), (.014, 0)], 16)), 0, .05)
    crown = lathe([(.195, .014), (.21, .014), (.21, lambda a: .026 + .002 * math.cos(16 * a)), (.24, lambda a: .026 + .002 * math.cos(16 * a)), (.245, .02), (.245, 0)], 48)
    p["Gold"] += rot(crown, "y", 90)
    for sx in (-1, 1):
        for sz in (-1, 1):
            p["Gold"] += slab(rect(.026, .075, sx * .098, sz * .2), -.035, .018, .006)
    drop = lambda s: [(-.012 - .125 * (i / 10) ** 2, s * (.195 + .19 * math.sin(i / 10 * 1.35) / math.sin(1.35))) for i in range(11)]
    for s in (1, -1):
        path = drop(s)
        p["Brown"] += ribbon(path, lambda t: .165 - .03 * t, .03)
        for i in range(1, 9):                     # 縫線
            y, z = path[i]
            for sx in (-1, 1):
                p["Wood"] += move(slab(rect(.007, .013), .0135, .0175, .001), sx * (.068 - .0014 * i), y, z)
    for i in (4, 6, 8):                           # 錶帶孔
        y, z = drop(-1)[i]
        p["Dark"] += move(slab(circle(.011, 12), .012, .0172, .001), 0, y, z)
    y, z = drop(1)[-1]
    p["Gold"] += move(rot(slab(round_rect(.19, .085, .02), -.013, .013, .004, [(a * .72, b * .5) for a, b in round_rect(.19, .085, .02)]), "x", 48), 0, y, z)
    return p


def can():
    n, w = 48, (lambda z: (lambda a: z + .022 * math.sin(2 * a)))
    top = [(.235, .172), (.27, .15), (.288, .141), (.294, .146), (.304, .146), (.306, .141), (.292, .134), (.286, .128), (.29, .12), (.29, 0)]
    base = [(-.275, 0), (-.29, .07), (-.308, .118), (-.308, .128), (-.285, .148), (-.255, .172)]
    tab = slab(round_rect(.056, .098, .026, 6), 0, .008, .002, [(a * .5, b * .42 - .018) for a, b in round_rect(.056, .098, .026, 6)])
    lay = lambda faces, y, z: move(rot(faces, "x", 90), 0, y, z)
    mouth = slab([(a, b) for a, b in round_rect(.078, .062, .03, 6)], 0, .004, .001)
    return {"Metal": lathe(base, n) + lathe(top, n) + lay(tab, .012, .296) + move(sphere(.011), 0, 0, .3),
            "Orange": lathe([(-.255, .172), (.235, .172)], n), "Dark": lay(mouth, -.068, .2895),
            "White": lathe([(w(-.075), .172), (w(-.073), .1745), (w(.045), .1745), (w(.047), .172)], n),
            "Green": lathe([(w(-.03), .174), (w(-.028), .1765), (w(0), .1765), (w(.002), .174)], n)}


def cup():
    r = lambda z: .125 + (z + .36) / .52 * .05      # 杯身上寬下窄
    n = 40
    pearls = []
    for row, (z, cnt) in enumerate([(-.318, 13), (-.283, 13), (-.25, 14), (-.217, 11)]):
        for k in range(cnt):
            a = TAU * (k + .5 * (row % 2)) / cnt + .13 * math.sin(k * 5 + row)
            pearls += move(sphere(.019, 10), (r(z) - .008) * math.cos(a), (r(z) - .008) * math.sin(a), z + .005 * math.sin(k * 7))
    lid = [(.16, .17), (.16, .187), (.168, .191), (.182, .191), (.188, .184), (.192, .165), (.212, .158), (.216, .15), (.216, 0)]
    straw = [(-.03, 0), (-.03, .027), (.235, .027), (.235, .02), (.1, .02)]
    straw = move(rot(lathe(straw, 20), "y", 14), .012, 0, .19)
    return {"Tea": lathe([(-.36, 0), (-.36, .115), (-.352, .125), (.105, r(.105))], n), "Dark": pearls,
            "White": lathe([(.105, r(.105)), (.16, r(.16))], n) + lathe(lid, n),
            "Green": lathe([(-.09, r(-.09)), (-.088, r(-.09) + .003), (.03, r(.03) + .003), (.032, r(.03))], n), "Red": straw}


def key():
    p = defaultdict(list)
    n = 36
    p["Metal"] += slab(circle(.125, n, 0, .08), -.02, .02, .007, circle(.036, n, 0, .145))
    p["Metal"] += slab(rect(.054, .4, 0, -.205), -.017, .017, .006)
    for z, l in ((-.375, .06), (-.325, .04), (-.275, .065), (-.225, .035)):
        p["Metal"] += slab(rect(l + .02, .032, .017 + l / 2, z), -.014, .014, .004)
    p["Dark"] += slab(rect(.012, .3, -.006, -.19), .016, .0185, .001)
    p["Gold"] += move(rot(torus(.095, .012), "x", 24), 0, .012, .25)
    tag = slab(round_rect(.15, .25, .04, 6), -.014, .014, .005, [(a * .16, b * .1 + .095) for a, b in round_rect(.15, .25, .04, 6)])
    label = slab(round_rect(.105, .13, .02, 6), .012, .0165, .001)
    lines = slab(rect(.075, .012, 0, .02), .015, .019, .001) + slab(rect(.055, .012, -.01, -.015), .015, .019, .001)
    place = lambda faces, dz=0: move(rot(move(faces, 0, 0, dz), "y", -42), .235, 0, .115)
    p["Red"] += place(tag)
    p["White"] += place(label, -.03)
    p["Dark"] += place(lines, -.03)
    p["Gold"] += move(rot(torus(.042, .008, 24, 8), "x", 20), .125, .004, .222)
    return p


def scale(faces, x, y, z): return [[(p[0] * x, p[1] * y, p[2] * z) for p in f] for f in faces]
def blob(x, y, z, rx, ry, rz, n=16): return move(scale(sphere(1, n), rx, ry, rz), x, y, z)


def tube(path, r, n=8):
    """沿任意路徑的圓管。r 可為每個點的半徑清單（尾端 0 = 尖的）。"""
    rings = []
    for i, p in enumerate(path):
        t = norm(sub(path[min(i + 1, len(path) - 1)], path[max(i - 1, 0)]))
        u = norm(cross((0, 1, 0) if abs(t[1]) < .9 else (1, 0, 0), t)); v = cross(t, u)
        w = r[i] if isinstance(r, list) else r
        rings.append([tuple(p[c] + w * (math.cos(TAU * k / n) * u[c] + math.sin(TAU * k / n) * v[c]) for c in range(3)) for k in range(n)])
    return [[lo[k], lo[(k + 1) % n], hi[(k + 1) % n], hi[k]] for lo, hi in zip(rings, rings[1:]) for k in range(n)] + [rings[0][::-1], rings[-1]]


def loft(layers):
    """由下往上疊的外形（XZ 平面、點數相同），[(outline, y)]。"""
    rings = [[(x, y, z) for x, z in o] for o, y in layers]; n = len(rings[0])
    return [[lo[k], hi[k], hi[(k + 1) % n], lo[(k + 1) % n]] for lo, hi in zip(rings, rings[1:]) for k in range(n)] + [rings[-1][::-1], rings[0]]


def bag():
    lump = lambda r, s: (lambda a: r * (1 + .05 * math.sin(5 * a + s) + .035 * math.sin(11 * a - 2 * s)))
    rim = lambda d: (lambda a: .06 + d + .13 * math.cos(a) ** 4)   # 袋口中間低、兩側高，接到提把
    prof = [(-.36, 0), (-.365, lump(.1, 0)), (-.33, lump(.19, .3)), (-.24, lump(.235, .7)), (-.1, lump(.235, 1.2)), (.02, lump(.22, 1.6)), (rim(0), lump(.2, 1.8)), (rim(-.02), .17), (-.05, 0)]
    flat = lambda f: scale(f, 1, .62, 1)
    band = lambda z, h: flat(lathe([(z, lump(.225, 1)), (z + .002, lump(.2415, 1.1)), (z + h, lump(.2415, 1.1)), (z + h + .002, lump(.225, 1.1))], 44))
    loops = []
    for s in (-1, 1):
        loops += tube([(s * .187, 0, .08)] + [(s * .145 + s * .042 * math.cos(math.pi * t / 10), 0, .14 + .22 * math.sin(math.pi * t / 10) ** .6) for t in range(11)] + [(s * .103, 0, .03)], .021, 10)
    return {"White": flat(lathe(prof, 44)) + loops, "Red": band(-.15, .05) + band(-.075, .015)}


def glass_bottle():
    body = [(-.4, 0), (-.41, .07), (-.4, .098), (-.38, .105), (.03, .105), (.08, .098), (.13, .074), (.18, .05), (.23, .041), (.33, .038), (.335, .047), (.36, .047), (.365, .038), (.38, .036)]
    teeth = lambda a: .049 + .003 * math.cos(16 * a)
    return {"Glass": lathe(body, 36), "Gold": lathe([(.366, teeth), (.392, .045), (.4, .034), (.4, 0)], 64),
            "Wood": lathe([(-.27, .104), (-.27, .108), (-.02, .108), (-.02, .104)], 36),
            "Brown": lathe([(-.165, .107), (-.165, .11), (-.125, .11), (-.125, .107)], 36) + lathe([(.24, .04), (.24, .0425), (.3, .041), (.3, .038)], 36)}


def flip_flop():
    def foot(g):                                  # 兩個圓的外切輪廓：前掌寬、腳跟窄
        k = 14; top, bot = .135 + g, .1 + g
        return [(top * math.cos(math.pi * i / k), .2 + top * math.sin(math.pi * i / k)) for i in range(k + 1)] + [(bot * math.cos(math.pi + math.pi * i / k), -.24 + bot * math.sin(math.pi + math.pi * i / k)) for i in range(k + 1)]
    strap = lambda s: tube([(0, .03 + .06 * math.sin(math.pi * min(t, .8)), .21) if t == 0 else (s * .115 * t ** .8, .02 + .085 * math.sin(math.pi * (.25 + .75 * t)), .21 - .25 * t) for t in (i / 10 for i in range(11))], .017, 10)
    turn = lambda f: rot(f, "y", 18)
    dots = []
    for z in range(5): dots += slab(rect(.12, .008, 0, -.1 - .04 * z), .018, .024, .001)
    return {"Bottle": turn(slab(foot(0), -.045, -.005, .008)), "Yellow": turn(slab(foot(-.004), -.005, .02, .006)),
            "Red": turn(strap(1) + strap(-1) + blob(0, .06, .21, .024, .05, .024)), "Orange": turn(dots)}


def tire():
    up = lambda f: rot(f, "x", -90)
    tread = lambda a: .385 if math.cos(26 * a) > -.3 else .366
    wall = [(-.07, .205), (-.105, .235), (-.112, .3), (-.1, .35), (-.08, tread), (-.012, tread), (-.012, .362), (.012, .362), (.012, tread), (.08, tread), (.1, .35), (.112, .3), (.105, .235), (.07, .205), (-.07, .205)]
    ring = lambda a, b: lathe([(.1, a), (.1145, a), (.1145, b), (.1, b)], 48)
    mud = [f for a in (.5, .75, 2.9, 4.4, 4.62) for f in blob(.29 * math.cos(a), .1, .29 * math.sin(a), .035, .02, .028, 10)]
    return {"Dark": up(lathe(wall, 156)), "Metal": up(ring(.318, .308) + ring(.25, .236)), "Brown": mud}


def battery():
    r = .13
    plus = slab(rect(.075, .02, 0, .2), .11, .1335, .001) + slab(rect(.02, .075, 0, .2), .11, .134, .001)
    bolt = slab([(.012, .02), (-.04, -.09), (.0, -.09)], .11, .1335, .001) + slab([(-.012, -.18), (.04, -.07), (.0, -.07)], .11, .1335, .001)
    return {"Dark": lathe([(-.34, r - .012), (-.33, r), (.09, r)], 40), "Gold": lathe([(.09, r), (.33, r), (.34, r - .012)], 40),
            "Metal": lathe([(-.345, 0), (-.345, .1), (-.34, .118)], 40) + lathe([(.34, .118), (.343, .05), (.375, .046), (.38, .04), (.38, 0)], 40),
            "White": plus + lathe([(.082, r - .002), (.082, r + .002), (.098, r + .002), (.098, r - .002)], 40), "Yellow": bolt}


def mask():
    def y(x, z):                                  # 中間鼓起、三道摺
        fold = ((z + .135) / .27 * 4) % 1
        return .085 * (1 - (x / .23) ** 2) * (1 - (z / .24) ** 2) + .012 * fold * (abs(z) < .13)
    def sheet(w, h, t, nx=16, nz=33, z0=0, lift=0):
        g = [[(w * (i / nx - .5), z0 + h * (j / nz - .5)) for j in range(nz + 1)] for i in range(nx + 1)]
        top = [[(a, y(a, b) + t / 2 + lift, b) for a, b in col] for col in g]; bot = [[(a, y(a, b) - t / 2 + lift, b) for a, b in col] for col in g]
        fs = [[top[i][j], top[i][j + 1], top[i + 1][j + 1], top[i + 1][j]] for i in range(nx) for j in range(nz)]
        fs += [[bot[i][j], bot[i + 1][j], bot[i + 1][j + 1], bot[i][j + 1]] for i in range(nx) for j in range(nz)]
        for j in range(nz):
            fs += [[bot[0][j], bot[0][j + 1], top[0][j + 1], top[0][j]], [bot[nx][j], top[nx][j], top[nx][j + 1], bot[nx][j + 1]]]
        for i in range(nx):
            fs += [[bot[i][0], top[i][0], top[i + 1][0], bot[i + 1][0]], [bot[i][nz], bot[i + 1][nz], top[i + 1][nz], top[i][nz]]]
        return fs
    loops = []
    for s in (-1, 1): loops += tube([(s * (.215 + .16 * math.sin(math.pi * t / 14) ** .8), -.05 * math.sin(math.pi * t / 14), .115 * math.cos(math.pi * t / 14)) for t in range(15)], .011, 8)
    hems = sheet(.462, .024, .02, 16, 2, .137, .004) + sheet(.462, .024, .02, 16, 2, -.137, .004)
    for s in (-1, 1): hems += slab(rect(.026, .29, s * .224), -.008, .02, .004)
    return {"Bottle": sheet(.45, .28, .012), "White": hems + loops}


def lunch_box():
    rr = lambda g: round_rect(.56 + g, .4 + g, .06 + g / 3, 5)
    body = loft([(rr(-.12), -.15), (rr(-.1), -.155 + .012), (rr(-.02), .03), (rr(-.02), .04)])
    lid = loft([(rr(.01), .03), (rr(.02), .038), (rr(.02), .055), (rr(-.01), .065), (rr(-.05), .068), (rr(-.07), .1), (rr(-.09), .108)])
    sticks = []
    for d in (-.016, .016): sticks += move(rot(lathe([(-.3, 0), (-.3, .008), (.3, .013), (.3, 0)], 10), "y", 62), 0, .131, d * 1.4)
    sleeve = move(rot(slab(rect(.075, .16), .115, .149, .004), "y", 62), -.09, 0, -.045)
    bandz = slab(rect(.03, .43, .16), .02, .113, .004)
    return {"Wood": body + sticks, "White": lid, "Red": bandz, "Green": sleeve}


def duck():
    at = lambda c, d, r: tuple(c[i] + norm(d)[i] * r for i in range(3))
    head = (.09, .02, .15)
    eye, shine = at(head, (.45, .82, .3), .143), at(head, (.5, .86, .4), .167)
    tail = tube([(-.2, 0, -.08), (-.27, 0, -.02), (-.335, 0, .06), (-.35, 0, .1)], [.1, .075, .03, 0], 14)
    return {"Yellow": blob(-.03, 0, -.13, .27, .2, .17, 28) + blob(*head, .15, .15, .15, 26) + tail + blob(-.07, .165, -.11, .13, .055, .085, 20),
            "Orange": blob(.255, .035, .135, .085, .075, .028, 18) + blob(.24, .03, .105, .065, .06, .022, 16),
            "Dark": blob(*eye, .026, .02, .03, 14), "White": blob(*shine, .009, .007, .009, 8)}


def pomeranian():
    """白色博美（彩蛋）：圓滾滾一大團，四隻小短腿，咧嘴笑。"""
    balls = [((-.02, .06, .14), (.185, .15, .15)), ((-.12, .06, .06), (.12, .11, .12)), ((.08, .06, .06), (.12, .11, .12)),   # 頭、臉頰
             ((-.02, .04, -.08), (.23, .17, .19)), ((.06, -.04, -.1), (.23, .16, .175)), ((.17, -.07, -.06), (.14, .12, .15)),     # 胸毛、身體、屁股
             ((.2, -.1, .1), (.085, .08, .1))]                                                                                  # 捲到背上的尾巴
    golden = math.pi * (3 - math.sqrt(5))
    locks = [(math.sqrt(1 - h * h) * math.cos(golden * i), math.sqrt(1 - h * h) * math.sin(golden * i), h) for i, h in ((i, 1 - (2 * i + 1) / 95) for i in range(95))]
    face = norm((-.03, .75, .42))

    def dist(q):                                  # 幾顆橢圓球融成一團的距離函式（smooth min）
        d = 1
        for c, r in balls:
            v = sub(q, c); a = math.sqrt(sum((v[k] / r[k]) ** 2 for k in range(3))); b = math.sqrt(sum((v[k] / r[k] ** 2) ** 2 for k in range(3))) or 1
            e = a * (a - 1) / b; h = max(.07 - abs(d - e), 0) / .07
            d = min(d, e) - h * h * .07 / 4
        return d

    def surface(o, d):                            # 從 o 往 d 方向找到表面
        lo, hi = 0, .6
        for _ in range(22):
            mid = (lo + hi) / 2
            if dist(tuple(o[k] + d[k] * mid for k in range(3))) < 0: lo = mid
            else: hi = mid
        return lo
    core, n, m = (.02, .02, .0), 90, 60
    rings = []
    for i in range(m + 1):
        h = math.pi * i / m; ring = []
        for k in range(n):
            a = TAU * k / n; d = (math.sin(h) * math.cos(a), math.sin(h) * math.sin(a), -math.cos(h))
            near = min((d[0] - l[0]) ** 2 + (d[1] - l[1]) ** 2 + .3 * (d[2] - l[2]) ** 2 for l in locks)   # 往下垂的圓潤毛束，臉上留平
            puff = .013 * max(0, 1 - near / .035) * min(1, max(0, (1 - dot(d, face)) / .1 - .55))
            r = surface(core, d) + puff
            ring.append(tuple(core[j] + d[j] * r for j in range(3)))
        rings.append(ring)
    p = defaultdict(list)
    p["Fur"] += [[lo[k], lo[(k + 1) % n], hi[(k + 1) % n], hi[k]] for lo, hi in zip(rings, rings[1:]) for k in range(n)]
    cx = -.02
    on = lambda x, z: surface((x, 0, z), (0, 1, 0))
    for s in (-1, 1):
        p["Fur"] += move(rot(blob(0, 0, 0, .042, .028, .062, 18), "y", s * 24), cx + s * .115, .06, .27)         # 小圓耳，半埋在毛裡
        p["Pink"] += move(rot(blob(0, 0, 0, .021, .012, .036, 14), "y", s * 24), cx + s * .118, .083, .28)
        ex, ez = cx + s * .066, .165
        p["Dark"] += blob(ex, on(ex, ez), ez, .021, .014, .021, 18)
        p["White"] += blob(ex + .006, on(ex, ez) + .013, ez + .008, .0065, .004, .0065, 8)
    my = on(cx, .1)
    for s in (-1, 1): p["Fur"] += blob(cx + s * .027, my + .01, .108, .037, .03, .024, 16)                        # 嘴邊
    p["Fur"] += blob(cx, my + .008, .126, .034, .03, .026, 16)
    p["Dark"] += blob(cx, my + .002, .08, .062, .026, .036, 20)                                                   # 張開的嘴
    p["Pink"] += blob(cx, my + .018, .07, .038, .02, .023, 16)                                                    # 舌頭
    p["Brown"] += blob(cx, my + .038, .131, .023, .015, .017, 16)                                                 # 鼻子
    for x, y in ((-.105, .06), (.035, .07), (.165, -.04), (.0, -.09)):                                            # 小短腿
        p["Fur"] += tube([(x, y, -.2), (x, y, -.29), (x, y + .004, -.345)], [.066, .05, .04], 14)
        p["Fur"] += blob(x, y + .016, -.352, .044, .052, .027, 16)
    return p


# ---------- 輸出 ----------
def smooth_normals(faces, limit=math.cos(math.radians(38))):
    fn, near = [], defaultdict(list)
    kk = lambda p: (round(p[0], 5), round(p[1], 5), round(p[2], 5))
    for i, f in enumerate(faces):
        n = (0, 0, 0)
        for a, b in zip(f, f[1:] + f[:1]):        # Newell 法，退化邊也安全
            n = (n[0] + (a[1] - b[1]) * (a[2] + b[2]), n[1] + (a[2] - b[2]) * (a[0] + b[0]), n[2] + (a[0] - b[0]) * (a[1] + b[1]))
        fn.append(n)
        for p in {kk(q) for q in f}: near[p].append(i)
    out = []
    for i, f in enumerate(faces):
        u, row = norm(fn[i]), []
        for p in f:
            s = (0, 0, 0)
            for j in near[kk(p)]:
                if dot(u, norm(fn[j])) > limit: s = tuple(x + y for x, y in zip(s, fn[j]))
            row.append(norm(s))
        out.append(row)
    return out


def write(name, parts):
    lines, vi, ni, tris, far = ["mtllib Items.mtl", f"o {name}"], {}, {}, 0, 0
    body = []
    for mat, faces in parts.items():
        faces = [[p for k, p in enumerate(f) if max(abs(c) for c in sub(p, f[k - 1])) > 1e-6] for f in faces]
        faces = [f for f in faces if len(f) > 2]
        body += [f"g {name}_{mat}", f"usemtl {mat}"]
        for f, ns in zip(faces, smooth_normals(faces)):
            tris += len(f) - 2
            far = max(far, *(math.sqrt(dot(p, p)) for p in f))
            # OBJ 是右手系，Unity 匯入時會把 X 反過來，所以這裡先反一次並倒轉頂點順序
            ids = []
            for p, n in zip(f[::-1], ns[::-1]):
                a = "%.5f %.5f %.5f" % (-p[0], p[1], p[2]); b = "%.4f %.4f %.4f" % (-n[0], n[1], n[2])
                ids.append(f"{vi.setdefault(a, len(vi) + 1)}//{ni.setdefault(b, len(ni) + 1)}")
            body.append("f " + " ".join(ids))
    lines += ["v " + v for v in vi] + ["vn " + v for v in ni] + body
    with open(os.path.join(OUT, name + ".obj"), "w", newline="\n") as fh: fh.write("\n".join(lines) + "\n")
    print(f"{name}: {tris} tris, radius {far:.3f}")
    assert far < .47, f"{name} 超出泡泡"


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "Items.mtl"), "w", newline="\n") as fh:
        for m, c in COLORS.items(): fh.write("newmtl %s\nKd %.3f %.3f %.3f\n\n" % (m, *c))
    for name, build in (("PlasticBottle", bottle), ("Pencil", pencil), ("OldWatch", watch), ("SodaCan", can), ("DrinkCup", cup), ("Key", key),
                        ("PlasticBag", bag), ("GlassBottle", glass_bottle), ("LunchBox", lunch_box), ("FaceMask", mask), ("Battery", battery),
                        ("Tire", tire), ("FlipFlop", flip_flop), ("RubberDuck", duck), ("Pomeranian", pomeranian)):
        write(name, build())
