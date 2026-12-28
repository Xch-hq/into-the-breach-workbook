from ui import white


# Tile centres advance by (+/-28, 21). Each pair of successive runs covers exactly 56 pixels.
def cell(a, cx, cy, fill, edge="#aabdb8", depth=0, side=("#bbccc6", "#aabeb8")):
    top = cy - 21
    if depth:
        for i in range(21):
            r = int((20.5 - i) * 4 / 3 + 0.5)
            a.rule(cx - r, cy + i + depth, cx - 1, cy + i + depth, side[0])
            a.rule(cx, cy + i + depth, cx + r - 1, cy + i + depth, side[1])
        for i in range(28):
            y = cy + int((i + 0.5) * 0.75)
            a.rule(cx - 28 + i, y, cx - 28 + i, y + depth - 1, side[0])
            a.rule(cx + 27 - i, y, cx + 27 - i, y + depth - 1, side[1])
            a.box(cx - 28 + i, y + depth, 1, 1, "#879e97")
            a.box(cx + 27 - i, y + depth, 1, 1, "#879e97")
    for j in range(42):
        r = int((min(j, 41 - j) + 0.5) * 4 / 3 + 0.5)
        y = top + j
        a.rule(cx - r, y, cx + r - 1, y, fill)
        if edge:
            i = min(j, 41 - j)
            width = max(1, r - int((i - 0.5) * 4 / 3 + 0.5))
            a.box(cx - r, y, width, 1, edge)
            a.box(cx + r - width, y, width, 1, edge)


def outline(a, x, y, w=56, h=42, fill=None, edge=None, t=1, side=None):
    pts = [
        (x - 1, y - h // 2),
        (x, y - h // 2),
        (x + w // 2 - 1, y - 1),
        (x + w // 2 - 1, y),
        (x, y + h // 2 - 1),
        (x - 1, y + h // 2 - 1),
        (x - w // 2, y),
        (x - w // 2, y - 1),
    ]
    if fill:
        a.d.polygon(pts, fill)
    if edge:
        if side == "l":
            pts = pts[7:] + pts[:1]
        elif side == "u":
            pts = pts[1:3]
        else:
            pts = pts + [pts[0]]
        a.d.line(pts, edge, width=t, joint="curve")


def paint(a, k, n, txt, fg, fill):
    deepwater = k in ("water", "acid", "lava", "flood")
    fill = {
        "water": "#c7e5f7",
        "acid": "#e0f3b3",
        "hole": "#526467",
        "ice": "#def6fc",
        "lava": "#ffd4b5",
        "sand": "#ffedc4",
        "flood": "#c7e5f7",
    }.get(k, fill)
    y = 28 if deepwater else (25 if k == "ice" else 22)
    if k == "hole":
        fg = white
    if k in ("ground", "square", "snow") and not txt:
        fill = "#f0f6f4"
    if k in ("water", "ice", "flood", "acid", "lava"):
        cell(a, 28, 22, "#aec5ca", "#8fa8a4", 7)
    cell(
        a, 28, y, fill, "#9eb6ae" if not deepwater else "#77acc9", 1 if deepwater else 7
    )
    if txt == "~":
        for dy in (-2, 2):
            a.d.line(
                [
                    (20, y + dy + 1),
                    (24, y + dy - 1),
                    (31, y + dy + 1),
                    (35, y + dy - 1),
                ],
                "#4d8db7",
                width=1,
            )
    elif txt:
        a.text(28, y - 1, txt, 10, fg, True)


def mark(a, n):
    whiteMask = "#fe0299" if n == "square" else "#ffffff"
    if n.startswith("square_line"):
        whiteMask = "#fe0277"
        side = "l" if n.endswith("_l") else ("u" if n.endswith("_u") else None)
        outline(a, 28, 22, 56, 42, None, whiteMask, 1, side)
    elif n == "square_small":
        outline(a, 27, 21, 26, 20, whiteMask)
    elif n == "square_outline":
        outline(a, 27, 21, 54, 40, None, whiteMask, 3)
    else:
        outline(a, 27, 21, 54, 40, whiteMask)
    return a
