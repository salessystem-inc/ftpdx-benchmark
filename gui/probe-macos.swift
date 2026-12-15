import Cocoa
import ApplicationServices

let options: CGWindowListOption = [.optionOnScreenOnly, .excludeDesktopElements]
let windows = CGWindowListCopyWindowInfo(options, kCGNullWindowID) as? [[String: Any]] ?? []
let observed = windows.compactMap { row -> [String: Any]? in
    guard let owner = row[kCGWindowOwnerName as String] as? String,
          let pid = row[kCGWindowOwnerPID as String] as? Int,
          let layer = row[kCGWindowLayer as String] as? Int,
          layer == 0 else { return nil }
    return ["owner": owner, "pid": pid,
            "name": row[kCGWindowName as String] as? String ?? "",
            "bounds": row[kCGWindowBounds as String] ?? [:]]
}
let result: [String: Any] = ["accessibility_trusted": AXIsProcessTrusted(), "windows": observed]
let data = try JSONSerialization.data(withJSONObject: result, options: [.prettyPrinted, .sortedKeys])
print(String(data: data, encoding: .utf8)!)
