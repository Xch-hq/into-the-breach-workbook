# Workbook · Into the Breach 办公版

把战场放进一份季度资源分配表。棋盘上用部门编号表示机甲，用条件格式标出移动范围，旁边是工时趋势、区域报表和一个模拟 SQL 终端。按 **F8**，战场就会切换到一张可选中单元格的工时表。

**macOS · Steam 1.2.93 · 中文 / English**　[English guide](docs/README.en.md) · [读懂棋盘](#读懂棋盘) · [卸载](#卸载)

![办公版棋盘示意，绿色单位位于中心，左右为数据报表](docs/allocation.png)

## 安装

需要自己拥有并安装 Steam 版 **Into the Breach 1.2.93**。已在 Apple Silicon、macOS 26.6.2 上验证本地构建。其他游戏版本会在校验时停止。没有 Windows 或 Linux 启动器。

1. 在 Steam 里运行一次原版，保存并完全退出。两个版本共用本地进度，建议先备份存档。
2. 安装 Apple Command Line Tools。已有 Swift 编译器、系统 Python 3 和 `iconutil` 可跳过这一步。在终端运行 `xcode-select --install`，等待系统完成安装。
3. 用 GitHub 的 **Code → Download ZIP** 下载并解压。打开终端，输入 `cd` 加一个空格，把解压后的文件夹拖进终端，按回车。
4. 在该目录运行以下命令。无需管理员权限。安装过程会用临时 Python 环境下载 Pillow，生成本机资源并编译启动器。

```sh
zsh install.command
```

安装成功后，在访达的「应用程序」中双击绿色表格图标 **Workbook**。也可以按 **⌘ 空格** 搜索 `Workbook`。进入首页后，选 **Open recent** 继续游戏，选 **New workbook** 开始新一局。

<details>
<summary>自定义 Steam 库、个人应用程序目录和安装前检查</summary>

默认读取 `~/Library/Application Support/Steam/steamapps/common/Into the Breach`。自定义路径应指向包含 `Into the Breach.app` 的文件夹。

```sh
zsh install.command --game "/Volumes/Games/SteamLibrary/steamapps/common/Into the Breach"
```

如果没有写入系统「应用程序」目录的权限，可安装到个人目录。

```sh
zsh install.command --apps "$HOME/Applications"
```

只构建并校验，完成后自动清理临时文件。

```sh
zsh install.command --check
```

安装器发现已有 `OfficeUI` 或同名应用时会停止。请先确认旧版本的来源，不要直接覆盖同名文件。

</details>

## 读懂棋盘

<img src="docs/board.png" width="420" alt="选中 P03 时，四个共边邻格呈绿色">

中间的 8×8 菱形是可操作区域。共边为相邻，只有一个角相接的两格属于对角。选中单位后查看绿色移动范围，选择武器后查看红色瞄准范围。

| 标记或按钮 | 对应操作 |
| --- | --- |
| P01 · P02 · P03 | 初始小队的近战、直射、远程单位 |
| 红色编号 · +1 | 敌方单位、敌方增援点 |
| B · PWR · ZIP | 建筑、电力设施、时间舱 |
| 蓝色波纹 · FR · MT | 水域、树林、山地 |
| SHIFT · LINE · OFFSET | 初始小队的三种武器，右键取消瞄准 |
| FIX · Undo · Reset row | 维修、撤销移动、重置本回合 |
| Task order · Submit | 查看行动顺序、结束回合 |

## 报表模式

在 Workbook 前台按 **F8** 或 **Control + Option + B** 切换。若键盘把 F8 用作播放键，请按 **fn + F8**。也可点左上角 **Report** 进入，点同一位置的 **Allocation** 返回。

![季度工时报表，包含每周明细、利用率和区域工时](docs/report.png)

在 Weekly allocation 中点击单元格或按方向键，公式栏会随选中项变化。报表和 SQL 终端使用示例数据，无法编辑真实文档，也不会连接数据库。

- 报表在单独的窗口中覆盖棋盘并拦截点击。切换不会主动暂停或静音。切到其他应用时覆盖层会收起，单独共享或录制游戏窗口可能仍显示棋盘。
- 推荐全屏。小窗口会减少周边图表。部分技能说明、过场、窗口标题和特效仍会显示游戏内容。
- 从 Steam 启动原版前先退出 Workbook。独立启动时，Steam 成就和云同步无法保证。

## 卸载

退出游戏，在解压目录运行以下命令。如安装时指定了 `--game` 或 `--apps`，卸载时带上同样参数。

```sh
zsh install.command --uninstall
```

卸载工具会检查安装标记和两个应用的标识，只移除本安装器生成的应用。游戏目录中的原版应用和存档目录不在删除范围内。

## 开发与验证

- `src/` 读取本机资源目录，绘制表格与图标，生成图形和本地化补丁，检查资源表、PNG 和中英文占位符。
- `launcher/` 使用 Swift 和 AppKit 实现启动、快捷键、报表交互及 Spotlight 入口。
- `tests/` 包含安装保护和数据一致性测试，另有使用本机 Steam 副本的临时安装与卸载测试。

在已安装 `requirements.txt` 依赖的 Python 3 环境中运行。最后一条命令需要本机游戏。

```sh
python3 -m unittest discover -s tests -v
xcrun swiftc -typecheck launcher/*.swift
python3 tests/integration.py
```

## 文件与来源

这是非官方界面模组，灵感来自[这条 Steam 社区演示](https://steamcommunity.com/sharedfiles/filedetails/?id=3843409375)。示意图由本项目的绘图组件生成，实际画面依分辨率和游戏状态而异。

仓库只提供模组代码和原创界面示意图。安装器在本机读取已有安装，在游戏目录下生成 `OfficeUI/stage/ReportEngine.app`，保留对原版资源的引用，并对生成的应用做本地签名。请勿将生成的应用、游戏文件或存档提交到仓库。Into the Breach 及相关游戏内容归各自权利人所有。
