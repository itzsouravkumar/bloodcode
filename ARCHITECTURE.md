# Technical feasibility and compatibility

## What the prototype establishes

A custom editor, native window, live terminal and compiler workflow can run in one Blood application on Apple Silicon. The release target is `bloodcode.main`. The independent `editorperf.main` entry exercises the same code during measurement. There is no embedded browser, editor widget, JavaScript runtime or application code in a second implementation language. The Makefile handles toolchain acquisition, builds, signing and launching. The property list supplies macOS metadata.

## Runtime boundaries

| Component | Responsibility |
|---|---|
| `src/main.blood`, `src/application.blood` | Startup, project discovery, tab state, command routing, job results and revision tracking |
| `src/editor` | UTF-8 lines, grapheme movement, visual columns, selection, replacement, history and editing commands |
| `src/ui` | Blood UI events, keyboard and pointer handling, native prompts, drawing, syntax state and clipped viewport |
| `src/workspace` | Directory traversal, filtering, file identity checks, atomic writes and bounded search |
| `src/tools` | Worker, language services, Git and compiler processes, PTY/VT shell, self-checks and measurement |
| `benchmarks` | Separate Blood executables for macOS process observation, Linux virtual display comparisons and portable CSV analysis |

The UI owns mutable state. A structured worker receives file operations, searches, tool tasks and language requests through bounded channels. At most eight jobs are outstanding. A single worker keeps ordering simple and can delay later operations behind a long build. Terminal I/O is polled from the event loop. File serialization still occurs before enqueueing a save or LSP request. Large selections, very long lines and serialization can stall the UI.

The text engine stores two stacks of lines with a gap between them. Reading any row is constant time. A single-line replacement allocates the exact new length and copies surviving bytes directly into the result. The operation still scales with line length. Inserting or removing rows can move the gap across the document. Undo records store text differences and selections. Revision IDs ensure that a save completing after another edit does not mark the new text clean. The history evicts batches above 8,192 patches or a 16 MiB text budget. A single large patch can exceed the budget.

Syntax highlighting caches lexical state every 32 rows and discards the invalid suffix after edits. Each window caches up to 128 tokenized lines. Entries require an exact match on source bytes and incoming lexer state. Lines over 1,024 bytes or 128 spans bypass this cache. Closing a file or switching projects clears it. Plain ASCII lines without tabs can skip tokenization and submit only the visible text. Very distant seeks can restart the lexer 64 rows before the visible area. That trades accurate color inside long multiline literals for bounded work. Lines over 8 KiB fall back to plain visible text. The editor redraws the visible viewport on changes. It does not shape bidirectional text as a full word processor would.

On Linux each opaque panel uses two solid triangles, avoiding a shader designed for borders and rounded corners. All platforms limit background fills to the areas left visible by panels. The [benchmark report](BENCHMARKS.md) separates CPU preparation from pixel observations on a virtual display.

## Dependencies and checks

Blood 0.0.28 is pinned by the Makefile. Official packages are locked at `c3b7430d145ebedb7248e0b92a86780d14c8c211`. The SDK provides the standard library, task runtime, filesystem, process and JSON primitives.

| Dependency | Use | Coverage |
|---|---|---|
| Blood `ui`, `ui.tokens`, `ui.desktop` | Native window, render buffers, clipboard, file picker and alerts | Application launch, editing, window capture, palette, native submission |
| Blood `syntax` | Blood, C-family, Rust, JS/TS, Swift, Python, shell, SQL, Kotlin and configuration highlighting | Blood rendering exercised. Go and Java use generic coloring |
| Blood `pty` and `vt`, system zsh | One opt-in interactive session | Shell I/O, resize and visible text verification. Styling is simplified |
| Blood compiler and `blood lsp --stdio` | Check, test, build, lint, error locations, hover, definitions and symbols | Smoke tests exercise all except in-app lint. Blood completion uses local words and keywords |
| Apple clangd | C and C++ requests over stdio | C hover, definition, file symbols and completion tested. C++ still needs fixture coverage |
| Optional executables on PATH | rust-analyzer, gopls, pyright-langserver, typescript-language-server, sourcekit-lsp | Launch adapters only. Install separately and validate against a real project |
| System Git | Status, diff and recent history | Temporary repository status tested. No staging or commit UI |
| CoreGraphics, CoreFoundation and Darwin process accounting | External benchmark only | PID, layer, window bounds and resource counters. No screen capture by the comparison driver |

LSP runs one short-lived server per request. Calls use UTF-16 positions and length-framed JSON-RPC. Identifiers from supported external servers can augment local completion. The client ignores code actions, extra edits and snippets. Slow project initialization or a server that requires client-side configuration can result in an incomplete response. No automatic server downloads or background project code execution are needed to open plain files.

## Limits and data safety

- Normal opens accept UTF-8 regular files up to 32 MiB, reject NULs and avoid following a final symlink in the bounded read. Uniform LF and CRLF are retained. There is no autosave or crash recovery.
- Save checks the recorded file metadata and uses Blood's atomic replacement path. Save As stages bytes privately and uses a fail-if-exists copy for a new destination. On an existing document, a concurrent write between checking and replacing can still race. There is no automatic refresh of externally edited buffers.
- Explorer scanning stops at 12,000 entries or depth 16. Hidden paths and common generated folders are skipped. There is no full Git ignore implementation or file watcher. Refresh manually through the palette.
- Workspace search reads files up to 1 MiB, up to 64 MiB total and 200 matching lines. It reports the first literal match on each matching line in saved files. The result cap and exclusions matter when comparing searches.
- Folder launches build an in-memory filter index between jobs, with a 2 MiB filter payload budget. For queries of at least eight bytes, a filter can rule out a file after checking path and metadata. Partial, stale or uncertain entries fall back to ordinary search. See [measurements](BENCHMARKS.md).
- Language requests are limited to 1 MiB of input. Compiler and Git tasks use fixed argument lists, a 60-second timeout and bounded output. They run with the user's permissions. The shell starts in the workspace active when it first opens.
- Apple Silicon and Linux ARM64 have been exercised. Appearance preferences persist across restarts. Distribution signing, notarization, accessibility coverage, native menus and native Windows verification remain open. See [desktop builds](PLATFORMS.md).

## Upgrade checklist

1. Change the compiler version, release digest and official source revision together on an isolated branch. Refresh and review the dependency lock.
2. Run `make verify` and exercise real file dialogs, Unicode composition, unsaved-close protection, scroll, resize and the terminal.
3. Verify compiler output parsing, LSP framing and positions, clamping, text round trips and external-write handling against the changed SDK.
4. Reconfirm the rusage ABI against the platform SDK and update the standard library fixture count if the source revision changes. Retain the previous dataset and record new tool versions.
5. Rerun the benchmarks in [BENCHMARKS.md](BENCHMARKS.md). Compare equivalent operations with unchanged project sizes. Report performance regressions and new correctness failures separately.

The next engineering priorities are durable recovery, cancellable tasks, persistent LSP sessions with incremental updates, a filesystem watcher and matched end-to-end interaction testing. Debugger, extension and AI work remain later milestones.
