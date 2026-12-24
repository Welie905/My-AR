"""把遊戲插畫匯出成給簡報／海報同仁用的素材：SVG 向量檔＋高解析透明 PNG。
用法：python Tools/export_design_kit.py 輸出資料夾 [只要匯出的名稱…]"""
import os, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
import make_ui_art as art

NAMES = {"Title": "標題字_泡泡筏子溪", "Egret": "白鷺鷥", "Hills": "遠山_可左右拼接", "Water": "溪水_可左右拼接", "Reeds": "甜根子草", "Sun": "夕陽",
         "Ripple": "漣漪", "FloatBubble": "平面泡泡", "WaveEdge": "波浪邊", "Stamp": "過關印章", "Step1": "玩法1_掃圖卡", "Step2": "玩法2_戳泡泡", "Step3": "玩法3_蓋章過關",
         "IconBack": "圖示_返回", "IconGo": "圖示_前進", "IconPause": "圖示_暫停", "IconClock": "圖示_計時", "IconBag": "圖示_背包圖鑑", "Bracket": "掃描框角"}
WHITE = {"IconBack", "IconGo", "IconPause", "IconClock", "IconBag", "Bracket"}     # 遊戲裡靠程式上色的白色圖，另外附一份深色版


def svg(name, color=None):
    w, h, body = art.ART[name][0]()
    return w, h, body.replace("#fff", color) if color else body


def put(name, x, y, w, h=None, slot=False):
    aw, ah, body = svg(name)
    return f'<svg x="{x}" y="{y}" width="{w}" height="{h or w * ah / aw:.0f}" viewBox="0 0 {aw} {ah}" preserveAspectRatio="{"none" if slot else "xMidYMid"}">{body}</svg>'


def rect(w, h, c, y=0): return f'<rect y="{y}" width="{w}" height="{h}" fill="{c}"/>'
def wave(w, y, h, c): return f'<svg x="0" y="{y}" width="{w}" height="{h}" viewBox="0 0 480 58" preserveAspectRatio="none">{svg("WaveEdge")[2].replace("#fff", c)}</svg>' + rect(w, 2000, c, y + h - 1)


def scenes():
    """無字底圖：文字由同仁自己放。"""
    W, H = 1920, 1080
    yield "簡報_封面", W, H, rect(W, H, art.MIST) + put("Sun", 1130, 130, 620) + put("Hills", 0, 470, W) + put("Water", 0, 800, W) + put("Ripple", 1195, 905, 330) + put("Egret", 1010, 290, 480) + put("Reeds", 1590, 420, 380)
    yield "簡報_內頁_淺色", W, H, rect(W, H, art.PAPER) + wave(W, 990, 60, art.DEEP)
    yield "簡報_內頁_薄荷", W, H, rect(W, H, art.MIST) + wave(W, 990, 60, art.DEEP)
    yield "簡報_內頁_深色", W, H, rect(W, H, art.DEEP) + wave(W, 990, 60, art.MID)
    yield "簡報_章節頁", W, H, rect(W, H, art.MIST) + put("Sun", 1270, 160, 520) + put("Water", 0, 740, W) + put("Reeds", 1370, 410, 390)
    W, H = 1080, 1527                                        # A 系列直式（A4/A3/A2 都是這個比例）
    yield "海報_直式A系列", W, H, rect(W, H, art.MIST) + put("Sun", 440, 470, 560) + put("Hills", -520, 745, 1400) + put("Hills", 879, 745, 1400) + put("Water", -200, 960, 1480) + put("Ripple", 435, 1105, 330) + put("Egret", 275, 560, 440) + put("Reeds", 790, 740, 330) + wave(W, 1200, 50, art.DEEP)


def export(job):
    fname, w, h, body, svg_dir, png_dir = job
    tag = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="%s" height="%s">{body}</svg>'
    with open(os.path.join(svg_dir, fname + ".svg"), "w", encoding="utf-8") as fh: fh.write(tag % (w, h))
    k = min(4, (4961 if fname.startswith("海報") else 3840 if fname.startswith("簡報") else 4000) / max(w, h)); W, H = round(w * k), round(h * k)
    with tempfile.TemporaryDirectory() as tmp:
        page, shot = os.path.join(tmp, "a.html"), os.path.join(tmp, "a.png")
        with open(page, "w", encoding="utf-8") as fh: fh.write('<style>*{margin:0}body{background:transparent;overflow:hidden}svg{display:block}</style>' + tag % (W, H))
        exe = next(b for b in art.BROWSERS if os.path.exists(b))
        subprocess.run([exe, "--headless=new", "--disable-gpu", f"--user-data-dir={os.path.join(tmp, 'p')}", "--hide-scrollbars", "--default-background-color=00000000",
                        f"--window-size={max(W, 600)},{max(H, 600) + 200}", f"--screenshot={shot}", "file:///" + page.replace("\\", "/")], check=True, capture_output=True, timeout=60)
        img = Image.open(shot).convert("RGBA").crop((0, 0, W, H))
    assert img.getbbox(), fname + " 是空的"
    img.save(os.path.join(png_dir, fname + ".png")); return f"{fname} {W}x{H}"


if __name__ == "__main__":
    out = sys.argv[1]; only = sys.argv[2:]; dirs = [os.path.join(out, d) for d in ("插畫_向量SVG", "插畫_透明PNG")]
    for d in dirs: os.makedirs(d, exist_ok=True)
    jobs = []
    for n, zh in NAMES.items():
        jobs.append((zh + ("_白" if n in WHITE else ""), *svg(n), *dirs))
        if n in WHITE: jobs.append((zh + "_深綠", *svg(n, art.INK), *dirs))
    w, h, body = svg("Title"); jobs.append(("標題字_泡泡筏子溪_淺色", w, h, body.replace(art.INK, art.PAPER), *dirs))
    bg = os.path.join(out, "..", "05_底圖_無字"); os.makedirs(bg, exist_ok=True)
    jobs += [(*s, bg, bg) for s in scenes()]
    if only: jobs = [j for j in jobs if j[0] in only]
    with ThreadPoolExecutor(4) as pool:
        for line in pool.map(export, jobs): print(line)
