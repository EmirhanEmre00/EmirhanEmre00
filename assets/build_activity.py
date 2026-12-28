"""Builds the activity card from the public contribution calendar.

Needs GH_TOKEN (the workflow's own token is enough) and GH_LOGIN.
"""
import json
import math
import os
import urllib.request
from theme import panel, prism, save, text

LOGIN = os.environ.get("GH_LOGIN", "EmirhanEmre00")
QUERY = """query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{
totalContributions weeks{contributionDays{date weekday contributionCount}}}}}}"""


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


def city(weeks, x0, y0, a, b, unit, c):
    peak = max((d["contributionCount"] for w in weeks for d in w["contributionDays"]), default=1) or 1
    boxes = []
    for w, week in enumerate(weeks):
        for d in week["contributionDays"]:
            n, day = d["contributionCount"], d["weekday"]
            # The square root keeps a quiet day visible beside a very busy one.
            height = 0 if not n else 10 + unit * math.sqrt(n / peak)
            color = c["tile"] if not n else c["cat"][[1, 2, 5, 0][min(3, int(4 * math.sqrt(n / peak) - .001))]]
            boxes.append((w + day, prism(x0 + (w - day) * a, y0 + (w + day) * b, a, b, height, color, c, .84, .84)))
    return "".join(box for _, box in sorted(boxes, key=lambda t: t[0]))


def card(c, narrow):
    days = [d for w in calendar["weeks"] for d in w["contributionDays"]]
    stats = [(calendar["totalContributions"], "contributions in a year"),
             (sum(d["contributionCount"] for d in days[-30:]), "in the last 30 days"),
             (sum(d["contributionCount"] > 0 for d in days), "active days")]
    aria = ", ".join(f"{n} {s}" for n, s in stats)
    if narrow:
        body = city(calendar["weeks"][-26:], 142, 190, 15.5, 7, 88, c)
        for (n, _), label, x in zip(stats, ("in a year", "last 30 days", "active days"), (36, 226, 416)):
            body += text(x, 74, n, 48, weight=800) + text(x, 108, label, 25, "m")
        return panel(600, 470, c, aria, body)
    body = city(calendar["weeks"], 150, 96, 17.2, 5.6, 104, c)
    for (n, label), x in zip(stats, (560, 810, 1040)):
        body += text(x, 78, n, 46, weight=800) + text(x, 108, label, 20, "m")
    body += text(48, 408, "Each block is a day.", 20, "m") + text(48, 434, "Taller means more contributions.", 20, "m")
    return panel(1200, 468, c, aria, body)


calendar = fetch()
save("activity", card)
