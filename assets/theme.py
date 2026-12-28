"""Shared look for the profile graphics."""
from html import escape
from pathlib import Path

OUT = Path(__file__).parent
SANS = '-apple-system,BlinkMacSystemFont,"Segoe UI","Noto Sans",Helvetica,Arial,sans-serif'
MONO = 'ui-monospace,SFMono-Regular,Menlo,Consolas,monospace'
THEMES = {
    "dark": dict(ink="#F3F6FB", muted="#A3AFC0", line="#2B3648", top="#0C1322", bot="#131B2E", tile="#2C3A55", shade=(.72, .5),
                 cat=["#F6A85B", "#45C4B0", "#6AA5FF", "#F07C9B", "#F4D35E", "#B69CFF"]),
    "light": dict(ink="#182033", muted="#55617A", line="#D5DCE8", top="#FFFFFF", bot="#EEF2F9", tile="#DFE5EF", shade=(.86, .7),
                  cat=["#B4530B", "#0B7A6B", "#2360C5", "#B8325A", "#8A6500", "#6A45C9"]),
}


def mix(color, k):
    return "#" + "".join(f"{int(int(color[i:i+2], 16) * k):02X}" for i in (1, 3, 5))


def text(x, y, s, size, cls="i", weight=400, anchor="start", fill=None):
    paint = f' style="fill:{fill}"' if fill else ""
    return f'<text x="{x:g}" y="{y:g}" font-size="{size}" font-weight="{weight}" class="{cls}" text-anchor="{anchor}"{paint}>{escape(str(s))}</text>'


def pulse(x, y, dx, dy, color, dur, delay, r=4):
    return f'<circle class="p" cx="{x:g}" cy="{y:g}" r="{r}" fill="{color}" style="--to:translate({dx:g}px,{dy:g}px);animation-duration:{dur:g}s;animation-delay:{delay:g}s"/>'


def prism(x, y, a, b, h, color, c, ca=1.0, cb=1.0):
    """Isometric box. (x, y) is the back corner of the base, a/b the tile half sizes."""
    k1, k2 = c["shade"]
    top = f'{x:g},{y-h:g} {x+a*ca:g},{y+b*ca-h:g} {x+a*(ca-cb):g},{y+b*(ca+cb)-h:g} {x-a*cb:g},{y+b*cb-h:g}'
    out = f'<polygon points="{top}" fill="{color}"/>'
    if h > 0:
        out += (f'<polygon points="{x-a*cb:g},{y+b*cb-h:g} {x+a*(ca-cb):g},{y+b*(ca+cb)-h:g} {x+a*(ca-cb):g},{y+b*(ca+cb):g} {x-a*cb:g},{y+b*cb:g}" fill="{mix(color, k1)}"/>'
                f'<polygon points="{x+a*ca:g},{y+b*ca-h:g} {x+a*(ca-cb):g},{y+b*(ca+cb)-h:g} {x+a*(ca-cb):g},{y+b*(ca+cb):g} {x+a*ca:g},{y+b*ca:g}" fill="{mix(color, k2)}"/>')
    return out


def panel(w, h, c, label, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(label)}">'
            f'<defs><linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{c["top"]}"/><stop offset="1" stop-color="{c["bot"]}"/></linearGradient></defs>'
            f'<style>text{{font-family:{SANS}}}.i{{fill:{c["ink"]}}}.m{{fill:{c["muted"]}}}.c{{font-family:{MONO};fill:{c["ink"]}}}'
            f'.p{{animation:run linear infinite;opacity:0}}.g{{animation:glow 5s ease-in-out infinite}}'
            f'@keyframes run{{0%{{transform:translate(0,0);opacity:0}}20%{{opacity:1}}80%{{opacity:1}}100%{{transform:var(--to);opacity:0}}}}'
            f'@keyframes glow{{0%,100%{{opacity:.16}}50%{{opacity:.34}}}}'
            f'@media (prefers-reduced-motion:reduce){{.p,.g{{animation:none}}}}</style>'
            f'<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="16" fill="url(#bg)" stroke="{c["line"]}" stroke-width="1.5"/>{body}</svg>\n')


def save(name, draw):
    for theme, c in THEMES.items():
        for narrow in (False, True):
            (OUT / f"{name}-{theme}{'-narrow' if narrow else ''}.svg").write_text(draw(c, narrow), encoding="utf-8", newline="\n")
