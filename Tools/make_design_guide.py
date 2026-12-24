"""產生給簡報／海報同仁看的「設計風格手冊」PDF。先跑 export_design_kit.py，素材齊了再跑這支。
用法：python Tools/make_design_guide.py"""
import os, subprocess, tempfile
from pathlib import Path
from PIL import Image
import make_ui_art as art

OUT = Path(art.ROOT).resolve() / "output"
KIT = OUT / "泡泡筏子溪_設計素材包"
PDF = OUT / "泡泡筏子溪_設計風格手冊.pdf"
TMP = Path(tempfile.mkdtemp())
SVG, PNG, BG = "02_插畫/插畫_向量SVG/", "02_插畫/插畫_透明PNG/", "05_底圖_無字/"
STICKER, BUBBLE, SHOT = "03_物品/貼紙_白邊/", "04_泡泡/3D泡泡_透明背景/", "06_遊戲畫面/"


def pic(rel, style="", size=0, cls=""):
    """size>0 時先縮小再放進 PDF，檔案才不會太大。"""
    src = KIT / rel
    if size:
        small = TMP / rel.replace("/", "_")
        if not small.exists():
            im = Image.open(src); im.thumbnail((size, size), Image.LANCZOS); im.save(small)
        src = small
    assert src.exists(), src
    return f'<img src="{src.as_uri()}" class="{cls}" style="{style}">'


def at(x, y, w, h=None): return f"position:absolute;left:{x}px;top:{y}px;width:{w}px;" + (f"height:{h}px;" if h else "")


pages = []


def page(kind, title, body, sub=""):
    n = len(pages) + 1
    bg = {"mist": "簡報_內頁_薄荷", "paper": "簡報_內頁_淺色", "deep": "簡報_內頁_深色"}[kind]
    head = f'<h1>{title}</h1>' + (f'<p class="sub">{sub}</p>' if sub else "")
    pages.append(f'<section class="{kind}">{pic(BG + bg + ".svg", at(0, 0, 1920, 1080))}<div class="in">{head}{body}</div><div class="no">{n}</div></section>')


# 1 封面
pages.append(f'<section class="mist">{pic(BG + "簡報_封面.svg", at(0, 0, 1920, 1080))}{pic(SVG + "標題字_泡泡筏子溪.svg", at(110, 60, 450))}'
             f'<p style="{at(118, 505, 700)}font-size:50px">設計風格手冊</p><p style="{at(120, 580, 700)}font-size:27px">給簡報與海報同仁｜程式與 AI 組整理</p></section>')

# 2 怎麼用
rows = [("做簡報", "第 14 頁", "05_底圖_無字、02_插畫"), ("做海報", "第 15 頁", "05_底圖_無字、03_物品"), ("放遊戲畫面", "第 11、12 頁", "06_遊戲畫面"),
        ("查顏色和字型", "第 5 到 7 頁", "01_色票與字型"), ("更新提案簡報的內容", "第 13 頁", "不用素材，照表改字"), ("印掃描用的圖卡", "第 18 頁", "07_掃描圖卡")]
page("mist", "先看這頁：你要做什麼？", '<table class="big"><tr><th>你要做的事</th><th>看哪一頁</th><th>用素材包的哪個資料夾</th></tr>' + "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>" for a, b, c in rows) + "</table>"
     '<p style="margin-top:44px">這份手冊是我們做遊戲畫面時用的設計，整理給你們沿用，讓遊戲、簡報、海報看起來是同一組作品。<br>素材可以直接拖進 PowerPoint、Canva 或 Illustrator。</p>')

# 3 遊戲
steps = [("玩法1_掃圖卡", "掃圖卡", "手機對準白鷺鷥圖卡，<br>泡泡就會冒出來。"), ("玩法2_戳泡泡", "戳泡泡", "點一下泡泡，收回裡面的<br>垃圾和遺失物。"), ("玩法3_蓋章過關", "蓋章過關", "過關後把畫面給工作人員看，<br>蓋章前往下一關。")]
page("paper", "一分鐘看懂遊戲", '<div class="row" style="gap:70px;margin-top:20px">' + "".join(f'<div style="width:520px">{pic(SVG + f + ".svg", "width:330px;display:block;margin-bottom:26px")}<h2><b class="sun">{i}</b> {t}</h2><p>{d}</p></div>' for i, (f, t, d) in enumerate(steps, 1)) + "</div>"
     '<div class="bar" style="margin-top:44px">過關條件：60 秒內找回 2 件遺失物，或拿到 100 分</div>', "用手機掃圖卡，戳破泡泡，把溪流撿乾淨。")

# 4 概念
local = [("白鷺鷥", "主角。圖卡、首頁、結算都是牠。"), ("甜根子草", "放在畫面角落，不要擋到字。"), ("高鐵橋", "橫過溪面的背景。"), ("夕陽", "一個橘色大圓，讓人先看到主角。"), ("溪水", "一層一層的波浪，也用來分隔版面。")]
page("mist", "設計概念：筏子溪海報 × 貼紙簿",
     f'<div class="row" style="gap:80px;margin-top:16px"><div style="width:800px"><h2>像海報</h2><p>大色塊、平塗、線條乾淨，不用漸層和立體陰影。</p><h2 style="margin-top:34px">像貼紙簿</h2><p>撿到的東西是有白邊的貼紙，一格一格貼進圖鑑。</p>'
     f'<div class="row" style="gap:6px;margin-top:50px">' + "".join(pic(STICKER + f, "width:198px", 400) for f in ("01_寶特瓶.png", "14_小鴨玩具.png", "13_鑰匙.png", "11_夾腳拖.png")) + "</div></div>"
     '<div style="width:820px"><h2>用筏子溪的元素</h2><table class="big">' + "".join(f'<tr><td style="width:190px">{a}</td><td>{b}</td></tr>' for a, b in local) + "</table></div></div>")

# 5 配色
main = [("薄荷", "#CBE6DA", "203 230 218", "12 0 5 10", "主要底色", 480), ("深溪綠", "#0E4F4C", "14 79 76", "82 0 4 69", "深色底、水底", 330), ("溪水綠", "#1F8A7D", "31 138 125", "78 0 9 46", "溪水", 280),
        ("紙白", "#FBFAF3", "251 250 243", "0 0 3 2", "紙張、深底文字", 250), ("夕陽橘", "#FF5A36", "255 90 54", "0 65 79 0", "夕陽、印章", 230), ("深墨綠", "#10302F", "16 48 47", "67 0 2 81", "文字", 190), ("黃", "#FFC83D", "255 200 61", "0 22 76 0", "唯一重點", 160)]
sw = ""; x = 0
for n, h, rgb, cmyk, use, w in main:
    c = art.PAPER if h in ("#0E4F4C", "#1F8A7D", "#10302F") else art.INK
    sw += f'<div style="{at(x, 250, w, 200)}background:{h}"></div><div style="{at(x + 18, 262, w - 24)}color:{c};font-size:32px">{n}</div>'; x += w
cols = "".join(f'<tr><td><i style="background:{h}"></i>{n}</td><td>{h}</td><td>{rgb}</td><td>{cmyk}</td><td>{use}</td></tr>' for n, h, rgb, cmyk, use, _ in main)
page("paper", "顏色：七個就夠", f'<table class="tight" style="margin-top:234px"><tr><th>名稱</th><th>色碼 HEX</th><th>RGB</th><th>CMYK（約略）</th><th>用在哪</th></tr>{cols}</table>', "色塊的寬度就是大概的使用比例。CMYK 請以印刷廠打樣為準，夕陽橘印出來通常會比螢幕暗。")
pages[-1] = pages[-1].replace('<div class="in">', sw + '<div class="in">')

# 6 搭配
ok = [("#CBE6DA", "#10302F", "深墨綠 × 薄荷", "內文、標題都可以"), ("#0E4F4C", "#FBFAF3", "紙白 × 深溪綠", "內文、標題都可以"), ("#FFC83D", "#10302F", "深墨綠 × 黃", "按鈕、最重要的一句"), ("#0E4F4C", "#FFC83D", "黃 × 深溪綠", "小標、數字")]
care = [("#CBE6DA", "#FF5A36", "橘 × 薄荷", "只用在很大的數字"), ("#FF5A36", "#FBFAF3", "紙白 × 橘", "只用在大標題"), ("#1F8A7D", "#FBFAF3", "紙白 × 溪水綠", "字要大一點")]
bad = [("#CBE6DA", "#FFC83D", "黃 × 薄荷", "幾乎看不到，不要用")]
chip = lambda b, f, n, d: f'<div class="chip"><div style="background:{b};color:{f}">筏子溪 60</div><p>{n}<br><small>{d}</small></p></div>'
page("paper", "顏色怎麼搭，字才看得清楚", '<h2>放心用</h2><div class="row" style="gap:32px">' + "".join(chip(*c) for c in ok) + '</div><div class="row" style="margin-top:26px"><h2 style="width:1296px">看情況用</h2><h2>不要用</h2></div><div class="row" style="gap:32px">' + "".join(chip(*c) for c in care + bad) + '</div>'
     '<div class="bar" style="margin-top:30px">一個畫面只放一個黃色重點，看的人才知道先看哪裡。</div>')

# 7 標題字、字型
page("mist", "標題字和字型",
     f'<div class="row" style="gap:70px"><div style="width:840px"><div class="row" style="gap:30px"><div class="box" style="background:{art.PAPER}">{pic(SVG + "標題字_泡泡筏子溪.svg", "width:300px")}</div><div class="box" style="background:{art.DEEP}">{pic(SVG + "標題字_泡泡筏子溪_淺色.svg", "width:300px")}</div></div>'
     '<p style="margin-top:28px">「泡、溪」的水字旁換成了泡泡，所以標題是<b>一張圖</b>，不能用打字的。淺底用深色版，深底用淺色版。</p></div>'
     '<div style="width:820px"><p style="font-size:100px;line-height:1.1;margin-bottom:12px">粉圓 筏子溪 60</p><p>全部文字都用粉圓（jf open 粉圓 2.1），素材包有安裝檔，按兩下就能裝。</p><table style="margin-top:22px"><tr><th>簡報用</th><th>建議大小</th></tr><tr><td>頁面標題</td><td>40 到 48 pt</td></tr><tr><td>小標</td><td>26 到 32 pt</td></tr><tr><td>內文</td><td>18 pt 以上</td></tr></table>'
     '<p style="margin-top:22px">粉圓只有一種粗細，不要按「粗體」，字會糊掉。想強調就放大或換顏色。</p></div></div>')

# 8 插畫
ill = ["白鷺鷥", "甜根子草", "夕陽", "平面泡泡", "過關印章", "遠山_可左右拼接", "溪水_可左右拼接", "漣漪", "圖示_背包圖鑑_深綠", "圖示_計時_深綠"]
page("mist", "插畫元素", '<div class="grid" style="grid-template-columns:repeat(5,1fr)">' + "".join(f'<div class="cell"><div class="hold">{pic(SVG + n + ".svg", "max-width:290px;max-height:250px")}</div><p>{n}</p></div>' for n in ill) + "</div>",
     "放在「02_插畫」。SVG 放多大都不會糊；軟體不支援 SVG 時改用同名的透明 PNG。")

# 9 泡泡
page("deep", "泡泡有兩種，看場合用",
     '<div class="row" style="gap:36px;margin-top:10px">' + "".join(pic(BUBBLE + f, "width:400px", 800) for f in ("泡泡_01_寶特瓶.png", "泡泡_14_小鴨玩具.png", "泡泡_13_鑰匙.png")) + f'<div style="width:400px;padding:30px">{pic(SVG + "平面泡泡.svg", "width:340px")}</div></div>'
     '<div class="row" style="gap:80px;margin-top:26px"><div style="width:1230px"><h2>3D 泡泡</h2><p>和遊戲裡戳的泡泡一樣，背景透明，會透出後面的顏色。15 種物品各一張。<br>當主角用，一個畫面放 1 到 3 顆就好。</p></div><div style="width:400px"><h2>平面泡泡</h2><p>當背景點綴，或圈住重點。</p></div></div>')

# 10 貼紙
names = sorted(p.name for p in (KIT / STICKER).iterdir())
cat = lambda i: "彩蛋 50 分" if i == 15 else "遺失物 30 分" if i > 10 else "廢棄物 10 分"
page("mist", "15 種物品貼紙", '<div class="grid" style="grid-template-columns:repeat(8,1fr);gap:14px 8px">' + "".join(f'<div class="cell s">{pic(STICKER + n, "width:196px", 420)}<p>{n[3:-4].split("_")[0]}<br><small>{cat(i)}</small></p></div>' for i, n in enumerate(names, 1)) + "</div>"
     '<p style="margin-top:22px">放在「03_物品」，有白邊和沒白邊各一套。白色博美是隱藏彩蛋，海報上建議不要放，留給玩家發現。</p>')

# 11 畫面
shots = [("1_首頁", "首頁"), ("2_怎麼玩", "怎麼玩"), ("7_圖鑑", "圖鑑"), ("8_物品介紹", "物品介紹"), ("9_過關結算", "過關結算")]
page("paper", "遊戲畫面", '<div class="row" style="justify-content:space-between">' + "".join(f'<div style="text-align:center">{pic(SHOT + f + ".png", "height:660px", 1400, "phone")}<p>{t}</p></div>' for f, t in shots) + "</div>",
     "放在「06_遊戲畫面」，每張 1080 × 2340。放進簡報時加圓角，比較像手機。")

# 12 透明畫面
scene = f'<div class="phone" style="{at(1290, 30, 384, 815)}overflow:hidden;background:{art.MIST}">{pic(BG + "海報_直式A系列.svg", at(-80, 0, 567))}'
scene += "".join(pic(BUBBLE + f, at(x, y, w), 800) for f, x, y, w in (("泡泡_02_鋁罐.png", 28, 200, 130), ("泡泡_14_小鴨玩具.png", 190, 290, 150), ("泡泡_13_鑰匙.png", 40, 480, 140))) + pic(SHOT + "5_遊戲中_透明背景.png", at(0, 0, 370), 1400) + "</div>"
page("mist", "想放「正在玩」的畫面？", '<div style="width:1080px"><p>檔名有「透明背景」的四張（掃描、倒數、遊戲中、暫停），只有按鈕和數字，後面是空的，可以疊在實景照片上。</p><h2 style="margin-top:40px">做法</h2>'
     '<table class="num"><tr><td>1</td><td>拍一張桌上放著圖卡的照片，直的拍。</td></tr><tr><td>2</td><td>放一到三顆 3D 泡泡在圖卡上方。</td></tr><tr><td>3</td><td>最上面疊「5_遊戲中_透明背景」。</td></tr><tr><td>4</td><td>旁邊寫「畫面為示意」。</td></tr></table>'
     '<p style="margin-top:36px">右邊是用插畫底圖合成的示意，不是手機實拍。<br>能拿到手機實際錄影的話，請優先用實拍。</p></div>' + scene)

# 13 舊簡報
old = [("第 5、6 頁", "3 種收集物", "15 種：廢棄物 10、遺失物 4、彩蛋 1"), ("第 2、4、5 頁", "過關條件（暫定）", "60 秒內找回 2 件遺失物，或拿到 100 分"), ("第 6 頁", "收集圖鑑列在「選做」", "已經做好，共 15 格"),
       ("第 7 頁", "Unity 2022.3、Vuforia 10.x、URP", "Unity 6（6000.3.17f1）、Vuforia 11.4.4，沒有用 URP"), ("第 7 頁", "Android 11 以上", "目前專案設定是 Android 7.1 以上"),
       ("第 3、10 頁", "A4 圖卡，寬 21 公分", "遊戲裡設定的是 20 × 20 公分的白鷺鷥圖卡"), ("第 8、9 頁", "程式碼範例", "已改寫，要放程式碼請找我們拿新的"), ("第 10 頁", "放截圖的空框", "用「06_遊戲畫面」的圖")]
page("paper", "提案簡報裡，這些已經變了", '<table class="tight"><tr><th style="width:230px">提案簡報</th><th style="width:560px">原本寫的</th><th>現在的遊戲</th></tr>' + "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>" for a, b, c in old) + "</table>"
     '<div class="bar" style="margin-top:34px">新版畫面還沒在手機上完整測過，簡報先不要寫「已完成實機測試」。</div>', "對照的是「第六組_簡報_修訂版」。期末簡報請用右邊的說法。")

# 14 簡報示範
mini = lambda bg, inner, cap: f'<div><div class="mini">{pic(BG + bg + ".svg", at(0, 0, 800))}{inner}</div><p>{cap}</p></div>'
m1 = mini("簡報_封面", pic(SVG + "標題字_泡泡筏子溪.svg", at(50, 28, 205)) + f'<p style="{at(54, 232, 400)}font-size:21px">第六組　期末成果報告</p>', "封面：左邊放標題，右邊留給白鷺鷥")
m2 = mini("簡報_內頁_薄荷", f'<p style="{at(50, 28, 600)}font-size:38px">遊戲怎麼玩</p>' + "".join(pic(SVG + f + ".svg", at(60 + i * 240, 120, 200)) + f'<p style="{at(60 + i * 240, 335, 200)}text-align:center;font-size:24px">{t}</p>' for i, (f, t, _) in enumerate(steps)), "內頁：一頁講一件事，最多三個重點")
m3 = mini("簡報_章節頁", f'<p style="{at(50, 90, 480)}font-size:58px">我們做了什麼</p>', "章節頁：只放一句話")
m4 = mini("簡報_內頁_深色", f'<p style="{at(50, 24, 600)}font-size:38px;color:{art.PAPER}">15 種可以撿的東西</p>' + "".join(pic(STICKER + names[k], at(50 + i % 5 * 142, 96 + i // 5 * 156, 140), 420) for i, k in enumerate((0, 1, 2, 3, 4, 8, 9, 10, 12, 13))), "圖多的頁面用深色底，貼紙會更跳")
page("mist", "簡報版面示範", f'<div class="grid" style="grid-template-columns:640px 640px;gap:4px 50px;margin-top:-6px;position:relative">{m1}{m2}{m3}{m4}<div style="{at(1410, 0, 290)}"><h2>小提醒</h2><p>字不要壓到列車、白鷺鷥和草。</p><p style="margin-top:22px">每頁標題放在同一個位置。</p><p style="margin-top:22px">最下面的波浪留給頁碼。</p><p style="margin-top:22px">遊戲換頁是溪水漲過畫面，簡報轉場可以用「推入」，方向由下往上。</p></div></div>')

# 15 海報示範
poster = f'<div style="{at(0, -10, 640, 905)}overflow:hidden">{pic(BG + "海報_直式A系列.svg", at(0, 0, 640, 905))}{pic(SVG + "標題字_泡泡筏子溪.svg", at(40, 34, 235))}<p style="{at(44, 268, 400)}font-size:21px">戳破泡泡，把溪流撿乾淨</p>'
poster += pic(BUBBLE + "泡泡_14_小鴨玩具.png", at(500, 170, 110), 800) + pic(BUBBLE + "泡泡_01_寶特瓶.png", at(40, 400, 100), 800)
poster += f'<p style="{at(40, 752, 420)}font-size:27px;color:{art.GOLD}">60 秒，你能撿回幾件？</p><p style="{at(40, 796, 420)}font-size:18px;color:{art.PAPER};line-height:1.6">拿起手機，掃圖卡，戳泡泡。<br>找回 2 件遺失物，或拿到 100 分就過關。</p>'
poster += f'<div style="{at(500, 750, 104, 104)}background:{art.PAPER};border-radius:14px;font-size:16px;text-align:center;padding-top:28px;line-height:1.4">QR Code<br>或攤位</div></div>'
page("paper", "", poster + '<div style="margin-left:730px"><h1>海報版面示範</h1><table class="num"><tr><td>1</td><td><b>上面：標題。</b>周圍留空，遠遠就看得到。</td></tr><tr><td>2</td><td><b>中間：白鷺鷥和夕陽。</b>只有一個主角，泡泡放一兩顆就好。</td></tr><tr><td>3</td><td><b>下面：深色水底。</b>放一句吸引人的話、玩法、QR Code 或攤位位置。</td></tr></table>'
     '<h2 style="margin-top:44px">尺寸</h2><p>無字底圖是 A 系列直式比例。PNG 印 A3 剛好 300 dpi；要印 A2、A1，請用 SVG 檔，放大不會糊。貼紙和 3D 泡泡是 1200 px，印出來 10 公分以內最清楚。</p><p style="margin-top:20px">底圖沒有留出血。印刷廠要求出血時，請把底圖稍微放大，讓四邊各多 3 mm。</p><p style="margin-top:20px">海報上的白鷺鷥是裝飾，手機掃了不會有反應。掃描用的圖卡看第 18 頁。</p></div>')

# 16 該做不該做
eg = pic(SVG + "白鷺鷥.svg", "height:200px"); du = pic(STICKER + "14_小鴨玩具.png", "height:200px", 420)
pair = [("等比例縮放", f'<div class="demo">{eg}</div>', "不要拉寬壓扁", f'<div class="demo">{pic(SVG + "白鷺鷥.svg", "height:200px;transform:scale(1.9,.6)")}</div>'),
        ("維持原本的顏色", f'<div class="demo">{du}</div>', "不要改色或加濾鏡", f'<div class="demo">{pic(STICKER + "14_小鴨玩具.png", "height:200px;filter:hue-rotate(200deg)", 420)}</div>'),
        ("用單一底色", f'<div class="demo" style="background:{art.MIST};font-size:40px">溪流變乾淨了</div>', "不要用漸層底和陰影字", '<div class="demo" style="background:linear-gradient(120deg,#7b5cff,#35d0ff);color:#fff;font-size:40px;white-space:nowrap"><span style="position:relative"><span style="position:absolute;left:5px;top:5px;color:#4a4a4a">溪流變乾淨了</span><span style="position:relative">溪流變乾淨了</span></span></div>'),
        ("一個主角，留白", f'<div class="demo" style="background:{art.DEEP}">{pic(BUBBLE + "泡泡_14_小鴨玩具.png", "height:190px", 800)}</div>', "不要把素材全塞進去", f'<div class="demo" style="background:{art.DEEP}">' + "".join(pic(STICKER + n, "height:96px;margin:-8px", 420) for n in names[:12]) + "</div>")]
page("paper", "這樣做，不要那樣做", '<div class="grid" style="grid-template-columns:repeat(4,1fr);gap:14px 34px">' + "".join(f'<div><p class="yes">可以</p>{a}<p>{t}</p></div>' for t, a, _, _ in pair) + "".join(f'<div><p class="nope">不要</p>{b}<p>{t}</p></div>' for _, _, t, b in pair) + "</div>")

# 17 用詞
word = [("作品名稱", "泡泡筏子溪", "不要加空格或標點"), ("標語", "戳破泡泡，把溪流撿乾淨", "和遊戲首頁一樣"), ("過關條件", "60 秒內找回 2 件遺失物，或拿到 100 分", "兩個條件達成一個就過關"), ("動作", "戳破泡泡、撿回東西", "不寫「點擊物件」"),
        ("兩種東西", "廢棄物、遺失物", "遺失物是小學生掉的"), ("收集頁", "圖鑑", "不寫「背包」或「收藏冊」"), ("掃描的圖", "圖卡", "不寫「Marker」或「辨識圖」")]
page("mist", "用詞統一", '<table class="big"><tr><th>講到</th><th>請寫</th><th>提醒</th></tr>' + "".join(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>" for a, b, c in word) + "</table>", "遊戲、簡報、海報寫一樣的詞，老師和參觀的人比較好懂。")

# 18 圖卡
page("paper", "手機要掃的是這張圖卡", f'<div class="row" style="gap:90px;margin-top:10px">{pic("07_掃描圖卡/掃描圖卡_列印20x20公分.png", "width:740px;height:740px")}'
     '<div style="width:870px"><table class="num"><tr><td>1</td><td>印成 <b>20 × 20 公分</b>的正方形，和遊戲裡的設定一樣。</td></tr><tr><td>2</td><td>不要改色、裁切、疊字或加框進圖裡，手機可能會認不出來。</td></tr><tr><td>3</td><td>用霧面紙，比較不會反光。</td></tr><tr><td>4</td><td>印好先用手機掃一次，再拿去展場。</td></tr></table>'
     f'<h2 style="margin-top:44px">不要印成這張</h2><div class="row" style="gap:36px;align-items:center"><div class="demo" style="width:260px;height:240px;position:relative">{pic(SVG + "夕陽.svg", at(70, 40, 150))}{pic(SVG + "白鷺鷥.svg", at(50, 24, 150))}</div><p style="width:560px">這隻是首頁和海報的裝飾，<br>掃了不會冒出泡泡。</p></div></div></div>')

# 19 清單
folder = [("01_色票與字型", "色票圖、色碼文字檔、粉圓字型和授權"), ("02_插畫", "標題字、白鷺鷥、溪水、圖示等，SVG 和 PNG 各一份"), ("03_物品", "15 種物品，貼紙版和去背版，每張 1200 px"), ("04_泡泡", "15 顆 3D 泡泡，透明背景，每張 1200 px"), ("05_底圖_無字", "簡報 5 張（16:9）、直式海報 1 張"), ("06_遊戲畫面", "9 張畫面，其中 4 張是透明背景"), ("07_掃描圖卡", "遊戲真正在掃的圖，印 20 × 20 公分")]
page("deep", "素材包裡有什麼", '<div class="row" style="gap:80px"><div style="width:960px"><table>' + "".join(f'<tr><td style="width:300px;color:{art.GOLD}">{a}</td><td>{b}</td></tr>' for a, b in folder) + "</table></div>"
     '<div style="width:680px"><h2>可以放心用嗎？</h2><p>圖卡是專案裡原有的圖。插畫和 3D 物品是程式與 AI 組用 AI 協助、寫程式畫出來的，沒有用圖庫或網路圖片。課程若要求標示 AI 使用，請寫上這一點。</p><p style="margin-top:24px">粉圓字型是 justfont 的開源字型（SIL OFL 1.1），可以用在簡報和印刷品。字型檔要轉傳給別人時，請連授權檔一起給。</p>'
     f'<h2 style="margin-top:36px">缺什麼就跟我們說</h2><p>要別的尺寸、別的角度或新的圖，我們可以再輸出。</p></div></div>')

CSS = f"""@font-face{{font-family:H;src:url({(KIT / '01_色票與字型/jf-openhuninn-2.1.ttf').as_uri()})}}
@page{{size:1920px 1080px;margin:0}}*{{box-sizing:border-box;margin:0}}body{{font-family:H;color:{art.INK};font-size:30px;line-height:1.55;-webkit-print-color-adjust:exact}}
section{{width:1920px;height:1080px;position:relative;overflow:hidden;page-break-after:always}}section:last-child{{page-break-after:auto}}.deep{{color:{art.PAPER}}}
.in{{position:absolute;left:110px;top:70px;width:1700px}}h1{{font-weight:400;font-size:68px;line-height:1.2;margin-bottom:26px}}h1:empty{{display:none}}h2{{font-weight:400;font-size:42px;line-height:1.3;margin-bottom:10px}}.sub{{margin:-12px 0 24px}}
b{{font-weight:400;color:#1A756A}}.sun{{color:{art.SUN};font-size:64px}}small{{font-size:24px}}.no{{position:absolute;right:60px;bottom:14px;font-size:26px;color:{art.PAPER}}}
p,td{{text-wrap:pretty}}.row{{display:flex}}.grid{{display:grid}}table{{border-collapse:collapse;width:100%}}td,th{{text-align:left;font-weight:400;padding:14px 20px 14px 0;border-bottom:2px solid rgba(16,48,47,.18);vertical-align:top}}.deep td{{border-color:rgba(251,250,243,.25)}}
th{{color:#1A756A;font-size:26px}}.big td{{font-size:34px;padding:16px 20px 16px 0}}.tight td{{padding:7px 20px 7px 0;font-size:28px}}.tight i{{display:inline-block;width:26px;height:26px;border-radius:13px;margin-right:14px;vertical-align:-3px;border:1px solid rgba(16,48,47,.25)}}
.num td{{border:0;padding:10px 16px 10px 0}}.num td:first-child{{width:60px;color:{art.SUN};font-size:48px;line-height:1}}
.bar{{background:{art.GOLD};color:{art.INK};border-radius:50px;padding:20px 44px;font-size:36px;display:inline-block;line-height:1.3}}
.chip{{width:400px}}.chip div{{font-size:56px;height:130px;display:flex;align-items:center;justify-content:center;border-radius:22px}}.chip p{{margin-top:8px;line-height:1.35}}
.box{{width:405px;height:360px;border-radius:30px;display:flex;align-items:center;justify-content:center}}.cell{{text-align:center}}.hold{{height:270px;display:flex;align-items:center;justify-content:center}}.cell p{{font-size:27px;margin:4px 0 14px}}.s p{{line-height:1.25;margin:-4px 0 0}}
.phone{{border-radius:38px;border:7px solid {art.INK}}}.mini{{position:relative;zoom:.8;width:800px;height:450px;overflow:hidden;border-radius:14px}}.mini+p{{font-size:27px;margin:6px 0 6px}}
.demo{{height:250px;background:{art.MIST};border-radius:22px;display:flex;flex-wrap:wrap;align-items:center;justify-content:center;overflow:hidden}}.yes,.nope{{display:inline-block;padding:2px 26px;border-radius:30px;margin-bottom:8px;font-size:28px}}.yes{{background:{art.DEEP};color:{art.PAPER}}}.nope{{background:{art.SUN};color:{art.INK}}}"""

if __name__ == "__main__":
    html = TMP / "guide.html"
    html.write_text(f'<!doctype html><html lang="zh-Hant"><meta charset="utf-8"><title>泡泡筏子溪 設計風格手冊</title><style>{CSS}</style><body>{"".join(pages)}</body></html>', encoding="utf-8")
    exe = next(b for b in art.BROWSERS if os.path.exists(b))
    subprocess.run([exe, "--headless=new", "--disable-gpu", f"--user-data-dir={TMP / 'p'}", "--allow-file-access-from-files", "--no-pdf-header-footer", f"--print-to-pdf={PDF}", html.as_uri()], check=True, capture_output=True, timeout=90)
    print(PDF, len(pages), "頁", PDF.stat().st_size // 1024, "KB")
