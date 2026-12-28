"""Exercise the full install and uninstall using a disposable Steam directory."""

import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import install


def test_build(source):
    app = install.verify_source(source)
    with (
        tempfile.TemporaryDirectory() as temp,
        patch("install.index"),
        patch("install.ensure_closed"),
    ):
        folder = Path(temp)
        game = folder / "Steam library"
        game.mkdir()
        (game / app.name).symlink_to(app)
        apps = folder / "Applications"
        scratch = game / "staging"
        scratch.mkdir()
        office, launcher = install.build(game, scratch)
        install.deploy(game, apps, office, launcher)
        installed = apps / "Workbook.app"
        assert install.plist(installed)["WorkbookGameDirectory"] == str(game)
        for target in [installed, game / "OfficeUI/stage/ReportEngine.app"]:
            install.run("/usr/bin/codesign", "--verify", "--verbose", target)
        install.uninstall(game, apps)
        assert not installed.exists()
        assert not (game / "OfficeUI").exists()
        install.verify_source(source)
    print("Integration test passed.")


if __name__ == "__main__":
    test_build(
        Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else install.DEFAULT_GAME
    )
