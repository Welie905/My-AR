"""把 64×64 格的像素圖做成 App 圖示。用法：python Tools/make_app_icon.py 原圖.png"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
ART = ROOT / "Assets/_Project/Art/AppIcon"; OUT = ROOT / "output/App圖示"
CELLS = 64


def squircle(n, k=5):
    """手機常見的平滑圓角（超橢圓），4 倍取樣讓邊緣平順。"""
    m = n * 4; t = np.abs((np.arange(m) + .5) / m * 2 - 1) ** k
    return Image.fromarray(((t[:, None] + t[None, :]) <= 1).astype("uint8") * 255).resize((n, n), Image.BOX)


def rounded(img): r = img.convert("RGBA"); r.putalpha(squircle(img.width)); return r


if __name__ == "__main__":
    src = Image.open(sys.argv[1]).convert("RGB"); step = src.width // CELLS
    assert src.size == (CELLS * step,) * 2, "原圖要是 64×64 格的正方形"
    cells = np.array(src)[step // 2::step, step // 2::step]
    assert (np.array(src) == cells.repeat(step, 0).repeat(step, 1)).all(), "原圖不是乾淨的像素格"
    for d in (ART, OUT): d.mkdir(parents=True, exist_ok=True)
    full = Image.fromarray(cells).resize((1024, 1024), Image.NEAREST)
    # Android 只會露出中間 2/3，外圍沿用邊緣的顏色往外延伸，圖案才不會被放大裁掉
    wide = Image.fromarray(np.pad(cells, ((16, 16), (16, 16), (0, 0)), "edge")).resize((864, 864), Image.NEAREST)
    wide.resize((432, 432), Image.BOX).save(ART / "AppIcon_Adaptive.png")
    rounded(full).resize((192, 192), Image.LANCZOS).save(ART / "AppIcon_Rounded.png")
    full.save(OUT / "App圖示_正方形_1024.png"); rounded(full).save(OUT / "App圖示_圓角_1024.png")
