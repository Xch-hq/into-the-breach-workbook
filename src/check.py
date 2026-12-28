import csv
import io
import re
import struct

from PIL import Image

from resources import out, readindex, res

target = out.parent

original_size = (res / "resource.dat").stat().st_size
allfiles = list(readindex())
errs = []
for t in (out / "scripts/localization").rglob("*.csv"):
    if t.is_symlink():
        continue
    src = res / t.relative_to(out)

    def rows(p):
        with p.open(encoding="utf-8-sig", newline="") as fp:
            return list(csv.reader(fp))

    a, b = rows(src), rows(t)
    if len(a) != len(b):
        raise ValueError(f"Row count changed for {t.name}")
    print(t.relative_to(out), sum(x != y for x, y in zip(a, b)))
    for x, y in zip(a, b):
        if x != y:
            if x[:1] + x[2:] != y[:1] + y[2:] or sorted(
                re.findall("[$][0-9]", x[1])
            ) != sorted(re.findall("[$][0-9]", y[1])):
                errs.append((x[0], x[1], y[1]))

with open(out / "resource.dat", "rb") as f:
    (m,) = struct.unpack("<I", f.read(4))
    pos = struct.unpack("<%dI" % m, f.read(m * 4))
    c = 0
    for i, off in enumerate(pos):
        name0, pos0, length, w, h = allfiles[i]
        f.seek(off)
        size, k = struct.unpack("<II", f.read(8))
        name = f.read(k).decode("utf8")
        if name != name0:
            raise ValueError("Resource order changed")
        if off >= original_size:
            c += 1
            if name.endswith(".png"):
                im = Image.open(io.BytesIO(f.read(size)))
                im.verify()
                if im.size != (w, h) and im.size != (2048, 1024):
                    errs.append(name)
        else:
            if size != length or f.tell() != pos0:
                raise ValueError("Unexpected resource offset")
    print(m, "items,", c, "modified")
for a in target.rglob("*"):
    if a.is_symlink() and not a.exists():
        errs.append(a.as_posix())
print("Errors", errs)
if errs or m != len(allfiles) or c == 0:
    raise SystemExit("Validation failed")
