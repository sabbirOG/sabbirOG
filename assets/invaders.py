"""Builds assets/invaders.svg: a ship shoots the letters of SABBIR out of a green grid.

Run: python assets/invaders.py  (no extra packages needed)
"""
from pathlib import Path

HERE = Path(__file__).parent
FONT = {
    "S": ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "B": ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    "I": ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
}
WORD = "SABBIR"
COLS, ROWS, P, S = 50, 16, 18, 14  # grid size, pitch and square size (px)
OX, OY = 7, 5                      # where the word starts on the grid
W, H = COLS * P, ROWS * P + 30
LOOP = 9.0                         # seconds per full loop

cells = {}  # column -> list of rows that hold a lit square
x = OX
for ch in WORD:
    for r, line in enumerate(FONT[ch]):
        for c, bit in enumerate(line):
            if bit == "1":
                cells.setdefault(x + c, []).append(OY + r)
    x += 6

cols = sorted(cells)
first, last = 8, 84  # percent of the loop during which the ship sweeps across
step = (last - first) / max(1, len(cols) - 1)
times = {c: first + i * step for i, c in enumerate(cols)}
centre = lambda c: c * P + S / 2 + 2
ship_y = ROWS * P + 8

css = []
# squares: each column's squares vanish when its shot lands, then come back for the next loop
for c in cols:
    t = times[c]
    css.append(
        f"@keyframes k{c}{{0%,{t - 0.1:.2f}%{{opacity:1}}{t + 0.6:.2f}%,90%{{opacity:0}}93%,100%{{opacity:1}}}}"
    )
    css.append(f".k{c}{{animation:k{c} {LOOP}s linear infinite}}")
    # bullet: rises from the ship to the top of the word
    css.append(
        f"@keyframes b{c}{{0%,{t - 0.3:.2f}%{{opacity:0;transform:translateY(0)}}{t:.2f}%{{opacity:1;transform:translateY(0)}}"
        f"{t + 2.6:.2f}%{{opacity:1;transform:translateY(-{ship_y - OY * P - 4}px)}}{t + 2.8:.2f}%,100%{{opacity:0}}}}"
    )
    css.append(f".b{c}{{animation:b{c} {LOOP}s linear infinite;transform-box:view-box}}")

# ship: slides to each column in turn, then rests
stops = [f"{first - 4:.2f}%{{transform:translateX({centre(cols[0]) - 12:.1f}px)}}"]
for c in cols:
    stops.append(f"{times[c]:.2f}%{{transform:translateX({centre(c) - 12:.1f}px)}}")
stops.append(f"90%{{transform:translateX({centre(cols[-1]) - 12:.1f}px)}}")
stops.append(f"100%{{transform:translateX({centre(cols[0]) - 12:.1f}px)}}")
css.append("@keyframes ship{" + "".join(stops) + "}")
css.append(f".ship{{animation:ship {LOOP}s linear infinite}}")
css.append("@keyframes flick{0%,100%{transform:scaleY(1)}50%{transform:scaleY(.6)}}")
css.append(".flame{transform-box:fill-box;transform-origin:top;animation:flick .25s ease-in-out infinite}")

squares = []
for c in cols:
    for r in cells[c]:
        squares.append(
            f'<rect class="k{c}" x="{c * P + 2}" y="{r * P + 2}" width="{S}" height="{S}" rx="3" fill="#39d353"/>'
        )
bullets = "".join(
    f'<rect class="b{c}" x="{centre(c) - 1.5:.1f}" y="{ship_y - 8}" width="3" height="10" rx="1.5" fill="#fde047"/>'
    for c in cols
)
stars = "".join(
    f'<circle cx="{(i * 97) % W}" cy="{(i * 53) % (H - 40)}" r="{0.8 + (i % 3) * 0.4:.1f}" fill="#fff" opacity=".35"/>'
    for i in range(46)
)
ship = (
    f'<g class="ship"><g transform="translate(0 {ship_y})">'
    '<path d="M0 -15 L3 -5 L5 -1 L13 5 L13 10 L6 8 L3 11 L-3 11 L-6 8 L-13 10 L-13 5 L-5 -1 L-3 -5 Z" fill="#60a5fa" stroke="#dbeafe" stroke-width="1" stroke-linejoin="round"/>'
    '<ellipse cx="0" cy="-5" rx="2.6" ry="3.6" fill="#bae6fd"/>'
    '<path class="flame" d="M-2.5 11 L0 19 L2.5 11 Z" fill="#fb923c"/>'
    "</g></g>"
)

svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="Animated space invaders shooting out the letters of SABBIR from a contribution grid">
<style>
{chr(10).join(css)}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
<rect width="{W}" height="{H}" rx="10" fill="#0d1117"/>
{stars}
{''.join(squares)}
{bullets}
{ship}
</svg>"""
(HERE / "invaders.svg").write_text(svg, encoding="utf-8")
print(len(cols), "columns,", len(squares), "squares")
