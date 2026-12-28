"""Builds the tool strip from the icons in assets/icons (tandpfun/skill-icons, MIT)."""
import base64
from pathlib import Path

HERE = Path(__file__).parent
TOOLS = ["PostgreSQL", "Python", "Docker", "Git", "GitHub Actions", "Linux",
         "FastAPI", "NestJS", "TypeScript", "PyTorch", "Supabase", "Firebase"]
INK = {"light": "#1F2328", "dark": "#F0F6FC"}
FONT = '-apple-system,BlinkMacSystemFont,Segoe UI,Noto Sans,Helvetica,Arial,sans-serif'


def icon(name, theme):
    stem = name.replace("GitHub Actions", "GithubActions")
    path = HERE / "icons" / f"{stem}-{theme.title()}.svg"
    if not path.exists():
        path = HERE / "icons" / f"{stem}.svg"
    return base64.b64encode(path.read_bytes()).decode()


def build(theme, cols, width, row, size, font):
    cell = width / cols
    rows = -(-len(TOOLS) // cols)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{rows*row}" viewBox="0 0 {width} {rows*row}" role="img" aria-label="{", ".join(TOOLS)}">']
    for i, name in enumerate(TOOLS):
        x, y = (i % cols + .5) * cell, i // cols * row + 8
        out.append(f'<image x="{x-size/2:g}" y="{y}" width="{size}" height="{size}" href="data:image/svg+xml;base64,{icon(name, theme)}"/>'
                   f'<text x="{x:g}" y="{y+size+font+8}" font-size="{font}" text-anchor="middle" font-family="{FONT}" fill="{INK[theme]}">{name.split()[-1] if cols == 4 else name}</text>')
    return "".join(out) + "</svg>\n"


for theme in INK:
    (HERE / f"stack-{theme}.svg").write_text(build(theme, 6, 1200, 156, 88, 23), encoding="utf-8", newline="\n")
    (HERE / f"stack-{theme}-narrow.svg").write_text(build(theme, 4, 600, 156, 84, 24), encoding="utf-8", newline="\n")
