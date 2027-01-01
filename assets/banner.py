"""Builds assets/banner.svg: a lively black-and-white night scene. Run: python assets/banner.py (needs Pillow)."""
import base64, math, random
from pathlib import Path
from PIL import Image

HERE = Path(__file__).parent
rng = random.Random(7)
W, H = 1000, 280


GX, GY = 610, 150  # galaxy centre
gal = []
for arm in range(2):
    for i in range(420):
        t = i / 420
        ang = t * 4.2 * math.pi + arm * math.pi
        rad = 8 + t * 120
        x = GX + rad * math.cos(ang) + rng.gauss(0, 7 * (0.3 + t))
        y = GY + rad * math.sin(ang) * 0.42 + rng.gauss(0, 4 * (0.3 + t))
        op = max(0.08, 0.9 - t * 0.7) * rng.uniform(0.5, 1)
        gal.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{rng.uniform(0.3, 1.1):.2f}" fill="#fff" opacity="{op:.2f}"/>')
galaxy = (
    f'<ellipse cx="{GX}" cy="{GY}" rx="120" ry="60" fill="#fff" opacity=".07" filter="url(#soft)"/>'
    f'<circle cx="{GX}" cy="{GY}" r="16" fill="#fff" opacity=".35" filter="url(#soft)"/>'
    f'<circle cx="{GX}" cy="{GY}" r="5" fill="#fff" opacity=".9"/>'
    + "".join(gal)
)

def astronaut(x, y, scale, delay, dur, flip):
    return f"""<g transform="translate({x} {y}) scale({scale})"><g class="float" style="animation-delay:{delay}s;animation-duration:{dur}s">
  <g transform="scale({flip} 1)">
    <rect x="-13" y="-6" width="9" height="14" rx="3" fill="#9ca3af"/>
    <line x1="-4" y1="6" x2="-16" y2="14" stroke="#e5e5e5" stroke-width="4" stroke-linecap="round"/>
    <line x1="4" y1="6" x2="14" y2="16" stroke="#e5e5e5" stroke-width="4" stroke-linecap="round"/>
    <line x1="-5" y1="-4" x2="-12" y2="-12" stroke="#e5e5e5" stroke-width="4" stroke-linecap="round"/>
    <line x1="5" y1="-4" x2="16" y2="-3" stroke="#e5e5e5" stroke-width="4" stroke-linecap="round"/>
    <rect x="-8" y="-8" width="16" height="20" rx="7" fill="#f5f5f5"/>
    <circle cx="0" cy="-16" r="9" fill="#ffffff"/>
    <rect x="-6" y="-19" width="12" height="7" rx="3.5" fill="#1f1f1f"/>
    <rect x="-5" y="-18" width="3" height="2" rx="1" fill="#fff" opacity=".6"/>
  </g>
</g></g>"""

astronauts = astronaut(430, 52, 1.4, 0, 9, 1) + astronaut(540, 226, 1.1, 3, 12, -1)

# logo: take the dark logo's shape and make it white for the night sky
logo = Image.open(HERE / "logo.png").convert("RGBA")
white = Image.new("RGBA", logo.size, (255, 255, 255, 0))
white.putalpha(logo.split()[3])
white.save(HERE / "logo-white.png")
logo_b64 = base64.b64encode((HERE / "logo-white.png").read_bytes()).decode()

stars = "".join(
    f'<circle class="tw" style="animation-delay:{rng.uniform(0, 3):.2f}s" cx="{rng.randint(0, W)}" cy="{rng.randint(0, 200)}" r="{rng.uniform(0.6, 1.7):.1f}" fill="#fff"/>'
    for _ in range(110)
) + "".join(
    f'<circle class="tw" style="animation-delay:{rng.uniform(0, 3):.2f}s" cx="{rng.randint(0, W)}" cy="{rng.randint(0, 260)}" r="2.2" fill="#fff"/>'
    for _ in range(8)
)

def skyline(base, hmin, hmax, fill, windows, seed):
    r = random.Random(seed)
    out, x = [], -10
    while x < W + 10:
        w = r.randint(30, 70)
        h = r.randint(hmin, hmax)
        out.append(f'<rect x="{x}" y="{base - h}" width="{w}" height="{h + 2}" fill="{fill}"/>')
        if windows:
            for wy in range(base - h + 10, base - 8, 12):
                for wx in range(x + 7, x + w - 8, 10):
                    if r.random() < 0.35:
                        out.append(f'<rect class="win" style="animation-delay:{r.uniform(0, 5):.2f}s" x="{wx}" y="{wy}" width="4" height="5" fill="#fff"/>')
        x += w + r.randint(2, 8)
    return "".join(out)

far = skyline(H, 30, 70, "#1c1c1c", False, 3)
near = skyline(H, 40, 95, "#0a0a0a", True, 11)

nebula = (
    '<ellipse cx="640" cy="120" rx="260" ry="90" fill="#ffffff" opacity=".05" filter="url(#soft)"/>'
    '<ellipse cx="260" cy="200" rx="200" ry="70" fill="#ffffff" opacity=".04" filter="url(#soft)"/>'
)
shooting = (
    '<line class="shoot" x1="0" y1="0" x2="90" y2="36" stroke="#fff" stroke-width="1.6" stroke-linecap="round"/>'
)
_unused_clouds = (
    '<g class="cloud" style="animation-duration:34s"><ellipse cx="180" cy="78" rx="70" ry="14" fill="#fff" opacity=".10"/><ellipse cx="215" cy="70" rx="42" ry="14" fill="#fff" opacity=".10"/></g>'
    '<g class="cloud" style="animation-duration:46s;animation-direction:alternate-reverse"><ellipse cx="560" cy="44" rx="90" ry="12" fill="#fff" opacity=".07"/><ellipse cx="600" cy="37" rx="50" ry="12" fill="#fff" opacity=".07"/></g>'
)

craters = "".join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="#bdbdbd" opacity=".55"/>' for x, y, r in [(748, 80, 9), (772, 104, 6), (735, 112, 5), (780, 72, 4)])
MX, MY = 846, 96
moon = (
    f'<circle cx="{MX}" cy="{MY}" r="84" fill="#fff" opacity=".07" filter="url(#soft)"/>'
    f'<circle cx="{MX}" cy="{MY}" r="50" fill="url(#moonG)"/>{craters}'
)

svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-label="Sabbir Ahmed, software engineer. Animated night scene: a UFO crashes into the moon.">
<defs>
  <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#050505"/><stop offset="1" stop-color="#262626"/></linearGradient>
  <radialGradient id="moonG" cx=".35" cy=".35" r=".75"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#b3b3b3"/></radialGradient>
  <filter id="soft" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="10"/></filter>
  <filter id="hot" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="3"/></filter>
  <clipPath id="frame"><rect width="{W}" height="{H}" rx="18"/></clipPath>
</defs>
<style>
.tw{{animation:tw 3s ease-in-out infinite}}
@keyframes tw{{0%,100%{{opacity:.2}}50%{{opacity:1}}}}
.win{{animation:win 6s steps(2,end) infinite}}
@keyframes win{{0%,100%{{opacity:.95}}50%{{opacity:.2}}}}
.cloud{{animation:drift 30s ease-in-out infinite alternate}}
@keyframes drift{{from{{transform:translateX(-40px)}}to{{transform:translateX(40px)}}}}
.ufo{{animation:fly 6s cubic-bezier(.55,0,.9,.5) infinite}}
@keyframes fly{{0%{{transform:translate(-60px,40px);opacity:0}}2%{{opacity:1}}44%{{transform:translate({MX - 52}px,{MY}px);opacity:1}}45%,100%{{transform:translate({MX - 52}px,{MY}px);opacity:0}}}}
.flash{{animation:flash 6s infinite;transform-box:fill-box;transform-origin:center}}
@keyframes flash{{0%,44%{{opacity:0;transform:scale(.3)}}45%{{opacity:1;transform:scale(1)}}50%{{opacity:0;transform:scale(2.6)}}100%{{opacity:0}}}}
.ring{{animation:ring 6s infinite;transform-box:fill-box;transform-origin:center}}
@keyframes ring{{0%,44%{{opacity:0;transform:scale(.2)}}45%{{opacity:1}}60%{{opacity:0;transform:scale(5)}}100%{{opacity:0}}}}
.spark{{animation:spark 6s ease-out infinite}}
@keyframes spark{{0%,44%{{opacity:0;transform:translate(0,0)}}45%{{opacity:1;transform:translate(0,0)}}62%{{opacity:0;transform:translate(var(--dx),var(--dy))}}100%{{opacity:0}}}}
.shoot{{animation:shoot 9s linear infinite;transform:translate(-120px,20px);opacity:0}}
@keyframes shoot{{0%,70%{{opacity:0;transform:translate(-120px,20px)}}72%{{opacity:1}}84%{{opacity:0;transform:translate(820px,220px)}}100%{{opacity:0;transform:translate(820px,220px)}}}}
.float{{animation:float 9s ease-in-out infinite alternate}}
@keyframes float{{from{{transform:translate(-12px,6px) rotate(-8deg)}}to{{transform:translate(14px,-8px) rotate(10deg)}}}}
.bob{{animation:bob 4s ease-in-out infinite}}
@keyframes bob{{0%,100%{{transform:translateY(0)}}50%{{transform:translateY(-4px)}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.ufo,.flash,.ring,.spark{{opacity:0}}}}
</style>
<g clip-path="url(#frame)">
  <rect width="{W}" height="{H}" fill="url(#sky)"/>
  {stars}
  {moon}
  {nebula}
  {galaxy}
  {shooting}
</g>
<g transform="translate({MX - 52} {MY})">
  <circle class="flash" cx="0" cy="0" r="22" fill="#fff" filter="url(#hot)"/>
  <circle class="ring" cx="0" cy="0" r="10" fill="none" stroke="#fff" stroke-width="3"/>
  {''.join(f'<circle class="spark" cx="0" cy="0" r="2.4" fill="#fff" style="--dx:{dx}px;--dy:{dy}px"/>' for dx, dy in [(-38,-30),(-10,-44),(18,-40),(40,-22),(46,6),(30,28),(-4,34),(-34,26),(-50,-4),(-20,-20)])}
</g>
<g class="ufo">
  <g stroke="#fff" stroke-width="2" stroke-linecap="round" opacity=".6"><line x1="-44" y1="-6" x2="-20" y2="-6"/><line x1="-56" y1="0" x2="-24" y2="0"/><line x1="-44" y1="6" x2="-20" y2="6"/></g>
  <ellipse cx="0" cy="-6" rx="11" ry="8" fill="#fff" opacity=".85"/>
  <ellipse cx="0" cy="0" rx="26" ry="8" fill="#bdbdbd" stroke="#fff" stroke-width="2"/>
  <circle cx="-14" cy="3" r="2" fill="#fff"/><circle cx="0" cy="5" r="2" fill="#fff"/><circle cx="14" cy="3" r="2" fill="#fff"/>
</g>
{astronauts}
<g class="bob">
  <image href="data:image/png;base64,{logo_b64}" x="64" y="44" width="46" height="34"/>
</g>
<text x="64" y="140" font-family="Segoe UI, Arial, sans-serif" font-weight="800" font-size="54" fill="#fff" letter-spacing="2">SABBIR AHMED</text>
<text x="66" y="172" font-family="Segoe UI, Arial, sans-serif" font-size="15" fill="#e5e5e5" letter-spacing="6">SOFTWARE ENGINEER</text>
</svg>"""
(HERE / "banner.svg").write_text(svg, encoding="utf-8")
print("banner written")
