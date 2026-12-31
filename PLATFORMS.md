# Desktop builds

Bloodcode is a developer preview. The application, editor, benchmarks and site generator are Blood source. The pinned Blood UI, terminal and PTY packages include native platform code. The Linux renderer also links wgpu-native. The site generator outputs browser-native HTML, CSS and inline SVG with no client JavaScript.

| Target | Evidence in this workspace | Distribution |
| --- | --- | --- |
| macOS ARM64 | Native build, tests, ad hoc signature check and smoke test | [Preview DMG](docs/downloads/Bloodcode-macos-arm64.dmg) for Apple Silicon, macOS 15 or later |
| Linux ARM64 | Native build, tests and X11 smoke test on Ubuntu 26.04 in Docker | [Preview tarball](docs/downloads/Bloodcode-linux-arm64.tar.gz) with a relative runtime library path |
| Linux x86-64 | Intermediate code generated on macOS | Native workflow pending |
| Windows x64 | Intermediate code generated on macOS. Cross-linking stopped at the Windows D3D12 binding | Native workflow pending |

The [desktop workflow](.github/workflows/desktop.yml) builds on native hosts and uploads preview artifacts. An artifact is available only after its job succeeds. A local ad hoc signature does not provide Developer ID signing or notarization. When `MACOS_SIGNING_IDENTITY`, `APPLE_ID`, `APPLE_TEAM_ID` and `APPLE_APP_SPECIFIC_PASSWORD` repository secrets are configured, the macOS job signs the app and DMG with Developer ID, enables the hardened runtime and submits both to `notarytool` with `stapler`, so Gatekeeper accepts the downloaded files without an override. Without those secrets, the job falls back to ad hoc signing and bundles `INSTALL.txt` with the quarantine-removal instructions. There are no auto-updater or verified hardware GPU results.

## macOS Gatekeeper and Linux downloads

A downloaded ad hoc signed DMG triggers the macOS warning that Apple could not verify the app or that the developer cannot be verified. This happens because the preview has no Developer ID notarization, not because the signature is invalid (`codesign --verify --strict --deep` passes). Copy `Bloodcode.app` to Applications and clear the download quarantine on that copy:

```sh
xattr -dr com.apple.quarantine /Applications/Bloodcode.app
open /Applications/Bloodcode.app
```

Alternatively right-click `Bloodcode.app` in Finder → **Open** → **Open**, or use System Settings → Privacy & Security → **Open Anyway**. Run `make unquarantine` to do the same for the local `build/Bloodcode.app`. To rebuild the published DMG with `INSTALL.txt`, run `make dmg`; `make sha` refreshes `docs/downloads/SHA256SUMS.txt`.

`Bloodcode-linux-arm64.tar.gz` is a Linux ARM64 executable archive, not a macOS installer and not a system package. A "Apple could not verify" or "cannot be opened" message on macOS means the wrong platform archive was downloaded. On Linux ARM64 extract it and run `./Bloodcode/bloodcode /absolute/path`, keeping the sibling `lib/` directory with the bundled `libwgpu_native.so`. `make linux-package` rebuilds it with `INSTALL.txt`.

## Installation size

Measured allocated disk blocks (`du -sk`) of each installed editor on this workspace, from [install_size.csv](benchmarks/results/v3/install_size.csv):

| Platform | Bloodcode | Zed | VS Code | Bloodcode vs Zed / VS Code |
|---|---:|---:|---:|---|
| macOS ARM64 | 2.6 MiB | 191.4 MiB | 939.5 MiB | 74× / 362× smaller |
| Linux ARM64 | 11.3 MiB | 203.0 MiB | 893.4 MiB | 18× / 79× smaller |

![Installed editor size](benchmarks/results/v3/install_size.svg)

Bloodcode on macOS links the platform graphics frameworks; the Linux package bundles `libwgpu_native.so` (9.1 MiB), which accounts for most of its installed size. Compressed download sizes are in [artifact_size.csv](benchmarks/results/v3/artifact_size.csv): Bloodcode 1.72 MiB DMG and 4.31 MiB Linux tarball, versus 88.90 MiB and 324.06 MiB for the matched Linux Zed and VS Code archives.

## Apple Silicon

Use Xcode Command Line Tools, Git and make. From a clean checkout run `make sources deps verify`, then `make run`. Git and the compiler run in the workspace. Desktop launches should have the Blood toolchain on PATH or an absolute path in BLOODCODE_COMPILER.

## Linux

Use the matching [Blood SDK](https://github.com/anomalyco/blood/releases/tag/v0.0.28) in `.toolchain/sdk`. Install Clang 19 or newer, lld, Git, make, patchelf, a Vulkan driver, fonts and the Wayland, XCB, xkbcommon, FreeType, HarfBuzz and Fontconfig development packages. Use the [wgpu-native release](https://github.com/gfx-rs/wgpu-native/releases/tag/v29.0.1.1) matching the architecture. The workflow includes pinned archive hashes and the exact installation paths.

Run `make sources deps check test lint linux`. Launch `build/Bloodcode/bloodcode /absolute/path`. Keep the sibling lib directory with the binary. The local package was built against Ubuntu 26.04 libraries. Rebuild on the intended distribution to check compatibility. The tested window backend was X11. Use Ctrl+Shift+O for a folder, Ctrl+O for a file and Ctrl+Shift+S for a new path. The Linux package uses in-editor prompts where the UI library lacks a native dialog. Type trust to authorize tools, or Escape to keep them disabled.

## Windows

Use Windows 10 or 11 x64, the experimental Windows [Blood SDK](https://github.com/anomalyco/blood/blob/v0.0.28/docs/windows-bootstrap.md), LLVM with clang and lld-link, Visual Studio C++ Build Tools, a recent Windows SDK and PowerShell 7. In a developer shell with blood.exe on PATH, run `blood pkg fetch`, `blood check` and `blood build --release -o Bloodcode.exe`. Git for Windows and clangd must be discoverable for those integrations. The terminal currently assumes the standard Windows system directory. Test paths, dialogs, DirectWrite, keyboard shortcuts and ConPTY on a Windows desktop before distributing.

## Landing page

Use `make website` on the configured Mac. Serve `docs` as the site root with directory indexes, for example `python3 -m http.server 8345 --bind 127.0.0.1 --directory docs`. Visit `http://127.0.0.1:8345/` for clean links to the report, raw observations, platform guide and downloads. [View timelines](https://developer.chrome.com/docs/css-ui/scroll-driven-animations) animate the exploded diagram and bars on supported browsers. The charts are readable with animations disabled. The landing page highlights two results and expands to show the remaining wins. The full report retains the complete measurements. The page embeds [Lucide](https://lucide.dev/license) paths and uses locally hosted IBM Plex Mono. Their notices are in docs/assets. The SDK and renderer notices ship with desktop packages.
