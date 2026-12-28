# Workbook for Into the Breach

[中文说明](../README.md)

A spreadsheet theme for the macOS Steam release of Into the Breach. Unit IDs, cell borders and conditional formatting show the board state. The surrounding charts, sample hours and SQL terminal share a fictional quarterly plan.

![Allocation view](allocation.png)

## Install

You need a local Steam copy of version **1.2.93**, Apple Command Line Tools, the system Python 3 and the standard macOS fonts. Local builds were tested on Apple Silicon with macOS 26.6.2. This project has no Windows or Linux launcher.

1. Run the Steam game once. Back up your progress, save and quit. Workbook shares the original local profile.
2. If needed, run `xcode-select --install` and finish installing the tools.
3. Download and extract **Code → Download ZIP**. From Terminal in that folder, run `zsh install.command`. The script downloads Pillow into a temporary environment, verifies the game resources and builds both apps locally. Run as your normal user.
4. Open **Workbook** in Applications. Choose **Open recent** to continue or **New workbook** to start over. Quit before switching back to Steam. Achievements and Steam Cloud may be unavailable in standalone mode.

The default Steam folder is `~/Library/Application Support/Steam/steamapps/common/Into the Breach`. Use `--game "/path/to/Into the Breach"` for a custom library. To install in your own Applications folder, add `--apps "$HOME/Applications"`. Use `--check` for a temporary build without installation. Existing installations are never overwritten.

## Read the board

The 8×8 diamond is interactive. Shared edges mark neighbors. Green highlights show movement and red highlights show targets. P01, P02 and P03 represent the starting melee, cannon and artillery units. Red +1 marks an incoming unit. B, PWR and ZIP indicate a building, power facility and time pod. Use FIX to repair, Task order to inspect attack order and Submit to end the turn.

## Switch to a report

Press **F8**, **fn + F8** or **Control + Option + B** while Workbook is in front. Clicking **Report** and **Allocation** switches views too. Select a cell in the weekly table with the mouse or arrow keys to update the formula bar.

![Quarterly report](report.png)

The report uses sample data. It covers the game in a separate window and intercepts clicks. It does not intentionally mute or pause gameplay. Switching away hides the overlay, and capturing just the underlying window can reveal the board. Full screen gives the charts more room. Some game tooltips and effects remain visible.

## Remove

Quit both apps. In the same folder run `zsh install.command --uninstall`, repeating any custom paths used during installation. The installer verifies its marker and the bundle identifiers before removing the locally generated apps. The Steam game and save folder are left intact.

This is an unofficial visual mod inspired by a [Steam Community demonstration](https://steamcommunity.com/sharedfiles/filedetails/?id=3843409375). The illustrations were rendered with the project's own drawing code. The repository contains no game executable, proprietary resource archive, music or saves. Keep the local build on your machine.
