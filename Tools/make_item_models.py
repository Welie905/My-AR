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
    for name, build in (("PlasticBottle", bottle), ("Pencil", pencil), ("OldWatch", watch), ("SodaCan", can), ("DrinkCup", cup), ("Key", key)):
        write(name, build())
