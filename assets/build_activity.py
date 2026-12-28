"""Builds the activity card from the public contribution calendar.

Needs GH_TOKEN (the workflow's own token is enough) and GH_LOGIN.
"""
import json
import os
import urllib.request
from datetime import date
from pathlib import Path

HERE = Path(__file__).parent
LOGIN = os.environ.get("GH_LOGIN", "EmirhanEmre00")
THEMES = {
    "light": dict(ink="#1F2328", muted="#59636E", levels=["#EBEEF1", "#F5D0AE", "#E79A5B", "#CC6A22", "#A8480A"], accent="#A8480A"),
    "dark": dict(ink="#F0F6FC", muted="#9198A1", levels=["#1B222B", "#5A3A1E", "#94602F", "#C98443", "#F2A65A"], accent="#F2A65A"),
}
LEVEL = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}
QUERY = """query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{
totalContributions weeks{contributionDays{date weekday contributionCount contributionLevel}}}}}}"""


def fetch():
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode(),
        headers={"Authorization": f"Bearer {os.environ['GH_TOKEN']}", "User-Agent": "profile-readme"})
    with urllib.request.urlopen(req, timeout=30) as res:
        body = json.load(res)
    if body.get("errors"):
        raise SystemExit(body["errors"])
    return body["data"]["user"]["contributionsCollection"]["contributionCalendar"]


def grid(weeks, x0, y0, step, c, font):
    out, last, last_x = [], None, -999
    for w, week in enumerate(weeks):
        x = x0 + w * step
        for d in week["contributionDays"]:
            out.append(f'<rect x="{x}" y="{y0+d["weekday"]*step}" width="{step-4}" height="{step-4}" rx="3" fill="{c["levels"][LEVEL[d["contributionLevel"]]]}"/>')
        month = date.fromisoformat(week["contributionDays"][0]["date"]).strftime("%b")
        if month != last:
            if x - last_x >= font * 2.4 and w < len(weeks) - 1:
                out.append(f'<text class="m" x="{x}" y="{y0-12}" font-size="{font}">{month}</text>')
                last_x = x
            last = month
    return "".join(out)


def card(cal, c, narrow):
    days = [d for w in cal["weeks"] for d in w["contributionDays"]]
    stats = [(cal["totalContributions"], "contributions in a year"),
             (sum(d["contributionCount"] for d in days[-30:]), "in the last 30 days"),
             (sum(d["contributionCount"] > 0 for d in days), "active days")]
    if narrow:
        w, h, body = 600, 330, grid(cal["weeks"][-26:], 0, 150, 23, c, 22)
        short = ["in a year", "last 30 days", "active days"]
        pos = [(i * 200, 48, 80) for i in range(3)]
        stats = [(n, s) for (n, _), s in zip(stats, short)]
        big, small = 50, 25
    else:
        w, h, body = 1200, 248, grid(cal["weeks"], 292, 76, 17, c, 19)
        pos = [(0, 52 + i * 78, 78 + i * 78) for i in range(3)]
        big, small = 44, 21
    for i, ((n, label), (x, y1, y2)) in enumerate(zip(stats, pos)):
        body += (f'<text x="{x}" y="{y1}" font-size="{big}" font-weight="700" class="{"a" if i == 0 else "i"}">{n}</text>'
                 f'<text x="{x}" y="{y2}" font-size="{small}" class="m">{label}</text>')
    aria = ", ".join(f"{n} {s}" for n, s in stats)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-label="{aria}">'
            f'<style>text{{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","Noto Sans",Helvetica,Arial,sans-serif}}'
            f'.i{{fill:{c["ink"]}}}.m{{fill:{c["muted"]}}}.a{{fill:{c["accent"]}}}</style>{body}</svg>\n')


calendar = fetch()
for theme, colors in THEMES.items():
    for narrow in (False, True):
        name = f"activity-{theme}{'-narrow' if narrow else ''}.svg"
        (HERE / name).write_text(card(calendar, colors, narrow), encoding="utf-8", newline="\n")
