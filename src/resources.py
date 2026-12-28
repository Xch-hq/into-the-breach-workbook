import os
import struct
from pathlib import Path

res = Path(os.environ["WORKBOOK_SOURCE"])
out = Path(os.environ["WORKBOOK_TARGET"])
if not (res / "resource.dat").is_file() or res.resolve() == out.resolve():
    raise RuntimeError("Separate source and target directories are required.")
if not out.is_dir() or not (out.parent.parent.parent / ".workbook-build").is_file():
    raise RuntimeError("Use install.command to build in a fresh staging folder.")


def readindex():
    with open(res / "resource.dat", "rb") as f:
        (n,) = struct.unpack("<I", f.read(4))
        for off in struct.unpack("<%dI" % n, f.read(n * 4)):
            f.seek(off)
            size, k = struct.unpack("<II", f.read(8))
            name = f.read(k).decode("utf8")
            start = f.tell()
            h = f.read(24)
            w, y = struct.unpack(">II", h[16:]) if h.startswith(b"\x89PNG") else (0, 0)
            yield (name, start, size, w, y)
