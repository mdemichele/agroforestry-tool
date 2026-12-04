import math, random
from PIL import Image
import os
HERE = os.path.dirname(os.path.abspath(__file__))
NB = os.path.join(HERE, '_work')
FS = os.path.join(HERE, 'node_modules', '@fontsource')
OUT = NB + '/out'
import os; os.makedirs(OUT, exist_ok=True)
INK = "#23408e"; RED = "#c23b2b"; TYPE = "#2a2a28"

def size(n):
    w, h = Image.open(f"{NB}/shot_{n}.png").size; return w / h

CSS = f"""
@font-face{{font-family:Kalam;src:url(file://{FS}/kalam/files/kalam-latin-400-normal.woff2)}}
@font-face{{font-family:Kalam;font-weight:700;src:url(file://{FS}/kalam/files/kalam-latin-700-normal.woff2)}}
@font-face{{font-family:Caveat;font-weight:700;src:url(file://{FS}/caveat/files/caveat-latin-700-normal.woff2)}}
@font-face{{font-family:Courier Prime;src:url(file://{FS}/courier-prime/files/courier-prime-latin-400-normal.woff2)}}
@font-face{{font-family:Courier Prime;font-weight:700;src:url(file://{FS}/courier-prime/files/courier-prime-latin-700-normal.woff2)}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1000px;height:1000px;overflow:hidden;position:relative;background:#EFE9DA;
 background-image:linear-gradient(rgba(60,100,140,.11) 1px,transparent 1px),linear-gradient(90deg,rgba(60,100,140,.11) 1px,transparent 1px);
 background-size:25px 25px;background-position:-1px -1px}}
.grain{{position:absolute;inset:0;background:url(file://{NB}/grain.png);opacity:.18;mix-blend-mode:multiply;pointer-events:none;z-index:50}}
.card{{position:absolute;background:#FCFAF3;padding:20px 26px 18px;box-shadow:0 1px 2px rgba(0,0,0,.18),0 4px 10px rgba(0,0,0,.06);
 background-image:linear-gradient(#FCFAF3 46px,#d98a8a 46px,#d98a8a 47.5px,transparent 47.5px),repeating-linear-gradient(transparent 0 27px,rgba(90,130,180,.28) 27px 28px);
 background-position:0 0,0 47px}}
.card .lab{{font-family:'Courier Prime';font-size:15px;letter-spacing:.12em;color:#7a6a4a;height:28px}}
.card .hd{{font-family:'Courier Prime';font-weight:700;font-size:40px;color:{TYPE};line-height:44px;margin:6px 0 6px}}
.card .hd.big{{font-size:58px;line-height:60px}}
.card .tx{{font-family:'Courier Prime';font-size:20px;color:{TYPE};line-height:28px}}
.shot{{position:absolute;background:#fff;padding:10px;box-shadow:0 1px 2px rgba(0,0,0,.2),0 8px 18px rgba(0,0,0,.08)}}
.shot img{{display:block;width:100%}}
.tape{{position:absolute;width:110px;height:30px;background:rgba(226,212,170,.78);z-index:5;
 clip-path:polygon(2% 8%,10% 0,22% 6%,35% 0,50% 5%,64% 0,78% 6%,90% 0,98% 7%,100% 50%,97% 94%,86% 100%,72% 94%,58% 100%,44% 95%,30% 100%,16% 94%,4% 100%,0 55%)}}
.note{{position:absolute;font-family:Caveat;font-weight:700;color:{INK};font-size:38px;line-height:1.0;z-index:10}}
.note.s{{font-size:32px}}
.term{{position:absolute;background:#1d2421;color:#d7e3c8;font-family:'Courier Prime';font-size:11px;line-height:13.5px;padding:36px 20px 16px;white-space:pre;box-shadow:0 2px 3px rgba(0,0,0,.25),0 10px 20px rgba(0,0,0,.12)}}
.term .c{{color:#f2c14e}}
svg.ov{{position:absolute;left:0;top:0;z-index:9}}
"""

def wobble_path(x1, y1, x2, y2, bend, seed):
    r = random.Random(seed)
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    dx, dy = x2 - x1, y2 - y1; L = math.hypot(dx, dy) or 1
    nx, ny = -dy / L, dx / L
    cx, cy = mx + nx * bend + r.uniform(-4, 4), my + ny * bend + r.uniform(-4, 4)
    d = f"M{x1:.1f},{y1:.1f} Q{cx:.1f},{cy:.1f} {x2:.1f},{y2:.1f}"
    # arrowhead along tangent at end
    tx, ty = x2 - cx, y2 - cy; tl = math.hypot(tx, ty) or 1; tx, ty = tx / tl, ty / tl
    heads = ""
    for a in (2.55, -2.6):
        ca, sa = math.cos(a), math.sin(a)
        hx, hy = tx * ca - ty * sa, tx * sa + ty * ca
        ln = 15 + r.uniform(-2, 2)
        heads += f" M{x2:.1f},{y2:.1f} L{x2 + hx*ln:.1f},{y2 + hy*ln:.1f}"
    return d + heads

def loop(cx, cy, rx, ry, seed):
    r = random.Random(seed); pts = []
    start = r.uniform(0, 6.28)
    for i in range(0, 46):
        t = start + i / 40 * 2 * math.pi * 1.08
        k = 1 + 0.04 * math.sin(i * 0.7 + seed) + i * 0.0018
        pts.append((cx + rx * k * math.cos(t), cy + ry * k * math.sin(t)))
    return "M" + " L".join(f"{x:.1f},{y:.1f}" for x, y in pts)

class Page:
    def __init__(s, name): s.name = name; s.parts = []; s.svg = []; s.n = 0
    def card(s, x, y, w, lab, hd=None, tx=None, rot=-1.0, big=False):
        inner = f'<div class="lab">{lab}</div>' + (f'<div class="hd{" big" if big else ""}">{hd}</div>' if hd else "") + (f'<div class="tx">{tx}</div>' if tx else "")
        s.parts.append(f'<div class="card" style="left:{x}px;top:{y}px;width:{w}px;transform:rotate({rot}deg)">{inner}</div>')
    def shot(s, n, x, y, w, rot=0.0, tapes=((0.08, -.5, -8), (0.92, -.5, 9))):
        ar = size(n); ih = (w - 20) / ar; h = ih + 20
        s.parts.append(f'<div class="shot" style="left:{x}px;top:{y}px;width:{w}px;transform:rotate({rot}deg)"><img src="file://{NB}/shot_{n}.png"></div>')
        for fx, fy, tr in tapes:
            tx = x + fx * w - 55; ty = y + (fy * 30 if fy < 0 else h - 15)
            s.parts.append(f'<div class="tape" style="left:{tx:.0f}px;top:{ty:.0f}px;transform:rotate({tr}deg)"></div>')
        # return mapper from image fraction to page coords (ignores tiny rotation)
        return lambda fx, fy: (x + 10 + fx * (w - 20), y + 10 + fy * ih), h
    def raw(s, html): s.parts.append(html)
    def note(s, x, y, text, rot=-2, cls="", w=None, color=INK):
        st = f"left:{x}px;top:{y}px;transform:rotate({rot}deg);color:{color};" + (f"width:{w}px;" if w else "")
        s.parts.append(f'<div class="note {cls}" style="{st}">{text}</div>')
    def arrow(s, a, b, bend=30, color=INK):
        s.n += 1; s.svg.append(f'<path d="{wobble_path(*a, *b, bend, s.n)}" fill="none" stroke="{color}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" opacity=".9"/>')
    def circle(s, c, rx, ry, color=RED):
        s.n += 1; s.svg.append(f'<path d="{loop(*c, rx, ry, s.n)}" fill="none" stroke="{color}" stroke-width="3.2" stroke-linecap="round" opacity=".85"/>')
    def under(s, x1, y, x2, color=RED):
        s.n += 1; r = random.Random(s.n)
        s.svg.append(f'<path d="M{x1},{y} Q{(x1+x2)/2},{y + r.uniform(-5,5)} {x2},{y + r.uniform(-3,3)}" stroke="{color}" stroke-width="3.5" fill="none" stroke-linecap="round" opacity=".8"/>')
    def save(s):
        h = (f'<html><head><meta charset="utf-8"><style>{CSS}</style></head><body>' + "".join(s.parts) +
             f'<svg class="ov" width="1000" height="1000">{"".join(s.svg)}</svg><div class="grain"></div></body></html>')
        open(f"{OUT}/{s.name}.html", "w").write(h)


import html as H
# 1 — cover
p = Page("01_cover")
m2, _ = p.shot("plan", 300, 640, 670, rot=2.4, tapes=((0.5, -.5, -3),))
m, h = p.shot("dashboard", 40, 280, 640, rot=-2.0)
p.card(50, 40, 700, "SPREADSHEET · EXCEL + GOOGLE SHEETS", "Food Forest Planner", "for planning a food forest, one guild at a time", rot=-1.2, big=True)
p.note(730, 320, "62 plants<br>built in", rot=5)
p.note(735, 450, "temperate<br>to tropical", rot=-3)
p.note(60, 905, "pick plants →<br>it does the math", rot=-3)
p.save()

# 2 — My Plan
p = Page("02_my_plan")
p.card(50, 40, 720, "TAB 4 · MY PLAN", "You pick the plants.", "Layer, spacing, zone check, first harvest and cost fill in on their own.", rot=-1.0)
m, h = p.shot("plan", 40, 420, 920, rot=0.6)
p.note(90, 300, "you fill in the<br>yellow columns", rot=-3)
p.arrow((250, 385), m(0.28, 0.06), bend=25)
p.note(690, 300, "the green ones<br>fill themselves in", rot=3)
p.arrow((760, 385), m(0.74, 0.05), bend=-25)
p.circle(m(0.69, 0.55), 62, 165)
p.note(380, 845, "checks every plant against your zone", rot=-1.5, color=RED)
p.save()

# 3 — Guild Builder
p = Page("03_guild_builder")
p.card(50, 40, 700, "TAB 5 · GUILD BUILDER", "Scores each guild out of 5", "and tells you what it's missing.", rot=-1.2)
m, h = p.shot("guild", 40, 340, 920, rot=-0.5)
p.circle(m(0.617, 0.62), 40, 64)
x1, y1 = m(0.66, 0.80); x2, _ = m(0.98, 0.80); p.under(x1, y1 + 6, x2)
p.note(540, 560, "Nut Edge needs a nutrient<br>accumulator + a pest helper.<br>(comfrey + chives<br>would do it)", rot=-2)
p.arrow((680, 552), m(0.78, 0.84), bend=-20)
p.note(70, 600, "1 point each for:", rot=-2)
p.note(90, 655, "· 4 or more layers<br>· a nitrogen fixer<br>· a nutrient accumulator<br>· a pollinator plant<br>· a pest helper", rot=-2)
p.save()

# 4 — Harvest Calendar
p = Page("04_harvest_calendar")
p.card(50, 40, 700, "TAB 6 · HARVEST CALENDAR", "What's ripe, month by month", rot=-1.0)
m, h = p.shot("calendar", 40, 250, 920, rot=0.5)
p.circle(m(0.51, 0.55), 80, 205)
p.circle(m(0.95, 0.55), 52, 205)
p.note(150, 735, "nothing from Nov–Mar in this sample plan.<br>Good to know <u>before</u> you plant.", rot=-1.5, color=RED)
p.note(150, 860, "each row comes straight from your plan.", rot=-1, cls="s")
p.save()

# 5 — Species Library
p = Page("05_species_library")
p.card(50, 40, 700, "TAB 8 · SPECIES LIBRARY", "62 plants, cold to tropical", "Chestnuts and currants to breadfruit and taro.", rot=-1.2)
m, h = p.shot("library", 60, 330, 860, rot=-0.6)
p.circle(m(0.95, 0.07), 52, 30)
p.note(720, 245, "filter by your zone", rot=3)
p.arrow((830, 290), m(0.93, 0.03), bend=-15)
p.note(90, 820, "+ blank rows at the bottom for your own plants", rot=-2)
p.save()

# 6 — Timeline
p = Page("06_timeline")
p.card(50, 40, 720, "TAB 7 · TIMELINE", "When it starts producing", "From your planting years and each plant's years to first harvest.", rot=-1.0)
m, h = p.shot("timeline", 50, 380, 900, rot=0.7)
p.note(250, 300, "most of the sample plan is bearing by year 4", rot=-2)
p.arrow((450, 345), m(0.385, 0.36), bend=20)
p.note(110, 830, "it also adds up what you spend<br>on planting each year.", rot=-1.5, cls="s")
p.save()

# 7 — Dashboard
p = Page("07_dashboard")
p.card(50, 40, 700, "TAB 3 · DASHBOARD", "The whole plan on one page", rot=-1.2)
m, h = p.shot("dashboard", 50, 330, 900, rot=-0.5)
p.circle(m(0.757, 0.105), 70, 46)
p.note(730, 175, "warns you if a<br>plant won't survive<br>your zone", rot=3, cls="s")
p.circle(m(0.597, 0.105), 70, 46, color=INK)
p.note(80, 205, "canopy coverage, so you<br>don't overplant the trees", rot=-2, cls="s")
p.arrow((380, 278), m(0.56, 0.06), bend=25)
p.note(90, 880, "it all updates as you change your plan.", rot=-1.5, cls="s")
p.save()

# 8 — About
cli = open(os.path.join(HERE, 'agro_map_output.txt')).read().rstrip()
p = Page("08_about")
p.card(50, 40, 900, "A NOTE FROM THE MAKER", "Why I made this",
       "I've been writing a small open-source tool for agroforestry design. It runs in a terminal, which isn't for everyone.<br><br>"
       "This spreadsheet grew out of that project. You pick plants, group them into guilds, and it works out zones, spacing, harvest months and cost.", rot=-0.8)
cmd = "$ agro map 40 20 --row Avocado@8 \\\n    --row Banana+Coffee@3 --row-spacing 4 --edge 1 --stagger"
p.raw(f'<div class="term" style="left:70px;top:370px;transform:rotate(1.2deg)"><span class="c">{H.escape(cmd)}</span>\n{H.escape(cli)}</div>')
p.raw('<div class="tape" style="left:30px;top:372px;transform:rotate(-4deg)"></div>')
p.note(680, 440, "the original<br>(terminal version)", rot=4)
p.arrow((700, 535), (630, 600), bend=-15)
p.note(680, 800, "questions?<br>just message me :)", rot=-3)
p.save()
print("ok")
