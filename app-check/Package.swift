// swift-tools-version: 6.0
// SPDX-License-Identifier: GPL-3.0-only
// MacGacha — https://github.com/deruta74/MacGacha — see LICENSE and NOTICE (additional term under GPL section 7(b)).
import PackageDescription

// scripts/check-supported-apps.sh links LauncherKit to the source of one app version.
let package = Package(name: "app-check", platforms: [.macOS("15.4")],
    dependencies: [.package(path: "LauncherKit")],
    targets: [.executableTarget(name: "app-check", dependencies: [
        .product(name: "RuntimeManager", package: "LauncherKit"), .product(name: "LauncherCore", package: "LauncherKit"),
    ])])
