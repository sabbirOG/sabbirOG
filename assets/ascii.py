"""Builds assets/ascii-portrait.svg: your photo drawn with text characters.

Run: python assets/ascii.py   (needs Pillow)
"""
from pathlib import Path
from PIL import Image, ImageFilter, ImageOps

HERE = Path(__file__).parent
COLS = 84          # characters across
CW = 6.6           # width of one character cell, px
LH = 10.5          # line height, px
RAMP = " .:-=+*01#@"  # dark to bright

img = ImageOps.grayscale(Image.open(HERE / "avatar.jpg"))
img = ImageOps.autocontrast(img, cutoff=0.5).filter(ImageFilter.UnsharpMask(3, 80, 2))
rows = round(COLS * img.height / img.width * 0.5)  # characters are about twice as tall as wide
img = img.resize((COLS, rows), Image.LANCZOS)


def colour(v):
    if v > 0.72:
        return "#f0fff7"
    if v > 0.45:
        return "#6ee7b7"
    return "#1f9d72"


W = 640
X0 = (W - COLS * CW) / 2
Y0 = 70
H = Y0 + rows * LH + 30
lines = []
for y in range(rows):
    spans = []
    for x in range(COLS):
        p = img.getpixel((x, y)) / 255
        v = p ** 0.7
        ch = RAMP[min(int(v * len(RAMP)), len(RAMP) - 1)]
        if ch == " ":
            spans.append(" ")
        else:
            spans.append(f'<tspan fill="{colour(v)}">{ch}</tspan>')
    lines.append(
        f'<text class="row" style="animation-delay:{y * 0.02:.2f}s" x="{X0:.1f}" y="{Y0 + y * LH:.1f}" '
        f'textLength="{COLS * CW:.1f}" lengthAdjust="spacing">{"".join(spans)}</text>'
    )

svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H:.0f}" role="img" aria-label="Text-character portrait of Sabbir Ahmed">
<defs><linearGradient id="scan" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6ee7b7" stop-opacity="0"/><stop offset="1" stop-color="#6ee7b7" stop-opacity=".25"/></linearGradient></defs>
<style>
text{{font-family:Consolas,'Cascadia Mono','Courier New',monospace;font-size:10px;white-space:pre}}
.row{{animation:in .4s ease-out both}}@keyframes in{{from{{opacity:0}}}}
.scan{{animation:scan 4.5s linear infinite}}@keyframes scan{{from{{transform:translateY(0)}}to{{transform:translateY({rows * LH + 20:.0f}px)}}}}
@media (prefers-reduced-motion:reduce){{.row{{animation:none}}.scan{{display:none}}}}
</style>
<rect width="{W}" height="{H:.0f}" rx="14" fill="#05080d"/>
<text x="{W / 2}" y="40" text-anchor="middle" fill="#6ee7b7" style="font-size:13px;letter-spacing:4px">SABBIR.EXE // PORTRAIT</text>
{chr(10).join(lines)}
<rect class="scan" x="{X0:.1f}" y="{Y0 - 20}" width="{COLS * CW:.1f}" height="20" fill="url(#scan)"/>
</svg>"""
(HERE / "ascii-portrait.svg").write_text(svg, encoding="utf-8")
