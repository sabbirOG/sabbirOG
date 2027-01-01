"""Builds assets/banner.svg: a pixel-art space scene that matches the pixel avatar.
Run: python assets/banner.py   (needs Pillow for the logo)
"""
import base64, math, random
from pathlib import Path
from PIL import Image

HERE = Path(__file__).parent
rng = random.Random(7)
W, H = 1000, 280
NAVY, PEACH, CREAM, SHADE, HAIR = "#121a2b", "#e8a27c", "#fde7c8", "#c97b5a", "#0d0d10"

# white logo, same shape as before
logo = Image.open(HERE / "logo.png").convert("RGBA")
white = Image.new("RGBA", logo.size, (255, 255, 255, 0))
white.putalpha(logo.split()[3])
white.save(HERE / "logo-white.png")
logo_b64 = base64.b64encode((HERE / "logo-white.png").read_bytes()).decode()


def px(x, y, s, fill, cls="", delay=0.0, extra=""):
    c = f' class="{cls}" style="animation-delay:{delay:.2f}s"' if cls else ""
    return f'<rect{c} x="{x:.0f}" y="{y:.0f}" width="{s}" height="{s}" fill="{fill}"{extra}/>'


# pixel stars
stars = []
for _ in range(90):
    stars.append(px(rng.randint(0, W // 4) * 4, rng.randint(0, 60) * 4, 4, rng.choice(["#fde7c8", "#e8a27c", "#ffffff"]), "tw", rng.uniform(0, 3)))
stars = "".join(stars)

# pixel galaxy: two spiral arms
GX, GY = 640, 140
gal = []
for arm in range(2):
    for i in range(340):
        t = i / 340
        ang = t * 4.2 * math.pi + arm * math.pi
        rad = 8 + t * 110
        x = GX + rad * math.cos(ang) + rng.gauss(0, 5 * (0.3 + t))
        y = GY + rad * math.sin(ang) * 0.45 + rng.gauss(0, 3 * (0.3 + t))
        col = rng.choice([CREAM, PEACH, "#ffffff"]) if t < 0.6 else rng.choice([PEACH, "#6b7a99"])
        gal.append(px(round(x / 4) * 4, round(y / 4) * 4, 4, col, extra=f' opacity="{max(0.25, 0.95 - t * 0.6):.2f}"'))
galaxy = "".join(gal) + px(GX - 8, GY - 8, 16, CREAM, extra=' opacity=".9"')

# pixel moon (circle made of blocks)
MX, MY, MR, B = 846, 96, 10, 6  # centre (px) radius (blocks) block size
moon = []
for j in range(-MR, MR + 1):
    for i in range(-MR, MR + 1):
        if i * i + j * j <= MR * MR:
            shade = CREAM if (i + j) < 2 else (PEACH if (i + j) < 9 else SHADE)
            moon.append(px(MX + i * B - B / 2, MY + j * B - B / 2, B, shade))
for cx, cy, r in [(-3, -2, 2), (3, 2, 1), (-1, 4, 1)]:
    for j in range(-r, r + 1):
        for i in range(-r, r + 1):
            if i * i + j * j <= r * r:
                moon.append(px(MX + (cx + i) * B - B / 2, MY + (cy + j) * B - B / 2, B, "#b06a4a", extra=' opacity=".6"'))
moon = "".join(moon)

# pixel astronaut sprite (11 x 11 blocks)
SPRITE = [
    "...WWWWW...",
    "..WWVVVWW..",
    "..WVVVVVW..",
    "..WWVVVWW..",
    "...WWWWW...",
    "..BSSOSSB..",
    ".BBSSOSSBB.",
    ".BSSSSSSSB.",
    "..SS...SS..",
    "..SS...SS..",
    ".SSS...SSS.",
]
COL = {"W": "#f5f5f5", "V": "#1e2a44", "S": "#d9e2ec", "B": "#7d8ba6", "O": PEACH}


def astronaut(x, y, s, delay, dur, flip):
    cells = []
    for r, row in enumerate(SPRITE):
        for c, ch in enumerate(row):
            if ch != ".":
                cx = (c if flip > 0 else len(row) - 1 - c)
                cells.append(px(cx * s, r * s, s, COL[ch]))
    return (
        f'<g transform="translate({x} {y})"><g class="float" style="animation-delay:{delay}s;animation-duration:{dur}s">'
        + "".join(cells) + "</g></g>"
    )


astronauts = astronaut(420, 30, 4, 0, 9, 1) + astronaut(540, 190, 3, 2.5, 12, -1)

# pixel UFO (flies into the moon)
UFO = (
    px(-10, -6, 4, "#fde7c8") + px(-6, -10, 4, "#e8a27c") + px(2, -10, 4, "#e8a27c") + px(-2, -14, 4, "#fde7c8")
    + px(-22, -2, 4, "#7d8ba6") + px(-18, -2, 4, "#d9e2ec") + px(-14, -2, 4, "#d9e2ec") + px(-10, -2, 4, "#d9e2ec")
    + px(-6, -2, 4, "#d9e2ec") + px(-2, -2, 4, "#d9e2ec") + px(2, -2, 4, "#d9e2ec") + px(6, -2, 4, "#d9e2ec")
    + px(10, -2, 4, "#d9e2ec") + px(14, -2, 4, "#7d8ba6") + px(-14, 2, 4, PEACH) + px(-2, 2, 4, PEACH) + px(10, 2, 4, PEACH)
)
burst = "".join(
    f'<rect class="spark" x="-2" y="-2" width="4" height="4" fill="{c}" style="--dx:{dx}px;--dy:{dy}px"/>'
    for dx, dy, c in [(-40,-30,PEACH),(-12,-44,CREAM),(16,-40,PEACH),(40,-20,CREAM),(46,8,PEACH),(28,30,CREAM),(-4,36,PEACH),(-36,26,CREAM),(-50,-4,PEACH),(-20,-22,CREAM)]
)

svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="Sabbir Ahmed, software engineer. Pixel-art space scene: a UFO crashes into the moon.">
<defs>
  <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0b1020"/><stop offset="1" stop-color="{NAVY}"/></linearGradient>
  <clipPath id="frame"><rect width="{W}" height="{H}" rx="14"/></clipPath>
</defs>
<style>
.tw{{animation:tw 3s steps(2,end) infinite}}
@keyframes tw{{0%,100%{{opacity:.25}}50%{{opacity:1}}}}
.float{{animation:float 9s ease-in-out infinite alternate}}
@keyframes float{{from{{transform:translate(-10px,6px)}}to{{transform:translate(12px,-8px)}}}}
.ufo{{animation:fly 6s steps(14,end) infinite}}
@keyframes fly{{0%{{transform:translate(-60px,40px);opacity:0}}2%{{opacity:1}}44%{{transform:translate({MX - 52}px,{MY}px);opacity:1}}45%,100%{{transform:translate({MX - 52}px,{MY}px);opacity:0}}}}
.flash{{animation:flash 6s steps(2,end) infinite}}
@keyframes flash{{0%,44%{{opacity:0}}45%{{opacity:1}}52%,100%{{opacity:0}}}}
.spark{{animation:spark 6s steps(6,end) infinite}}
@keyframes spark{{0%,44%{{opacity:0;transform:translate(0,0)}}45%{{opacity:1;transform:translate(0,0)}}62%{{opacity:0;transform:translate(var(--dx),var(--dy))}}100%{{opacity:0}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.ufo,.flash,.spark{{opacity:0}}}}
</style>
<g clip-path="url(#frame)" shape-rendering="crispEdges">
  <rect width="{W}" height="{H}" fill="url(#sky)"/>
  {stars}
  {galaxy}
  {moon}
  {astronauts}
  <g transform="translate({MX - 52} {MY})"><g class="flash">{px(-26, -20, 48, PEACH, extra=' opacity=".35"')}</g></g>
  <g transform="translate({MX - 52} {MY})">{burst}</g>
  <g class="ufo">{UFO}</g>
</g>
<image href="data:image/png;base64,{logo_b64}" x="64" y="44" width="46" height="34"/>
<text x="64" y="140" font-family="Segoe UI, Arial, sans-serif" font-weight="800" font-size="54" fill="#ffffff" letter-spacing="2">SABBIR AHMED</text>
<text x="66" y="172" font-family="Segoe UI, Arial, sans-serif" font-size="15" fill="{PEACH}" letter-spacing="6">SOFTWARE ENGINEER</text>
</svg>"""
(HERE / "banner.svg").write_text(svg, encoding="utf-8")
print("banner written")
