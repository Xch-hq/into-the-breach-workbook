import AppKit
import Carbon.HIToolbox

struct Grid: Decodable {
  let cells: [[String]]
  let x: [CGFloat]
}
final class ReportView: NSView {
  let sheet = NSImage(contentsOf: Bundle.main.url(forResource: "Report", withExtension: "png")!)!
  let grid = try! JSONDecoder().decode(
    Grid.self, from: Data(contentsOf: Bundle.main.url(forResource: "cells", withExtension: "json")!)
  )
  var column = 5
  var row = 5
  var resume: (() -> Void)?
  override var isFlipped: Bool { true }
  override var acceptsFirstResponder: Bool { true }
  override var isOpaque: Bool { true }
  override func acceptsFirstMouse(for event: NSEvent?) -> Bool { true }
  override func resetCursorRects() { addCursorRect(bounds, cursor: .arrow) }
  override func draw(_ dirtyRect: NSRect) {
    NSColor.white.setFill()
    bounds.fill()
    sheet.draw(
      in: bounds, from: .zero, operation: .copy, fraction: 1, respectFlipped: true,
      hints: [.interpolation: NSImageInterpolation.high])
    let tr = NSAffineTransform()
    tr.scaleX(by: bounds.width / 1408, yBy: bounds.height / 881)
    tr.concat()
    let green = NSColor(srgbRed: 0.055, green: 0.465, blue: 0.31, alpha: 1)
    let ink = NSColor(srgbRed: 0.15, green: 0.22, blue: 0.24, alpha: 1)
    let col = ["E", "G", "I", "K", "M", "O", "Q"][column]
    let n = row + 15
    var formula = grid.cells[row][column]
    if column == 4 { formula = "=I\(n)-K\(n)" }
    if column == 5 { formula = "=IFERROR(K\(n)/I\(n), 0)" }
    if column == 6 && row < 13 {
      formula = "=IF(O\(n)>70%, \"High\", IF(O\(n)<63%, \"Low\", \"On plan\"))"
    }
    if row == 13 && (2...4).contains(column) { formula = "=SUM(\(col)15:\(col)27)" }
    func drawText(
      _ s: String, _ x: CGFloat, _ y: CGFloat, _ size: CGFloat = 12, _ c: NSColor? = nil
    ) {
      (s as NSString).draw(
        at: NSPoint(x: x, y: y),
        withAttributes: [.font: NSFont.systemFont(ofSize: size), .foregroundColor: c ?? ink])
    }
    let x = grid.x[column]
    let y = CGFloat(388 + 21 * row)
    let w = grid.x[column + 1] - x
    let shade = NSColor(srgbRed: 0.858, green: 0.941, blue: 0.89, alpha: 1)
    drawText(col + String(n), 25, 58)
    drawText(formula, 187, 57, 13)
    shade.setFill()
    NSRect(x: x + 1, y: 80, width: 55, height: 14).fill()
    drawText(col, x + 24, 80, 12, green)
    green.setFill()
    NSRect(x: x + 1, y: 92, width: 55, height: 2).fill()
    let border = NSBezierPath(rect: NSRect(x: x, y: y, width: w, height: 21))
    border.lineWidth = 2
    green.setStroke()
    border.stroke()
    NSRect(x: x + w - 3, y: y + 18, width: 6, height: 6).fill()
  }
  override func mouseDown(with e: NSEvent) {
    let q = convert(e.locationInWindow, from: nil)
    let x = q.x * 1408 / bounds.width
    let y = q.y * 881 / bounds.height
    if y >= 388, y < 682, x >= grid.x[0], x < grid.x.last! {
      row = Int((y - 388) / 21)
      column = grid.x.lastIndex(where: { $0 <= x })!
      needsDisplay = true
    }
  }
  override func rightMouseDown(with e: NSEvent) {}
  override func scrollWheel(with e: NSEvent) {}
  override func keyDown(with e: NSEvent) {
    switch Int(e.keyCode) {
    case kVK_LeftArrow: column = max(0, column - 1)
    case kVK_RightArrow: column = min(6, column + 1)
    case kVK_UpArrow: row = max(0, row - 1)
    case kVK_DownArrow: row = min(13, row + 1)
    case kVK_Escape, kVK_F8: if !e.isARepeat { resume?() }
    case kVK_ANSI_B where e.modifierFlags.contains([.control, .option]):
      if !e.isARepeat { resume?() }
    default: return
    }
    needsDisplay = true
  }
}
final class ReportPanel: NSPanel {
  override var canBecomeKey: Bool { true }
  override var canBecomeMain: Bool { false }
  override func cancelOperation(_ sender: Any?) { (contentView as? ReportView)?.resume?() }
}

final class SheetButton: NSView {
  var action: (() -> Void)?
  var covered = false { didSet { needsDisplay = true } }
  override func acceptsFirstMouse(for event: NSEvent?) -> Bool { true }
  override var isFlipped: Bool { true }
  override func resetCursorRects() { addCursorRect(bounds, cursor: .pointingHand) }
  override func draw(_ rect: NSRect) {
    NSColor(srgbRed: 0.063, green: 0.459, blue: 0.29, alpha: 1).setFill()
    bounds.fill()
    let frame = NSBezierPath(roundedRect: bounds.insetBy(dx: 1, dy: 1), xRadius: 4, yRadius: 4)
    NSColor.white.withAlphaComponent(0.13).setFill()
    frame.fill()
    NSColor.white.withAlphaComponent(0.60).setStroke()
    frame.stroke()
    NSColor.white.setFill()
    for (i, h) in [5, 11, 8].enumerated() {
      NSRect(x: 9 + 4 * i, y: 17 - h, width: 3, height: h).fill()
    }
    ((covered ? "Allocation" : "Report") as NSString).draw(
      at: NSPoint(x: 27, y: 4),
      withAttributes: [
        .font: NSFont.systemFont(ofSize: 11, weight: .medium), .foregroundColor: NSColor.white,
      ])
    ("F8" as NSString).draw(
      at: NSPoint(x: 90, y: 4),
      withAttributes: [
        .font: NSFont.monospacedSystemFont(ofSize: 11, weight: .medium),
        .foregroundColor: NSColor.white.withAlphaComponent(0.9),
      ])
  }
  override func accessibilityPerformPress() -> Bool {
    action?()
    return true
  }
  override func mouseDown(with e: NSEvent) { action?() }
}
