"""Builds the profile header SVGs (light/dark, wide/narrow). Run: python assets/build_header.py"""
from html import escape
from pathlib import Path

OUT = Path(__file__).parent
THEMES = {
    "light": dict(ink="#1F2328", muted="#59636E", line="#C4CCD4", accent="#A8480A", box="#F6F8FA"),
    "dark": dict(ink="#F0F6FC", muted="#9198A1", line="#3D444D", accent="#F2A65A", box="#151B23"),
}
NAME = "Emirhan Emre"
TAGLINE = "Data engineer. I turn raw records into decisions."
COLS = ("raw record", "model and rules", "decision")
LANES = [
    ("Geri Kazan", "waste pickup request", "PostgreSQL schema, workflow", "collect, inspect, reward"),
    ("SERA", "outfit photo", "embeddings, compatibility", "do these clothes match"),
    ("MOS'SO", "order history", "SQL scoring, segments", "who is at risk of leaving"),
]


def style(c):
    return f"""<style>
text{{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","Noto Sans",Helvetica,Arial,sans-serif;fill:{c['ink']}}}
.m{{fill:{c['muted']}}}.a{{fill:{c['accent']}}}.l{{stroke:{c['line']};stroke-width:1.5;fill:none}}
.b{{fill:{c['box']};stroke:{c['line']};stroke-width:1.5}}
.p{{fill:{c['accent']};animation:run 5s cubic-bezier(.45,0,.55,1) infinite}}
@media (prefers-reduced-motion:reduce){{.p{{animation:none}}}}
@keyframes run{{0%{{transform:translate(0,0);opacity:0}}10%{{opacity:1}}90%{{opacity:1}}100%{{transform:var(--to);opacity:0}}}}
</style>"""


def text(x, y, s, size, cls="", weight=400, anchor="start"):
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" class="{cls}" text-anchor="{anchor}">{escape(s)}</text>'


def wrap(w, h, c, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" '
            f'aria-label="{NAME}. {TAGLINE}">{style(c)}{"".join(body)}</svg>\n')


def wide(c):
    b = [text(0, 62, NAME, 64, weight=700), text(2, 108, TAGLINE, 27, "m")]
    for x, s in zip((190, 510, 912), COLS):
        b.append(text(x, 180, s, 20, "m"))
    for i, (name, raw, mid, end) in enumerate(LANES):
        y = 232 + i * 76
        b += [text(0, y + 8, name, 25, weight=600), text(190, y + 8, raw, 23),
              f'<path class="l" d="M430 {y}H494M850 {y}H896"/>',
              f'<rect class="b" x="494" y="{y-27}" width="356" height="54" rx="6"/>',
              text(510, y + 8, mid, 23), text(912, y + 8, end, 23, "a", 600),
              f'<circle class="p" r="6" cx="430" cy="{y}" style="--to:translate(64px,0);animation-delay:{i*.9}s"/>',
              f'<circle class="p" r="6" cx="850" cy="{y}" style="--to:translate(46px,0);animation-delay:{i*.9+1.6}s"/>']
    return wrap(1200, 424, c, b)


def narrow(c):
    b = [text(0, 60, NAME, 62, weight=700), text(2, 110, "Data engineer.", 31, "m"),
         text(2, 150, "I turn raw records into decisions.", 31, "m")]
    for i, (name, raw, mid, end) in enumerate(LANES):
        y = 226 + i * 216
        b += [text(0, y, name, 31, weight=600), f'<path class="l" d="M10 {y+42}V{y+146}"/>']
        for j, (s, cls, wt) in enumerate(((raw, "", 400), (mid, "", 400), (end, "a", 600))):
            cy = y + 42 + j * 52
            b += [f'<circle class="b" cx="10" cy="{cy}" r="8"/>', text(36, cy + 10, s, 29, cls, wt)]
        b.append(f'<circle class="p" r="6" cx="10" cy="{y+42}" style="--to:translate(0,104px);animation-delay:{i*.9}s"/>')
    return wrap(600, 830, c, b)


for theme, colors in THEMES.items():
    (OUT / f"header-{theme}.svg").write_text(wide(colors), encoding="utf-8")
    (OUT / f"header-{theme}-narrow.svg").write_text(narrow(colors), encoding="utf-8")
