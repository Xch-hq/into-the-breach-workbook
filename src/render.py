import csv
import io
import re
import struct
from collections import Counter
from functools import lru_cache
from pathlib import Path

from board import cell, mark, outline, paint
from extras import extra
from resources import out, readindex, res
from ui import (
    Surface,
    blue,
    brand,
    deep,
    green,
    ink,
    light,
    line,
    muted,
    page,
    red,
    textstrip,
    unit,
    unit_specs,
    white,
)

meta = unit_specs(res / "scripts")
labels = dict(
    [
        s.split(":")
        for s in """mech_punch:P01 mech_tank:P02 mech_artillery:P03 mech_charge:CH mech_dstrike:SG mech_electric:EL mech_flame:FL mech_grav:GV mech_guard:GD mech_ice:IC mech_ignite:IG mech_jet:JT mech_judo:JD mech_laser:LS mech_leap:LP mech_mirror:MR mech_nano:NA mech_pulse:PL mech_rockart:RK mech_rocket:RT mech_science:DF mech_tele:SW mech_unstable:UN mech_wall:HK vek_beetle:VB vek_hornet:VH vek_scarab:VS scorpion:SC firefly:FF scarab:SR hornet:HN spider:SP spiderling:SL leaper:LP digger:DG blobber:BR beetle:BT crab:CR burrower:BW centipede:CP jelly:JS bouncer:BN starfish:ST moth:MO shaman:SH mosquito:MQ dungbeetle:DB burnbug:BB totem:TT blob:BL slime:SM train:TR trainarmor:TA civilian_1:CV tankacid_1:AC helicopter_1:HL dam:DM smalltank_1:TK terraformer_1:TF barrel:DR bomb:BM egg:EG""".split()
    ]
)
pilots = {
    r[0][:-5]: "".join(t[0] for t in r[1].split() if t)[:2]
    for r in list(
        csv.reader((res / "scripts/localization/Pawns.csv").open(encoding="utf-8-sig"))
    )[1:]
    if r and r[0].startswith("Pilot_") and r[0].endswith("_Name") and r[1]
}
strxy = {
    k: (-int(x), 21 - int(y))
    for k, x, y in re.findall(
        r"(\w+1)\s*=\s*Point\((-?\d+),\s*(-?\d+)\)",
        (res / "scripts/images.lua").read_text(),
    )
}


@lru_cache(None)
def sheet(mode):
    return page(mode).png()


def sprite(path, w, h):
    if not path.startswith("img/"):
        return None
    f = path[4:-4].replace("advanced/", "")
    g, _, n = f.rpartition("/")
    t = extra(g, n, w, h)
    if t is not None:
        return t
    if f in ("strategy/waterbg", "main_menus/space_stars"):
        return sheet(1)
    if f == "strategy/bg" or f.startswith("combat/background_"):
        return sheet(2)
    if g == "main_menus" and n == "bg0":
        return sheet(0)
    a = Surface(w, h)
    if f in (
        "strategy/watertile",
        "strategy/waterbg_transition",
        "combat/map_shadow",
        "combat/map_shadow_final",
        "combat/fall_shadow",
        "strategy/hangar_main",
        "strategy/hangar_crane",
        "strategy/hangar_lights",
        "strategy/hangar_fake",
        "strategy/hangar_sky_top",
        "strategy/hangar_sky_bottom",
        "strategy/hangar_platform_shadow",
        "ui/hangar/big_swirl",
        "ui/hangar/small_swirl",
    ) or n.startswith(("tooltipshadow", "text_shadow", "pod_smoke")):
        return a
    if g == "main_menus" and (n in ["bg1", "bg2", "bg3"] or n.startswith("space_")):
        return a
    if g == "main_menus" and n.startswith("title_"):
        # desktop title is part of the sheet
        return a
    if n == "Loading_main":
        a.box(0, 0, w, h, white, line)
        brand(a, 19, 21, 45)
        a.text(80, 32, "Workbook", 21, deep, True, "l")
        a.text(81, 53, "Loading resource plan...", 12, muted, False, "l")
        return a
    if g.startswith("units/"):
        if "color_boxes" in f:
            return None
        return unit(g.split("/")[1], n, w, h, meta, labels)
    if g.startswith("portraits/") and w % 61 == 0 and h == 61:
        n = re.sub("_(blink|glare|2)$", "", n)
        who = g.split("/")[1]
        t = {
            "pilots": ("STAFF", deep, light),
            "enemy": ("ISSUE", red, "#fff0ef"),
            "ceo": ("OWNER", blue, "#e0efff"),
        }.get(who, ("STAFF", deep, light))
        code = pilots.get(n, n.split("_")[-1][:2].upper())
        if who == "enemy":
            code = labels.get(re.sub("[12B]$", "", n.lower()), n[:2].upper())
        for i in range(w // 61):
            x = i * 61
            a.box(x, 0, 61, 61, white, line)
            a.box(x, 0, 61, 11, t[2])
            a.text(x + 30, 6, t[0], 7, t[1], True)
            a.text(x + 30, 27, code, 16, t[1], True, width=52)
            a.box(x + 16, 40, 29, 2, line)
        return a
    if g.startswith("weapons"):
        if (w, h) == (32, 80):
            a.box(0, 0, w, h, "#f2f6f4", line)
            a.text(16, 28, "+", 21, deep, True)
            a.text(16, 48, "FIX", 11, deep, True)
            return a
        if (w, h) != (60, 40):
            return None
        head = n.split("_")[0].lower()
        op = {
            "prime_punchmech": "SHIFT",
            "prime_punch": "SHIFT",
            "brute_tankmech": "LINE",
            "ranged_artillery": "OFFSET",
            "ranged_artillerymech": "OFFSET",
        }.get(
            n.lower(),
            re.sub("(?<=[a-z])([A-Z])", r" \1", n.split("_")[-1]).upper()[:10],
        )
        a.box(0, 0, w, h, white, line)
        a.box(0, 0, w, 12, "#e2f0ea")
        a.text(30, 6, "fx   " + head.upper(), 8, deep, True, width=56)
        a.text(30, 25, op, 10, ink, True, width=54)
        return a
    if g.startswith("achievements") and w == h == 64:
        a.box(0, 0, w, h, "#ecf7f2", green)
        a.text(32, 21, "#", 21, green, True)
        a.text(32, 43, n.split("_")[-1].upper(), 10, deep, True, width=58)
        return a
    if g == "combat/structures":
        s = n.split("_")[1]
        x, y = strxy.get(s, (w // 2, h // 2))
        label = {
            "power1": "PWR",
            "research1": "R&D",
            "timelab1": "LAB",
            "tower1": "HQ",
            "factory1": "MFG",
            "hospital1": "MED",
            "airfield1": "AIR",
            "solar1": "SOL",
            "radar1": "RF",
            "shield1": "DEF",
            "battery1": "BAT",
            "wind1": "WND",
            "energy1": "NRG",
            "bar1": "BAR",
            "recycle1": "REC",
        }.get(s, s[:3].upper())
        a.chip(
            max(12, min(x, w - 13)),
            max(7, min(y, h - 8)),
            26,
            15,
            label if "broken" not in n else "N/A",
            blue if "broken" not in n else muted,
            "#d9edff",
            9,
        )
        return a
    if g.startswith("combat/tiles_") or f in [
        "combat/square_plain",
        "combat/square_fadeaway",
    ]:
        if n.startswith("building_sheet"):
            for i in range(3):
                a.chip(i * 31 + 15, 26, 13, 13, "B", blue, "#e1efff", 9)
        elif n in ("mountain", "mountain_0", "mountain_0_broken", "pyramid"):
            cell(a, 28, 43, "#d5dfe0", "#83969a")
            a.d.polygon([(21, 33), (25, 28), (29, 33)], fill="#607477")
            a.d.polygon([(26, 33), (31, 26), (36, 33)], fill="#607477")
            a.text(28, 44, "M-1" if "broken" in n else "MT", 10, "#445960", True)
        elif n == "forest_0":
            outline(a, 25, 17, 46, 34, "#cfe9cc")
            a.text(25, 16, "FR", 10, "#346f43", True)
        elif (
            w == 56
            and not n.endswith("_front")
            and not n.startswith(("waterfall", "water_anim"))
        ):
            k = n.split("_")[0]
            fill, txt, fg = {
                "water": ("#dfefff", "~", "#286b9d"),
                "sand": ("#fcf3d9", "SD", "#936a20"),
                "hole": ("#e2e5e7", "NA", "#4b555b"),
                "acid": ("#ecf5cf", "AC", "#536d19"),
                "lava": ("#ffded1", "LV", "#a3432c"),
                "ice": ("#e1f8fa", "IC" if "crack" not in n else "IC-", "#227c8a"),
                "vines": ("#deebe7", "VN", deep),
                "flood": ("#daedf7", "~", blue),
                "snow": ("#eff6fb", "SN", blue),
            }.get(k, ("#f8fbfa", "", "#a3b5ad"))
            if "burnt" in n:
                txt = "BR"
            if "rail" in n:
                txt = "RL"
                fill = "#e3e9ec"
                fg = ink
            if "secret" in n:
                txt = "?"
                fg = red
            if "missilesilo" in n:
                txt = "MS"
                fg = red
            paint(a, k, n, txt, fg, fill)
        elif n.startswith(("conveyor", "supervolcano", "square_missile")):
            return None
        elif n in ("water_secret", "ice_1_secret", "ice_2_secret"):
            return None
        return a
    if g == "combat/pod" and n.startswith("crashed_pod"):
        if not n.endswith("empty"):
            a.chip(20, 13, 26, 14, "ZIP", "#89601d", "#fff0bb")
        return a
    if g == "combat" and n in ("emerge_loop", "emerge_intro", "emerge_crack"):
        for i in range(w // 56):
            outline(a, i * 56 + 28, 22, 52, 40, "#feeae7", "#ce6365", 1)
            a.chip(i * 56 + 28, 21, 22, 14, "+1", red, "#ffeded")
        return a
    if g == "combat" and n.startswith(("mine", "freeze_mine", "repair_mine")):
        a.chip(
            w // 2,
            23,
            25,
            13,
            "!" if n == "mine" else ("+" if "repair" in n else "IC"),
            red if n == "mine" else blue,
            "#fff1db",
        )
        return a
    if g == "combat" and n.startswith("square"):
        return mark(a, n)
    if n == "warningstripes":
        for i in range(6):
            for j in range(5):
                a.box(i * 54 + 14 + j * 5, 27, 3, 3, white)
        return a
    if g == "ui/combat" and n.startswith("attackorder"):
        a.box(
            1,
            2,
            w - 2,
            70,
            "#d6f0e2" if "select" in n else white,
            green if "select" in n else "#b5c9be",
        )
        for i, z in enumerate([18, 13, 9]):
            a.box(w // 2 - 10, 12 + i * 5, z, 2, deep)
        return a
    if g == "ui/combat" and n.startswith("turn_"):
        a.box(0, 0, w, h, "#f1f9f5")
        a.box(0, 0, w, 2, green)
        a.box(0, h - 2, w, 2, green)
        return a
    if n.startswith("warn_enemy_activity"):
        return a
    if g == "ui/overlay":
        a.text(7, 10, n[-1], 12, deep, True)
        return a
    if g == "ui" and n.startswith("options"):
        for y in [-1, 0, 1]:
            a.box(w // 5, h // 2 + y * w // 5, 3 * w // 5, 2, deep)
        return a
    if f.startswith(("ui/corps/", "strategy/corp/")) or f in [
        "strategy/hangar_background",
        "ui/hangar/hangar",
    ]:
        for x in range(0, w, 48):
            a.rule(x, 0, x, h, "#dce8e1")
        for y in range(0, h, 20):
            a.rule(0, y, w, y, "#dce8e1")
        return a
    if f.startswith("strategy/island_art"):
        return textstrip(w, h, "REGION 0" + str(int(n[-1]) + 1), "Allocation")
    if g == "combat/icons" and n in (
        "icon_emerge",
        "icon_emerge_cb",
        "icon_hp",
        "icon_move",
        "icon_flying",
        "icon_massive",
        "icon_fire",
        "icon_acid",
        "icon_shield",
        "icon_armor",
        "icon_smoke",
        "icon_frozen",
        "icon_water",
        "icon_power",
    ):
        c = red if n.startswith("icon_emerge") or n == "icon_fire" else deep
        code = {
            "icon_hp": "+",
            "icon_move": "M",
            "icon_flying": "F",
            "icon_massive": "W",
            "icon_fire": "!",
            "icon_acid": "A",
            "icon_shield": "S",
            "icon_armor": "D",
            "icon_smoke": "~",
            "icon_frozen": "IC",
            "icon_water": "W",
            "icon_power": "P",
        }.get(n, "+1")
        a.chip(w // 2, h // 2, w - 2, min(h - 2, 15), code, c, white, 10)
        return a
    if g == "ui" and n.startswith(("star", "power", "pod", "core", "flask", "people")):
        lab = {
            "star": "R",
            "power": "P",
            "pod": "Z",
            "core": "C",
            "flask": "F",
            "people": "#",
        }[n.split("_")[0]]
        co = (
            muted
            if "off" in n
            else {"R": "#92631a", "P": deep, "C": blue}.get(lab, deep)
        )
        a.chip(w // 2, h // 2, w - 2, min(h - 2, 16), lab, co, white, 11)
        return a
    return None


def compile_data():
    entries = list(readindex())
    stream = io.BytesIO()
    total = (res / "resource.dat").stat().st_size
    with (res / "resource.dat").open("rb") as fp:
        idx = bytearray(fp.read(4 + len(entries) * 4))
    count = Counter()
    for i, (name, offset, len0, w, h) in enumerate(entries):
        if name.startswith("fonts/Justin") or name == "fonts/c&c.ttf":
            fontfile = (
                "Arial Bold.ttf"
                if "Bold" in name
                or name in ["fonts/Justin15.ttf", "fonts/Justin13.ttf", "fonts/c&c.ttf"]
                else "Arial.ttf"
            )
            data = Path("/System/Library/Fonts/Supplemental", fontfile).read_bytes()
        else:
            s = sprite(name, w, h)
            if s is None:
                continue
            data = s if isinstance(s, bytes) else s.png()
        count[name.split("/")[1]] += 1
        struct.pack_into("<I", idx, 4 + 4 * i, total + stream.tell())
        fn = name.encode()
        stream.write(struct.pack("<II", len(data), len(fn)))
        stream.write(fn)
        stream.write(data)
    print(sum(count.values()), count, stream.tell())
    d = out / "resource.dat"
    if d.is_symlink() or d.samefile(res / "resource.dat"):
        raise RuntimeError("Refusing to overwrite the original game package")
    with d.open("rb+") as fp:
        fp.seek(total)
        fp.write(stream.getvalue())
        fp.truncate()
        fp.seek(0)
        fp.write(idx)


if __name__ == "__main__":
    compile_data()
