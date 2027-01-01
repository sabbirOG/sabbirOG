"""Draws the comic-book SVGs used by the profile README.

Edit the values below, then run:  python assets/build.py
Needs Windows fonts (Impact, Comic Sans) and `pip install fonttools`.
Text is converted to shapes, so it looks the same for every visitor.
"""
import base64
import math
from html import escape
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

OUT = Path(__file__).parent
FONTS = Path("C:/Windows/Fonts")

# Numbers as of 1 January 2027
STATS = [  # label, value, filled blocks out of 10
    ("CONTRIBUTIONS", "2.1K", 10),
    ("LONGEST STREAK", "36", 8),
    ("REPOSITORIES", "19", 6),
    ("STARS", "10", 4),
    ("FOLLOWERS", "7", 3),
]
CHAPTERS = [  # file, name, shout, two description lines, language
    ("linkuiu", "LINKUIU", "ZAP!", ["Alumni networking platform", "for UIU students & grads"], "TYPESCRIPT"),
    ("orangeroute", "ORANGEROUTE", "VROOM!", ["Real-time shuttle tracking", "and management for students"], "PHP"),
    ("pawconnect", "PAWCONNECT", "MEOW!", ["Pet adoption, vet bookings", "and a pet-lover community"], "PHP"),
]
STACK = [
    ("LANGUAGES", "#ff4f8b", ["Python", "C++", "C", "Java", "JavaScript", "TypeScript"]),
    ("WEB", "#27b6e6", ["HTML", "CSS", "React", "Next.js", "Node.js", "Express", "Tailwind"]),
    ("AI / ML", "#ffd52e", ["PyTorch", "TensorFlow", "Computer Vision", "Automation"]),
    ("DATA & TOOLS", "#7bd66f", ["MySQL", "PostgreSQL", "MongoDB", "Firebase", "Supabase", "Git", "Docker", "Figma", "VS Code"]),
]

INK, PAPER, YELLOW, PINK, BLUE = "#15120f", "#fdf6e3", "#ffd52e", "#ff4f8b", "#27b6e6"


class Font:
    def __init__(self, name):
        f = TTFont(FONTS / name)
        self.glyphs = f.getGlyphSet()
        self.cmap = f.getBestCmap()
        self.upm = f["head"].unitsPerEm

    def _glyph(self, ch):
        return self.glyphs[self.cmap.get(ord(ch), ".notdef")]

    def width(self, s, size):
        return sum(self._glyph(c).width for c in s) * size / self.upm

    def text(self, s, x, y, size, fill=INK, anchor="start", max_w=None, outline=0, shadow=0, skew=0):
        if max_w and self.width(s, size) > max_w:
            size *= max_w / self.width(s, size)
        w = self.width(s, size)
        x -= {"start": 0, "middle": w / 2, "end": w}[anchor]
        paths, adv = [], 0
        for c in s:
            g = self._glyph(c)
            pen = SVGPathPen(self.glyphs)
            g.draw(pen)
            if pen.getCommands():
                paths.append(f'<path transform="translate({adv} 0)" d="{pen.getCommands()}"/>')
            adv += g.width
        k = size / self.upm
        body = "".join(paths)
        tf = f"translate({x:.1f} {y:.1f}) skewX({skew}) scale({k:.5f} {-k:.5f})"
        out = ""
        if shadow:
            out += f'<g transform="translate({shadow} {shadow})"><g transform="{tf}" fill="{INK}" stroke="{INK}" stroke-width="{outline * 2 / k:.0f}" stroke-linejoin="round">{body}</g></g>'
        if outline:
            out += f'<g transform="{tf}" fill="{INK}" stroke="{INK}" stroke-width="{outline * 2 / k:.0f}" stroke-linejoin="round">{body}</g>'
        return out + f'<g transform="{tf}" fill="{fill}">{body}</g>'


IMPACT, COMIC = Font("impact.ttf"), Font("comicbd.ttf")


def rect(x, y, w, h, fill, sw=4, rx=4, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{INK}" stroke-width="{sw}" {extra}/>'


def panel(x, y, w, h, fill=PAPER):
    return rect(x + 7, y + 7, w, h, INK, rx=8) + rect(x, y, w, h, fill, sw=5, rx=8)


def rays(cx, cy, r, color, n=28):
    out = []
    for i in range(n):
        a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 0.5) / n
        out.append(f"M{cx} {cy}L{cx + r * math.cos(a):.1f} {cy + r * math.sin(a):.1f}L{cx + r * math.cos(b):.1f} {cy + r * math.sin(b):.1f}Z")
    return f'<path d="{"".join(out)}" fill="{color}"/>'


def burst(cx, cy, r, fill, n=16):
    pts = []
    for i in range(n * 2):
        a = math.pi * i / n
        rr = r if i % 2 == 0 else r * 0.74
        pts.append(f"{cx + rr * math.cos(a):.1f},{cy + rr * math.sin(a):.1f}")
    return f'<polygon points="{" ".join(pts)}" fill="{fill}" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>'


def svg(name, w, h, label, body):
    label = escape(label)
    defs = (
        '<defs><pattern id="dots" width="12" height="12" patternUnits="userSpaceOnUse">'
        '<circle cx="3" cy="3" r="1.8" fill="#000" opacity=".09"/></pattern></defs>'
    )
    (OUT / f"{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="{label}"><title>{label}</title>{defs}{body}</svg>',
        encoding="utf-8",
    )


def hero():
    b = panel(8, 8, 750, 560)
    b += rect(8, 8, 750, 136, YELLOW, sw=5, rx=8)
    b += IMPACT.text("@SABBIROG PRESENTS", 32, 42, 22)
    b += IMPACT.text("SABBIR AHMED", 34, 128, 92, "#fff", max_w=540, outline=6, shadow=5, skew=-8)
    b += rect(614, 28, 122, 98, PAPER)
    b += IMPACT.text("ISSUE", 675, 53, 20, anchor="middle")
    b += IMPACT.text("#01", 675, 98, 46, PINK, anchor="middle", outline=2)
    b += IMPACT.text("2027 EDITION", 675, 118, 16, anchor="middle")
    b += '<rect x="12" y="148" width="742" height="362" fill="url(#dots)"/>'

    # portrait with sunburst
    img = base64.b64encode((OUT / "avatar.jpg").read_bytes()).decode()
    b += '<clipPath id="frame"><rect x="400" y="164" width="336" height="346"/></clipPath>'
    b += f'<g clip-path="url(#frame)"><rect x="400" y="164" width="336" height="346" fill="{PAPER}"/>{rays(568, 337, 300, BLUE)}</g>'
    b += rect(422, 190, 292, 292, "none", sw=10, rx=2)
    b += f'<image href="data:image/jpeg;base64,{img}" x="422" y="190" width="292" height="292"/>'
    b += rect(422, 190, 292, 292, "none", sw=5, rx=2) + rect(400, 164, 336, 346, "none", sw=5, rx=2)

    # speech bubble
    b += f'<path d="M318 250 L414 296 L292 290 Z" fill="#fff" stroke="{INK}" stroke-width="4" stroke-linejoin="round"/>'
    b += f'<ellipse cx="208" cy="234" rx="178" ry="74" fill="#fff" stroke="{INK}" stroke-width="4"/>'
    b += '<path d="M316 252 L366 272 L296 285 Z" fill="#fff"/>'
    for i, line in enumerate(["IDEA, BUILD, TEST,", "IMPROVE. THAT'S", "HOW I ROLL!"]):
        b += COMIC.text(line, 208, 212 + i * 30, 23, anchor="middle")

    b += burst(140, 408, 98, PINK)
    b += IMPACT.text("2,070", 140, 408, 52, "#fff", anchor="middle", outline=4, skew=-6)
    b += IMPACT.text("CONTRIBUTIONS!", 140, 442, 23, YELLOW, anchor="middle", outline=3)
    b += COMIC.text("in the last year", 140, 466, 15, "#fff", anchor="middle", outline=2)

    b += rect(8, 514, 750, 54, YELLOW, sw=5, rx=8)
    b += IMPACT.text("IN THIS ISSUE:  LINKUIU  \u2022  ORANGEROUTE  \u2022  PAWCONNECT!", 32, 550, 27, max_w=700)

    # power stats
    b += panel(782, 8, 405, 300)
    b += rect(798, 22, 190, 44, YELLOW) + IMPACT.text("POWER STATS", 893, 55, 30, anchor="middle", max_w=170)
    for i, (label, value, filled) in enumerate(STATS):
        y = 106 + i * 44
        b += IMPACT.text(label, 800, y, 21, max_w=135)
        b += IMPACT.text(value, 994, y, 22, anchor="end")
        for j in range(10):
            color = "#fff" if j >= filled else (PINK if j >= 7 else BLUE)
            b += rect(1004 + j * 17, y - 18, 13, 19, color, sw=2, rx=1)

    # origin story
    b += panel(782, 328, 405, 240)
    b += f'<clipPath id="origin"><rect x="785" y="331" width="399" height="234"/></clipPath><g clip-path="url(#origin)" opacity=".22">{rays(984, 448, 330, BLUE)}</g>'
    b += rect(798, 342, 190, 44, YELLOW) + IMPACT.text("ORIGIN STORY", 893, 375, 30, anchor="middle", max_w=170)
    b += rect(800, 404, 370, 146, "#fff", sw=3, rx=14)
    for i, line in enumerate(["A product-minded developer", "from Dhaka, mixing software,", "AI and product thinking to", "solve real problems."]):
        b += COMIC.text(line, 985, 438 + i * 31, 21, anchor="middle", max_w=345)

    svg("hero", 1200, 582, "Sabbir Ahmed, issue 1: product builder in software and AI. 2,070 contributions in the last year.", b)


def chapters():
    for n, (file, name, shout, lines, lang) in enumerate(CHAPTERS, 1):
        b = panel(6, 6, 381, 220)
        b += f'<clipPath id="c"><rect x="9" y="9" width="375" height="214"/></clipPath><g clip-path="url(#c)" opacity=".28">{rays(196, 120, 300, BLUE)}</g>'
        b += rect(22, 22, 118, 32, YELLOW, sw=3) + IMPACT.text(f"CHAPTER {n}", 81, 46, 20, anchor="middle")
        b += IMPACT.text(shout, 370, 50, 34, PINK, anchor="end", outline=4, skew=-10)
        b += IMPACT.text(name, 24, 106, 50, "#fff", max_w=335, outline=5, shadow=4, skew=-8)
        b += rect(20, 122, 353, 62, "#fff", sw=3, rx=16)
        for i, line in enumerate(lines):
            b += COMIC.text(line, 196, 148 + i * 25, 19, anchor="middle", max_w=335)
        b += IMPACT.text(f"\u2022 {lang}", 24, 212, 20)
        b += IMPACT.text("READ \u25ba", 370, 212, 20, anchor="end")
        svg(file, 400, 240, f"Chapter {n}: {name}. {' '.join(lines)}", b)


def stack():
    body, y = "", 92
    for title, color, items in STACK:
        body += rect(30, y, 210, 46, color) + IMPACT.text(title, 135, y + 34, 27, anchor="middle", max_w=190)
        x = 262
        for item in items:
            w = COMIC.width(item, 22) + 30
            if x + w > 1168:
                x, y = 262, y + 58
            body += rect(x + 3, y + 3, w, 46, INK, sw=3, rx=10) + rect(x, y, w, 46, "#fff", sw=3, rx=10)
            body += COMIC.text(item, x + w / 2, y + 31, 22, anchor="middle")
            x += w + 14
        y += 66
    h = y + 10
    head = panel(8, 8, 1179, h - 18)
    head += f'<rect x="12" y="12" width="1171" height="{h - 26}" fill="url(#dots)"/>'
    head += rect(30, 24, 300, 50, YELLOW) + IMPACT.text("THE UTILITY BELT", 180, 61, 34, anchor="middle", max_w=275)
    label = "Tech stack: " + "; ".join(f"{t.replace('&', 'and')}: {', '.join(i)}" for t, _, i in STACK)
    svg("stack", 1200, h, label, head + body)


def button(file, text, fill, label):
    b = panel(6, 6, 381, 78, fill)
    b += IMPACT.text(text + " \u25ba", 196, 59, 34, anchor="middle", max_w=345)
    svg(file, 400, 98, label, b)


hero()
chapters()
stack()
button("website", "VISIT MY WEBSITE", BLUE, "Visit sabbirahmed.me")
button("linkedin", "TEAM UP ON LINKEDIN", YELLOW, "Connect on LinkedIn")
