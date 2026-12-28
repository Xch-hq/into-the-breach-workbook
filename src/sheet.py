import json

# Use our normal Workbook ribbon, navigation and all seven report modules in place.
import sys
from pathlib import Path

import reports as r
from ui import deep, green, ink, line, muted, page, white

a = page(2, desktop=True)
for k, func, x, y, w, h, yy in r.parts:
    if k != "balance":
        func(a, x, y, w, h)
a.box(0, 851, 1408, 30, "#f1f3f3", line)
for i, (x, label) in enumerate(
    [
        (125, "Overview"),
        (218, "Regions"),
        (323, "Allocation"),
        (426, "Resources"),
        (518, "History"),
        (580, "+"),
    ]
):
    if i == 2:
        a.box(x - 53, 852, 108, 29, white)
        a.box(x - 53, 878, 108, 3, green)
    a.text(x, 866, label, 13, deep if i == 2 else muted, i == 2)
a.text(1284, 866, "Ready          –   ───────  +       100%", 12, muted)


def label(x, y, s, sz=12, c=ink, b=False):
    a.text(x, y, s, sz, c, b, "l")


def value(x, y, s, sz=12, c=ink, b=False):
    a.text(x, y, s, sz, c, b, "r")


def card(x, y, w, h):
    a.box(x, y, w, h, "#ffffff", "#c0d2cc")


def rule(x, y, w):
    a.rule(x, y, x + w - 1, y, "#dce6e4")


def tag(x, y, col):
    a.box(x, y, 3, 15, col)


# Grid header and formula content will follow the selected cell.
a.box(8, 58, 66, 16, white)
a.box(182, 57, 1208, 17, white)
a.box(452, 80, 55, 14, "#f1f4f3")
a.text(480, 87, "H", 12, muted)
card(48, 113, 1048, 82)
a.box(48, 113, 5, 82, green)
label(68, 134, "OPERATIONS     /     Q4     /     RESOURCE PLANNING", 11, green, True)
label(67, 166, "Quarterly capacity review", 24, ink, True)
for u, title, v, c in [
    (504, "Planned hours", "5,400", ink),
    (710, "Reported hours", "3,577", green),
    (916, "Open hours", "1,823", "#326e9a"),
]:
    a.box(u - 21, 128, 1, 52, line)
    label(u, 136, title, 12, muted)
    label(u - 1, 164, v, 22, c, True)
r.doughnut(a, 919, 222, 177, 66)
card(919, 287, 177, 39)
label(931, 306, "Reporting weeks", 11, muted)
value(1081, 306, "13", 13, green, True)
card(48, 222, 124, 222)
a.box(49, 223, 122, 27, "#e5f2ed")
label(58, 236, "Region", 12, deep, True)
for i, s in enumerate(["All regions", "North", "East", "West", "Central", "South"]):
    y = 257 + i * 30
    a.box(55, y, 110, 25, "#e4f3ea" if not i else "#f6f9f9", green if not i else line)
    label(65, y + 12, s, 11, deep if not i else ink, not i)
    if not i:
        a.rule(147, y + 11, 150, y + 15, green, 2)
        a.rule(150, y + 15, 156, y + 8, green, 2)
# Month breakdown, same Q4 sample as the charts.
card(420, 222, 484, 104)
a.box(421, 223, 482, 23, "#e6f2ec")
for x, s in [
    (433, "Month"),
    (616, "Planned"),
    (706, "Reported"),
    (790, "Open"),
    (888, "Used"),
]:
    (label if x == 433 else value)(x, 235, s, 11, deep, True)
for i, (month, lo, hi) in enumerate(
    [("October", 0, 4), ("November", 4, 8), ("December", 8, 13)]
):
    p = sum(r.forecast[lo:hi])
    u = sum(r.weeks[lo:hi])
    y = 259 + 26 * i
    if i:
        rule(421, y - 13, 482)
    label(433, y, month)
    for x, n in [(616, p), (706, u), (790, p - u)]:
        value(x, y, f"{n:,}")
    value(888, y, f"{u / p:.1%}", 12, green, True)
card(1110, 113, 255, 230)
label(1125, 134, "Review checklist", 14, ink, True)
value(1349, 134, "3 / 4", 12, green, True)
a.box(1125, 153, 224, 4, line)
a.box(1125, 153, 168, 4, green)
for i, s in enumerate(
    [
        "Import regional hours",
        "Validate project codes",
        "Reconcile weekly totals",
        "Approve allocation",
    ]
):
    y = 184 + i * 38
    a.box(1126, y - 7, 14, 14, green if i < 3 else white, green if i < 3 else "#95a6a6")
    if i < 3:
        a.rule(1129, y, 1132, y + 3, white, 2)
        a.rule(1132, y + 3, 1137, y - 3, white, 2)
    label(1152, y, s, 12, ink)
    if i < 3:
        rule(1126, y + 19, 223)
# Weekly pivot table. Exact sheet boundaries let the native view select cells.
grid = [283, 395, 507, 619, 731, 843, 955, 1039]
a.box(283, 346, 757, 26, "#186e50")
label(296, 359, "Weekly allocation", 13, white, True)
value(1027, 359, "Q4    /    HOURS", 10, white, True)
head = ["Week", "Period", "Planned", "Reported", "Available", "Utilization", "Review"]
data = []
for i, (p, u) in enumerate(zip(r.forecast, r.weeks)):
    data.append(
        [
            f"W{40 + i}",
            ("Oct" if i < 4 else "Nov" if i < 8 else "Dec"),
            f"{p:,}",
            f"{u:,}",
            f"{p - u:,}",
            f"{u / p:.1%}",
            "High" if u / p > 0.70 else "Low" if u / p < 0.63 else "On plan",
        ]
    )
data.append(
    [
        "Total",
        "Q4",
        f"{r.plan:,}",
        f"{r.used:,}",
        f"{r.remaining:,}",
        f"{r.ratio:.1%}",
        "",
    ]
)
a.box(283, 372, 757, 16, "#e0eee8")
for i, t in enumerate(head):
    x = grid[i]
    right = grid[i + 1]
    label(x + 10, 380, t, 11, deep, True)
    a.d.polygon([(right - 14, 378), (right - 8, 378), (right - 11, 381)], "#579882")
for i, cols in enumerate(data):
    y = 388 + i * 21
    a.box(283, y, 757, 21, "#e1f1e9" if i == 13 else "#f5f9f8" if i % 2 else "#ffffff")
    for j, col in enumerate(cols):
        x = grid[j]
        right = grid[j + 1]
        c = ink
        a.rule(x, y, x, y + 20, "#d2e2dc")
        if j == 5:
            a.box(x + 4, y + 4, int(98 * float(col[:-1]) / 100), 13, "#b7ddce")
        if j == 6:
            c = {"Low": "#976519", "High": "#305d9b"}.get(col, muted)
        if j in (0, 1, 6):
            label(x + 10, y + 10, col, 12, c, i == 13)
        else:
            value(right - 11, y + 10, col, 12, c, i == 13)
    rule(283, y, 757)
a.box(283, 372, 757, 310, None, "#a9c6bb")
a.rule(283, 661, 1039, 661, green)
card(48, 694, 307, 136)
label(62, 711, "Regional capacity", 13, ink, True)
value(340, 711, "Hours available", 11, muted)
for i, (region, team, p, u) in enumerate(r.teams):
    y = 735 + i * 20
    label(62, y, region, 11)
    a.box(122, y - 4, 164, 9, "#e1e9ec")
    a.box(122, y - 4, round((p - u) / 720 * 164), 9, "#6598b7")
    value(340, y, f"{p - u:,}", 11, ink)
card(1092, 730, 273, 95)
label(1106, 746, "Data model", 12, ink, True)
for i, (s, z) in enumerate(
    [("Connection", "Local file"), ("Refresh", "Complete"), ("Period", "Weeks 40–52")]
):
    y = 767 + i * 20
    label(1106, y, s, 11, muted)
    value(1349, y, z, 11, green if i == 1 else ink, i == 1)
card(590, 726, 275, 104)
label(606, 744, "Utilization by month", 12, ink, True)
for i, (m, l, h) in enumerate([("Oct", 0, 4), ("Nov", 4, 8), ("Dec", 8, 13)]):
    y = 768 + 22 * i
    label(606, y, m, 11)
    q = sum(r.weeks[l:h]) / sum(r.forecast[l:h])
    a.box(640, y - 5, 141, 10, "#e1ebe9")
    a.box(640, y - 5, int(q * 141), 10, "#368d78")
    value(852, y, f"{q:.1%}", 11)
base = Path(sys.argv[1])
a.im.save(base / "Report.png")
(base / "cells.json").write_text(json.dumps({"cells": data, "x": grid}))
