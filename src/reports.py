"""Workbook's quarter-end example. The visual terminal is only a text drawing."""

import math
from functools import lru_cache

from PIL import ImageFont

# All displays share the same small local example, in hours.
teams = [
    ("North", "Planning", 1200, 935),
    ("East", "Engineering", 960, 573),
    ("West", "Operations", 840, 715),
    ("Central", "Support", 1320, 622),
    ("South", "Logistics", 1080, 732),
]
plan = sum(t[2] for t in teams)
used = sum(t[3] for t in teams)
remaining = plan - used
ratio = used / plan
rows = teams + [("Total", "", plan, used)]
# Sample weekly billable hours and planned hours from weeks 40 to 52.
weeks = [235, 282, 261, 293, 258, 310, 265, 289, 302, 270, 326, 276, 210]
forecast = [375, 418, 408, 422, 403, 440, 420, 432, 447, 423, 450, 440, 322]
assert sum(weeks) == used and sum(forecast) == plan
frame = "#bacbc9"
paper = "#ffffff"
muted = "#65787d"
navy = "#2a4250"
green = "#137653"
mint = "#e4f2eb"
line = "#dbe5e3"
teal = "#248d83"
azure = "#467eae"


def chart(a, x, y, w, h):
    a.box(x, y, w, h, paper, frame)


def txt(a, x, y, t, s=11, c=navy, b=False):
    a.text(x, y, t, s, c, b, "l")


def end(a, x, y, t, s=11, c=navy, b=False):
    a.text(x, y, t, s, c, b, "r")


def linechart(a, x, y, w=220, h=104, large=False):
    chart(a, x, y, w, h)
    txt(a, x + 11, y + 14, "Capacity used", 13 if large else 12, navy, True)
    end(a, x + w - 11, y + 14, "Q4", 11, muted, True)
    txt(a, x + 10, y + 36, f"{ratio:.1%}", 23 if large else 20, green, True)
    end(a, x + w - 11, y + 37, f"{used:,} / {plan:,} h", 12 if large else 11, muted)
    x0 = x + 12
    x1 = x + w - 12
    y0 = y + 52
    y1 = y + h - 19
    for i in range(3):
        pos = y0 + round((y1 - y0) * i / 2)
        a.rule(x0, pos, x1, pos, "#e1e9e7")
    points = [
        (x0 + round((x1 - x0) * i / 12), y1 - round((v / b - 0.55) / 0.21 * (y1 - y0)))
        for i, (v, b) in enumerate(zip(weeks, forecast))
    ]
    a.d.polygon([(x0, y1)] + points + [(x1, y1)], "#dcf1ea")
    for i in range(x0, x1, 5):
        a.rule(
            i,
            y0 + round(0.2857 * (y1 - y0)),
            i + 2,
            y0 + round(0.2857 * (y1 - y0)),
            "#9eaaa9",
        )
    a.d.line(points, "#248367", 2, joint="curve")
    for i in [0, 5, 9, 12]:
        px, py = points[i]
        a.dot(px, py, 2, "#147457")
        a.dot(px, py, 1, paper)
    for i, k in enumerate(["Oct", "Nov", "Dec"]):
        a.text(
            [x0, (x0 + x1) // 2, x1][i],
            y1 + 10,
            k,
            10,
            muted,
            False,
            ["l", "c", "r"][i],
        )


def doughnut(a, x, y, w=177, h=66):
    chart(a, x, y, w, h)
    cx = x + 34
    cy = y + h // 2
    a.d.ellipse((cx - 22, cy - 22, cx + 22, cy + 22), "#dce9e6")
    a.d.pieslice(
        (cx - 22, cy - 22, cx + 22, cy + 22), -90, -90 + round(360 * (1 - ratio)), azure
    )
    a.dot(cx, cy, 15, paper)
    a.text(cx, cy, f"{1 - ratio:.0%}", 11, "#446c90", True)
    txt(a, x + 69, y + 19, "Hours available", 11, muted, True)
    txt(a, x + 68, y + 42, f"{remaining:,} h", 19, navy, True)


def table(a, x, y, w=216, h=148):
    chart(a, x, y, w, h)
    a.box(x, y, w, 22, "#30745e")
    for l, k in [(8, "Team"), (90, "Hours"), (144, "Used")]:
        txt(a, x + l, y + 11, k, 11, paper, True)
    for r in (80, 132, 206):
        a.d.polygon(
            [(x + r - 6, y + 9), (x + r, y + 9), (x + r - 3, y + 12)], "#ccede2"
        )
    for i, (_, t, p, u) in enumerate(rows):
        cy = y + 22 + 21 * i
        if i % 2:
            a.box(x + 1, cy, w - 2, 21, "#f2f7f6")
        if i == 5:
            a.box(x + 1, cy, w - 2, 20, mint)
        a.rule(x + 1, cy, x + w - 2, cy, "#96c1b4" if i == 5 else line)
        for v in [84, 137]:
            a.rule(x + v, cy, x + v, cy + 20, "#d1dfde")
        txt(a, x + 8, cy + 10, t or "Total", 11, navy, i == 5)
        end(a, x + 130, cy + 10, f"{u:,}", 11, navy, i == 5)
        a.box(
            x + 141,
            cy + 5,
            round((w - 146) * u / p),
            11,
            "#b8dfd1" if i != 5 else "#9fcfbe",
        )
        end(a, x + w - 7, cy + 10, f"{u / p:.0%}", 11, "#2e544d", i == 5)
    a.box(x, y, w, h, None, "#a8c2ba")


def bars(a, x, y, w=196, h=156):
    chart(a, x, y, w, h)
    txt(a, x + 10, y + 14, "Hours by region", 12, navy, True)
    for dx, c, k in [(11, azure, "Planned"), (85, teal, "Used")]:
        a.box(x + dx, y + 29, 8, 8, c)
        txt(a, x + dx + 13, y + 33, k, 10, muted)
    x0 = x + 35
    x1 = x + w - 7
    y1 = y + h - 24
    for n in (0, 500, 1000, 1500):
        p = y1 - round((h - 75) * n / 1500)
        end(
            a,
            x0 - 5,
            p,
            str(n) if n < 1000 else ("1k" if n == 1000 else "1.5k"),
            10,
            muted,
        )
        a.rule(x0, p, x1, p, line)
    step = (x1 - x0) / 5
    for i, (r, t, p, u) in enumerate(teams):
        cx = x0 + round((i + 0.5) * step)
        for d, v, c in [(-8, p, azure), (1, u, teal)]:
            n = round(v * (h - 75) / 1500)
            a.box(cx + d, y1 - n, 7, n, c)
        a.text(cx, y1 + 12, r[:3], 10, muted)


def matrix(a, x, y, w=190, h=104):
    # Five weekly load distributions, expressed as conditional formatting cells.
    chart(a, x, y, w, h)
    txt(a, x + 9, y + 13, "Weekly load", 12, navy, True)
    end(a, x + w - 9, y + 13, "W40–52", 10, muted)
    a.rule(x + 1, y + 24, x + w - 2, y + 24, line)
    colors = ["#ecf4f4", "#d9eae9", "#b4dcd5", "#81c3b3", "#479f92", "#24786d"]
    for j, (r, t, p, u) in enumerate(teams):
        txt(a, x + 9, y + 34 + j * 14, r[:3], 10, muted)
        for i, (v, b) in enumerate(zip(weeks, forecast)):
            f = (
                (u / p - 0.4) * 7
                + (v / b - ratio) * 8
                + 0.7
                + math.sin(i * 1.25 + j * 4.7) * 1.35
            )
            a.box(
                x + 37 + 11 * i,
                y + 29 + 14 * j,
                10,
                11,
                colors[max(0, min(5, round(f)))],
            )


def feeds(a, x, y, w=185, h=95):
    chart(a, x, y, w, h)
    a.box(x + 1, y + 1, w - 2, 22, "#e5eeef")
    txt(a, x + 9, y + 12, "Queries", 11, navy, True)
    end(a, x + w - 8, y + 12, "Rows", 10, muted, True)
    for i, (name, num) in enumerate(
        [("dim_region", "5"), ("fact_capacity", "65"), ("vw_quarterly", "5")]
    ):
        yy = y + 35 + i * 23
        if i:
            a.rule(x, yy - 12, x + w - 1, yy - 12, line)
        a.box(x + 9, yy - 5, 12, 10, None, "#548f82")
        a.box(x + 9, yy - 5, 12, 3, "#548f82")
        a.rule(x + 14, yy - 2, x + 14, yy + 4, "#548f82")
        a.rule(x + 9, yy + 1, x + 20, yy + 1, "#548f82")
        txt(a, x + 28, yy, name, 11, navy)
        end(a, x + w - 9, yy, num, 11, green, True)


@lru_cache(None)
def mono(size):
    return ImageFont.truetype("/System/Library/Fonts/Menlo.ttc", size)


def terminal(a, x, y, w=312, h=155):
    # A simulated, static session. No shell or connections.
    black = "#1e2936"
    top = "#344352"
    base = "#d7e2ec"
    aqua = "#81dac4"
    key = "#a8c9ff"
    violet = "#d1b6ed"
    dim = "#96acbe"
    num = "#f2c185"
    a.box(x, y, w, h, black, "#223849")
    a.box(x + 1, y + 1, w - 2, 22, top)
    for i, c in enumerate(["#ef897c", "#e7c379", "#7bc9a2"]):
        a.dot(x + 13 + i * 13, y + 12, 4, c)
    a.text(x + w // 2, y + 12, "analytics   —   duckdb", 11, "#dce5e9", True)
    for i in range(3):
        a.dot(x + w - 23 + 5 * i, y + 12, 1, "#a3b3bf")
    size = 11 if w >= 300 else 10

    def row(i, segments):
        q = x + 11
        f = mono(size)
        for s, c in segments:
            a.d.text((round(q), y + 28 + i * 15), s, font=f, fill=c)
            q += f.getlength(s)
        assert q <= x + w - 5, (q - x, w)
        return int(q)

    row(0, [("~/planning ", aqua), ("❯ ", violet), ("duckdb -readonly ops.db", base)])
    row(
        1,
        [
            ("D ", dim),
            ("SELECT ", key),
            ("count", violet),
            ("(*) ", base),
            ("AS ", key),
            ("rows_read,", base),
        ],
    )
    row(
        2,
        [
            ("         ", base),
            ("sum", violet),
            ("(hours) ", base),
            ("AS ", key),
            ("total_hours", base),
        ],
    )
    row(3, [("  FROM ", key), ("fact_capacity;", base)])
    row(4, [("   rows_read  │  total_hours", dim)])
    row(
        5,
        [
            ("          65  ", num),
            ("│", dim),
            ("         3577", num),
            ("     0.013 s", aqua),
        ],
    )
    q = row(6, [("D ", aqua)])
    a.box(q, y + 120, 6, 11, "#a7e2d8")
    a.box(x + 1, y + h - 19, w - 2, 18, "#2b3c4c")
    a.dot(x + 11, y + h - 10, 3, "#76c7ac")
    txt(a, x + 20, y + h - 10, "ops.db   /   main", 10, "#d0dce5")
    end(a, x + w - 9, y + h - 10, "READ ONLY       UTF-8", 10, "#b8c9da")


# Each module gets one dedicated rectangle in the spare part of the combat texture.
# x,y coordinates are in the same logical pixel space as the fixed-size HUD.
parts = [
    ("trend", linechart, 185, 222, 220, 104, 108),
    ("balance", doughnut, 919, 194, 177, 66, 220),
    ("split", table, 48, 487, 216, 148, 294),
    ("regions", bars, 1169, 382, 196, 156, 450),
    ("shell", terminal, 1053, 555, 312, 155, 614),
    ("weeks", matrix, 383, 726, 190, 104, 778),
    ("queries", feeds, 884, 730, 185, 95, 890),
]


def narrow(a, x, y):
    w = 240
    h = 121
    a.box(x, y, w, h, "#1e2936", "#223849")
    a.box(x + 1, y + 1, w - 2, 20, "#344352")
    for i, c in enumerate(["#ef897c", "#e7c379", "#7bc9a2"]):
        a.dot(x + 11 + i * 11, y + 10, 3, c)
    a.text(x + 130, y + 10, "analytics  —  duckdb", 10, "#dce5e9", True)
    for i, (s, c) in enumerate(
        [
            ("❯ duckdb -readonly ops.db", "#84dac7"),
            ("D SELECT sum(hours) AS used", "#b4ccff"),
            ("  FROM fact_capacity;", "#b4ccff"),
            ("  used       3577", "#f5cf96"),
            ("  1 row   •   0.013 s", "#9fb8c7"),
            ("D ▍", "#84dac7"),
        ]
    ):
        a.d.text((x + 10, y + 24 + i * 15), s, font=mono(11), fill=c)


def smallchart(a, x, y):
    chart(a, x, y, 160, 76)
    txt(a, x + 9, y + 15, "Capacity used", 11, navy, True)
    end(a, x + 151, y + 15, f"{ratio:.1%}", 14, green, True)
    for sy in (31, 43, 55):
        a.rule(x + 9, y + sy, x + 151, y + sy, line)
    pts = [
        (x + 9 + round(i * 142 / 12), y + 54 - round((n / b - 0.55) * 112))
        for i, (n, b) in enumerate(zip(weeks, forecast))
    ]
    a.d.polygon([(x + 9, y + 55)] + pts + [(x + 151, y + 55)], "#d9ede7")
    a.d.line(pts, green, 2)
    for i, k in enumerate(["Oct", "Nov", "Dec"]):
        a.text(x + 9 + 71 * i, y + 65, k, 10, muted, False, ["l", "c", "r"][i])


def pack(a):
    smallchart(a, 1460, 807)
    narrow(a, 1460, 675)
    for _, paint, x, y, w, h, sy in parts:
        paint(a, 1712, sy, w, h)


def landing(a):
    linechart(a, 467, 557, 381, 155, True)
    terminal(a, 862, 557, 325, 155)


def shader():
    rules = []
    for key, _, x, y, w, h, sy in parts:
        cond = "true"
        if key == "trend":
            cond = "view.y>=867."
        if key == "balance":
            cond = "view.y>=870."
        if key == "split":
            cond = "view.y>=839."
        if key == "regions":
            cond = "view.y>=850."
        if key == "queries":
            cond = "view.y>=800."
        if key == "weeks":
            cond = "view.x>=1390."
        rules.append(f"""    if({cond} && panel.x>={x}. && panel.x<{x + w}. && panel.y>={y}. && panel.y<{y + h}.)
       v=panel+vec2({1712 - x}.,{sy - y}.);""")
    return (
        """
  if(mode>1.5 && p.y>=95. && p.y<view.y-30.) {
    // Wrap surplus worksheet columns before the report atlas.
    if(v.x>=1459.)v.x=787.+mod(v.x-787.,672.);
    vec2 panel=p-floor((view-vec2(1408.,881.))*.5);
    if(view.x>=1340. && view.y>=800. && (view.x<1800. || view.y<900.)){
"""
        + "\n".join(rules)
        + """
      if(view.y<839. && panel.x>=48. && panel.x<225. && panel.y>=523. && panel.y<589.)
        v=panel+vec2(1664.,-303.);
    } else if(view.x>=1200. && view.y>=700. && (view.x<1800. || view.y<900.)) {
      // When there is less room, use the compact terminal below the right edge.
      vec2 left=p-vec2(16.,floor(view.y*.5)+54.);
      vec2 right=p-vec2(view.x-256.,view.y-269.+max(0.,1280.-view.x)*.44);
      if(all(greaterThanEqual(left,vec2(0.))) && left.x<177. && left.y<66.)
        v=left+vec2(1712.,220.);
      if(all(greaterThanEqual(right,vec2(0.))) && right.x<240. && right.y<121.)
        v=right+vec2(1460.,675.);
      vec2 trim=p-vec2(155.,view.y>=780. ? 222. : 183.);
      if(view.x>=1260. && all(greaterThanEqual(trim,vec2(0.))) && trim.x<160. && trim.y<76.)
        v=trim+vec2(1460.,807.);
    } else if(view.x>=1800. && view.y>=900.) {
      // Keep large-monitor reports by the outer edges, clear of a bigger board.
      vec2 L=p-vec2(18.,floor(view.y*.5)+48.);
      vec2 R=p-vec2(view.x-330.,view.y-325.);
      if(all(greaterThanEqual(L,vec2(0.))) && L.x<216. && L.y<148.)
        v=L+vec2(1712.,294.);
      if(all(greaterThanEqual(R,vec2(0.))) && R.x<312. && R.y<155.)
        v=R+vec2(1712.,614.);
      vec2 T=p-vec2(floor((view.x-1800.)*.5)+200.,241.);
      if(all(greaterThanEqual(T,vec2(0.))) && T.x<220. && T.y<104.)
        v=T+vec2(1712.,108.);
      vec2 B=p-vec2(view.x-214.,floor(view.y*.5)-64.);
      if(all(greaterThanEqual(B,vec2(0.))) && B.x<196. && B.y<156.)
        v=B+vec2(1712.,450.);
    }
  }
"""
    )
