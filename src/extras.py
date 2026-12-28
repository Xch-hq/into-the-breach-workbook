import re

from board import outline
from ui import Surface, blue, deep, green, ink, muted, red, white

dir_xy = [(1, -1), (1, 1), (-1, 1), (-1, -1)]


def arrow(a, x, y, i, col, length=7, width=2):
    dx, dy = dir_xy[i]
    ex, ey = x + dx * length, y + dy * round(0.75 * length)
    sx, sy = x - dx * length, y - dy * round(0.75 * length)
    a.rule(sx, sy, ex, ey, white, width + 2)
    a.rule(sx, sy, ex, ey, col, width)
    a.rule(ex, ey, ex - 6 * dx, ey, col, width)
    a.rule(ex, ey, ex, ey - 5 * dy, col, width)


def extra(g, n, w, h):
    a = Surface(w, h)
    if g == "combat" and n.startswith("melee_") and n[-1] in "0123":
        arrow(a, 10, 10, int(n[-1]), "#bb3437", 5, 2)
    elif g == "combat" and re.match(
        "arrow_(off_|hit_|guard_)?(right|left|up|down)$", n
    ):
        i = ["up", "right", "down", "left"].index(n.split("_")[-1])
        c = "#516e7f" if "off" in n else ("#b93141" if "hit" in n else "#157b54")
        arrow(a, 27, 20, i, c, 6, 2)
        if "hit" in n or "guard" in n:
            dx, dy = dir_xy[i]
            a.rule(27 + dx * 5, 20 + dy * 11, 27 + dx * 13, 20 + dy * 1, c, 2)
    elif g == "combat" and n in ("artillery_icon_up", "artillery_icon_down"):
        # The game mirrors the two arcs for the opposite two directions.
        up = n.endswith("_up")
        x = w // 2
        dy = -1 if up else 1
        a.rule(x + 4, 13 - dy * 3, x - 4, 13 + dy * 3, "#922832", 2)
        a.rule(x - 4, 13 + dy * 3, x + 1, 13 + dy * 3, "#922832", 2)
        a.rule(x - 4, 13 + dy * 3, x - 4, 13 - dy, "#922832", 2)
    elif g == "combat" and n == "turn_icon_1":
        a.box(5, 10, 13, 3, white)
        a.box(6, 11, 11, 1, "#ffffff")
    elif g == "combat" and n == "turn_icon_2":
        pass
    elif g == "combat/icons" and n == "icon_healthbar_shadow":
        pass
    elif g == "combat/icons" and n.startswith("warn_line"):
        y = 21
        if n.startswith("warn_line1"):
            a.rule(6, h - 5, 6, y, red)
            a.rule(6, y, w - 1, y, red)
        else:
            a.rule(0, y, w - 1, y, red)
    elif g == "combat" and n.startswith("projectile_arrow_") and n[-1] in "0123":
        arrow(a, 27, 20, int(n[-1]), "#bd3546", 6)
    elif g == "combat" and n in ("push_box", "joy_box"):
        outline(a, 28, 22, 54, 40, None, "#61736f", 1)
    elif g == "combat" and n in ("projectile_arrow_dot", "artillery_dot"):
        a.dot(w // 2, h // 2, 2, "#c25750" if n.startswith("projectile") else blue)
    elif g == "combat" and n == "deployment_arrow":
        a.rule(w // 2, 7, w // 2, 38, deep, 2)
        a.rule(9, 31, 15, 38, deep, 2)
        a.rule(15, 38, 21, 31, deep, 2)
    elif g == "combat" and n.startswith("fire"):
        if "front" not in n:
            for i in range(4):
                a.chip(31 + 62 * i, 27, 26, 15, "HOT", "#a33517", "#ffded3", 9)
    elif g == "effects" and n.startswith("hold_"):
        if n == "hold_front":
            a.chip(17, 17, 24, 9, "LOCK", "#944451", "#fff2ef", 7)
        if n[-1] in "0123":
            dx, dy = dir_xy[int(n[-1])]
            for i in range(-4, 5, 2):
                a.box(w // 2 + i * dx, h // 2 + int(0.75 * i) * dy, 2, 2, "#7e4c83")
    elif g == "effects" and n.startswith("smoke_") and w >= 276:
        if "back" in n and "OL" not in n:
            for i in range(w // 46):
                a.chip(i * 46 + 23, 19, 26, 14, "SM", muted, "#e7e9ef")
    elif g == "combat/icons" and n.startswith("icon_gridpower_"):
        if "glow" not in n:
            a.chip(
                w // 2,
                h // 2,
                12,
                12,
                "!",
                red if "gray" not in n else muted,
                "#fff6e9",
                10,
            )
    elif g == "combat/icons" and n in (
        "icon_move",
        "icon_move_glow",
        "icon_hp",
        "icon_hp_glow",
    ):
        a.box(2, h - 4, w - 4, 2, green if "move" in n else red)
    elif g == "combat/icons" and n.startswith("icon_emerge"):
        if "glow" not in n:
            a.chip(w // 2, 6, 20, 12, "+1", red, "#ffedeb", 10)
    elif g == "combat/icons" and n == "warn_spawn_tilewhite":
        outline(a, 26, 22, 50, 38, None, "#dc7770", 1)
    elif g == "combat/icons" and n in (
        "icon_danger",
        "icon_grapple",
        "icon_grapple_glow",
    ):
        if "glow" not in n:
            a.chip(
                w // 2,
                h // 2,
                19,
                13,
                "!" if n == "icon_danger" else "LK",
                red,
                "#fff6e9",
            )
    elif g == "ui/combat" and n.startswith("name_plate"):
        a.box(0, 0, w, h, "#e2efe9")
        a.box(0, 0, 3, h, green)
    elif g == "combat" and n == "iceblock":
        a.box(20, 23, 31, 21, None, "#65afc7", 2)
        a.box(20, 23, 8, 4, "#65afc7")
    elif g == "combat" and n.startswith(("creep", "acid_front")):
        for i in range(w // 62 if w % 62 == 0 else 8):
            a.box(i * 51 + 12, h // 2, 21, 2, "#779130")
    elif g == "combat" and (
        n.startswith("shield_back") or n.startswith("shield_front")
    ):
        if n == "shield_front":
            a.box(8, 10, 30, 21, None, "#3e91cf", 1)
            a.box(8, 10, 6, 5, blue)
        elif n != "shield_back":
            return None
    elif g == "combat" and n == "square_fire":
        outline(a, 27, 21, 54, 40, None, "#c45426", 2)
    elif g.startswith("mouse") and n.startswith("pointer"):
        if n == "pointer":
            a.d.polygon(
                [(1, 1), (1, 25), (7, 19), (12, 28), (16, 26), (11, 17), (20, 17)],
                ink,
                white,
                width=1,
            )
        else:
            c = muted if n.endswith("off") else (red if "combat" in n else deep)
            # spreadsheet selection cursor and its lower-right state cue
            x = 12
            y = 13
            a.box(x - 3, y - 10, 7, 21, white, c, 2)
            a.box(x - 10, y - 3, 21, 7, white, c, 2)
            a.box(x - 1, y - 3, 3, 7, white)
            a.box(x + 8, y + 8, 5, 5, c)
    else:
        return None
    return a
