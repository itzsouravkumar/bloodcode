# Bloodcode

A native code editor written completely in [Blood](https://github.com/anomalyco/blood).

Fast startup, low memory, small binary — built from scratch without Electron or an extension host. Currently a **0.0.1 developer preview** for macOS (Apple Silicon) and Linux (ARM64).

[Downloads](#downloads) · [Performance](BENCHMARKS.md) · [Architecture](ARCHITECTURE.md) · [Platforms](PLATFORMS.md) · [Security](SECURITY.md)

---

## Highlights

- **Tiny footprint** — `2.6 MiB` installed on macOS (`1.72 MiB` DMG) and `11.3 MiB` on Linux ARM64 (`4.31 MiB` tarball).
- **Fast and light** — `312 ms` returning launch, `82.14 MiB` memory footprint at 8 seconds, and `0.38 s` CPU on Apple M4 opening 681 Blood source files.
- **Built for real work** — multi-tab editing, syntax highlighting, Quick Open, background filtered search, built-in terminal (PTY), read-only Git views, Blood compiler diagnostics, and `clangd`.
- **Workspace trust** — external tools (Git, shell, builds, LSP) stay disabled until you explicitly trust a folder.

Read the full [performance report](BENCHMARKS.md) for methodology, trade-offs, and raw data.

## Downloads

| Platform | Download | Size | Status |
|---|---|---:|---|
| macOS · Apple Silicon | [Bloodcode-macos-arm64.dmg](docs/downloads/Bloodcode-macos-arm64.dmg) | 1.72 MiB | Preview |
| Linux · ARM64 | [Bloodcode-linux-arm64.tar.gz](docs/downloads/Bloodcode-linux-arm64.tar.gz) | 4.31 MiB | Preview |
| Checksums | [SHA256SUMS.txt](docs/downloads/SHA256SUMS.txt) | — | — |

**Opening on macOS**

The preview DMG is ad hoc signed and not notarized yet. If Gatekeeper blocks it, open **System Settings → Privacy & Security** and click **Open Anyway**, or run:

```sh
xattr -dr com.apple.quarantine ~/Downloads/Bloodcode-macos-arm64.dmg
```

After dragging `Bloodcode.app` to Applications:

```sh
xattr -dr com.apple.quarantine /Applications/Bloodcode.app
open /Applications/Bloodcode.app
```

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
make deps
make check test lint
make run
```

Common targets:

| Command | Description |
|---|---|
| `make package` | Build and verify `build/Bloodcode.app` |
| `make run-low-memory` | Run with `BLOOD_JOBS=2` to reduce peak compiler memory |
| `make verify` | Run checks, tests, lint, benchmark checks, and smoke test |
| `make dmg` | Rebuild the macOS DMG and refresh checksums |
| `make linux-package` | Rebuild the Linux ARM64 tarball and refresh checksums |
| `make charts website` | Validate saved data, rebuild charts, and regenerate `docs/` |

Launch a specific folder or file from the shell:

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

## Docs

- [Performance report](BENCHMARKS.md) — comparisons, optimization trials, and methodology
- [Architecture](ARCHITECTURE.md) — codebase layout, dependencies, and limits
- [Platforms](PLATFORMS.md) — build requirements, Gatekeeper notes, and CI status
- [Security](SECURITY.md) — workspace trust model and known limitations
- [Landing page source](site/) — static site generator written in Blood
