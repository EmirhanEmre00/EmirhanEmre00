"""Builds the header, the schema numbers, the MOS'SO layers and the SERA split."""
import json
import math
from theme import OUT, mix, panel, prism, pulse, save, text

GRAPH = json.loads((OUT / "schema_graph.json").read_text(encoding="utf-8"))
DOMAINS = ["Accounts", "Waste requests", "Field operations", "Inspection", "Rewards", "Municipality and platform"]


def network(c, x0, y0, w, h, scale=1.0):
    pos = [(x0 + x * w, y0 + y * h) for x, y in GRAPH["pos"]]
    dom, edges = GRAPH["domain"], GRAPH["edges"]
    deg = [0] * len(pos)
    for a, b in edges:
        deg[a] += 1
        deg[b] += 1
    out, seen = [], {}
    for a, b in edges:
        (xa, ya), (xb, yb) = pos[a], pos[b]
        k = seen[(a, b)] = seen.get((a, b), 0) + 1
        color = c["cat"][dom[a]]
        if a == b:
            r = 9 * scale
            d = f"M{xa:.0f} {ya:.0f}a{r:g} {r:g} 0 1 1 1 0"
        else:
            bend = (.10 + .09 * (k - 1)) * (1 if (a + b) % 2 else -1)
            d = f"M{xa:.0f} {ya:.0f}Q{(xa+xb)/2-(yb-ya)*bend:.0f} {(ya+yb)/2+(xb-xa)*bend:.0f} {xb:.0f} {yb:.0f}"
        out.append(f'<path d="{d}" stroke="{color}" stroke-opacity=".34" stroke-width="{1.2*scale:g}" fill="none"/>')
    for i in sorted(range(len(pos)), key=lambda i: -deg[i])[:9]:
        out.append(f'<circle class="g" cx="{pos[i][0]:.0f}" cy="{pos[i][1]:.0f}" r="{(12+3.2*math.sqrt(deg[i])*1.5)*scale:.0f}" fill="{c["cat"][dom[i]]}" opacity=".2" style="animation-delay:{i%5}s"/>')
    for i, (x, y) in enumerate(pos):
        out.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{(3.4+1.75*math.sqrt(deg[i]))*scale:.1f}" fill="{c["cat"][dom[i]]}" stroke="{c["top"]}" stroke-width="1.5"/>')
    for n, (a, b) in enumerate([e for e in edges if e[0] != e[1]][::9]):
        (xa, ya), (xb, yb) = pos[a], pos[b]
        out.append(pulse(round(xa), round(ya), round(xb - xa), round(yb - ya), c["ink"], 2.6 + n % 4 * .5, n * .37 % 5, 2.6 * scale))
    return "".join(out)


def legend(c, spots, size):
    return "".join(f'<circle cx="{x+7}" cy="{y-size*.33:g}" r="7" fill="{c["cat"][i]}"/>' + text(x + 24, y, DOMAINS[i], size, "m") for i, (x, y) in enumerate(spots))


def header(c, narrow):
    label = "Emirhan Emre, data engineer. Map of the Geri Kazan database: 97 tables joined by 271 foreign keys."
    if narrow:
        body = network(c, 48, 320, 504, 420, 1.15)
        body += text(36, 92, "Emirhan Emre", 66, weight=800) + text(38, 144, "Data engineer", 36, fill=c["cat"][0], weight=600)
        body += text(38, 206, "The Geri Kazan database:", 27, "m") + text(38, 242, "97 tables, 271 foreign keys", 27, "m")
        return panel(600, 910, c, label, body + legend(c, [(36, 806), (300, 806), (36, 846), (300, 846), (36, 886), (190, 886)], 24))
    body = network(c, 520, 48, 636, 420)
    body += text(48, 128, "Emirhan", 88, weight=800) + text(48, 216, "Emre", 88, weight=800)
    body += text(50, 272, "Data engineer", 34, fill=c["cat"][0], weight=600)
    body += text(50, 340, "On the right: the Geri Kazan database.", 22, "m")
    body += text(50, 372, "Each dot is a table, each line a foreign key.", 22, "m")
    body += text(50, 446, "97", 48, weight=700) + text(112, 446, "tables", 22, "m") + text(200, 446, "271", 48, weight=700) + text(290, 446, "foreign keys", 22, "m")
    return panel(1200, 560, c, label, body + legend(c, [(48, 526), (190, 526), (388, 526), (596, 526), (742, 526), (870, 526)], 21))


NUMBERS = [("573", "check constraints"), ("253", "functions"), ("394", "indexes"), ("18", "migrations")]


def schema(c, narrow):
    cols, w, row = (2, 600, 124) if narrow else (4, 1200, 140)
    body, step = "", (w - 40) / cols
    for i, (n, label) in enumerate(NUMBERS):
        x, y = 40 + i % cols * step, i // cols * row
        body += f'<rect x="{x-14:g}" y="{y+36}" width="4" height="{row-60}" rx="2" fill="{c["cat"][i]}"/>'
        body += text(x + 2, y + 78, n, 50, weight=800) + text(x + 3, y + 110, label, 26 if narrow else 22, "m")
    return panel(w, row * -(-len(NUMBERS) // cols) + (16 if narrow else 6), c, ", ".join(f"{n} {s}" for n, s in NUMBERS), body)


LAYERS = [("Serve", "what the store acts on", ["product demand", "margin and profit", "customer_segments"]),
          ("Model", "SQL views and a 15-minute rollup", ["daily_product_stats", "sales_lines", "customer_stats"]),
          ("Source", "raw events and orders", ["events", "order_lines", "orders"])]
PAINT = [1, 0, 5]


def layers(c, narrow):
    label = "; ".join(" to ".join(LAYERS[k][2][i] for k in (2, 1, 0)) for i in range(3))
    a, b, cx = (74, 27, 300) if narrow else (86, 31, 300)
    gap, y0 = (190, 84) if narrow else (212, 88)
    heights = [[66, 44, 84], [42, 42, 42], [20, 20, 20]]
    spots = [(.35, 1.95), (1.2, 1.1), (2.05, .25)]
    body = ""
    for k in (2, 1, 0):
        y = y0 + k * gap
        body += f'<g opacity=".95">{prism(cx, y + 10, a, b, 10, c["tile"], c, 3.05, 3.05)}</g>'
        order = sorted(range(3), key=lambda i: sum(spots[i]))
        for i in order:
            u, v = spots[i]
            px, py = cx + (u - v) * a, y + (u + v) * b
            body += prism(px, py, a, b, heights[k][i], c["cat"][PAINT[i]], c, .72, .72)
            if k:
                x, bottom = px, py + .72 * b - heights[k][i]
                up = gap - heights[k][i] - 4
                body += f'<path d="M{x:g} {bottom:g}V{bottom-up:g}" stroke="{c["cat"][PAINT[i]]}" stroke-width="2" stroke-dasharray="3 7" stroke-opacity=".8"/>'
                body += pulse(x, bottom, 0, -up, c["ink"], 2.4, i * .6 + k * .5, 4.5)
    if narrow:
        y = 690
        for i in range(3):
            body += f'<rect x="36" y="{y+i*132-26}" width="5" height="104" rx="2.5" fill="{c["cat"][PAINT[i]]}"/>'
            for j, k in enumerate((2, 1, 0)):
                body += text(60, y + i * 132 + j * 38, LAYERS[k][2][i], 26, "c" if "_" in LAYERS[k][2][i] or k == 2 else "i", 600 if k == 0 else 400)
        return panel(600, 1070, c, label, body)
    for k, (title, note, names) in enumerate(LAYERS):
        y = y0 + k * gap + 40
        body += text(640, y, title, 30, weight=700) + text(640 + len(title) * 17 + 16, y, note, 20, "m")
        for i, name in enumerate(names):
            x = 640 + [0, 236, 392][i] if k == 1 else 640 + [0, 176, 360][i]
            code = "_" in name or k == 2
            body += f'<rect x="{x}" y="{y+24}" width="28" height="5" rx="2.5" fill="{c["cat"][PAINT[i]]}"/>' + text(x, y + 58, name, 18.5 if code else 20, "c" if code else "i", 600)
    return panel(1200, 730, c, label, body)


def flow(x1, y1, h1, x2, y2, color, op):
    m = (x1 + x2) / 2
    return f'<path d="M{x1:g} {y1:g}C{m:g} {y1:g} {m:g} {y2:g} {x2:g} {y2:g}V{y2+h1:g}C{m:g} {y2+h1:g} {m:g} {y1+h1:g} {x1:g} {y1+h1:g}Z" fill="{color}" fill-opacity="{op}"/>'


def split(c, narrow):
    label = "998,048 cleaned outfits: 779,600 kept and 218,448 filtered out. Kept outfits split into 623,680 for training, 77,960 for validation and 77,960 for testing."
    w, top, total = (600, 150, 300) if narrow else (1200, 76, 270)
    s = total / 998048
    kept, cut, train, part = 779600 * s, 218448 * s, 623680 * s, 77960 * s
    xs = (36, 262, 430) if narrow else (48, 520, 900)
    bar, big, small, gap = (12, 28, 23, 40) if narrow else (14, 34, 21, 34)
    amber, teal, blue, violet, grey = c["cat"][0], c["cat"][1], c["cat"][2], c["cat"][5], c["muted"]
    y2 = [top, top + train + gap, top + train + part + 2 * gap]
    body = flow(xs[0] + bar, top, kept, xs[1], top, amber, .3) + flow(xs[0] + bar, top + kept, cut, xs[1], top + kept + gap, grey, .18)
    off = 0
    for h, y, col in ((train, y2[0], teal), (part, y2[1], blue), (part, y2[2], violet)):
        body += flow(xs[1] + bar, top + off, h, xs[2], y, col, .34) + f'<rect x="{xs[2]}" y="{y:g}" width="{bar}" height="{h:g}" rx="3" fill="{col}"/>'
        off += h
    for x, y, h, col in ((xs[0], top, total, amber), (xs[1], top, kept, amber), (xs[1], top + kept + gap, cut, grey)):
        body += f'<rect x="{x}" y="{y:g}" width="{bar}" height="{h:g}" rx="3" fill="{col}"/>'
    for i in range(5):
        body += pulse(xs[0] + bar, top + 24 + i * 40, xs[1] - xs[0] - bar, 0, c["ink"], 3, i * .55, 3.5)
        body += pulse(xs[1] + bar, top + 20 + i * 32, xs[2] - xs[1] - bar, 0, c["ink"], 2.6, i * .5 + 1, 3.5)
    if narrow:
        body += text(36, 66, "998,048", 40, weight=800) + text(36, 98, "cleaned", small, "m") + text(262, 66, "779,600", 40, weight=800) + text(262, 98, "kept", small, "m")
        tx = xs[2] + 24
        for y, h, n, l in ((y2[0], train, "623,680", "training"), (y2[1], part, "77,960", "validation"), (y2[2], part, "77,960", "test")):
            body += text(tx, y + h / 2 - 1, n, big, weight=700) + text(tx, y + h / 2 + 25, l, small, "m")
        body += text(xs[1] + 24, top + kept + gap + cut + 30, "218,448 out", small, "m", anchor="middle")
        return panel(w, 550, c, label, body)
    body += text(48, 52, "998,048", big, weight=800) + text(196, 52, "cleaned outfits", small, "m")
    body += text(520, 52, "779,600", big, weight=800) + text(668, 52, "kept", small, "m")
    body += text(546, top + kept + gap + cut / 2 + 7, "218,448 filtered out", small, "m")
    for y, h, n, l in ((y2[0], train, "623,680", "training"), (y2[1], part, "77,960", "validation"), (y2[2], part, "77,960", "test")):
        body += text(932, y + h / 2 + 8, n, big if h > 50 else 26, weight=800) + text(1082 if h > 50 else 1032, y + h / 2 + 8, l, small, "m")
    return panel(w, 420, c, label, body)


for name, draw in (("header", header), ("schema", schema), ("layers", layers), ("split", split)):
    save(name, draw)
