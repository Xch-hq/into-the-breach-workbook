"""Offline tests. No Steam installation, Spotlight edits or GUI required."""

import plistlib
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import install
import reports


class LocalInstall(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base = Path(tmp.name)
        self.apps = self.base / "Applications"
        self.game = self.base / "Game"
        self.apps.mkdir()
        self.game.mkdir()
        self.app = self.apps / "Workbook.app"
        self.office = self.game / "OfficeUI"
        self.engine = self.office / "stage/ReportEngine.app"
        self.original = self.game / "Into the Breach.app/Contents/Resources"
        self.original.mkdir(parents=True)
        self.source = self.original / "resource.dat"
        self.source.write_bytes(b"unchanged")

    def test_invalid_version(self):
        (self.original.parent / "Info.plist").write_bytes(
            plistlib.dumps({"CFBundleShortVersionString": "0"})
        )
        with self.assertRaises(ValueError):
            install.verify_source(self.game)
        self.assertFalse(self.office.exists())

    def test_no_clobber(self):
        self.app.symlink_to(self.base / "missing")
        with self.assertRaises(FileExistsError):
            install.ensure_free(self.office, self.app)

    def test_build_preserves_data(self):
        (self.original / "scripts").mkdir()
        lua = self.original / "scripts/images.lua"
        lua.write_text("original")
        dest = self.base / "build"
        install.mirror_resources(self.original, dest)
        self.assertFalse((dest / "resource.dat").exists())
        temp = dest / "scripts/images.tmp"
        temp.write_text("changed")
        temp.replace(dest / "scripts/images.lua")
        self.assertEqual(lua.read_text(), "original")

    @patch("install.ensure_closed")
    @patch("install.index")
    def test_remove_only_managed_bundles(self, update_index, closed):
        for app, identifier in [
            (self.app, install.LAUNCHER_ID),
            (self.engine, install.ENGINE_ID),
        ]:
            (app / "Contents").mkdir(parents=True)
            (app / "Contents/Info.plist").write_bytes(
                plistlib.dumps(
                    dict(
                        CFBundleIdentifier=identifier,
                        WorkbookGameDirectory=str(self.game),
                    )
                )
            )
        (self.engine / "Contents/linked-data").symlink_to(self.source)
        with self.assertRaises(ValueError):
            install.uninstall(self.game, self.apps)
        (self.office / install.MARKER).write_text(install.LAUNCHER_ID)
        extra = self.office / "personal-note"
        extra.touch()
        with self.assertRaises(ValueError):
            install.uninstall(self.game, self.apps)
        extra.unlink()
        install.uninstall(self.game, self.apps)
        self.assertEqual(self.source.read_bytes(), b"unchanged")
        self.assertFalse(self.app.exists())
        self.assertFalse(self.office.exists())
        update_index.assert_called_once()

    def test_report_totals(self):
        self.assertEqual(len(reports.forecast), 13)
        self.assertEqual(sum(reports.weeks), reports.used)
        self.assertEqual(sum(reports.forecast), reports.plan)


if __name__ == "__main__":
    unittest.main()
