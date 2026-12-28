"""Builds the schema numbers and the analytics lineage. Run: python assets/build_data.py

The numbers were counted in an empty PostgreSQL after applying migrations V001 to V018.
"""
from html import escape
from pathlib import Path

OUT = Path(__file__).parent
THEMES = {
    "light": dict(ink="#1F2328", muted="#59636E", line="#AFB8C1", accent="#A8480A", box="#F6F8FA"),
    "dark": dict(ink="#F0F6FC", muted="#9198A1", line="#4A525C", accent="#F2A65A", box="#151B23"),
}
NUMBERS = [("97", "tables"), ("271", "foreign keys"), ("573", "check constraints"),
           ("253", "functions"), ("394", "indexes"), ("18", "migrations")]
# Each chain: (relation, what it does), last item is the use.
CHAINS = [
    [("events", "raw shopper events"), ("daily_product_stats", "daily totals, 3-day rebuild"), "product demand"],
    [("order_lines", "orders and returns"), ("sales_lines", "net, VAT and cost per line"), "margin and profit"],
    [("customer_stats", "orders and spend"), ("customer_segments", "RFM, churn, yearly value"), "campaign targeting"],
]


def svg(w, h, c, label, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(label)}">'
            f'<style>text{{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","Noto Sans",Helvetica,Arial,sans-serif;fill:{c["ink"]}}}'
            f'.c{{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-weight:600}}.m{{fill:{c["muted"]}}}.a{{fill:{c["accent"]};font-weight:600}}'
            f'.b{{fill:{c["box"]};stroke:{c["line"]};stroke-width:1.5}}.l{{stroke:{c["line"]};stroke-width:1.5;fill:none}}'
            f'.p{{fill:{c["accent"]};animation:run 4s cubic-bezier(.45,0,.55,1) infinite}}'
            f'@media (prefers-reduced-motion:reduce){{.p{{animation:none}}}}'
            f'@keyframes run{{0%{{transform:translate(0,0);opacity:0}}15%{{opacity:1}}85%{{opacity:1}}100%{{transform:var(--to);opacity:0}}}}</style>{body}</svg>\n')


def t(x, y, s, size, cls="", extra=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" class="{cls}" {extra}>{escape(s)}</text>'


def numbers(c, narrow):
    cols, w, row, big, small = (3, 600, 112, 52, 24) if narrow else (6, 1200, 112, 54, 21)
    body = ""
    for i, (n, label) in enumerate(NUMBERS):
        x, y = i % cols * w // cols, i // cols * row
        body += t(x, y + 50, n, big, "a" if i == 0 else "", 'style="font-weight:700"') + t(x, y + 84, label, small if len(label) < 14 else small - 2, "m")
    return svg(w, row * -(-len(NUMBERS) // cols), c, ", ".join(f"{n} {s}" for n, s in NUMBERS), body)


def lineage(c, narrow):
    body, label = "", "; ".join(f"{a[0]} to {b[0]} to {u}" for a, b, u in CHAINS)
    if narrow:
        for i, (a, b, use) in enumerate(CHAINS):
            y = i * 270
            for j, (name, note) in enumerate((a, b)):
                body += f'<rect class="b" x="1" y="{y+j*106+1}" width="560" height="78" rx="6"/>' + t(20, y + j * 106 + 34, name, 26, "c") + t(20, y + j * 106 + 65, note, 24, "m")
            body += f'<path class="l" d="M32 {y+79}V{y+107}M32 {y+185}V{y+206}"/><circle class="p" r="5" cx="32" cy="{y+79}" style="--to:translate(0,28px);animation-delay:{i*.7}s"/>' + t(20, y + 234, use, 27, "a")
        return svg(600, 790, c, label, body)
    for i, (a, b, use) in enumerate(CHAINS):
        y = i * 100
        for x, w, (name, note) in ((1, 330, a), (430, 400, b)):
            body += f'<rect class="b" x="{x}" y="{y+1}" width="{w}" height="78" rx="6"/>' + t(x + 18, y + 34, name, 23, "c") + t(x + 18, y + 63, note, 21, "m")
        body += (f'<path class="l" d="M331 {y+40}H430M830 {y+40}H920"/>'
                 f'<circle class="p" r="5" cx="331" cy="{y+40}" style="--to:translate(99px,0);animation-delay:{i*.7}s"/>'
                 f'<circle class="p" r="5" cx="830" cy="{y+40}" style="--to:translate(90px,0);animation-delay:{i*.7+1.3}s"/>') + t(938, y + 48, use, 24, "a")
    return svg(1200, 284, c, label, body)


for theme, colors in THEMES.items():
    for narrow in (False, True):
        end = f"{theme}{'-narrow' if narrow else ''}.svg"
        (OUT / f"schema-{end}").write_text(numbers(colors, narrow), encoding="utf-8", newline="\n")
        (OUT / f"lineage-{end}").write_text(lineage(colors, narrow), encoding="utf-8", newline="\n")
