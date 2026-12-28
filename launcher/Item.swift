import AppKit
import CoreSpotlight
import UniformTypeIdentifiers

enum WorkbookSearch {
  static let itemID = "workbook.allocation"
  static func register(_ finish: @escaping (Error?) -> Void) {
    let info = CSSearchableItemAttributeSet(contentType: .applicationBundle)
    info.title = "Workbook"
    info.displayName = "Workbook"
    info.alternateNames = ["Workbook.app", "工作簿"]
    info.contentDescription = "Q4 Resource Allocation"
    info.contentURL = Bundle.main.bundleURL
    info.thumbnailURL = Bundle.main.url(forResource: "Workbook", withExtension: "icns")
    let item = CSSearchableItem(
      uniqueIdentifier: itemID, domainIdentifier: "local.itb.workbook.launcher", attributeSet: info)
    item.expirationDate = Date.distantFuture
    CSSearchableIndex.default().indexSearchableItems([item], completionHandler: finish)
  }
  static func commandLine() {
    guard let cmd = CommandLine.arguments.dropFirst().first,
      ["--index-workbook", "--unindex-workbook", "--query-workbook"].contains(cmd)
    else { return }
    print(Bundle.main.bundleIdentifier ?? "unknown", CSSearchableIndex.isIndexingAvailable())
    fflush(stdout)
    let done: (Error?) -> Void = { err in
      if let err = err {
        print(err.localizedDescription)
        exit(1)
      }
      print("ok")
      exit(0)
    }
    switch cmd {
    case "--index-workbook": register(done)
    case "--unindex-workbook":
      CSSearchableIndex.default().deleteSearchableItems(
        withIdentifiers: [itemID], completionHandler: done)
    default:
      let context = CSSearchQueryContext()
      context.fetchAttributes = ["title", "contentURL"]
      let q = CSSearchQuery(queryString: "title == \"Workbook\"cd", queryContext: context)
      q.foundItemsHandler = { items in
        for i in items where i.uniqueIdentifier == itemID {
          print(
            i.uniqueIdentifier, i.attributeSet.title ?? "", i.attributeSet.contentURL?.path ?? "")
        }
      }
      q.completionHandler = done
      q.start()
      withExtendedLifetime(q) { RunLoop.main.run(until: Date(timeIntervalSinceNow: 10)) }
      exit(2)
    }
    RunLoop.main.run(until: Date(timeIntervalSinceNow: 10))
    print("timed out")
    exit(2)
  }
}
