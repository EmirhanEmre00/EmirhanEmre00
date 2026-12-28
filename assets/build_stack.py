"""Builds the tool strip from the icons in assets/icons (tandpfun/skill-icons, MIT)."""
import base64
from pathlib import Path
from theme import THEMES, panel, save, text

HERE = Path(__file__).parent
TOOLS = ["PostgreSQL", "Python", "Docker", "Git", "GitHub Actions", "Linux",
         "FastAPI", "NestJS", "TypeScript", "PyTorch", "Supabase", "Firebase"]


def icon(name, theme):
    stem = name.replace("GitHub Actions", "GithubActions")
    path = HERE / "icons" / f"{stem}-{theme}.svg"
    if not path.exists():
        path = HERE / "icons" / f"{stem}.svg"
    return base64.b64encode(path.read_bytes()).decode()


def strip(c, narrow):
    cols, width, row, size, font = (4, 600, 158, 84, 24) if narrow else (6, 1200, 162, 88, 23)
    theme = "Dark" if c is THEMES["dark"] else "Light"
    cell, body = (width - 32) / cols, ""
    for i, name in enumerate(TOOLS):
        x, y = 16 + (i % cols + .5) * cell, 30 + i // cols * row
        body += f'<image x="{x-size/2:g}" y="{y}" width="{size}" height="{size}" href="data:image/svg+xml;base64,{icon(name, theme)}"/>'
        body += text(round(x), y + size + font + 8, name.split()[-1] if narrow else name, font, anchor="middle")
    return panel(width, 30 + row * -(-len(TOOLS) // cols), c, ", ".join(TOOLS), body)


save("stack", strip)
