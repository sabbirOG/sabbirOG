"""Builds assets/ascii-portrait.svg: your photo drawn with text characters.

Run: python assets/ascii.py   (needs Pillow)
"""
from pathlib import Path
from PIL import Image, ImageFilter, ImageOps

HERE = Path(__file__).parent
COLS = 64          # characters across
CW = 5.4           # width of one character cell, px
LH = 6.2           # line height, px (tight rows, so the circle stays round)
RAMP = " .:-=+*01#@"  # dark to bright

img = ImageOps.grayscale(Image.open(HERE / "full-photo.jpg"))
img = ImageOps.autocontrast(img, cutoff=0.5).filter(ImageFilter.UnsharpMask(3, 80, 2))
rows = round(COLS * img.height / img.width * 0.5)  # characters are about twice as tall as wide
img = img.resize((COLS, rows), Image.LANCZOS)


def colour(v):
    if v > 0.72:
        return "#f0fff7"
    if v > 0.45:
        return "#6ee7b7"
    return "#1f9d72"


SIZE = 340          # whole round badge, px
R = SIZE / 2
CX = CY = R
ROWS_PX = rows * LH
X0 = (SIZE - COLS * CW) / 2
Y0 = (SIZE - ROWS_PX) / 2 + LH
lines = []
for y in range(rows):
    spans = []
    for x in range(COLS):
        cx = X0 + x * CW + CW / 2
        cy = Y0 + y * LH - LH / 2
        if (cx - CX) ** 2 + (cy - CY) ** 2 > (R - 10) ** 2:
            spans.append(" ")
            continue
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

svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {SIZE} {SIZE}" role="img" aria-label="Text-character portrait of Sabbir Ahmed">
<defs><linearGradient id="scan" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6ee7b7" stop-opacity="0"/><stop offset="1" stop-color="#6ee7b7" stop-opacity=".25"/></linearGradient></defs>
<style>
text{{font-family:Consolas,'Cascadia Mono','Courier New',monospace;font-size:6.6px;white-space:pre}}
.row{{animation:in .4s ease-out both}}@keyframes in{{from{{opacity:0}}}}
.scan{{animation:scan 4s linear infinite}}@keyframes scan{{from{{transform:translateY(0)}}to{{transform:translateY({ROWS_PX + 10:.0f}px)}}}}
@media (prefers-reduced-motion:reduce){{.row{{animation:none}}.scan{{display:none}}}}
</style>
<circle cx="{CX}" cy="{CY}" r="{R - 2}" fill="#05080d" stroke="#6ee7b7" stroke-opacity=".5" stroke-width="2"/>
<circle cx="{CX}" cy="{CY}" r="{R - 12}" fill="none" stroke="#6ee7b7" stroke-opacity=".18" stroke-dasharray="2 6"/>
{chr(10).join(lines)}
<rect class="scan" x="{X0:.1f}" y="{Y0 - 10:.1f}" width="{COLS * CW:.1f}" height="10" fill="url(#scan)"/>
</svg>"""
(HERE / "ascii-portrait.svg").write_text(svg, encoding="utf-8")
