"""Builds the pixel-style README pieces: link buttons and section headings.
Run: python assets/pixel_ui.py
"""
from pathlib import Path

HERE = Path(__file__).parent
NAVY, PEACH, CREAM, SHADOW = "#121a2b", "#e8a27c", "#fde7c8", "#7c4a2f"
FONT = {
    "A": ["01110","10001","10001","11111","10001","10001","10001"],
    "B": ["11110","10001","10001","11110","10001","10001","11110"],
    "D": ["11110","10001","10001","10001","10001","10001","11110"],
    "E": ["11111","10000","10000","11110","10000","10000","11111"],
    "G": ["01110","10001","10000","10111","10001","10001","01111"],
    "H": ["10001","10001","10001","11111","10001","10001","10001"],
    "I": ["01110","00100","00100","00100","00100","00100","01110"],
    "K": ["10001","10010","10100","11000","10100","10010","10001"],
    "L": ["10000","10000","10000","10000","10000","10000","11111"],
    "M": ["10001","11011","10101","10101","10001","10001","10001"],
    "N": ["10001","11001","10101","10011","10001","10001","10001"],
    "O": ["01110","10001","10001","10001","10001","10001","01110"],
    "R": ["11110","10001","10001","11110","10100","10010","10001"],
    "S": ["01111","10000","10000","01110","00001","00001","11110"],
    "T": ["11111","00100","00100","00100","00100","00100","00100"],
    "U": ["10001","10001","10001","10001","10001","10001","01110"],
    "W": ["10001","10001","10001","10101","10101","11011","10001"],
    "Y": ["10001","10001","01010","00100","00100","00100","00100"],
    ".": ["00000","00000","00000","00000","00000","01100","01100"],
    "/": ["00001","00010","00010","00100","01000","01000","10000"],
    " ": ["00000"] * 7,
}

def cells(text, x, y, block, color, shadow=None):
    out = []
    cx = x
    for ch in text:
        for r, row in enumerate(FONT.get(ch.upper(), FONT[" "])):
            for c, bit in enumerate(row):
                if bit == "1":
                    if shadow:
                        out.append(f'<rect x="{cx + c*block + block:.0f}" y="{y + r*block + block:.0f}" width="{block}" height="{block}" fill="{shadow}"/>')
                    out.append(f'<rect x="{cx + c*block:.0f}" y="{y + r*block:.0f}" width="{block}" height="{block}" fill="{color}"/>')
        cx += 6 * block
    return "".join(out), cx - x

def button(name, label, value, url_text, out_file):
    lw = 6 * 3 * len(label) + 12
    body, vw = cells(value, 0, 0, 3, "#ffffff")
    width = 36 + 6 * 3 * len(label) + 6 * 3 * len(value) + 10
    height = 60
    lab, _ = cells(label, 14, 22, 3, PEACH)
    val, _ = cells(value, 14 + 6 * 3 * len(label) + 14, 22, 3, "#ffffff", SHADOW)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" aria-label="{url_text}">'
           f'<rect x="3" y="3" width="{width - 6}" height="{height - 6}" fill="{NAVY}" stroke="{PEACH}" stroke-width="4"/>'
           f'<rect x="3" y="3" width="{width - 6}" height="6" fill="{PEACH}" opacity=".5"/>'
           f'<g shape-rendering="crispEdges">{lab}{val}</g></svg>')
    (HERE / out_file).write_text(svg, encoding="utf-8")

def heading(text, out_file):
    block = 7
    body, w = cells(text, 0, 0, block, CREAM, SHADOW)
    width, height = w + 60, 7 * block + 34
    body, _ = cells(text, 30, 17, block, CREAM, SHADOW)
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" aria-label="{text.title()}">'
           f'<g shape-rendering="crispEdges">{body}</g>'
           f'<rect x="30" y="{height - 6}" width="{w}" height="4" fill="{PEACH}"/></svg>')
    (HERE / out_file).write_text(svg, encoding="utf-8")

button("website", "WEB", "SABBIRAHMED.ME", "Website: sabbirahmed.me", "btn-website.svg")
button("linkedin", "LINKEDIN", "CONNECT", "LinkedIn", "btn-linkedin.svg")
heading("ABOUT ME", "head-about.svg")
heading("TECH STACK", "head-tech.svg")
heading("LIVE ACTIVITY", "head-live.svg")
print("pixel UI written")
