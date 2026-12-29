#!/usr/bin/env python3
"""Draw the SVG figures of the guide from data/pads.csv.

Usage: python3 tools/make_drawings.py
All coordinates are millimetres, origin at the top-left corner of the board,
seen from the component side.
"""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
W, H = 40.64, 17.78
ANT = (0, 0, 27.94, 3.7)                      # antenna keep-out
SWD = [("GND", 15.24), ("SWCLK", 17.78), ("SWDIO", 20.32), ("3V3", 22.86)]
SWD_Y = 7.62
VBUS = (26.00, 10.80)
LEGS = [(29.02, 2.60, 1.8), (37.66, 2.60, 1.8), (29.02, 6.78, 2.1), (37.66, 6.78, 2.1)]
WINDOW = (13.7, 5.9, 24.4, 9.4)
USB_X = 33.34
FONT = "'Hiragino Sans','Hiragino Kaku Gothic ProN','Noto Sans JP','Yu Gothic',Meiryo,sans-serif"
INK, DIM, GREEN, GOLD, RED, BLUE = "#1b1f1d", "#2b5fa8", "#1f4a37", "#d9a400", "#b4532a", "#2b5fa8"

pads = list(csv.DictReader(open(ROOT / "data/pads.csv", encoding="utf-8")))
for p in pads:
    for k in list(p):
        if k.endswith("_mm"):
            p[k[:-3]] = float(p.pop(k))
    p["edge"] = p["pad"][0]


class Fig:
    def __init__(self, w, h, s, ox, oy, title):
        self.w, self.h, self.s, self.ox, self.oy, self.b = w, h, s, ox, oy, []
        self.title = title

    def X(self, x): return round(self.ox + x * self.s, 2)
    def Y(self, y): return round(self.oy + y * self.s, 2)
    def add(self, t): self.b.append(t)

    def rect(self, x, y, w, h, extra, r=0):
        self.add(f'<rect x="{self.X(x)}" y="{self.Y(y)}" width="{round(w*self.s,2)}" height="{round(h*self.s,2)}" rx="{round(r*self.s,2)}" {extra}/>')

    def circle(self, x, y, d, extra):
        self.add(f'<circle cx="{self.X(x)}" cy="{self.Y(y)}" r="{round(d/2*self.s,2)}" {extra}/>')

    def text(self, px, py, t, size=15, anchor="middle", fill=INK, weight=400, rot=None):
        r = f' transform="rotate({rot} {px} {py})"' if rot is not None else ""
        self.add(f'<text x="{px}" y="{py}" font-size="{size}" text-anchor="{anchor}" fill="{fill}" font-weight="{weight}"{r}>{t}</text>')

    def line(self, x1, y1, x2, y2, extra): self.add(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" {extra}/>')

    def hdim(self, x1, x2, py, t, y_from, tdy=-7, size=16, y_from2=None):
        """Horizontal dimension: x1..x2 in mm, drawn at pixel row py."""
        a, b = self.X(x1), self.X(x2)
        for q, yf in ((a, y_from), (b, y_from if y_from2 is None else y_from2)):
            self.line(q, yf, q, py + (5 if py > yf else -5), f'stroke="{DIM}" stroke-width="0.8"')
        self._arrow(a, py, b, py)
        self.text((a + b) / 2, py + tdy, t, size, fill=DIM, weight=600)

    def vdim(self, y1, y2, px, t, x_from, tdx=-7, size=16, x_from2=None):
        a, b = self.Y(y1), self.Y(y2)
        for q, xf in ((a, x_from), (b, x_from if x_from2 is None else x_from2)):
            self.line(xf, q, px + (5 if px > xf else -5), q, f'stroke="{DIM}" stroke-width="0.8"')
        self._arrow(px, a, px, b)
        self.text(px + tdx, (a + b) / 2, t, size, fill=DIM, weight=600, rot=-90)

    def _arrow(self, x1, y1, x2, y2):
        self.line(x1, y1, x2, y2, f'stroke="{DIM}" stroke-width="1.2" marker-start="url(#ar)" marker-end="url(#ar)"')

    def save(self, name):
        svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}" font-family="{FONT}">
<title>{self.title}</title>
<defs>
<marker id="ar" viewBox="0 0 10 10" refX="9.5" refY="5" markerWidth="8" markerHeight="8" orient="auto-start-reverse"><path d="M0 1.5 L10 5 L0 8.5 z" fill="{DIM}"/></marker>
<pattern id="hr" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="9" height="9" fill="#fbf1ec"/><line x1="0" y1="0" x2="0" y2="9" stroke="{RED}" stroke-width="2.4" opacity=".5"/></pattern>
</defs>
<rect width="100%" height="100%" fill="#fff"/>
''' + "\n".join(self.b) + "\n</svg>\n"
        (ROOT / "img" / name).write_text(svg, encoding="utf-8")


def board_pads(f, back=False):
    """Castellated pads as they are on the board (front 1.0 mm deep, back 1.2 mm)."""
    d = 1.2 if back else 1.0
    for p in pads:
        x, y = p["x"], p["y"]
        cx, cy, r = f.X(x), f.Y(y), 0.5 * f.s
        rx, ry, w, h = {"L": (x, y - .8, d, 1.6), "R": (x - d, y - .8, d, 1.6), "B": (x - .8, y - d, 1.6, d)}[p["edge"]]
        f.rect(rx, ry, w, h, f'fill="{GOLD}" stroke="#8a6900" stroke-width="1"')
        arc = {"L": (cx, cy - r, cx, cy + r, 1), "R": (cx, cy - r, cx, cy + r, 0), "B": (cx - r, cy, cx + r, cy, 1)}[p["edge"]]
        f.add(f'<path d="M{arc[0]} {arc[1]} A{r} {r} 0 0 {arc[4]} {arc[2]} {arc[3]} z" fill="#fff" stroke="#8a6900" stroke-width="1"/>')


def pad_names(f, inset=1.2, size=14):
    for p in pads:
        cx, cy = f.X(p["x"]), f.Y(p["y"])
        k = inset * f.s
        x, y, a = {"L": (cx + k, cy + 5, "start"), "R": (cx - k, cy + 5, "end"), "B": (cx, cy - k, "middle")}[p["edge"]]
        f.text(round(x, 1), round(y, 1), p["pad"], size, a, GREEN, 700)


def origin(f, inside=False):
    x, y = f.X(0), f.Y(0)
    f.add(f'<circle cx="{x}" cy="{y}" r="5" fill="{RED}"/>')
    if inside:
        f.text(x + 12, y + 22, "原点 (0, 0)", 14, "start", RED, 700)
    else:
        f.text(x - 12, y - 12, "原点 (0, 0)", 14, "end", RED, 700)


# --- 1. outline and pad positions ------------------------------------------------
S = 22
f = Fig(1250, 735, S, 175, 165, "modulo dev board 外形とパッドの位置（部品面から見た図、単位 mm）")
f.text(40, 38, "① 外形とパッドの位置", 22, "start", GREEN, 700)
f.text(40, 64, "部品面から見た図　単位 mm　パッドの中心は基板の辺の上", 15, "start", "#56605b")
f.rect(0, 0, W, H, f'fill="#eef4f0" stroke="{GREEN}" stroke-width="2"')
grey = 'fill="#dfe5e2" stroke="#8b9690" stroke-width="1"'
f.rect(2.1, 0, 9.3, 14.3, grey)
f.text(f.X(6.75), f.Y(7.0), "MDBT53-1M", 16, weight=700, fill="#46504b")
f.text(f.X(6.75), f.Y(7.95), "（nRF5340）", 13, fill="#46504b")
f.text(f.X(6.75), f.Y(1.4), "アンテナ側", 13, fill="#46504b")
f.rect(USB_X - 4.47, 0, 8.94, 7.35, grey)
f.text(f.X(USB_X), f.Y(5.6), "USB Type-C", 15, fill="#46504b", weight=700)
f.rect(17.1, 4.15, 3.0, 2.5, grey); f.rect(22, 4, 2, 2, grey)
f.text(f.X(18.6), f.Y(7.5), "リセット", 13, fill="#46504b")
f.text(f.X(18.6), f.Y(8.2), "(18.6, 5.4)", 13, fill="#46504b")
f.text(f.X(23.0), f.Y(7.5), "LED", 13, fill="#46504b")
f.text(f.X(23.0), f.Y(8.2), "(23.0, 5.0)", 13, fill="#46504b")
board_pads(f); pad_names(f); origin(f)
top, bot, lef, rig = f.Y(0), f.Y(H), f.X(0), f.X(W)
f.hdim(0, W, top - 66, "40.64", top - 4)
f.hdim(0, USB_X, top - 28, "33.34（USB Type-C の中心）", top - 4)
f.line(f.X(USB_X), top - 4, f.X(USB_X), f.Y(4.6), f'stroke="{DIM}" stroke-width="0.8" stroke-dasharray="8 3 2 3"')
f.hdim(0, 2.54, bot + 40, "2.54", bot + 4, 22)
f.hdim(2.54, 38.10, bot + 40, "14 × 2.54 = 35.56（B1〜B15）", bot + 4, 22)
f.hdim(38.10, W, bot + 40, "2.54", bot + 4, 22)
f.vdim(0, 5.08, lef - 45, "5.08", lef - 4)
f.vdim(5.08, 15.24, lef - 45, "4 × 2.54 = 10.16", lef - 4)
f.vdim(15.24, H, lef - 45, "2.54", lef - 4)
f.vdim(0, 2.54, rig + 45, "2.54", rig + 4, 20)
f.vdim(2.54, 15.24, rig + 45, "5 × 2.54 = 12.70", rig + 4, 20)
f.vdim(15.24, H, rig + 45, "2.54", rig + 4, 20)
f.vdim(0, H, rig + 105, "17.78", rig + 4, 20)
f.text(40, 675, "・パッドのピッチはすべて 2.54 mm。角と上辺にはパッドがありません。基板の厚さは 1.6 mm。", 15, "start")
f.text(40, 702, "・x は右向き、y は下向きが正。各パッドの座標は表と CSV にあります。", 15, "start")
f.save("dimensions.svg")

# --- 2. recommended land pattern ---------------------------------------------------
f = Fig(1250, 745, S, 175, 165, "キーボード基板側の推奨ランド（部品面から見た図、単位 mm）")
f.text(40, 38, "② キーボード基板側の推奨ランド", 22, "start", GREEN, 700)
f.text(40, 64, "ボードを載せる面から見た図　単位 mm　金色がランド、破線がボードの外形", 15, "start", "#56605b")
for p in pads:
    f.rect(p["land_center_x"] - p["land_width"] / 2, p["land_center_y"] - p["land_height"] / 2, p["land_width"], p["land_height"],
           f'fill="{GOLD}" fill-opacity=".85" stroke="#8a6900" stroke-width="1"')
f.rect(0, 0, W, H, f'fill="none" stroke="{GREEN}" stroke-width="2" stroke-dasharray="9 5"')
pad_names(f, 1.55); origin(f, True)
top, bot, lef, rig = f.Y(0), f.Y(H), f.X(0), f.X(W)
lb, ll, lr = f.Y(H + 1.5), f.X(-1.5), f.X(W + 1.5)
f.text(f.X(20.32), f.Y(6.2), "ランドは 26 個とも同じ大きさ", 17, weight=700, fill=GREEN)
f.text(f.X(20.32), f.Y(7.4), "幅 1.6 × 長さ 2.8", 20, weight=700, fill=DIM)
f.text(f.X(20.32), f.Y(8.5), "（ボードの下に 1.3、外側に 1.5）", 16, fill=DIM)
f.hdim(-1.5, W + 1.5, top - 60, "43.64（左右のランドの外側から外側）", f.Y(4.2), y_from2=f.Y(1.7))
f.hdim(1.3, W - 1.3, f.Y(10.9), "38.04（左右のランドの内側から内側）", f.Y(10.1), -8)
f.hdim(0, 2.54, lb + 38, "2.54", lb + 4, 22)
f.hdim(2.54, 38.10, lb + 38, "14 × 2.54 = 35.56（B1〜B15）", lb + 4, 22)
f.hdim(38.10, W, lb + 38, "2.54", lb + 4, 22)
f.vdim(0, 5.08, ll - 30, "5.08", ll - 4, x_from2=ll - 4)
f.vdim(5.08, 15.24, ll - 30, "4 × 2.54 = 10.16", ll - 4)
f.vdim(15.24, H, ll - 30, "2.54", ll - 4)
f.vdim(0, 2.54, lr + 30, "2.54", lr + 4, 20)
f.vdim(2.54, 15.24, lr + 30, "5 × 2.54 = 12.70", lr + 4, 20)
f.vdim(15.24, H, lr + 30, "2.54", lr + 4, 20)
f.vdim(0, H + 1.5, lr + 85, "19.28（上辺から下辺のランドの外側）", lr + 4, 20)
f.text(40, 700, "・左右の「2.54」「5.08」とピッチは、ランドの幅の中心までの寸法。ボードの上辺（y = 0）が基準です。", 15, "start")
f.text(40, 725, "・手はんだ用の寸法です。リフローで付ける場合は、はんだペーストの量に合わせて調整してください。", 15, "start")
f.save("land-pattern.svg")

# --- 4. keep-out areas --------------------------------------------------------------
f = Fig(1250, 730, S, 175, 200, "キーボード基板側で銅箔を避ける場所（部品面から見た図、単位 mm）")
f.text(40, 38, "④ キーボード基板側で銅箔を避ける場所", 22, "start", GREEN, 700)
f.text(40, 64, "ボードを載せる面から見た図　単位 mm", 15, "start", "#56605b")
f.rect(0, -2.6, 27.94, 2.6, f'fill="url(#hr)" fill-opacity=".45" stroke="{RED}" stroke-width="1" stroke-dasharray="4 4" opacity=".6"')
f.text(f.X(14), f.Y(-1.1), "できれば上辺の外側も空ける", 14, fill=RED)
f.rect(*ANT, f'fill="url(#hr)" stroke="{RED}" stroke-width="1.6"')
f.add(f'<rect x="{f.X(4.4)}" y="{f.Y(0.75)}" width="{19.2*S}" height="{2.2*S}" fill="#fff" opacity=".88" rx="4"/>')
f.text(f.X(14), f.Y(1.65), "アンテナの下：全層で銅箔・配線・部品なし", 17, weight=700, fill=RED)
f.text(f.X(14), f.Y(2.6), "x 0〜27.94、y 0〜3.7", 15, fill=RED)
for p in pads:
    f.rect(p["land_center_x"] - p["land_width"] / 2, p["land_center_y"] - p["land_height"] / 2, p["land_width"], p["land_height"],
           'fill="#e9e3cd" stroke="#b9ad80" stroke-width="1"')
f.rect(0, 0, W, H, f'fill="none" stroke="{GREEN}" stroke-width="2" stroke-dasharray="9 5"')
x1, y1, x2, y2 = WINDOW
f.rect(x1, y1, x2 - x1, y2 - y1, f'fill="#eaf1fb" stroke="{BLUE}" stroke-width="1.6" stroke-dasharray="7 4"', 1.0)
for n, x in SWD:
    f.circle(x, SWD_Y, 1.5, f'fill="#f0c9b8" stroke="{RED}" stroke-width="1.6"')
f.circle(*VBUS, 2.5, f'fill="none" stroke="{RED}" stroke-width="1" stroke-dasharray="4 3"')
f.circle(*VBUS, 1.5, f'fill="#f0c9b8" stroke="{RED}" stroke-width="1.6"')
for x, y, h in LEGS:
    f.rect(x - 1, y - h / 2 - .5, 2, h + 1, f'fill="none" stroke="{RED}" stroke-width="1" stroke-dasharray="4 3"')
    f.rect(x - .5, y - h / 2, 1, h, f'fill="#f0c9b8" stroke="{RED}" stroke-width="1.6"', .5)
# labels
f.text(f.X(12.9), f.Y(5.3), "SWD パッド（裏面 Ø1.5、y = 7.62）", 14, "start", RED, 700)
for n, x in SWD:
    f.text(f.X(x), f.Y(10.15), n, 13, fill=INK, weight=700)
    f.text(f.X(x), f.Y(10.85), f"x {x:.2f}", 12, fill=INK)
f.text(f.X(13.2), f.Y(12.2), "青の破線：SWD 用の窓（任意）", 14, "start", BLUE, 700)
f.text(f.X(13.2), f.Y(13.05), "x 13.7〜24.4、y 5.9〜9.4、角 R1.0", 14, "start", BLUE)
f.text(f.X(27.6), f.Y(10.75), "VBUS パッド（裏面 Ø1.5）", 14, "start", RED, 700)
f.text(f.X(27.6), f.Y(11.55), "(26.00, 10.80)", 14, "start", INK)
f.text(f.X(USB_X), f.Y(4.2), "USB Type-C の", 14, fill=RED, weight=700)
f.text(f.X(USB_X), f.Y(5.0), "固定脚（4 か所）", 14, fill=RED, weight=700)
top, rig, lef = f.Y(0), f.X(W), f.X(0)
f.vdim(0, 3.7, lef - 40, "3.7", lef - 4)
f.hdim(0, 27.94, top - 72, "27.94", f.Y(-2.6) - 3)
f.hdim(29.02, 37.66, top - 28, "8.64", f.Y(1.2))
f.text(f.X(29.02), f.Y(9.15), "x 29.02", 13)
f.text(f.X(37.0), f.Y(9.15), "x 37.66", 13)
f.vdim(0, 2.60, f.X(W + 1.5) + 34, "2.60", f.X(38.7), 20)
f.vdim(0, 6.78, f.X(W + 1.5) + 84, "6.78", f.X(38.7), 20)
f.text(40, 665, "・裏面のパッドと固定脚の真下には、レジストから露出した銅（パッド、テンティングしていないビア）を置かないでください。", 15, "start")
f.text(40, 690, "・赤の細い破線は 0.5 mm の余裕を加えた範囲。固定脚のランドは幅 1.0、長さは y 2.60 側が 1.8、y 6.78 側が 2.1。", 15, "start")
f.save("keepout.svg")

# --- 3. pad detail --------------------------------------------------------------------
P = 78
f = Fig(1250, 610, P, 0, 0, "パッドとランドの詳細（単位 mm）")
f.text(40, 38, "③ パッドとランドの詳細", 22, "start", GREEN, 700)
f.text(40, 64, "下辺の例。左辺・右辺も同じ寸法　単位 mm", 15, "start", "#56605b")
# left panel: the board's own pad (back side)
f.ox, f.oy = 150, 330
f.text(f.X(2.45), 108, "ボード側のパッド（裏面）", 17, weight=700, fill=GREEN)
f.rect(-.6, -2.2, 6.1, 2.2, 'fill="#eef4f0"')
f.line(f.X(-.6), f.Y(0), f.X(5.5), f.Y(0), f'stroke="{GREEN}" stroke-width="2.4"')
f.text(f.X(5.45), f.Y(0) + 22, "基板の端", 14, "end", GREEN, 700)
for x in (1.2, 3.74):
    f.rect(x - .8, -1.2, 1.6, 1.2, f'fill="{GOLD}" stroke="#8a6900" stroke-width="1.2"')
    r = .5 * P
    f.add(f'<path d="M{f.X(x)-r} {f.Y(0)} A{r} {r} 0 0 1 {f.X(x)+r} {f.Y(0)} z" fill="#fff" stroke="#8a6900" stroke-width="1.2"/>')
    f.line(f.X(x), f.Y(-1.45), f.X(x), f.Y(.9), f'stroke="{DIM}" stroke-width="0.8" stroke-dasharray="8 3 2 3"')
f.hdim(.4, 2.0, f.Y(-1.75), "1.6", f.Y(-1.24))
f.hdim(1.2, 3.74, f.Y(.75), "2.54", f.Y(.05), 21)
f.vdim(-1.2, 0, f.X(-.2), "1.2", f.X(.36), -8)
f.text(f.X(4.68), f.Y(-.62), "半円の穴", 14, "start", INK)
f.text(f.X(4.68), f.Y(-.38), "Ø1.0", 14, "start", DIM, 600)
f.line(f.X(4.64), f.Y(-.55), f.X(4.12), f.Y(-.33), f'stroke="{DIM}" stroke-width="1"')
f.text(f.X(-.6), 470, "・表面（部品面）のパッドは 1.6 × 1.0", 15, "start")
f.text(f.X(-.6), 495, "・穴の中心は基板の端の線の上", 15, "start")
# right panel: recommended land
f.ox, f.oy = 740, 330
f.text(f.X(2.45), 108, "キーボード側の推奨ランド", 17, weight=700, fill=GREEN)
f.rect(-.6, -2.2, 6.5, 2.2, 'fill="#eef4f0"')
for x in (1.2, 3.74):
    f.rect(x - .8, -1.3, 1.6, 2.8, f'fill="{GOLD}" fill-opacity=".85" stroke="#8a6900" stroke-width="1.2"')
f.line(f.X(-.6), f.Y(0), f.X(5.28), f.Y(0), f'stroke="{GREEN}" stroke-width="2.4" stroke-dasharray="9 5"')
f.text(f.X(-.6), f.Y(0) + 20, "ボードの端", 14, "start", GREEN, 700)
f.hdim(.4, 2.0, f.Y(-1.75), "1.6", f.Y(-1.34))
f.hdim(2.0, 2.94, f.Y(-1.75), "0.94", f.Y(-1.34))
f.vdim(-1.3, 0, f.X(4.85), "1.3", f.X(4.58), 20)
f.vdim(0, 1.5, f.X(4.85), "1.5", f.X(4.58), 20)
f.vdim(-1.3, 1.5, f.X(5.4), "2.8", f.X(4.58), 20)
f.hdim(1.2, 3.74, f.Y(1.9), "2.54", f.Y(1.54), 21)
f.text(f.X(-.6), 535, "・外側の 1.5 mm は、はんだごてを当てるための余白", 15, "start")
f.text(f.X(-.6), 560, "・ランドの中心は、ボードの端から外側へ 0.1", 15, "start")
f.save("pad-detail.svg")
print("ok")
