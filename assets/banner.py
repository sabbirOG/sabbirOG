"""Builds assets/banner.svg: pixel-art space scene. A rocket hits the Earth, which cracks and throws lava.
Run: python assets/banner.py   (needs Pillow for the logo)
"""
import base64, math, random
from pathlib import Path
from PIL import Image

HERE = Path(__file__).parent
rng = random.Random(7)
W, H = 1000, 280
NAVY, PEACH, CREAM = "#121a2b", "#e8a27c", "#fde7c8"
LAVA, LAVA_HOT, SMOKE = "#ff7a1a", "#fde047", "#d6d3d1"

logo = Image.open(HERE / "logo.png").convert("RGBA")
white = Image.new("RGBA", logo.size, (255, 255, 255, 0))
white.putalpha(logo.split()[3])
white.save(HERE / "logo-white.png")
logo_b64 = base64.b64encode((HERE / "logo-white.png").read_bytes()).decode()


def px(x, y, s, fill, cls="", delay=0.0, extra=""):
    c = f' class="{cls}" style="animation-delay:{delay:.2f}s"' if cls else ""
    return f'<rect{c} x="{x:.0f}" y="{y:.0f}" width="{s}" height="{s}" fill="{fill}"{extra}/>'


# pixel stars
stars = "".join(
    px(rng.randint(0, W // 4) * 4, rng.randint(0, 60) * 4, 4, rng.choice([CREAM, PEACH, "#ffffff"]), "tw", rng.uniform(0, 3))
    for _ in range(90)
)

# pixel galaxy: two spiral arms, pre-drawn as frames so it spins with crisp pixels
GX, GY = 640, 140
FRAMES, SPIN = 24, 6.0  # half a turn (the two arms match) every SPIN seconds
arm_points = []
for i in range(260):
    t = i / 260
    col = rng.choice([CREAM, PEACH, "#ffffff"]) if t < 0.6 else rng.choice([PEACH, "#6b7a99"])
    arm_points.append((
        t * 4.2 * math.pi, 8 + t * 110,
        rng.gauss(0, 5 * (0.3 + t)), rng.gauss(0, 5 * (0.3 + t)),
        col, round(max(0.25, 0.95 - t * 0.6), 1),
    ))

def galaxy_frame(turn):
    layers = {}
    for arm in (0, math.pi):
        for ang, rad, jx, jy, col, op in arm_points:
            u = rad * math.cos(ang) + jx
            v = rad * math.sin(ang) + jy
            c, n = math.cos(turn + arm), math.sin(turn + arm)
            x = round((GX + u * c - v * n) / 4) * 4
            y = round((GY + (u * n + v * c) * 0.45) / 4) * 4
            layers.setdefault((col, op), set()).add((x, y))
    return "".join(
        f'<path fill="{col}" opacity="{op}" d="' + "".join(f"M{x} {y}h4v4h-4z" for x, y in sorted(pts)) + '"/>'
        for (col, op), pts in layers.items()
    )

galaxy = "".join(
    f'<g class="gf{" gf0" if k == 0 else ""}" style="animation-delay:-{((FRAMES - k) % FRAMES) * SPIN / FRAMES:.3f}s">'
    + galaxy_frame(math.pi * k / FRAMES) + "</g>"
    for k in range(FRAMES)
) + px(GX - 8, GY - 8, 16, CREAM, extra=' opacity=".9"')

# pixel Earth
MX, MY, MR, B = 846, 96, 10, 6
OCEAN, OCEAN_D, LAND, LAND_D, DESERT, CLOUD = "#2f6fdb", "#1e4fa8", "#3fae5a", "#2a7d40", "#9a6b3f", "#ffffff"
LANDS = [(-4, -3, 3), (1, 1, 3), (-5, 4, 2), (4, -5, 2), (5, 4, 2), (-1, -6, 1)]
CLOUDS = [(-2, -1, 2), (4, 3, 1), (-6, 2, 1), (2, -6, 1)]
# the Earth breaks into irregular shards (nearest-seed regions of the disk)
IX, IY = MX - MR * B - 4, MY  # impact point on the left edge
seeds = []
while len(seeds) < 11:
    sx, sy = rng.uniform(-MR, MR), rng.uniform(-MR, MR)
    if sx * sx + sy * sy < (MR - 1) ** 2:
        seeds.append((sx, sy))
shard_px = [[] for _ in seeds]
for j in range(-MR, MR + 1):
    for i in range(-MR, MR + 1):
        if i * i + j * j > MR * MR:
            continue
        k = min(range(len(seeds)), key=lambda n: (seeds[n][0] - i) ** 2 + (seeds[n][1] - j) ** 2)
        edge = (i * i + j * j) > (MR - 1.5) ** 2
        col = OCEAN_D if edge else OCEAN
        for lx, ly, lr in LANDS:
            if (i - lx) ** 2 + (j - ly) ** 2 <= lr * lr:
                col = DESERT if (i + j) % 5 == 0 else (LAND_D if edge else LAND)
        for cx, cy, cr in CLOUDS:
            if (i - cx) ** 2 + (j - cy) ** 2 <= cr * cr:
                col = CLOUD
        shard_px[k].append(px(MX + i * B - B / 2, MY + j * B - B / 2, B, col))
parts = []
for k, cells in enumerate(shard_px):
    if not cells:
        continue
    sx, sy = seeds[k]
    cxp, cyp = MX + sx * B, MY + sy * B
    dx, dy = cxp - IX, cyp - IY
    d = math.hypot(dx, dy) or 1
    push = rng.uniform(46, 78)
    tx, ty = dx / d * push + rng.uniform(-8, 8), dy / d * push + rng.uniform(-8, 8)
    rot = rng.uniform(-40, 40)
    parts.append(f'<g class="shard" style="--tx:{tx:.1f}px;--ty:{ty:.1f}px;--rot:{rot:.1f}deg">' + "".join(cells) + "</g>")
earth = "".join(parts)

# glowing cracks across the Earth, visible after impact
cracks = (
    f'<path class="crack" d="M{MX - 30} {MY - 20} L{MX - 12} {MY - 6} L{MX - 22} {MY + 8} L{MX - 4} {MY + 18} L{MX - 14} {MY + 34}" '
    f'fill="none" stroke="{LAVA}" stroke-width="3" stroke-linejoin="miter" filter="url(#glow)"/>'
    f'<path class="crack" d="M{MX + 6} {MY - 26} L{MX + 14} {MY - 10} L{MX + 4} {MY + 2} L{MX + 18} {MY + 14} L{MX + 8} {MY + 30}" '
    f'fill="none" stroke="{LAVA_HOT}" stroke-width="2" stroke-linejoin="miter" filter="url(#glow)"/>'
)

# pixel rocket (nose to the right), 12 x 8 blocks of 4px
ROCKET = [
    "....KK......",
    "...KWWK.....",
    "..KWWWWKKKK.",
    "KKWWRWWWWWWK",
    "KKWWWWWWWWWK",
    "..KWWWWKKKK.",
    "...KWWK.....",
    "....KK......",
]
RCOL = {"K": "#0b1020", "W": "#e5e7eb", "R": "#ef4444"}
RS = 4
rocket_cells = []
for r, row in enumerate(ROCKET):
    for c, ch in enumerate(row):
        if ch != ".":
            rocket_cells.append(px(c * RS, r * RS, RS, RCOL[ch]))
# flame trail behind the rocket (left side)
flame = px(-8, 12, 8, LAVA, "flame") + px(-16, 16, 8, LAVA_HOT, "flame", 0.1) + px(-8, 20, 8, LAVA, "flame", 0.2)
ROCKET_SVG = f'<g class="rocket">{flame}{"".join(rocket_cells)}</g>'

# impact burst and lava that falls back down
IX, IY = MX - MR * B - 4, MY  # left edge of the Earth
burst = "".join(
    f'<rect class="spark" x="-3" y="-3" width="6" height="6" fill="{c}" style="--dx:{dx}px;--dy:{dy}px"/>'
    for dx, dy, c in [(-44,-36,LAVA),(-16,-52,LAVA_HOT),(18,-48,LAVA),(46,-22,LAVA_HOT),(54,10,LAVA),(30,40,LAVA_HOT),(-6,50,LAVA),(-40,34,LAVA_HOT),(-58,-6,LAVA),(-26,-22,LAVA_HOT)]
)
lava = "".join(
    f'<rect class="lava" x="-3" y="-3" width="6" height="6" fill="{c}" style="--dx:{dx}px;--dy:{dy}px;--fall:{fall}px"/>'
    for dx, dy, fall, c in [
        (-30,-20,110,LAVA),(-10,-36,140,LAVA_HOT),(14,-30,120,LAVA),(34,-10,100,LAVA_HOT),(44,10,130,LAVA),
        (-44,4,95,LAVA_HOT),(6,-52,160,LAVA),(26,-44,150,LAVA_HOT),(-20,24,120,LAVA),(38,30,110,LAVA_HOT),
    ]
)
smoke = "".join(
    f'<circle class="smoke" cx="{dx}" cy="{dy}" r="{r}" fill="{SMOKE}" style="--dx:{dx}px;--dy:{dy}px"/>'
    for dx, dy, r in [(-14,-10,9),(10,-16,12),(30,4,8),(-30,12,7)]
)

# green block grid (like the GitHub shooter): a cannon ship at the bottom shoots each column up
COLX = [470, 500, 530, 560, 590]   # column centres
ROWY = [40, 56, 72, 88, 104]       # block rows
BLOCK = 12
GREEN = "#39d353"
SHIP_UP = [
    "....K....",
    "...KSK...",
    "...KSK...",
    "..KSSSK..",
    ".KSSWSSK.",
    "KKSSSSSKK",
    "K.KKKKK.K",
]
SHCOL = {"K": "#0b1020", "S": "#d9e2ec", "W": "#7dd3fc"}
SS = 4
ship_cells = "".join(
    px(c * SS, r * SS, SS, SHCOL[ch]) for r, row in enumerate(SHIP_UP) for c, ch in enumerate(row) if ch != "."
)
cannon = f'<g transform="translate(0 232)"><g class="cannon">{ship_cells}</g></g>'
blocks = []
for ci, cx in enumerate(COLX):
    for ry in ROWY:
        blocks.append(f'<rect class="kill{ci}" x="{cx - BLOCK // 2}" y="{ry}" width="{BLOCK}" height="{BLOCK}" rx="2" fill="{GREEN}"/>')
shots = "".join(
    f'<rect class="shot{ci}" x="{cx - 2}" y="226" width="4" height="10" fill="#fde047"/>' for ci, cx in enumerate(COLX)
)
fight = ""  # block shooter removed

# 5x7 pixel font for the name and subtitle
FONT = {
    "A": ["01110","10001","10001","11111","10001","10001","10001"],
    "B": ["11110","10001","10001","11110","10001","10001","11110"],
    "D": ["11110","10001","10001","10001","10001","10001","11110"],
    "E": ["11111","10000","10000","11110","10000","10000","11111"],
    "F": ["11111","10000","10000","11110","10000","10000","10000"],
    "G": ["01110","10001","10000","10111","10001","10001","01111"],
    "H": ["10001","10001","10001","11111","10001","10001","10001"],
    "I": ["01110","00100","00100","00100","00100","00100","01110"],
    "M": ["10001","11011","10101","10101","10001","10001","10001"],
    "N": ["10001","11001","10101","10011","10001","10001","10001"],
    "O": ["01110","10001","10001","10001","10001","10001","01110"],
    "R": ["11110","10001","10001","11110","10100","10010","10001"],
    "S": ["01111","10000","10000","01110","00001","00001","11110"],
    "T": ["11111","00100","00100","00100","00100","00100","00100"],
    "W": ["10001","10001","10001","10101","10101","11011","10001"],
    " ": ["00000"] * 7,
}

def pixel_text(text, x, y, block, color, shadow):
    out, cx = [], x
    for ch in text:
        glyph = FONT[ch]
        for r, row in enumerate(glyph):
            for c, bit in enumerate(row):
                if bit == "1":
                    out.append(px(cx + c * block + block, y + r * block + block, block, shadow))
                    out.append(px(cx + c * block, y + r * block, block, color))
        cx += (6 * block) if ch != " " else (3 * block)
    return "".join(out)

def pixel_logo(x, y, cells_w=16, cells_h=12, block=4, color="#ffffff"):
    src = Image.open(HERE / "logo.png").convert("RGBA").split()[3]
    small = src.resize((cells_w, cells_h), Image.BOX)
    out = []
    for r in range(cells_h):
        for c in range(cells_w):
            if small.getpixel((c, r)) > 110:
                out.append(px(x + c * block, y + r * block, block, color))
    return "".join(out)

NAME_SVG = pixel_text("SABBIR AHMED", 64, 112, 7, "#ffffff", "#e8a27c")
SUB_SVG = pixel_text("SOFTWARE ENGINEER", 66, 186, 3, "#e8a27c", "#7c4a2f")
LOGO_SVG = pixel_logo(64, 44)

astronauts = ""

svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="Sabbir Ahmed, software engineer. Pixel-art space scene: a rocket hits the Earth and it bursts with lava.">
<defs>
  <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0b1020"/><stop offset="1" stop-color="{NAVY}"/></linearGradient>
  <filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="2.5" result="b"/><feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <clipPath id="frame"><rect width="{W}" height="{H}" rx="14"/></clipPath>
</defs>
<style>
.tw{{animation:tw 3s steps(2,end) infinite}}
@keyframes tw{{0%,100%{{opacity:.25}}50%{{opacity:1}}}}
.rocket{{animation:fly 6s cubic-bezier(.55,0,.9,.5) infinite}}
@keyframes fly{{0%{{transform:translate(-80px,20px);opacity:0}}3%{{opacity:1}}44%{{transform:translate({IX - 50}px,{MY - 16}px);opacity:1}}45%,100%{{transform:translate({IX - 50}px,{MY - 16}px);opacity:0}}}}
.flame{{animation:flick .2s steps(2,end) infinite}}
@keyframes flick{{0%{{opacity:1}}50%{{opacity:.4}}100%{{opacity:1}}}}
.earth{{animation:shake 6s steps(1,end) infinite}}
@keyframes shake{{0%,43%{{transform:translate(0,0)}}44%{{transform:translate(-5px,3px)}}45%{{transform:translate(5px,-4px)}}46%{{transform:translate(-4px,4px)}}47%,100%{{transform:translate(0,0)}}}}
.shard{{transform-box:fill-box;transform-origin:center;animation:shard 6s ease-out infinite}}
@keyframes shard{{0%,44%{{transform:translate(0,0) rotate(0);opacity:1}}45%{{transform:translate(calc(var(--tx)*.06),calc(var(--ty)*.06)) rotate(calc(var(--rot)*.08))}}62%,90%{{transform:translate(var(--tx),var(--ty)) rotate(var(--rot));opacity:1}}93%,100%{{transform:translate(var(--tx),var(--ty)) rotate(var(--rot));opacity:0}}}}
.core{{animation:core 6s ease-out infinite;opacity:0}}
@keyframes core{{0%,44%{{opacity:0;transform:scale(.3)}}45%{{opacity:1;transform:scale(1.4)}}58%{{opacity:.9;transform:scale(2.2)}}75%,100%{{opacity:0;transform:scale(3)}}}}
.crack{{animation:crack 6s steps(1,end) infinite;opacity:0}}
@keyframes crack{{0%,44%{{opacity:0}}45%,88%{{opacity:1}}94%,100%{{opacity:0}}}}
.bullet{{animation:bullet 6s linear infinite;opacity:0}}
@keyframes bullet{{0%,4%{{opacity:0;transform:translate(0,0)}}5%{{opacity:1;transform:translate(0,0)}}30%{{opacity:1;transform:translate(0,-176px)}}31%,100%{{opacity:0;transform:translate(0,-176px)}}}}
.enemy{{animation:enemy 6s steps(1,end) infinite}}
@keyframes enemy{{0%,31%{{opacity:1}}32%,96%{{opacity:0}}97%,100%{{opacity:1}}}}
.eboom{{animation:eboom 6s ease-out infinite;opacity:0}}
@keyframes eboom{{0%,30%{{opacity:0;transform:translate(0,0)}}31%{{opacity:1;transform:translate(0,0)}}44%{{opacity:0;transform:translate(var(--dx),var(--dy))}}100%{{opacity:0}}}}
.kill0{{animation:kill0 6s steps(1,end) infinite}}
@keyframes kill0{{0%,15%{{opacity:1}}16%,92%{{opacity:0}}93%,100%{{opacity:1}}}}
.shot0{{animation:shot0 6s linear infinite;opacity:0}}
@keyframes shot0{{0%,10%{{opacity:0;transform:translate(0,0)}}10.2%{{opacity:1;transform:translate(0,0)}}15%{{opacity:1;transform:translate(0,-196px)}}15.2%,100%{{opacity:0;transform:translate(0,-196px)}}}}
.kill1{{animation:kill1 6s steps(1,end) infinite}}
@keyframes kill1{{0%,30%{{opacity:1}}31%,92%{{opacity:0}}93%,100%{{opacity:1}}}}
.shot1{{animation:shot1 6s linear infinite;opacity:0}}
@keyframes shot1{{0%,25%{{opacity:0;transform:translate(0,0)}}25.2%{{opacity:1;transform:translate(0,0)}}30%{{opacity:1;transform:translate(0,-196px)}}30.2%,100%{{opacity:0;transform:translate(0,-196px)}}}}
.kill2{{animation:kill2 6s steps(1,end) infinite}}
@keyframes kill2{{0%,45%{{opacity:1}}46%,92%{{opacity:0}}93%,100%{{opacity:1}}}}
.shot2{{animation:shot2 6s linear infinite;opacity:0}}
@keyframes shot2{{0%,40%{{opacity:0;transform:translate(0,0)}}40.2%{{opacity:1;transform:translate(0,0)}}45%{{opacity:1;transform:translate(0,-196px)}}45.2%,100%{{opacity:0;transform:translate(0,-196px)}}}}
.kill3{{animation:kill3 6s steps(1,end) infinite}}
@keyframes kill3{{0%,60%{{opacity:1}}61%,92%{{opacity:0}}93%,100%{{opacity:1}}}}
.shot3{{animation:shot3 6s linear infinite;opacity:0}}
@keyframes shot3{{0%,55%{{opacity:0;transform:translate(0,0)}}55.2%{{opacity:1;transform:translate(0,0)}}60%{{opacity:1;transform:translate(0,-196px)}}60.2%,100%{{opacity:0;transform:translate(0,-196px)}}}}
.kill4{{animation:kill4 6s steps(1,end) infinite}}
@keyframes kill4{{0%,75%{{opacity:1}}76%,92%{{opacity:0}}93%,100%{{opacity:1}}}}
.shot4{{animation:shot4 6s linear infinite;opacity:0}}
@keyframes shot4{{0%,70%{{opacity:0;transform:translate(0,0)}}70.2%{{opacity:1;transform:translate(0,0)}}75%{{opacity:1;transform:translate(0,-196px)}}75.2%,100%{{opacity:0;transform:translate(0,-196px)}}}}
.cannon{{animation:cannon 6s linear infinite}}
@keyframes cannon{{0%{{transform:translateX(452px)}}7%{{transform:translateX(452px)}}22%{{transform:translateX(482px)}}37%{{transform:translateX(512px)}}52%{{transform:translateX(542px)}}67%{{transform:translateX(572px)}}92%{{transform:translateX(452px)}}100%{{transform:translateX(452px)}}}}
.gf{{opacity:0;animation:gf 6s steps(1,end) infinite}}
@keyframes gf{{0%{{opacity:1}}4.1667%,100%{{opacity:0}}}}
.flash{{animation:flash 6s steps(2,end) infinite}}
@keyframes flash{{0%,44%{{opacity:0}}45%{{opacity:1}}52%,100%{{opacity:0}}}}
.spark{{animation:spark 6s steps(6,end) infinite}}
@keyframes spark{{0%,44%{{opacity:0;transform:translate(0,0)}}45%{{opacity:1;transform:translate(0,0)}}60%{{opacity:0;transform:translate(var(--dx),var(--dy))}}100%{{opacity:0}}}}
.lava{{animation:lava 6s ease-in infinite;opacity:0}}
@keyframes lava{{0%,44%{{opacity:0;transform:translate(0,0)}}45%{{opacity:1;transform:translate(0,0)}}60%{{opacity:1;transform:translate(var(--dx),var(--dy))}}88%{{opacity:.9;transform:translate(var(--dx),var(--fall))}}94%,100%{{opacity:0;transform:translate(var(--dx),var(--fall))}}}}
.smoke{{animation:smoke 6s ease-out infinite;opacity:0}}
@keyframes smoke{{0%,45%{{opacity:0;transform:translate(0,0) scale(.5)}}50%{{opacity:.7}}90%{{opacity:0;transform:translate(var(--dx),var(--dy)) scale(2.5)}}100%{{opacity:0}}}}
@media (prefers-reduced-motion:reduce){{.gf0{{opacity:1}}*{{animation:none!important}}.rocket,.flash,.spark,.lava,.smoke,.crack{{opacity:0}}}}
</style>
<g clip-path="url(#frame)" shape-rendering="crispEdges">
  <rect width="{W}" height="{H}" fill="url(#sky)"/>
  {stars}
  {galaxy}
  {fight}
  <g class="earth">{earth}</g>
  <circle class="core" cx="{MX}" cy="{MY}" r="16" fill="{LAVA_HOT}" filter="url(#glow)"/>
  <g transform="translate({IX} {IY})">
    <circle class="flash" cx="0" cy="0" r="26" fill="#fff" opacity="0"/>
    {smoke}
    {burst}
    {lava}
  </g>
  {ROCKET_SVG}
</g>
{LOGO_SVG}
{NAME_SVG}
{SUB_SVG}
</svg>"""
(HERE / "banner.svg").write_text(svg, encoding="utf-8")
print("banner written")
