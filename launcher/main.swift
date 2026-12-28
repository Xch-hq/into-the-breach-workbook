import AppKit
import Carbon.HIToolbox

let root = URL(
  fileURLWithPath: Bundle.main.object(forInfoDictionaryKey: "WorkbookGameDirectory") as! String,
  isDirectory: true)
let product = root.appendingPathComponent("OfficeUI/stage/ReportEngine.app", isDirectory: true)
let original = root.appendingPathComponent("Into the Breach.app", isDirectory: true)
let appID = "local.itb.workbook"
let signature: OSType = 0x5742_4b31
func message(_ title: String, _ text: String, _ confirm: Bool = false) -> Bool {
  NSApp.activate(ignoringOtherApps: true)
  let alert = NSAlert()
  alert.messageText = title
  alert.informativeText = text
  alert.addButton(withTitle: confirm ? "取消" : "好")
  if confirm { alert.addButton(withTitle: "继续启动") }
  return alert.runModal() == .alertSecondButtonReturn
}
func fail(_ title: String, _ text: String) -> Never {
  _ = message(title, text)
  exit(1)
}
func activeGame() -> NSRunningApplication? {
  NSRunningApplication.runningApplications(withBundleIdentifier: appID).first(where: {
    !$0.isTerminated
  })
}
final class Workbook: NSObject, NSApplicationDelegate {
  var game: NSRunningApplication?
  var report: ReportPanel!
  var keys = [EventHotKeyRef]()
  var handler: EventHandlerRef?
  var timer: Timer?
  var watching = false
  var isCovered = false
  var registering = false
  var lastAction: TimeInterval = 0
  var button: NSPanel!
  let label = SheetButton(frame: NSRect(x: 0, y: 0, width: 113, height: 23))
  var held = Set<UInt32>()
  var shownWarning = false
  func applicationDidFinishLaunching(_ notification: Notification) {
    if let existing = activeGame() {
      attached(existing)
      existing.activate(options: [.activateAllWindows])
      return
    }
    if !NSRunningApplication.runningApplications(withBundleIdentifier: "subset.Into-the-Breach")
      .isEmpty
    {
      fail("请先保存并关闭原版", "两个版本共用同一份本地进度。请完全退出原版，再打开 Workbook。")
    }
    guard Bundle(url: product)?.bundleIdentifier == appID,
      let ver = Bundle(url: original)?.object(forInfoDictionaryKey: "CFBundleShortVersionString")
        as? String,
      FileManager.default.fileExists(
        atPath: original.appendingPathComponent("Contents/Resources/resource.dat").path)
    else { fail("找不到本机安装文件", "请检查本机 Steam 里的 Into the Breach 和 OfficeUI 文件夹。") }
    if ver != "1.2.93" && !message("原版游戏版本已更新", "此办公界面适配 1.2.93，尚未在新版本验证。", true) { exit(0) }
    let config = NSWorkspace.OpenConfiguration()
    config.createsNewApplicationInstance = false
    config.activates = true
    NSWorkspace.shared.openApplication(at: product, configuration: config) { target, error in
      DispatchQueue.main.async {
        guard let target = target else {
          fail("无法启动 Workbook", error?.localizedDescription ?? "请检查办公版的安装文件。")
        }
        self.attached(target)
      }
    }
  }
  func application(
    _ application: NSApplication, continue userActivity: NSUserActivity,
    restorationHandler: @escaping ([NSUserActivityRestoring]) -> Void
  ) -> Bool {
    game?.unhide()
    gfocus()
    return true
  }
  func applicationShouldHandleReopen(_ sender: NSApplication, hasVisibleWindows flag: Bool) -> Bool
  {
    game?.unhide()
    game?.activate(options: [.activateAllWindows])
    return false
  }
  func attached(_ target: NSRunningApplication) {
    game = target
    let prefs: NSWindow.StyleMask = [.borderless, .nonactivatingPanel]
    report = ReportPanel(
      contentRect: NSRect(x: 0, y: 0, width: 1408, height: 881), styleMask: prefs,
      backing: .buffered, defer: false)
    report.title = "Q4 Resource Allocation"
    report.isOpaque = true
    report.hasShadow = false
    report.backgroundColor = .white
    report.isReleasedWhenClosed = false
    report.hidesOnDeactivate = false
    report.level = .floating
    report.isFloatingPanel = true
    report.becomesKeyOnlyIfNeeded = false
    report.collectionBehavior = [
      .canJoinAllSpaces, .fullScreenAuxiliary, .ignoresCycle, .stationary,
    ]
    report.animationBehavior = .none
    report.isMovable = false
    let view = ReportView(frame: report.contentRect(forFrameRect: report.frame))
    view.resume = { [weak self] in self?.setCover(false) }
    report.contentView = view
    button = NSPanel(contentRect: label.frame, styleMask: prefs, backing: .buffered, defer: false)
    button.title = "Workbook View"
    button.hasShadow = false
    button.isReleasedWhenClosed = false
    button.hidesOnDeactivate = false
    button.collectionBehavior = report.collectionBehavior
    button.animationBehavior = .none
    button.level = NSWindow.Level(rawValue: NSWindow.Level.floating.rawValue + 1)
    button.isMovable = false
    button.becomesKeyOnlyIfNeeded = true
    label.action = { [weak self] in
      guard let host = self else { return }
      host.setCover(!host.isCovered)
    }
    button.contentView = label
    label.setAccessibilityElement(true)
    label.setAccessibilityRole(.button)
    label.setAccessibilityLabel("Report   F8")
    var events = [
      EventTypeSpec(
        eventClass: OSType(kEventClassKeyboard), eventKind: UInt32(kEventHotKeyPressed)),
      EventTypeSpec(
        eventClass: OSType(kEventClassKeyboard), eventKind: UInt32(kEventHotKeyReleased)),
    ]
    let callback: EventHandlerUPP = { _, ev, data in
      guard let ev = ev, let data = data else { return OSStatus(eventNotHandledErr) }
      var id = EventHotKeyID()
      let rc = GetEventParameter(
        ev, EventParamName(kEventParamDirectObject), EventParamType(typeEventHotKeyID), nil,
        MemoryLayout<EventHotKeyID>.size, nil, &id)
      guard rc == noErr && id.signature == signature else { return OSStatus(eventNotHandledErr) }
      let host = Unmanaged<Workbook>.fromOpaque(data).takeUnretainedValue()
      host.handle(id.id, GetEventKind(ev) == UInt32(kEventHotKeyPressed))
      return noErr
    }
    let code = InstallEventHandler(
      GetApplicationEventTarget(), callback, 2, &events, Unmanaged.passUnretained(self).toOpaque(),
      &handler)
    guard code == noErr else { fail("快捷键暂不可用", "请保存并退出后再打开 Workbook。") }
    let center = NSWorkspace.shared.notificationCenter
    for event in [
      NSWorkspace.didActivateApplicationNotification, NSWorkspace.didHideApplicationNotification,
      NSWorkspace.didTerminateApplicationNotification, NSWorkspace.activeSpaceDidChangeNotification,
    ] {
      center.addObserver(self, selector: #selector(refresh), name: event, object: nil)
    }
    timer = Timer.scheduledTimer(withTimeInterval: 0.25, repeats: true) { [weak self] _ in
      self?.refresh()
    }
    refresh()
  }
  var inFront: Bool {
    guard let g = game, !g.isTerminated, !g.isHidden else { return false }
    let pid = NSWorkspace.shared.frontmostApplication?.processIdentifier
    return g.isActive || pid == g.processIdentifier || (isCovered && pid == getpid())
  }
  @objc func refresh() {
    guard let g = game else { return }
    if g.isTerminated {
      game = nil
      unregister()
      report.orderOut(nil)
      button.orderOut(nil)
      NSApp.terminate(nil)
      return
    }
    if inFront {
      if !watching { register() }
      positionReport()
    } else if watching || report.isVisible {
      unregister()
      report.orderOut(nil)
      button.orderOut(nil)
    }
  }
  func register() {
    if registering { return }
    registering = true
    watching = true
    defer { registering = false }
    let options = [(kVK_F8, 0, "F8"), (kVK_ANSI_B, controlKey | optionKey, "⌃⌥B")]
    var errors = [String]()
    for (i, pair) in options.enumerated() {
      var ref: EventHotKeyRef?
      let rc = RegisterEventHotKey(
        UInt32(pair.0), UInt32(pair.1), EventHotKeyID(signature: signature, id: UInt32(i + 1)),
        GetApplicationEventTarget(), 0, &ref)
      if rc == noErr, let k = ref { keys.append(k) } else { errors.append(pair.2) }
    }
    if !errors.isEmpty && !shownWarning {
      shownWarning = true
      let info = keys.isEmpty ? "请检查冲突的快捷键，再重新启动 Workbook。" : "请使用另一个快捷键切换报表。"
      _ = message("快捷键被占用", errors.joined(separator: "、") + " 当前不可用。" + info)
      gfocus()
    }
  }
  func gfocus() { game?.activate(options: [.activateAllWindows]) }
  func unregister() {
    for key in keys { UnregisterEventHotKey(key) }
    keys.removeAll()
    held.removeAll()
    watching = false
  }
  func handle(_ id: UInt32, _ down: Bool) {
    if !down {
      held.remove(id)
      return
    }
    guard inFront, held.insert(id).inserted else { return }
    let now = ProcessInfo.processInfo.systemUptime
    if now - lastAction < 0.15 { return }
    lastAction = now
    setCover(!isCovered)
  }
  func setCover(_ on: Bool) {
    isCovered = on
    label.covered = on
    label.setAccessibilityLabel(on ? "Allocation   F8" : "Report   F8")
    if on {
      positionReport()
    } else {
      report.orderOut(nil)
      gfocus()
    }
  }
  func positionReport() {
    guard let g = game, let screen = NSScreen.screens.first else { return }
    // Only the bounds of this game's visible window are needed, no screen capture.
    let windows =
      CGWindowListCopyWindowInfo([.optionOnScreenOnly, .excludeDesktopElements], kCGNullWindowID)
      as? [[String: Any]] ?? []
    var rect = NSRect.zero
    for w in windows where (w[kCGWindowOwnerPID as String] as? Int32) == g.processIdentifier {
      guard let r = w[kCGWindowBounds as String] as? [String: CGFloat],
        let x = r["X"], let y = r["Y"], let width = r["Width"], let height = r["Height"],
        width > 380, height > 240, width * height > rect.width * rect.height
      else { continue }
      rect = NSRect(x: x, y: screen.frame.maxY - y - height, width: width, height: height)
    }
    if rect.isEmpty {
      if report.isVisible { report.orderOut(nil) }
      button.orderOut(nil)
      return
    }
    let windowed = !NSScreen.screens.contains(where: {
      abs($0.frame.height - rect.height) < 3 && abs($0.frame.width - rect.width) < 3
    })
    let inset: CGFloat = windowed && !isCovered ? 28 : 0
    let center = rect.maxY - inset - (isCovered ? 14.5 * rect.height / 881 : 14.5)
    let buttonFrame = NSRect(
      x: rect.minX + min(264, rect.width * 0.205), y: (center - 11.5).rounded(), width: 113,
      height: 23)
    if button.frame != buttonFrame { button.setFrame(buttonFrame, display: false) }
    if !button.isVisible { button.orderFrontRegardless() }
    guard isCovered else { return }
    if report.frame != rect { report.setFrame(rect, display: false) }
    if !report.isVisible {
      report.makeKeyAndOrderFront(nil)
      report.makeFirstResponder(report.contentView)
      NSCursor.arrow.set()
      report.displayIfNeeded()
      button.orderFrontRegardless()
    }
  }
  func applicationWillTerminate(_ notification: Notification) {
    timer?.invalidate()
    unregister()
    if let handler = handler { RemoveEventHandler(handler) }
  }
}
WorkbookSearch.commandLine()
let app = NSApplication.shared
app.setActivationPolicy(.accessory)
let host = Workbook()
app.delegate = host
app.run()
