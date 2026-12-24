"""畫出 UI 用的插畫與圖示（全部自製，無第三方素材；標題字形取自 jf open 粉圓，SIL OFL 1.1）。

用法：python Tools/make_ui_art.py            需要 fonttools、Pillow，以及 Edge 或 Chrome（把 SVG 轉成透明 PNG）
輸出：Assets/_Project/Art/UI/Art/*.png
"""
import math
import os
import random
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.ttLib import TTFont

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
OUT = os.path.join(ROOT, "Assets", "_Project", "Art", "UI", "Art")
FONT = os.path.join(ROOT, "Assets", "ThirdParty", "Fonts", "jf-openhuninn", "jf-openhuninn-2.1.ttf")
CROP = ("Title", "Egret", "Reed", "Water")   # 首頁會動的零件：裁掉四周空白，並印出在原圖裡的位置，排版時照著放
BROWSERS = [r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe", r"C:\Program Files\Google\Chrome\Application\chrome.exe"]

INK, DEEP, MID, MIST, SUN, GOLD, PAPER = "#10302F", "#0E4F4C", "#1F8A7D", "#CBE6DA", "#FF5A36", "#FFC83D", "#FBFAF3"
FAR, NEAR, REED, REED2, SHADE = "#9CCDBD", "#58A796", "#FCEBD3", "#F2CDB0", "#CFE3DA"
rnd = random.Random(7)


def bez(p, t):
    a, b, c, d = p; u = 1 - t
    return tuple(u ** 3 * a[i] + 3 * u * u * t * b[i] + 3 * u * t * t * c[i] + t ** 3 * d[i] for i in (0, 1))


def taper(curves, w0, w1, fill, mid=None):
    """沿貝茲曲線、粗細漸變的筆畫（白鷺鷥的脖子、草莖）。"""
    pts = [bez(c, t / 24) for c in curves for t in range(25)]
    left, right = [], []
    for i, (x, y) in enumerate(pts):
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, len(pts) - 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dy) or 1; k = i / (len(pts) - 1)
        w = (w0 + (w1 - w0) * k) / 2
        left.append((x - dy / l * w, y + dx / l * w)); right.append((x + dy / l * w, y - dx / l * w))
    poly = " ".join(f"{x:.1f},{y:.1f}" for x, y in left + right[::-1])
    cap = "".join(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{w / 2:.1f}" fill="{fill}"/>' for (x, y), w in ((pts[0], w0), (pts[-1], w1)))
    return f'<polygon points="{poly}" fill="{fill}"/>{cap}'


# ---------- 標題字：水字旁換成泡泡 ----------
def glyph(ch, drop=()):
    font = glyph.font = getattr(glyph, "font", None) or TTFont(FONT)
    gs = font.getGlyphSet(); pen = DecomposingRecordingPen(gs); gs[font.getBestCmap()[ord(ch)]].draw(pen)
    contours, cur = [], []
    for op in pen.value:
        cur.append(op)
        if op[0] in ("closePath", "endPath"): contours.append(cur); cur = []
    out = SVGPathPen(gs)
    for i, c in enumerate(contours):
        if i in drop: continue
        for op, args in c: getattr(out, op)(*args)
    return out.getCommands()


def bubble(x, y, r, w=16, fill="#FFFFFF", o=.22):
    return (f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" fill-opacity="{o}" stroke="{PAPER}" stroke-width="{w}"/>'
            f'<path d="M{x - r * .52:.1f},{y - r * .12:.1f} A{r * .55:.1f},{r * .55:.1f} 0 0 1 {x - r * .05:.1f},{y - r * .54:.1f}" fill="none" stroke="{PAPER}" stroke-width="{w * .8:.1f}" stroke-linecap="round"/>')


TITLE = (("Pao", "泡", 20, 350, .37, 44), ("Pao", "泡", 412, 350, .37, 44), ("Fa", "筏", 20, 750, .285, 22), ("Zi", "子", 304, 750, .285, 40), ("Xi", "溪", 588, 750, .285, 22))
WATER = {"泡": ((1, 2, 5), ((205, 735, 92), (150, 470, 76), (180, 130, 118))), "溪": ((1, 2, 3), ((210, 735, 92), (155, 470, 76), (170, 110, 110)))}   # 要拿掉的筆畫、換上的泡泡（字形座標）


def title_char(i):
    _, c, x, y, k, bold = TITLE[i]
    return 900, 860, f'<g transform="translate({x},{y}) scale({k},{-k})"><path d="{glyph(c, WATER.get(c, ((),))[0])}" fill="{INK}" stroke="{INK}" stroke-width="{bold}" stroke-linejoin="round"/></g>'


def dot(x, y, r): return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{SUN}"/><circle cx="{x - r * .3:.1f}" cy="{y - r * .32:.1f}" r="{r * .24:.1f}" fill="{PAPER}"/>'
def title_dots(i):
    _, c, x, y, k, _ = TITLE[i]
    return [(x + cx * k, y - cy * k, r * k) for cx, cy, r in WATER.get(c, ((), ()))[1]]


def title():
    return 900, 860, "".join(title_char(i)[2] + "".join(dot(*d) for d in title_dots(i)) for i in range(5))


# ---------- 白鷺鷥 ----------
# 拆成腳、身體、脖子、頭、頭羽，首頁由 EgretRig.cs 讓牠動；這裡的脖子和 EgretRig 的站立姿勢用同一組數字。
NECK_BASE, NECK_LEN, NECK_REST = (396, 650), 600, (-161, -145, -121, -82, -49, -45, -71, -117, -162)
EGRET = (940, 1260)


def egret_legs():
    legs = "".join(f'<path d="{d}" fill="none" stroke="{INK}" stroke-width="15" stroke-linecap="round" stroke-linejoin="round"/>'
                   for d in ("M540,790 L556,960 L528,1240", "M628,800 L668,950 L650,1240"))
    return *EGRET, legs + "".join(f'<circle cx="{x}" cy="{y}" r="13" fill="{INK}"/>' for x, y in ((556, 960), (668, 950)))


def egret_body():
    body = f'<path d="M300,640 C300,520 455,490 600,556 C720,612 800,720 878,850 C770,842 690,850 600,836 C430,812 300,770 300,640 Z" fill="#FFFFFF"/>'
    under = f'<path d="M306,680 C330,772 450,812 600,836 C690,850 770,842 878,850 C856,814 834,780 810,748 C770,790 660,806 560,780 C450,752 350,740 306,680 Z" fill="{SHADE}"/>'
    wing = f'<path d="M455,600 C560,560 690,640 790,770 C680,770 560,760 500,712 C462,682 440,640 455,600 Z" fill="#FFFFFF"/>' + "".join(
        f'<path d="{d}" fill="none" stroke="{SHADE}" stroke-width="9" stroke-linecap="round"/>' for d in
        ("M470,636 C500,712 610,752 742,758", "M520,622 C566,684 660,716 748,730", "M584,618 C628,660 690,690 744,706"))
    plumes = "".join(taper([((640, 590), (740, 640), (820, 740 + k * 26), (900 - k * 14, 800 + k * 44))], 16, 2, "#FFFFFF") for k in range(3))
    chest = "".join(taper([((330 + k * 26, 640), (306 + k * 26, 700), (320 + k * 26, 745), (338 + k * 28, 800 - k * 8))], 18, 2, "#FFFFFF") for k in range(4))
    return *EGRET, plumes + body + under + wing + chest


def egret_neck():
    """固定長度、只改變彎曲：每段方向由 NECK_REST 內插。"""
    n, (x, y), pts = 32, NECK_BASE, [NECK_BASE]
    for i in range(n):
        u = (i + .5) / n * (len(NECK_REST) - 1); k = int(u); a = math.radians(NECK_REST[k] + (NECK_REST[k + 1] - NECK_REST[k]) * (u - k))
        x += math.cos(a) * NECK_LEN / n; y += math.sin(a) * NECK_LEN / n; pts.append((x, y))
    left, right = [], []
    for i, (x, y) in enumerate(pts):
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, n)]; dx, dy = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dy); t = i / n
        w = next(wa + (wb - wa) * (t - a_) / (b_ - a_) for (a_, wa), (b_, wb) in (((0, 112), (.18, 76)), ((.18, 76), (.45, 56)), ((.45, 56), (1, 44))) if t <= b_) / 2
        left.append((x - dy / l * w, y + dx / l * w)); right.append((x + dy / l * w, y - dx / l * w))
    return *EGRET, f'<polygon points="{" ".join(f"{x:.1f},{y:.1f}" for x, y in left + right[::-1])}" fill="#FFFFFF"/>'


def egret_crest():
    return *EGRET, "".join(taper([((345, 176), (420, 170), (470, 210 + k * 26), (500 - k * 22, 276 + k * 26))], 13, 2, "#FFFFFF") for k in range(2))


def egret_head():
    head = '<path d="M368,186 C362,142 300,136 266,162 C250,176 240,196 236,206 C262,222 324,232 354,214 C368,206 371,198 368,186 Z" fill="#FFFFFF"/>'
    beak = f'<path d="M264,174 C190,190 104,216 30,246 C112,240 200,230 268,217 Z" fill="{INK}"/><path d="M252,175 C274,167 292,172 298,187 C292,203 268,210 248,206 Z" fill="{GOLD}"/>'
    return *EGRET, head + beak + f'<circle cx="298" cy="174" r="12" fill="{GOLD}"/><circle cx="296" cy="174" r="7" fill="{INK}"/>'


def egret_lid(): return *EGRET, f'<circle cx="298" cy="174" r="14" fill="#FFFFFF"/><path d="M286,174 Q297,184 309,174" fill="none" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>'


def egret_wing():
    """受驚時張開的翅膀，肩膀在 (470,610)。"""
    tips = ((548, 178), (628, 196), (700, 238), (758, 298), (796, 368), (812, 442), (800, 512))     # 由前到後每根飛羽的尖端
    at = lambda x, y, k: (470 + (x - 470) * k, 610 + (y - 610) * k ** .8)
    s = "".join(taper([((470, 610), at(x, y, .3), at(x, y, .7), (x, y))], 110, 74, "#FFFFFF") for x, y in tips)
    for (x0, y0), (x1, y1) in zip(tips, tips[1:]):   # 羽毛之間的分隔線
        (ax, ay), (bx, by) = at((x0 + x1) / 2, (y0 + y1) / 2, .5), at((x0 + x1) / 2, (y0 + y1) / 2, 1)
        s += f'<path d="M{ax:.0f},{ay:.0f} L{bx:.0f},{by:.0f}" stroke="{SHADE}" stroke-width="9" stroke-linecap="round"/>'
    return *EGRET, s


def alert(): return 80, 180, f'<path d="M22,14 Q40,2 58,14 L50,112 Q40,122 30,112 Z" fill="{SUN}" stroke="{SUN}" stroke-width="10" stroke-linejoin="round"/><circle cx="40" cy="154" r="17" fill="{SUN}"/>'


def egret(): return *EGRET, "".join(f()[2] for f in (egret_legs, egret_body, egret_neck, egret_crest, egret_head))


# ---------- 風景（左右可無限拼接，電腦寬螢幕也不會斷） ----------
def ridge(w, h, base, waves, fill):
    pts = [f"{x},{base - sum(a * math.sin(TAU * (n * x / w) + p) for a, n, p in waves):.1f}" for x in range(0, w + 1, 8)]
    return f'<polygon points="0,{h} {" ".join(pts)} {w},{h}" fill="{fill}"/>'


TAU = math.tau


def hills(parked=True):
    w, h = 1600, 460
    s = ridge(w, h, 170, ((56, 1, .4), (30, 2, 1.7), (12, 5, .2)), FAR)
    # 高鐵高架橋：筏子溪旁就看得到
    s += f'<rect x="0" y="238" width="{w}" height="17" fill="{PAPER}"/><rect x="0" y="255" width="{w}" height="7" fill="{SHADE}"/>'
    for x in range(80, w, 200): s += f'<path d="M{x - 26},262 H{x + 26} L{x + 13},284 V{h} H{x - 13} V284 Z" fill="{PAPER}"/><path d="M{x + 5},284 H{x + 13} V{h} H{x + 5} Z" fill="{SHADE}"/>'
    if parked: s += f'<g transform="translate(240,196)">{train(3)[2]}</g>'
    return w, h, s + ridge(w, h, 372, ((26, 2, 2.1), (14, 3, .6), (7, 8, 1)), NEAR)


def train(cars=6):
    """高鐵：兩頭都是流線車頭，往右開。原點在左上，底邊貼橋面。"""
    w, h, c = cars * 206, 40, 206
    s = f'<path d="M0,40 C18,18 56,0 96,0 H{w - 96} C{w - 56},0 {w - 18},18 {w},40 Z" fill="{PAPER}"/><path d="M8,30 H{w - 8} L{w},40 H0 Z" fill="{SUN}"/>'
    s += f'<path d="M30,25 C42,17 56,11 70,8 V25 Z" fill="{INK}"/><path d="M{w - 30},25 C{w - 42},17 {w - 56},11 {w - 70},8 V25 Z" fill="{INK}"/>'
    for i in range(cars):
        x0, x1 = i * c + (92 if i == 0 else 14), (i + 1) * c - (92 if i == cars - 1 else 14)
        s += "".join(f'<rect x="{x}" y="9" width="20" height="11" rx="4" fill="{INK}"/>' for x in range(x0, x1 - 19, 32))
        if i: s += f'<rect x="{i * c - 2}" y="0" width="4" height="40" fill="{SHADE}"/>'
    return w, h, s


def water_layer(i):
    w, h, r = 1600, 900, random.Random(20 + i)
    base, waves, fill = ((26, ((9, 6, 0), (5, 11, 1)), MID), (150, ((13, 4, 1.2), (6, 9, 0)), "#176F68"), (330, ((15, 3, .3), (7, 8, 2)), DEEP))[i]
    s = ridge(w, h, base, waves, fill)
    for k in range((9, 13, 5)[i]):               # 水紋跟著自己那一層漂
        x, y, l = 40 + int((k * .618 + i * .3) % 1 * (w - 270)), base + 34 + k * (8, 11, 14)[i] + r.randrange(8), r.randrange(60, 190)
        s += f'<path d="M{x},{y} q{l / 4:.0f},-9 {l / 2:.0f},0 t{l / 2:.0f},0" fill="none" stroke="{PAPER}" stroke-opacity="{(.5, .38, .2)[i] - k * .012:.2f}" stroke-width="6" stroke-linecap="round"/>'
    return w, h, s


def water(): return 1600, 900, "".join(water_layer(i)[2] for i in range(3))


REEDS = ((40, 330, 250, 60), (90, 210, 70, 20), (150, 470, 330, 90), (20, 90, 330, 0), (210, 560, 520, 110), (120, 300, 480, 40))


def reeds(stalks=REEDS, leaves=True):
    """甜根子草（筏子溪秋冬的白色草浪）。"""
    w, h, s = 620, 1080, ""
    for x0, tipx, tipy, bend in stalks:
        curve = ((x0, h), (x0 + bend * .3, h - (h - tipy) * .45), (x0 + (tipx - x0) * .4, tipy + 160), (tipx, tipy))
        s += taper([curve], 13, 5, "#2C7E6E")
        for i in range(46):                       # 花穗：沿莖往外一撮一撮
            t = .66 + .34 * i / 45; x, y = bez(curve, t); x2, y2 = bez(curve, min(t + .02, 1)); a = math.atan2(y2 - y, x2 - x) if t < .98 else a
            side = 1 if i % 2 else -1; l = 74 * math.sin(math.pi * min(1, (t - .62) / .42)) + 16; b = a + side * (.42 + .1 * (i % 3))
            s += taper([((x, y), (x + math.cos(b) * l * .4, y + math.sin(b) * l * .4), (x + math.cos(b) * l * .8, y + math.sin(b) * l * .8 + 6), (x + math.cos(b) * l, y + math.sin(b) * l + 16))], 13, 3, REED if i % 3 else REED2)
    for x0, tx, ty in ((0, 170, 640), (60, 360, 700), (110, 30, 560), (180, 500, 800), (30, 250, 820)) if leaves else ():
        s += taper([((x0, h), (x0 + 10, h - 200), (x0 + (tx - x0) * .4, ty + 60), (tx, ty))], 26, 2, "#3B9A86")
    return w, h, s


def sun(): return 700, 700, f'<circle cx="350" cy="350" r="346" fill="{SUN}"/>'
def ripple(): return 460, 80, "".join(f'<ellipse cx="230" cy="40" rx="{r}" ry="{r * .15:.0f}" fill="none" stroke="{PAPER}" stroke-width="6" stroke-opacity="{o}"/>' for r, o in ((60, .9), (130, .6), (215, .35)))
def ring(): return 440, 80, f'<ellipse cx="220" cy="40" rx="214" ry="35" fill="none" stroke="{PAPER}" stroke-width="7"/>'
def glint(): return 420, 20, '<path d="M0,10 C90,0 330,0 420,10 C330,20 90,20 0,10 Z" fill="#fff"/>'
def title_dot(): return 100, 100, dot(50, 50, 49)
def float_bubble(o=.26): return 400, 400, bubble(200, 200, 186, 12, PAPER, o) + f'<path d="M320,270 A130,130 0 0 1 262,322" fill="none" stroke="{PAPER}" stroke-width="10" stroke-linecap="round"/>'

def wipe_bubble():                               # 換頁時水裡的泡泡：深色底上半透明白會變灰，所以用實色
    return 400, 400, bubble(200, 200, 186, 12, "#1B7A70", 1) + f'<path d="M320,270 A130,130 0 0 1 262,322" fill="none" stroke="{PAPER}" stroke-width="10" stroke-linecap="round"/>'


# ---------- 介面零件（白色，Unity 裡再上色） ----------
def wave_edge():
    w, h = 480, 60
    pts = " ".join(f"{x},{26 - 15 * math.sin(TAU * x / 240) - 6 * math.sin(TAU * x / 160 + 1):.1f}" for x in range(0, w + 1, 4))
    return w, h, f'<polygon points="0,{h} {pts} {w},{h}" fill="#fff"/>'


def pill(): return 200, 200, '<rect width="200" height="200" rx="100" fill="#fff"/>'
def card(): return 160, 160, '<rect width="160" height="160" rx="44" fill="#fff"/>'
def icon(d, w=15): return 160, 160, f'<g fill="none" stroke="#fff" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round">{d}</g>'
def i_back(): return icon('<path d="M122,80 H40 M76,42 L38,80 L76,118"/>')
def i_go(): return icon('<path d="M38,80 H120 M84,42 L122,80 L84,118"/>')
def i_pause(): return icon('<path d="M58,46 V114 M102,46 V114"/>', 20)
def i_clock(): return icon('<circle cx="80" cy="86" r="50"/><path d="M80,58 V88 L100,100 M66,20 H94"/>', 13)
def i_bag():                                    # 參考組員畫的背包：圓頂、上蓋、前口袋、兩側背帶
    return 160, 160, ('<path d="M64,30 V22 A8,8 0 0 1 72,14 H88 A8,8 0 0 1 96,22 V30" fill="none" stroke="#fff" stroke-width="10"/>'
                      '<path d="M22,88 A14,14 0 0 0 10,102 V124 A12,12 0 0 0 22,136 Z M138,88 A14,14 0 0 1 150,102 V124 A12,12 0 0 1 138,136 Z" fill="#fff"/>'
                      '<path fill-rule="evenodd" d="M30,78 C30,46 50,28 80,28 C110,28 130,46 130,78 V132 A16,16 0 0 1 114,148 H46 A16,16 0 0 1 30,132 Z M50,62 A5,5 0 0 0 50,72 H110 A5,5 0 0 0 110,62 Z M58,94 A8,8 0 0 0 50,102 V122 A8,8 0 0 0 58,130 H102 A8,8 0 0 0 110,122 V102 A8,8 0 0 0 102,94 Z M60,104 H72 V110 A8,8 0 0 0 88,110 V104 H100 V120 H60 Z" fill="#fff"/>')


def bracket(): return 160, 160, '<path d="M12,72 V46 A34,34 0 0 1 46,12 H72" fill="none" stroke="#fff" stroke-width="16" stroke-linecap="round"/>'


def mini_egret(x, y, s, body="#fff", dark=INK):
    w, h, art = egret()
    return f'<g transform="translate({x},{y}) scale({s})">{art}</g>'


def stamp():
    rough = " ".join(f"{250 + (232 + rnd.uniform(-3.5, 3.5)) * math.cos(TAU * k / 120):.1f},{250 + (232 + rnd.uniform(-3.5, 3.5)) * math.sin(TAU * k / 120):.1f}" for k in range(120))
    s = f'<polygon points="{rough}" fill="none" stroke="{SUN}" stroke-width="20" stroke-linejoin="round"/><circle cx="250" cy="250" r="200" fill="none" stroke="{SUN}" stroke-width="6"/>'
    for i, c in enumerate("過關"):
        s += f'<g transform="translate({66 + i * 180},{322}) scale(.185,-.185)"><path d="{glyph(c)}" fill="{SUN}" stroke="{SUN}" stroke-width="{34 if c == "過" else 10}" stroke-linejoin="round"/></g>'
    for a in range(-45, 46, 22): s += f'<circle cx="{250 + 166 * math.sin(math.radians(a)):.0f}" cy="{250 - 166 * math.cos(math.radians(a)):.0f}" r="8" fill="{SUN}"/><circle cx="{250 + 166 * math.sin(math.radians(a)):.0f}" cy="{250 + 166 * math.cos(math.radians(a)):.0f}" r="8" fill="{SUN}"/>'
    return 500, 500, s


# ---------- 玩法三步驟 ----------
def egret_card(x, y, w, h, rot=0):
    return (f'<g transform="translate({x},{y}) rotate({rot})"><rect width="{w}" height="{h}" rx="16" fill="{PAPER}"/><rect x="12" y="12" width="{w - 24}" height="{h - 24}" rx="8" fill="{MIST}"/>'
            f'<circle cx="{w * .56}" cy="{h * .44}" r="{h * .25}" fill="{SUN}"/>{mini_egret(w * .28, h * .16, h * .00058)}<rect x="12" y="{h * .78}" width="{w - 24}" height="{h * .22 - 12}" rx="6" fill="{MID}"/></g>')


def step1():
    s = f'<circle cx="230" cy="230" r="222" fill="{GOLD}"/>' + egret_card(60, 270, 300, 180, -6)
    s += f'<g transform="translate(212,36) rotate(9)"><rect width="190" height="330" rx="30" fill="{INK}"/><rect x="13" y="13" width="164" height="304" rx="18" fill="{MIST}"/>{egret_card(27, 118, 136, 96)}'
    s += f'<path d="M34,96 V78 H52 M156,96 V78 H138 M34,240 V258 H52 M156,240 V258 H138" fill="none" stroke="{SUN}" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/></g>'
    return 460, 460, s


def step2():
    s = f'<circle cx="230" cy="230" r="222" fill="{MID}"/>' + bubble(206, 206, 116, 11, PAPER, .24)
    s += f'<g transform="translate(206,206) rotate(14)"><rect x="-25" y="-58" width="50" height="122" rx="16" fill="{GOLD}"/><rect x="-25" y="-18" width="50" height="40" fill="{PAPER}"/><rect x="-13" y="-82" width="26" height="30" rx="6" fill="{SUN}"/></g>'
    for a in (200, 235, 270, 305, 340): s += f'<path d="M{206 + 136 * math.cos(math.radians(a)):.0f},{206 + 136 * math.sin(math.radians(a)):.0f} L{206 + 160 * math.cos(math.radians(a)):.0f},{206 + 160 * math.sin(math.radians(a)):.0f}" stroke="{GOLD}" stroke-width="11" stroke-linecap="round"/>'
    s += (f'<clipPath id="c"><circle cx="230" cy="230" r="222"/></clipPath><g clip-path="url(#c)"><g transform="translate(262,262) rotate(-18)"><path d="M0,24 A24,24 0 0 1 48,24 V96 C60,84 84,88 88,104 C100,94 122,98 126,116 C138,110 156,118 156,136 V190 C156,240 126,268 80,268 C36,268 18,244 0,210 L-40,150 C-50,132 -26,114 -10,130 L0,142 Z" fill="{PAPER}"/>'
          f'<path d="M48,98 V134 M88,106 V136 M126,118 V140" stroke="{INK}" stroke-opacity=".25" stroke-width="7" stroke-linecap="round"/></g></g>')
    return 460, 460, s


def step3():
    s = f'<circle cx="230" cy="230" r="222" fill="{SUN}"/><g transform="translate(92,84) rotate(-6)"><rect width="270" height="300" rx="22" fill="{PAPER}"/>'
    s += "".join(f'<circle cx="{58 + c * 76}" cy="{64 + r * 72}" r="27" fill="{MIST if (r, c) != (0, 0) and (r, c) != (0, 1) else GOLD}"/>' for r in range(2) for c in range(3))
    s += f'<rect x="32" y="196" width="120" height="16" rx="8" fill="{INK}"/><rect x="32" y="228" width="84" height="12" rx="6" fill="{SHADE}"/></g>'
    _, _, st = stamp()
    return 460, 460, s + f'<g transform="translate(226,214) rotate(14) scale(.4)"><circle cx="250" cy="250" r="244" fill="{PAPER}"/>{st}</g>'


ART = {"Title": (title, 1.2), "Egret": (egret, 1), "Hills": (hills, 1), "Water": (water, 1), "Reeds": (reeds, 1), "Sun": (sun, 1), "Ripple": (ripple, 1), "FloatBubble": (float_bubble, 1), "WipeBubble": (wipe_bubble, 1),
       "WaveEdge": (wave_edge, 1), "Pill": (pill, 1), "Card": (card, 1), "IconBack": (i_back, 1), "IconGo": (i_go, 1), "IconPause": (i_pause, 1), "IconClock": (i_clock, 1), "IconBag": (i_bag, 1),
       **{f"Title{TITLE[i][0]}": (lambda i=i: title_char(i), 1.2) for i in (0, 2, 3, 4)}, "TitleDot": (title_dot, 1),
       "EgretLegs": (egret_legs, 1), "EgretBody": (egret_body, 1), "EgretCrest": (egret_crest, 1), "EgretHead": (egret_head, 1), "EgretLid": (egret_lid, 1), "EgretWing": (egret_wing, 1), "Alert": (alert, 1),
       "HillsOnly": (lambda: hills(False), 1), "Train": (train, 1), **{f"Water{i + 1}": (lambda i=i: water_layer(i), 1) for i in range(3)}, "Ring": (ring, 1), "Glint": (glint, 1), "BubbleRim": (lambda: float_bubble(0), 1),   # 只有框和反光，疊在物品前面才不會讓物品褪色
      
       **{f"Reed{i + 1}": (lambda i=i: reeds(REEDS[i:i + 1], False), 1) for i in range(6)}, "ReedLeaves": (lambda: reeds((), True), 1),
       "Bracket": (bracket, 1), "Stamp": (stamp, 1), "Step1": (step1, 1), "Step2": (step2, 1), "Step3": (step3, 1)}


def render(name):
    fn, scale = ART[name]; w, h, body = fn(); W, H = round(w * scale), round(h * scale)
    with tempfile.TemporaryDirectory() as tmp:
        page = os.path.join(tmp, "a.html")
        with open(page, "w", encoding="utf-8") as fh:
            fh.write(f'<style>*{{margin:0}}body{{background:transparent;overflow:hidden}}</style><svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {w} {h}" style="display:block">{body}</svg>')
        exe = next(b for b in BROWSERS if os.path.exists(b)); shot = os.path.join(tmp, "a.png")
        # 視窗太小時瀏覽器會自己加寬，所以開大一點再裁
        subprocess.run([exe, "--headless=new", "--disable-gpu", f"--user-data-dir={os.path.join(tmp, 'p')}", "--hide-scrollbars", "--default-background-color=00000000",
                        f"--window-size={max(W, 600)},{max(H, 600) + 200}", f"--screenshot={shot}", "file:///" + page.replace("\\", "/")], check=True, capture_output=True, timeout=60)
        from PIL import Image
        img = Image.open(shot).convert("RGBA").crop((0, 0, W, H)); box = (0, 0, W, H)
        if name.startswith(CROP) and name not in ("Title", "Egret", "Reeds", "Water", "TitleDot"):
            l, t, r, b = img.getbbox(); box = (max(l - 2, 0), max(t - 2, 0), min(r + 2, W), min(b + 2, H)); img = img.crop(box)
            if name in ("Water1", "Water2"): img = img.crop((0, 0, W, 330)); box = (*box[:3], box[1] + 330)
        img.save(os.path.join(OUT, name + ".png"), optimize=True)
    assert img.getbbox(), f"{name} 是空的"
    return f"{name} " + " ".join(f"{v / scale:.1f}" for v in (box[0], box[1], box[2] - box[0], box[3] - box[1]))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    with ThreadPoolExecutor(4) as pool:
        for line in pool.map(render, sys.argv[1:] or ART): print(line)
