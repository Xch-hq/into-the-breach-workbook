import subprocess
import sys
from pathlib import Path

from ui import Surface

folder = Path(sys.argv[1]) / "Workbook.iconset"
folder.mkdir(exist_ok=True)
for res in (16, 32, 128, 256, 512):
    for k in (1, 2):
        w = res * k
        u = w / 100
        a = Surface(w, w)
        a.d.rounded_rectangle([u * 7, u * 7, u * 93, u * 93], u * 19, fill="#0a6d48")
        a.d.rounded_rectangle([u * 21, u * 24, u * 79, u * 76], u * 5, fill="#f7fffc")
        for i in range(3):
            for j in range(3):
                a.box(
                    round((25 + i * 17.5) * u),
                    round((37 + j * 12) * u),
                    max(1, round(15 * u)),
                    max(1, round(10 * u)),
                    ["#108352", "#69ca99", "#bfeace"][i],
                )
        a.box(round(u * 25), round(u * 28), round(50 * u), round(6 * u), "#0c814f")
        (
            folder / ("icon_%dx%d%s.png" % (res, res, "@2x" if k == 2 else ""))
        ).write_bytes(a.png())
subprocess.run(["iconutil", "-c", "icns", folder], check=True)
