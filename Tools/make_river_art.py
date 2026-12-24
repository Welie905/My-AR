"""畫 AR 小溪用的圖：溪底、魚、水紋、水域形狀。配色沿用 make_ui_art.py。
用法：python -X utf8 Tools/make_river_art.py   （輸出到 Assets/_Project/Art/River）
"""
import math, os, random
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter
from scipy.spatial import cKDTree
import make_ui_art as ui

OUT = ui.OUT = os.path.join(ui.ROOT, "Assets", "_Project", "Art", "River")
SPAN = .4          # 溪底圖與形狀圖涵蓋的寬度（公尺），中心是圖卡中心
SDF_RANGE = .04    # 形狀圖 0..1 對應離岸 -4..+4 公分，水裡是正的


def shore(t):
    """水域邊界。RiverMeshes 建模時用同一條公式。"""
    c, s, e = math.cos(t), math.sin(t), 2 / 3.2
    k = 1 + .035 * math.sin(3 * t + .6) + .025 * math.sin(5 * t + 2) + .015 * math.sin(8 * t)
    return .142 * math.copysign(abs(c) ** e, c) * k, .005 + .125 * math.copysign(abs(s) ** e, s) * k


def px(x, z, size=1024): return (x / SPAN + .5) * size, (.5 - z / SPAN) * size


def blob(cx, cy, r, squash, rot, rnd):
    pts = [(cx + math.cos(a) * r * k, cy + math.sin(a) * r * squash * k) for a, k in ((i * math.tau / 7, rnd.uniform(.86, 1.12)) for i in range(7))]
    mid = [((x0 + x1) / 2, (y0 + y1) / 2) for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1])]
    d = f"M{mid[-1][0]:.1f},{mid[-1][1]:.1f} " + " ".join(f"Q{p[0]:.1f},{p[1]:.1f} {m[0]:.1f},{m[1]:.1f}" for p, m in zip(pts, mid))
    return d, f'transform="rotate({rot:.0f} {cx:.1f} {cy:.1f})"'


def bed():
    rnd = random.Random(7); s = '<rect width="1024" height="1024" fill="#E6DDBB"/>'
    for _ in range(26):                                             # 沙地的深淺
        d, t = blob(rnd.uniform(120, 900), rnd.uniform(150, 880), rnd.uniform(50, 120), .45, rnd.uniform(-20, 20), rnd)
        s += f'<path d="{d}" {t} fill="{rnd.choice(("#F1EACF", "#D8D0A9", "#DCD7B4"))}" opacity=".7"/>'
    tones = (("#7FB5A5", "#A9D2C4"), ("#5E9C8E", "#86BCAE"), ("#F7F3E2", "#FFFFFF"), ("#C9BE94", "#E0D8B5"), ("#3F8478", "#66A698"), ("#A8CFC1", "#CBE6DA"))
    placed = []
    for i in range(900):
        big = i < 60
        if rnd.random() < .62: a = rnd.uniform(0, math.tau); k = rnd.uniform(.7, 1.0); x, z = shore(a); x *= k; z *= k      # 石頭多半堆在岸邊
        else: x, z = rnd.uniform(-.14, .14), rnd.uniform(-.12, .13)
        cx, cy = px(x, z); r = rnd.uniform(24, 44) if big else rnd.uniform(6, 17)
        if any((cx - a) ** 2 + (cy - b) ** 2 < ((r + c) * .92) ** 2 for a, b, c in placed): continue
        placed.append((cx, cy, r)); q = rnd.uniform(.66, .92); rot = rnd.uniform(-40, 40); base, top = rnd.choice(tones)
        if not big and rnd.random() < .05: base, top = ("#F08A5B", "#FFB38C")
        d, t = blob(cx + r * .12, cy + r * .2, r * 1.03, q, rot, random.Random(i)); s += f'<path d="{d}" {t} fill="#8E9A76" opacity=".55"/>'
        d, t = blob(cx, cy, r, q, rot, random.Random(i)); s += f'<path d="{d}" {t} fill="{base}"/>'
        d, t = blob(cx - r * .13, cy - r * .17, r * .68, q, rot, random.Random(i)); s += f'<path d="{d}" {t} fill="{top}"/>'
    for x, z, n in ((-.09, .05, 9), (.085, -.05, 8), (-.03, -.085, 6), (.03, .09, 7)):       # 水草，順著水流往右倒
        cx, cy = px(x, z)
        for k in range(n):
            a, l = rnd.uniform(-.55, .55), rnd.uniform(60, 120); x1, y1 = cx + math.cos(a) * l, cy + math.sin(a) * l
            s += ui.taper([((cx, cy), (cx + l * .3, cy + rnd.uniform(-14, 14)), (cx + l * .7, y1 + rnd.uniform(-16, 16)), (x1, y1))], 13, 3, rnd.choice(("#2F8F7C", "#1F7568", "#57AD8F")))
    return 1024, 1024, s


def fish_top():
    """從上往下看的魚，頭朝右。"""
    s = '<path d="M150,30 Q128,2 104,8 Q118,28 124,44 Z M150,98 Q128,126 104,120 Q118,100 124,84 Z" fill="#0E4F4C"/>'
    s += '<path d="M62,64 Q30,40 6,30 Q20,64 6,98 Q30,88 62,64 Z" fill="#0E4F4C"/>'
    s += '<path d="M250,64 Q236,26 178,24 Q104,28 44,60 L44,68 Q104,100 178,104 Q236,102 250,64 Z" fill="#17695F"/>'
    s += '<path d="M240,64 Q222,46 178,46 Q110,48 56,63 L56,65 Q110,80 178,82 Q222,82 240,64 Z" fill="#FF8A5C"/>'
    s += "".join(f'<path d="M{x},{64 - h} Q{x - 10},64 {x},{64 + h}" stroke="#0E4F4C" stroke-width="7" fill="none" stroke-linecap="round"/>' for x, h in ((176, 30), (150, 28), (124, 23), (98, 16)))
    return 256, 128, s + '<circle cx="222" cy="42" r="6" fill="#10302F"/><circle cx="222" cy="86" r="6" fill="#10302F"/>'


def fish_side():
    """跳出水面的魚，頭朝右。"""
    s = '<path d="M60,82 Q26,44 6,40 Q22,82 4,128 Q30,120 60,90 Z M150,40 Q168,6 206,12 Q200,30 208,46 Z M160,124 Q158,150 138,154 Q138,134 142,120 Z" fill="#17695F"/>'
    s += '<path d="M292,84 Q258,34 180,34 Q100,40 46,86 Q104,130 184,132 Q262,130 292,84 Z" fill="#FF8A5C"/><path d="M286,92 Q240,104 180,102 Q104,104 58,92 Q110,130 184,132 Q256,130 286,92 Z" fill="#FBFAF3"/>'
    s += "".join(f'<path d="M{x},{y} q-9,18 -2,34" stroke="#0E4F4C" stroke-width="9" fill="none" stroke-linecap="round"/>' for x, y in ((206, 48), (178, 46), (150, 48), (122, 54)))
    return 300, 160, s + '<path d="M58,90 Q160,104 284,88" stroke="#17695F" stroke-width="7" fill="none" stroke-linecap="round"/><circle cx="252" cy="74" r="12" fill="#FBFAF3"/><circle cx="254" cy="74" r="7" fill="#10302F"/>'


def shape(size=256):
    n = 1024; pts = np.array([px(*shore(i / 2000 * math.tau), n) for i in range(2000)])
    from PIL import ImageDraw
    im = Image.new("L", (n, n)); ImageDraw.Draw(im).polygon([tuple(p) for p in pts], fill=255); a = np.asarray(im) > 127
    d = (distance_transform_edt(a) - distance_transform_edt(~a)) * SPAN / n
    v = np.clip(d / SDF_RANGE * .5 + .5, 0, 1).reshape(size, n // size, size, n // size).mean((1, 3))
    Image.fromarray((v * 255 + .5).astype(np.uint8), "L").save(os.path.join(OUT, "RiverShape.png"))


def ripples(n=512):
    """可無縫拼接：RG = 水波的斜率，B = 水底光紋，A = 水面上的短白線（跟首頁溪水同一種筆觸）。"""
    r = np.random.default_rng(3)
    def noise(sig): v = gaussian_filter(r.standard_normal((n, n)), sig, mode="wrap"); return v / v.std()
    h = noise((16, 30)) + .45 * noise((8, 14)); gx, gy = (np.roll(h, -1, 1) - np.roll(h, 1, 1)), (np.roll(h, -1, 0) - np.roll(h, 1, 0))
    k = 3 * max(gx.std(), gy.std()); rg = [np.clip(g / k * .5 + .5, 0, 1) for g in (gx, -gy)]
    p = r.uniform(0, n, (46, 2)); tiles = np.concatenate([p + (i * n, j * n) for i in (-1, 0, 1) for j in (-1, 0, 1)])
    yy, xx = np.mgrid[0:n, 0:n]; wx, wy = noise(26) * 9, noise(26) * 9
    d, _ = cKDTree(tiles).query(np.stack([xx + wx, yy + wy], -1).reshape(-1, 2), k=2); f = (d[:, 1] - d[:, 0]).reshape(n, n)
    caustic = np.clip(1 - f / 13, 0, 1) ** 1.6
    rnd = random.Random(11); dash = Image.new("L", (n * 2, n * 2)); from PIL import ImageDraw; dr = ImageDraw.Draw(dash); used = []
    while len(used) < 26:
        x, y, l = rnd.uniform(0, n * 2), rnd.uniform(0, n * 2), rnd.uniform(90, 230)
        if any(min(abs(x - a), 2 * n - abs(x - a)) < 190 and min(abs(y - b), 2 * n - abs(y - b)) < 62 for a, b in used): continue
        used.append((x, y)); amp = rnd.uniform(8, 15) * rnd.choice((-1, 1))
        for i in range(120):
            t = i / 119; w = 6.5 * math.sin(math.pi * t) ** .5 + .6; cx, cy = x + l * t, y + amp * math.sin(t * math.tau)
            for ox in (-2 * n, 0, 2 * n):
                for oy in (-2 * n, 0, 2 * n): dr.ellipse((cx + ox - w, cy + oy - w, cx + ox + w, cy + oy + w), fill=255)
    a = np.asarray(dash.resize((n, n), Image.LANCZOS)) / 255
    Image.fromarray((np.stack([*rg, caustic, a], -1) * 255 + .5).astype(np.uint8), "RGBA").save(os.path.join(OUT, "RiverRipples.png"))


def shadow(n=128):
    yy, xx = np.mgrid[0:n, 0:n] / (n - 1) * 2 - 1; d = (np.abs(xx) ** 3 + np.abs(yy) ** 3) ** (1 / 3)
    a = np.clip((1 - d) / .3, 0, 1); a = a * a * (3 - 2 * a)
    Image.fromarray(np.stack([np.full_like(a, 16), np.full_like(a, 48), np.full_like(a, 47), a * 255], -1).astype(np.uint8), "RGBA").save(os.path.join(OUT, "RiverShadow.png"))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True); shape(); ripples(); shadow()
    ui.ART.update({"RiverBed": (bed, 1), "FishTop": (fish_top, 1), "FishSide": (fish_side, 1)})
    for name in ("RiverBed", "FishTop", "FishSide"): print(ui.render(name))
