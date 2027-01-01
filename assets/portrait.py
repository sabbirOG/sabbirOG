"""Turns assets/avatar.jpg into the animated dot portrait: python assets/portrait.py (needs Pillow)."""
from pathlib import Path
from PIL import Image, ImageFilter, ImageOps

HERE = Path(__file__).parent
N, STEP, X0, Y0 = 80, 4.5, 140, 40  # dots per side, spacing, top-left corner

img = ImageOps.grayscale(Image.open(HERE / "avatar.jpg"))
img = ImageOps.autocontrast(img, cutoff=0.5).filter(ImageFilter.UnsharpMask(3, 60, 2))
img = img.resize((N, N), Image.LANCZOS)

COLORS = ["#27385c", "#3c5684", "#5a7bb0", "#84a3d1", "#b4c8e8", "#e6d3bd", "#fff1dc"]
rows = []
for y in range(N):
    dots = ""
    for x in range(N):
        v = (img.getpixel((x, y)) / 255) ** 0.62
        level = min(int(v * len(COLORS)), len(COLORS) - 1)
        if v > 0.05:
            r = 0.7 + 1.35 * v
            dots += f'<circle cx="{X0 + x * STEP + 2.25}" cy="{Y0 + y * STEP + 2.25}" r="{r:.2f}" fill="{COLORS[level]}"/>'
    rows.append(f'<g class="row" style="animation-delay:{y * 0.025:.3f}s">{dots}</g>')

CX, CY = 320, 220
svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 440" role="img" aria-label="Pixel portrait of Sabbir Ahmed">
<defs><pattern id="grid" width="22" height="22" patternUnits="userSpaceOnUse"><path d="M22 0H0V22" fill="none" stroke="#3b5bdb" stroke-opacity=".13"/></pattern>
<linearGradient id="scan" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#7aa2ff" stop-opacity="0"/><stop offset="1" stop-color="#7aa2ff" stop-opacity=".35"/></linearGradient></defs>
<style>
.row{{animation:in .5s ease-out both}}@keyframes in{{from{{opacity:0}}}}
.ring{{transform-origin:{CX}px {CY}px;animation:spin 30s linear infinite}}.rev{{animation-duration:45s;animation-direction:reverse}}@keyframes spin{{to{{transform:rotate(360deg)}}}}
.scan{{animation:scan 5s linear infinite}}@keyframes scan{{from{{transform:translateY(0)}}to{{transform:translateY(360px)}}}}
@media (prefers-reduced-motion:reduce){{.row,.ring,.scan{{animation:none}}.scan{{display:none}}}}
</style>
<rect width="640" height="440" rx="14" fill="#070b16"/><rect width="640" height="440" rx="14" fill="url(#grid)"/>
<circle class="ring" cx="{CX}" cy="{CY}" r="208" fill="none" stroke="#5c7cfa" stroke-opacity=".7" stroke-width="1.5" stroke-dasharray="240 40 90 60 160 80"/>
<circle class="ring rev" cx="{CX}" cy="{CY}" r="196" fill="none" stroke="#5c7cfa" stroke-opacity=".35" stroke-dasharray="3 9"/>
{"".join(rows)}
<rect class="scan" x="{X0}" y="{Y0 - 26}" width="{N * STEP:.0f}" height="26" fill="url(#scan)"/>
</svg>"""
(HERE / "portrait.svg").write_text(svg, encoding="utf-8")
