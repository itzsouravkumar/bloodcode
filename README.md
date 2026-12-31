# Bloodcode

A native editor for mixed-language projects, written in [Blood](https://github.com/anomalyco/blood). Open a folder, find a file and make an edit before deciding whether to let the project run tools.

**Developer preview 0.0.1** · Independent community project · Blood 0.0.28

[Downloads](#downloads) · [Build](#build-from-source) · [Project idea](IDEA.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md)

## Try it in a project

1. Open a folder with **⌘⇧O** or **Ctrl+Shift+O**. Use **⌘P** or **Ctrl+P** to find a file by name.
2. Edit UTF-8 text in multiple tabs and search saved files across the workspace. Use **F1** to explore available commands.
3. In a trusted folder, open the terminal with **Ctrl+T** to run your own toolchain. Use the command palette for Git status, diff and history.

Bloodcode can edit projects in any language. Built-in check, test and build commands target Blood. C and C++ integration uses an installed clangd. Other language servers have varying coverage. See [language support](ARCHITECTURE.md).

## Built with Blood

The editor, benchmark tools and website generator are written in Blood. The desktop UI and terminal packages use native bindings. The editor runs without an embedded browser or extension host.

| Explore | What to look for |
|---|---|
| [Application state](src/application.blood) | Tabs, background replies and workspace changes |
| [Text buffer](src/editor/buffer.blood) | Line edits, selections and undo |
| [Viewport](src/ui/viewport.blood) | Visible text and cached syntax spans |
| [Workspace index](src/workspace/index.blood) | Filtering files during literal search |

## Performance

Bloodcode led Zed and VS Code on **8 of 14 measured metrics** in the recorded comparison. Returning launches took 312 ms to show a window, with an 82.14 MiB median footprint at eight seconds. VS Code had the lowest median typing latency and Zed discovered the project files first. The editors start different services.

[All results and limitations](BENCHMARKS.md) · [Launch samples](benchmarks/results/v3/stdlib.csv) · [Interaction summary](benchmarks/results/v3/interaction.csv)

## Downloads

| Platform | Download | Size | Status |
|---|---|---:|---|
| macOS · Apple Silicon | [Bloodcode-macos-arm64.dmg](docs/downloads/Bloodcode-macos-arm64.dmg) | 1.72 MiB | Preview |
| Linux · ARM64 | [Bloodcode-linux-arm64.tar.gz](docs/downloads/Bloodcode-linux-arm64.tar.gz) | 4.31 MiB | Preview |
| Checksums | [SHA256SUMS.txt](docs/downloads/SHA256SUMS.txt) | — | — |

Compare your download with the published checksum. The Mac preview is ad hoc signed and has no notarization. If you cannot verify its origin, leave the app blocked. See the [platform guide](PLATFORMS.md) for source builds and experimental targets.

**Linux ARM64**

Extract the archive and keep the sibling `lib/` folder alongside the binary (contains `libwgpu_native.so`):

```sh
tar -xzf Bloodcode-linux-arm64.tar.gz
cd Bloodcode
./bloodcode /path/to/project
```

See [PLATFORMS.md](PLATFORMS.md) for dependencies and Windows / Linux x86-64 status.

## Build from source

Requires an Apple Silicon Mac with Xcode Command Line Tools, Git, `curl`, and `make` (macOS 15+). The first run downloads the pinned [Blood 0.0.28 SDK](https://github.com/anomalyco/blood/releases/tag/v0.0.28) into `.toolchain/sdk`.

```sh
git clone https://github.com/itzsouravkumar/bloodcode.git
cd bloodcode
make sources deps
make check test lint
make run
```

### Common targets

| Command | Description |
|---|---|
| `make package` | Build and verify `build/Bloodcode.app` |
| `make run-low-memory` | Run with `BLOOD_JOBS=2` to reduce peak compiler memory |
| `make verify` | Run checks, tests, lint, benchmark checks, and smoke test |
| `make dmg` | Rebuild the macOS DMG and refresh checksums |
| `make linux-package` | Rebuild the Linux ARM64 tarball and refresh checksums |
| `make charts website` | Validate saved data, rebuild charts, and regenerate `docs/` |

### Launch a folder or file

```sh
./build/Bloodcode.app/Contents/MacOS/Bloodcode .
./build/Bloodcode.app/Contents/MacOS/Bloodcode src/main.blood
```

Set `BLOODCODE_COMPILER` to an absolute path if `blood` is not discoverable on `PATH`.

## Shortcuts

Use `⌘` on macOS and `Ctrl` on Linux and Windows.

| Action | Shortcut |
|---|---|
| New project | `⌘⇧N` |
| Command palette / Quick Open | `⌘⇧P` or `F1` / `⌘P` |
| Open folder / Open file | `⌘⇧O` / `⌘O` |
| New / Close / Switch tabs | `⌘N` / `⌘W` / `⌘[` or `⌘]` |
| Save / Save As | `⌘S` / `⌘⇧S` |
| Undo / Redo | `⌘Z` / `⌘⇧Z` |
| Find / Find next / Replace | `⌘F` / `⌘G` / `⌘R` |
| Search workspace / Go to line | `⌘⇧F` / `⌃G` |
| Duplicate line / Toggle comment | `⌘D` / `⌘/` |
| Completion / Go to definition | `⌘.` or `⌃Space` / `F12` or `⌘`-click |
| Blood check / Test / Build | `⌘K` / `⌘T` / `⌘⇧B` |
| Terminal / Bottom panel / Explorer | `⌃T` / `⌘J` / `⌘B` |
| Preferences | `⌘,` |

## Scope

This is an early preview focused on a clean, small core. It does not yet include an extension host, multi-cursor editing, split editors, an integrated debugger, AI features, or crash-recovery journals. Unsaved buffers are volatile.

## Get involved

Read the [contribution guide](CONTRIBUTING.md) to reproduce a bug, propose a workflow or test a change. The [project idea](IDEA.md) explains what this preview explores. Report security concerns [privately](SECURITY.md).

## Licensing

Bloodcode is an independent project. This repository currently has no project-wide license. The [Blood license](https://github.com/anomalyco/blood/blob/v0.0.28/LICENSE) covers the upstream project. Bundled dependencies retain their own notices.

## Docs

- [Performance report](BENCHMARKS.md) — comparisons, optimization trials, and methodology
- [Architecture](ARCHITECTURE.md) — codebase layout, dependencies, and limits
- [Platforms](PLATFORMS.md) — build requirements, Gatekeeper notes, and CI status
- [Security](SECURITY.md) — workspace trust model and known limitations
- [Landing page source](site/) — static site generator written in Blood
