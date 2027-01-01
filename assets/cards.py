"""Builds one SVG card per project in assets/cards/. Run: python assets/cards.py"""
from html import escape
from pathlib import Path

OUT = Path(__file__).parent / "cards"
OUT.mkdir(exist_ok=True)
LANG = {"TypeScript": "#3178c6", "JavaScript": "#f1e05a", "PHP": "#4F5D95", "Python": "#3572A5"}
PROJECTS = [
    ("linkuiu", "LinkUIU", "TypeScript", "Dec 2026", "Alumni networking platform for UIU students and graduates.", "#22d3ee"),
    ("orangeroute", "OrangeRoute", "PHP", "Dec 2025", "Real-time shuttle tracking and management for students.", "#fb923c"),
    ("pawconnect", "PawConnect", "PHP", "Aug 2026", "Pet adoption, vet bookings and a community for pet lovers.", "#f472b6"),
    ("unote", "Unote", "TypeScript", "Dec 2026", "Academic notes library: search, preview and share study material.", "#a78bfa"),
    ("ogapp", "ogapp", "TypeScript", "Oct 2026", "A personal web app and playground for new ideas.", "#34d399"),
    ("perahinuiu", "perahinUIU", "JavaScript", "Nov 2025", "A resource platform for the UIU student community.", "#fde047"),
]


def wrap(text, width=44):
    words, lines, line = text.split(), [], ""
    for w in words:
        if len(line) + len(w) + 1 > width:
            lines.append(line)
            line = w
        else:
            line = f"{line} {w}".strip()
    lines.append(line)
    return lines[:2]


for slug, name, lang, date, desc, accent in PROJECTS:
    lines = "".join(
        f'<text x="24" y="{92 + i * 22}" font-size="15" fill="#cbd5e1">{escape(t)}</text>'
        for i, t in enumerate(wrap(desc))
    )
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 380 190" role="img" aria-label="{escape(name)}: {escape(desc)}">
<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#161b22"/><stop offset="1" stop-color="#0d1117"/></linearGradient>
<linearGradient id="b" x1="0" x2="1"><stop offset="0" stop-color="{accent}"/><stop offset="1" stop-color="#818cf8"/></linearGradient></defs>
<style>text{{font-family:Segoe UI,Arial,sans-serif}}.card{{transition:none}}</style>
<rect x="1" y="1" width="378" height="188" rx="14" fill="url(#g)" stroke="url(#b)" stroke-width="1.5"/>
<rect x="24" y="22" width="4" height="26" rx="2" fill="{accent}"/>
<text x="38" y="42" font-size="22" font-weight="700" fill="#f8fafc">{escape(name)}</text>
{lines}
<circle cx="30" cy="150" r="6" fill="{LANG[lang]}"/>
<text x="42" y="155" font-size="13" fill="#e2e8f0">{lang}</text>
<text x="356" y="155" text-anchor="end" font-size="13" fill="#94a3b8">Updated {date}</text>
</svg>"""
    (OUT / f"{slug}.svg").write_text(svg, encoding="utf-8")
print("wrote", len(PROJECTS), "cards")
