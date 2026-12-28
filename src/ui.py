import functools
import io
import re

# Standalone Office UI components rendered from text, rules, and layout primitives.
from PIL import Image, ImageDraw, ImageFont

import reports

ink = "#28353b"
muted = "#5b6b6a"
line = "#d4dcdb"
green = "#107c51"
deep = "#096441"
light = "#e3f4e9"
blue = "#175898"
red = "#ae3435"
white = "#fcfdfd"


@functools.lru_cache(None)
def font(sz, bold=False):
    return ImageFont.truetype(
        "/System/Library/Fonts/Supplemental/"
        + ("Arial Bold.ttf" if bold else "Arial.ttf"),
        sz,
    )


class Surface:
    def __init__(self, w, h, bg=None):
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), bg)
        self.d = ImageDraw.Draw(self.im)

    def box(self, x, y, w, h, fill=None, edge=None, b=1):
        if w > 0 and h > 0:
            self.d.rectangle([x, y, x + w - 1, y + h - 1], fill, edge, width=b)

    def text(self, x, y, s, sz=12, c=ink, b=False, align="c", width=0):
        while width and sz > 6 and font(sz, b).getlength(s) > width:
            sz -= 1
        f = font(sz, b)
        l, t, r, z = f.getbbox(s)
        if align == "c":
            x -= round((r + l) / 2)
        elif align == "r":
            x -= r
        self.d.text((x, round(y - (t + z) / 2)), s, font=f, fill=c)

    def rule(self, x, y, x2, y2, c=line, t=1):
        self.d.line([x, y, x2, y2], fill=c, width=t)

    def dot(self, x, y, r, c):
        self.d.ellipse([x - r, y - r, x + r, y + r], fill=c)

    def chip(self, x, y, w, h, s, c=green, fill=light, sz=10, b=True):
        a = int(x - w // 2)
        k = int(y - h // 2)
        self.box(a, k, w, h, fill, c)
        self.box(a, k, 2, h, c)
        self.text(x + 1, y, s, sz, c, b, width=w - 4)

    def png(self):
        tmp = io.BytesIO()
        self.im.save(tmp, format="PNG", compress_level=3)
        return tmp.getvalue()


def brand(a, x, y, s):
    u = s // 5
    a.box(x + u, y, 4 * u, 5 * u, "#21a366")
    a.box(x + u, y + 2 * u, 4 * u, 3 * u, "#138552")
    a.box(x + 3 * u, y + 2 * u, 2 * u, 3 * u, "#0d6843")
    a.box(x, y + u, 3 * u, 3 * u, "#075b39")
    a.text(x + 1.5 * u, y + 2.5 * u, "W", int(2.05 * u), white, True)


def page(mode, desktop=False):
    # Screen-space atlas: the game shader tiles the grid independently at every window size.
    width = 1408 if desktop else 2048
    a = Surface(width, 881 if desktop else 1024, white)
    a.box(0, 0, 2048, 29, "#10754a")
    # Workbook, quick access icons
    a.box(14, 7, 15, 15, None, white)
    a.rule(18, 7, 18, 21, white)
    a.rule(14, 12, 28, 12, white)
    a.rule(14, 16, 28, 16, white)
    a.text(43, 14, "AutoSave", 12, white, True, "l")
    a.d.rounded_rectangle([107, 7, 136, 21], 7, None, white)
    a.dot(128, 14, 4, white)
    a.box(155, 7, 14, 15, None, white)
    a.box(158, 7, 7, 6, white)
    a.box(158, 15, 8, 7, None, white)
    a.d.arc([183, 10, 197, 24], 220, 380, white, 2)
    a.d.polygon([(182, 8), (181, 16), (189, 15)], white)
    a.d.arc([211, 10, 225, 24], 160, 319, "#c1dfcf", 2)
    a.d.polygon([(225, 8), (226, 16), (218, 15)], "#c1dfcf")
    a.text(
        width // 2, 14, "Q4_Resource_Allocation.xlsx    -    Workbook", 13, white, True
    )
    a.text((width - 163), 14, "Local file", 12, "#ebfff4", False, "r")
    a.rule((width - 133), 14, (width - 123), 14, white)
    a.box((width - 86), 10, 10, 10, None, white)
    a.rule((width - 37), 10, (width - 28), 19, white)
    a.rule((width - 37), 19, (width - 28), 10, white)
    a.box(0, 29, 2048, 25, "#f5f6f6")
    a.rule(0, 53, 2047, 53, "#ced4d3")
    for x, txt in [
        (18, "File"),
        (70, "Home"),
        (137, "Insert"),
        (202, "Page Layout"),
        (309, "Formulas"),
        (397, "Data"),
        (460, "Review"),
        (531, "View"),
        (590, "Help"),
    ]:
        a.text(x, 41, txt, 13, deep if x == 70 else ink, x == 70, "l")
    a.box(66, 51, 45, 3, green)
    a.text((width - 23), 41, "Comments      |      Share", 12, deep, True, "r")
    a.box(0, 54, 2048, 25, "#f5f6f6")
    a.box(6, 56, 82, 20, white, "#c8cdcc")
    a.text(37, 65, "J10" if mode == 0 else "H8", 12)
    a.d.polygon([(74, 64), (80, 64), (77, 68)], muted)
    a.text(109, 65, "×", 15, muted)
    a.rule(126, 66, 129, 69, green, 2)
    a.rule(129, 69, 136, 61, green, 2)
    a.text(158, 65, "fx", 14, deep, True)
    a.box(178, 56, (width - 184), 20, white, "#c8cdcc")
    a.text(
        187,
        65,
        "=SUMIFS(Allocation[Hours], Allocation[Region], $G10, Allocation[Period], J$4)"
        if mode == 0
        else "=IFERROR(INDEX(Regions, MATCH($B8, Owners, 0), H$4), 0)",
        13,
        ink,
        False,
        "l",
    )
    # column and row tracks
    a.box(0, 79, 2048, 20, "#f2f4f3")
    a.rule(0, 79, 2047, 79, line)
    a.rule(0, 98, 2047, 98, "#c6cecb")
    a.box(0, 99, 35, 895, "#f4f5f5")
    a.rule(34, 79, 34, 993, "#c6cecb")
    a.d.polygon([(18, 94), (29, 94), (29, 83)], "#a7b5b0")
    for k in range(32):
        x = 35 + k * 72
        if k == (9 if mode == 0 else 7):
            a.box(x, 80, 72, 18, "#d4ebdf")
            a.box(x, 97, 72, 2, green)
        a.rule(x + 71, 80, x + 71, 98, "#c6cecb")
        a.text(
            x + 36,
            89,
            ("" if k < 26 else "A") + str(chr(65 + k % 26)),
            12,
            deep if k == (9 if mode == 0 else 7) else muted,
            k == (9 if mode == 0 else 7),
        )
    for i in range(41):
        y = 99 + i * 22
        a.text(17, y + 10, str(i + 1), 11, muted)
        a.rule(0, y + 21, 34, y + 21, "#c6cecb")
        a.rule(35, y + 21, 2047, y + 21, "#e6e9e8")
    for k in range(30):
        a.rule(106 + k * 72, 99, 106 + k * 72, 993, "#e6e9e8")

    if mode == 2:
        # Native 1408 x 881 desktop worksheet. Each board entry is two worksheet rows high.
        a.box(0, 79, 2048, 915, white)
        a.box(0, 79, 2048, 16, "#f1f4f3")
        a.box(0, 95, 60, 899, "#f1f4f3")
        a.d.polygon([(43, 91), (54, 91), (54, 81)], "#a7b5b0")
        for i in range(37):
            x = 60 + 56 * i
            if i == 7:
                a.box(x, 79, 56, 16, "#dbf1e2")
                a.box(x, 93, 56, 2, green)
            a.rule(x - 1, 79, x - 1, 94, "#cbd4d1")
            a.rule(x - 1, 95, x - 1, 993, "#e4e9e6")
            a.text(
                x + 28,
                87,
                ("" if i < 26 else "A") + chr(65 + i % 26),
                12,
                deep if i == 7 else muted,
                i == 7,
            )
        for k in range(43):
            y = 95 + 21 * k
            a.rule(0, y - 1, 59, y - 1, "#cbd4d1")
            a.rule(60, y - 1, 2047, y - 1, "#e4e9e6")
            a.text(31, y + 10, str(k + 1), 11, muted)
        a.rule(0, 79, 2047, 79, line)
    if mode == 0:
        a.box(0, 99, 346, 895, "#f3f7f5")
        a.box(345, 99, 1, 895, "#cddbd4")
        a.box(0, 99, 345, 80, "#e3efe9")
        brand(a, 28, 119, 40)
        a.text(84, 135, "Workbook", 22, deep, True, "l")
        a.text(84, 154, "FILE    /    LOCAL", 10, muted, True, "l")
        for i in range(5):
            y = 210 + i * 52
            a.box(0, y, 345, 45, "#e1efe8" if i == 0 else white)
            a.box(0, y, 5, 45, green if i == 0 else "#bdd4c8")
            a.text(38, y + 23, str(i + 1).zfill(2), 15, deep, True)
    if desktop:
        return a
    # Sheet tabs + status
    a.box(0, 994, 2048, 30, "#f1f3f3")
    a.rule(0, 994, 2047, 994, "#c6cecb")
    a.d.polygon([(25, 1004), (20, 1009), (25, 1014)], muted)
    a.d.polygon([(46, 1004), (51, 1009), (46, 1014)], muted)
    x = 80
    for i, (name, w) in enumerate(
        [
            ("Overview", 95),
            ("Regions", 93),
            ("Allocation", 110),
            ("Resources", 97),
            ("History", 82),
        ]
    ):
        if i == mode:
            a.box(x, 995, w, 29, white)
            a.box(x, 1021, w, 3, green)
        a.rule(x - 1, 1001, x - 1, 1017, line)
        a.text(x + w // 2, 1009, name, 13, deep if i == mode else muted, i == mode)
        x += w
    a.text(x + 23, 1009, "+", 19, muted)
    a.text((width - 224), 1009, "Ready", 12, muted)
    a.text((width - 182), 1009, "-", 16, ink)
    a.rule((width - 165), 1009, (width - 78), 1009, "#83928e")
    a.box((width - 120), 1003, 3, 13, green)
    a.text((width - 66), 1009, "+", 13)
    a.text((width - 27), 1009, "100%", 12)
    if mode == 0:
        # Workbook landing sheet, grid range G6:P20.
        x = 467
        y = 209
        a.box(x, y, 720, 330, white, "#c5d7cf")
        a.box(x, y, 720, 44, "#126d49")
        a.text(x + 17, y + 22, "Quarterly capacity plan", 18, white, True, "l")
        a.text(x + 702, y + 22, "Q4    /    OPERATIONS", 12, white, True, "r")
        labels = ["Region", "Owner", "Planned", "Used", "Available", "Utilization"]
        xx = [15, 117, 324, 411, 514, 565]
        a.box(x + 1, y + 44, 718, 33, "#e6f2ec")
        for j, l in enumerate(labels):
            a.text(x + xx[j], y + 60, l, 13, deep, True, "r" if j in (2, 3, 4) else "l")
        for i, (r, o, n, k) in enumerate(reports.rows):
            v = y + 77 + 41 * i
            if i == 5:
                a.box(x + 1, v, 718, 47, "#e7f3ed")
            elif i % 2:
                a.box(x + 1, v, 718, 41, "#f7faf8")
            a.rule(x, v, x + 718, v, line)
            for j, q in enumerate([r, o, f"{n:,}", f"{k:,}", f"{n - k:,}"]):
                a.text(x + xx[j], v + 20, q, 14, ink, i == 5, "r" if j > 1 else "l")
            a.box(x + 565, v + 15, 84, 10, "#dce9e3")
            a.box(x + 565, v + 15, int(84 * k / n), 10, "#20845f")
            a.text(x + 699, v + 20, str(round(k / n * 100)) + "%", 13, deep, True, "r")
        a.box(x + 216, y + 77, 119, 42, None, green, 2)
        a.box(x + 332, y + 115, 6, 6, green)
    if mode == 0:
        reports.landing(a)
    if mode == 2:
        reports.pack(a)
    # identifier for shader lookup in unused corner
    a.box(0, 0, 4, 4, (253, 2, 171 + mode, 255))
    return a


def textstrip(w, h, label, sub=""):
    a = Surface(w, h, white)
    a.box(0, 0, 3, h, green)
    a.box(0, h - 1, w, 1, line)
    a.text(w // 2, h // 2 - (7 if sub else 0), label, 13, deep, True, width=w - 6)
    if sub:
        a.text(w // 2, h // 2 + 9, sub, 10, muted, width=w - 6)
    return a


def unit_specs(src):
    dic = {
        "BaseUnit": dict(Height=1, PosX=-19, PosY=-4),
        "BaseEmerge": dict(Height=3, NumFrames=10, PosX=-24, PosY=0),
        "EnemyUnit": dict(Height=3, PosX=-19, PosY=-4),
        "MechIcon": dict(Height=1),
        "MechUnit": dict(Height=1),
    }
    md = {}
    for s in ["animations.lua", "advanced/ae_animations.lua"]:
        code = re.sub(r"--[^\n]*", "", (src / s).read_text())
        for m in re.finditer(r"(\w+)\s*=\s*(\w+):new\s*\(?\s*\{([^{}]*)\}", code):
            key, base, txt = m.groups()
            attrs = dict(dic.get(base, {}))
            attrs.update(
                {
                    k: int(q)
                    for k, q in re.findall(
                        r"(PosX|PosY|NumFrames|Height)\s*=\s*(-?\d+)", txt
                    )
                }
            )
            dic[key] = attrs
            im = re.search(r'Image\s*=\s*"([^"]+)"', txt)
            if im and "units/" in im[1]:
                md.setdefault(im[1].split("units/")[-1], attrs)
    return md


def short(n):
    return re.sub(
        "(_broken|_off|_ns|_Bw|_w|_h|_a|_death|_emerge|_disabled|_spawn|_hatch)+$",
        "",
        n,
    )


def unit(cat, name, w, h, meta, labels):
    info = meta.get(cat + "/" + name + ".png", {})
    u = Surface(w, h)
    g = short(name)
    if g.endswith("a") and g[:-1] in labels:
        g = g[:-1]
    n = info.get("NumFrames", 1)
    rows = info.get("Height", 1)
    if cat == "player":
        rows = 1
    if h > 68 and rows == 1:
        rows = (
            10
            if "jelly" in name
            else (
                5
                if "scorpion" in name
                else (4 if "hornet" in name or "firefly" in name else 3)
            )
        )
    if w > 95 and n == 1:
        n = next(
            (
                i
                for i in [4, 3, 6, 8, 10, 11, 12, 16]
                if w % i == 0 and 22 <= w / i <= 65
            ),
            1,
        )
    if w < 65:
        n = 1
    if h < 65:
        rows = 1
    fw, fh = w // n, h // rows
    tx = -info.get("PosX", -fw // 2)
    ty = 21 - info.get("PosY", 21 - fh // 2)
    if name.endswith(("_ns", "_h")):
        tx = fw // 2
        ty = fh // 2
    if cat == "aliens" and g.startswith(("rock", "debris")):
        cat = "mission"
    friendly = cat == "player"
    enemy = cat in ("aliens", "snowbots")
    code = labels.get(
        g,
        re.sub(r"^(?:mech|science|ranged|prime|brute|vek)_", "", g)
        .split("_")[0][:3]
        .upper(),
    )
    size = min(26, fw - 2)
    high = min(15, fh - 1)
    tx = max(size // 2 + 1, min(fw - size // 2 - 1, tx))
    ty = max(high // 2 + 1, min(fh - high // 2 - 1, ty))
    for j in range(rows):
        for i in range(n):
            if "death" in name and i >= n - 1:
                continue
            c, bg = (
                (deep, "#d7f2df")
                if friendly
                else ((red, "#fff0ee") if enemy else (blue, "#edf4ff"))
            )
            lab = code
            if enemy and rows > 1:
                if g == "jelly":
                    lab = "J" + str(j + 1)
                elif j == 1:
                    c = "#913549"
                    bg = "#ffc9c8"
                    lab = code[:2] + "+"
                elif j == 2:
                    c = white
                    bg = "#a32c43"
                    lab = code[:2] + "!"
                elif j >= 3:
                    lab = code[:2] + str(j + 1)
            if "broken" in name or "death" in name or "disabled" in name:
                c = "#707777"
                bg = "#e4e6e5"
                lab = code[:2] + "-"
            if "emerge" in name:
                lab = "+" + code[:2]
            u.chip(i * fw + tx, j * fh + ty, size, high, lab, c, bg, 10)
    return u
