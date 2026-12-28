"""Build a local Workbook from a licensed Mac Steam installation."""

import argparse
import hashlib
import os
import plistlib
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SRC = Path(__file__).resolve().parent
DEFAULT_GAME = (
    Path.home() / "Library/Application Support/Steam/steamapps/common/Into the Breach"
)
VERSION = "1.2.93"
HASH = "529118d5b120b61cfef4091def5fea96b29f179a3cb077418aad6f3a0131d266"
ENGINE_ID = "local.itb.workbook"
LAUNCHER_ID = "local.itb.workbook.launcher"
APP_NAME = "Workbook.app"
MARKER = ".workbook-managed"
SCRIPT_DIRS = {"shadersOGL", "scripts", "localization", "chinese"}


def run(*args, **kw):
    subprocess.run([str(a) for a in args], check=True, **kw)


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as fp:
        for chunk in iter(lambda: fp.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def plist(app):
    return plistlib.loads((app / "Contents/Info.plist").read_bytes())


def verify_source(game):
    app = game / "Into the Breach.app"
    info = plist(app)
    if (
        info.get("CFBundleIdentifier") != "subset.Into-the-Breach"
        or info.get("CFBundleShortVersionString") != VERSION
    ):
        raise ValueError("Expected Into the Breach for Mac, Steam version " + VERSION)
    data = app / "Contents/Resources/resource.dat"
    if digest(data) != HASH:
        raise ValueError(
            "Unrecognized resource.dat. Use an unmodified Steam installation of 1.2.93."
        )
    return app


def mirror_resources(src, dst):
    """Materialize writable directories only. Preserve other installed assets by reference."""
    dst.mkdir()
    for entry in src.iterdir():
        dest = dst / entry.name
        if entry.name in ("resource.dat", "exe_icon.icns"):
            continue
        if entry.name in SCRIPT_DIRS and entry.is_dir():
            mirror_resources(entry, dest)
        else:
            dest.symlink_to(entry)


def sign(app, strict=False):
    run("/usr/bin/codesign", "--force", "--sign", "-", app)
    options = ["--strict"] if strict else []
    run("/usr/bin/codesign", "--verify", "--verbose", *options, app)


def build_engine(app, stage, icon):
    engine = stage / "ReportEngine.app"
    src = app / "Contents"
    dst = engine / "Contents"
    (dst / "MacOS").mkdir(parents=True)
    info = plist(app)
    shutil.copyfile(src / "MacOS" / info["CFBundleExecutable"], dst / "MacOS/Workbook")
    (dst / "MacOS/Workbook").chmod(0o755)
    shutil.copytree(
        src / "Frameworks", dst / "Frameworks", symlinks=True, copy_function=shutil.copy
    )
    info.update(
        CFBundleDisplayName="Workbook",
        CFBundleName="Workbook",
        CFBundleIdentifier=ENGINE_ID,
        CFBundleExecutable="Workbook",
        LSApplicationCategoryType="public.app-category.productivity",
    )
    (dst / "Info.plist").write_bytes(plistlib.dumps(info))
    source = src / "Resources"
    target = dst / "Resources"
    mirror_resources(source, target)
    shutil.copyfile(icon, target / "exe_icon.icns")
    shutil.copyfile(source / "resource.dat", target / "resource.dat")
    marker = stage / ".workbook-build"
    marker.touch(exist_ok=False)
    env = dict(os.environ, WORKBOOK_SOURCE=str(source), WORKBOOK_TARGET=str(target))
    for name in ("render.py", "styles.py", "check.py"):
        run(sys.executable, "-B", SRC / name, env=env)
    marker.unlink()
    sign(engine)


def build_launcher(game, folder, icon):
    launcher = folder / APP_NAME
    contents = launcher / "Contents"
    resources = contents / "Resources"
    resources.mkdir(parents=True)
    (contents / "MacOS").mkdir()
    shutil.copyfile(icon, resources / "Workbook.icns")
    run(sys.executable, "-B", SRC / "sheet.py", resources)
    sources = sorted((SRC.parent / "launcher").glob("*.swift"))
    run("xcrun", "swiftc", "-O", *sources, "-o", contents / "MacOS/LaunchWorkbook")
    info = dict(
        CFBundleDisplayName="Workbook",
        CFBundleExecutable="LaunchWorkbook",
        CFBundleIdentifier=LAUNCHER_ID,
        CFBundleIconFile="Workbook.icns",
        CFBundleName="Workbook",
        CFBundlePackageType="APPL",
        CFBundleInfoDictionaryVersion="6.0",
        CFBundleShortVersionString="1.3.2",
        CFBundleVersion="6",
        CFBundleDevelopmentRegion="en",
        NSHighResolutionCapable=True,
        NSPrincipalClass="NSApplication",
        CFBundleSupportedPlatforms=["MacOSX"],
        LSApplicationCategoryType="public.app-category.productivity",
        WorkbookGameDirectory=str(game),
    )
    (contents / "Info.plist").write_bytes(plistlib.dumps(info))
    sign(launcher, strict=True)
    return launcher


def build(game, temp):
    print("Checking the original installation…", flush=True)
    app = verify_source(game)
    run(sys.executable, "-B", SRC / "icon.py", temp)
    icon = temp / "Workbook.icns"
    office = temp / "OfficeUI"
    stage = office / "stage"
    print("Drawing the worksheet and checking resources…", flush=True)
    build_engine(app, stage, icon)
    print("Compiling the launcher…", flush=True)
    launcher = build_launcher(game, temp, icon)
    verify_source(game)
    (office / MARKER).write_text(LAUNCHER_ID + "\n")
    return office, launcher


def ensure_free(*paths):
    for p in paths:
        if os.path.lexists(p):
            raise FileExistsError(f"{p} already exists. Nothing will be overwritten.")


def ensure_closed():
    checks = subprocess.run(
        ["/usr/bin/pgrep", "-f", r"/MacOS/(LaunchWorkbook|Workbook|Into the Breach)$"],
        stdout=subprocess.DEVNULL,
    )
    if checks.returncode != 1:
        raise RuntimeError(
            "Please save and close both Into the Breach and Workbook first."
        )


def index(launcher, option):
    try:
        run(launcher / "Contents/MacOS/LaunchWorkbook", option, timeout=15)
    except (OSError, subprocess.SubprocessError):
        print("Spotlight did not respond. You can use Finder to open the app.")


def deploy(game, apps, office, launcher):
    destination = game / "OfficeUI"
    entry = apps / APP_NAME
    apps.mkdir(parents=True, exist_ok=True)
    ensure_free(destination, entry)
    with tempfile.TemporaryDirectory(dir=apps, prefix=".workbook-") as staging:
        local = Path(staging) / APP_NAME
        shutil.copytree(launcher, local, copy_function=shutil.copy)
        run("/usr/bin/codesign", "--verify", "--strict", local)
        ensure_closed()
        ensure_free(destination, entry)
        office.rename(destination)
        try:
            local.rename(entry)
        except BaseException:
            destination.rename(office)
            raise
    print("Installed", entry)
    index(entry, "--index-workbook")


def uninstall(game, apps):
    office = game / "OfficeUI"
    entry = apps / APP_NAME
    stage = office / "stage"
    engine = stage / "ReportEngine.app"
    marker = office / MARKER
    ensure_closed()
    if (
        any(p.is_symlink() for p in [entry, office, marker, stage, engine])
        or not marker.is_file()
        or marker.read_text().strip() != LAUNCHER_ID
        or plist(entry).get("CFBundleIdentifier") != LAUNCHER_ID
        or plist(entry).get("WorkbookGameDirectory") != str(game)
        or plist(engine).get("CFBundleIdentifier") != ENGINE_ID
        or {p.name for p in office.iterdir()} - {MARKER, "stage", ".DS_Store"}
        or {p.name for p in stage.iterdir()} - {"ReportEngine.app", ".DS_Store"}
    ):
        raise ValueError("These folders do not match this installer. No files removed.")
    index(entry, "--unindex-workbook")
    # Both app bundles are generated. The source game and save directory are outside them.
    shutil.rmtree(entry)
    shutil.rmtree(engine)
    marker.unlink()
    for p in [stage, office]:
        if not any(p.iterdir()):
            p.rmdir()
    print("Removed Workbook. Steam and save files are unchanged.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--game",
        type=Path,
        default=DEFAULT_GAME,
        help="Folder containing Into the Breach.app",
    )
    parser.add_argument(
        "--apps",
        type=Path,
        default=Path("/Applications"),
        help="Destination for Workbook.app",
    )
    group = parser.add_mutually_exclusive_group()
    group.add_argument(
        "--check",
        action="store_true",
        help="Build and verify in a temporary directory only",
    )
    group.add_argument(
        "--uninstall",
        action="store_true",
        help="Remove a copy created by this installer",
    )
    args = parser.parse_args()
    game = args.game.expanduser().resolve()
    apps = args.apps.expanduser().resolve()
    if sys.platform != "darwin" or os.geteuid() == 0:
        raise RuntimeError("Run on macOS as your normal user, without sudo.")
    if args.uninstall:
        uninstall(game, apps)
        return
    if not args.check:
        ensure_closed()
        ensure_free(game / "OfficeUI", apps / APP_NAME)
    with tempfile.TemporaryDirectory(
        dir=None if args.check else game, prefix=".workbook-"
    ) as scratch:
        office, launcher = build(game, Path(scratch))
        if args.check:
            print("Build verified. No app installed.")
        else:
            deploy(game, apps, office, launcher)


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, subprocess.CalledProcessError, RuntimeError) as err:
        raise SystemExit(f"Workbook: {err}")
