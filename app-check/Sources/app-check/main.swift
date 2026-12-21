// SPDX-License-Identifier: GPL-3.0-only
// MacGacha — https://github.com/deruta74/MacGacha — see LICENSE and NOTICE (additional term under GPL section 7(b)).
// Reads a catalog the way one app version does and prints what that version would install.
import Foundation
import RuntimeManager

let baseline = try RuntimeManifest.load(from: URL(fileURLWithPath: CommandLine.arguments[1]))
let bytes = try Data(contentsOf: URL(fileURLWithPath: CommandLine.arguments[2]))
let catalog = try await RuntimeCatalogService(baseline: baseline).accept(metadata: bytes).catalog
for (backend, id) in catalog.recommendedBundles.sorted(by: { $0.key.rawValue < $1.key.rawValue }) {
    print("r\(catalog.revision) \(backend.rawValue): \(id.rawValue)\(catalog.needsAppUpdate.bundles.contains(backend) ? " (older, the newest needs an app update)" : "")")
}
for (kind, id) in catalog.recommendedHelpers.sorted(by: { $0.key.rawValue < $1.key.rawValue }) {
    print("r\(catalog.revision) \(kind.rawValue): \(id.rawValue)\(catalog.needsAppUpdate.helpers.contains(kind) ? " (older, the newest needs an app update)" : "")")
}
