# Security and reliability in this preview

Bloodcode is a local editor running with the current user's permissions. Run builds and tests only on projects you trust. Published preview builds are ad hoc signed and have no notarization, tool sandbox or independent security audit. There is no security score or ranking against other editors.

On macOS, Gatekeeper blocks a downloaded ad hoc signed app with an "Apple could not verify" or "developer cannot be verified" warning. The `INSTALL.txt` bundled in the DMG documents the local override (`xattr -dr com.apple.quarantine /Applications/Bloodcode.app`, or right-click → Open). This removes the quarantine flag from that copy; it does not change the code signature. CI can produce Developer ID signed, notarized and stapled artifacts when Apple signing secrets are configured; those require no quarantine override. Verify `codesign --verify --strict --deep` and the SHA-256 sums in `docs/downloads/SHA256SUMS.txt` before allowing any downloaded build.

## Boundaries

- Opening a folder scans and reads files. Source viewing, literal search, editing and local completion work without starting a language server, shell, compiler or Git.
- Before first starting developer tools from the UI, the editor asks whether to allow tools for the displayed folder. Choosing Keep editing leaves the folder untrusted. The affirmative choice is held in memory. Switching to a different root clears it. Code already running can continue, including the existing shell. Close untrusted sessions and restart the app before changing trust context.
- This is a user decision about a path. It cannot authenticate a project, stop an allowed process from reading other files, or protect against a directory replaced at the same path. Root membership for LSP uses normalized paths and does not resolve every symlinked ancestor.
- Compiler tasks and Git operations use explicit command arguments. Commands, build logic, Git configuration, server binaries and the interactive shell can still execute code. Use trusted tools on PATH and keep the local compiler installation under your control.
- The editor caps file input, workspace search, task output and LSP responses. The terminal accepts single-line clipboard text and rejects ASCII controls. The shell accepts typed commands, including destructive ones. Clipboard contents deserve the same review as typed commands.
- A save to an existing path compares metadata before replacing the file atomically. Save As to a new path uses a private staging file and fail-if-exists publication. The metadata check and replacement on an existing path are two operations. A simultaneous external writer can still race. There is no versioned backup, crash journal or lock coordination with other editors.

## Verification

Run `make verify` in a macOS GUI session with the pinned SDK and Apple clangd available. The native integration test owns a temporary project and explicitly trusts only that test path. It never grants trust to folders in the interactive application.

| Check | Evidence |
|---|---|
| Starting untrusted, rejecting an out-of-root path, clearing trust on project switch and ignoring stale definition jumps | `src/workspace/files_tests.blood` |
| Refusing linked files, NUL-containing or malformed UTF-8 input, oversized reads and a conflicting external edit | In-memory filesystem tests |
| Real temporary symlink, exclusive creation, repeated creation with preserved contents | Release `--smoke` |
| Clipboard controls, disallowed newlines, partial LSP frames, UTF-16 positioning, stale completions | Workspace and protocol tests |
| Save revision tracking, dirty tabs, undo/redo and randomized line splices against a flat reference string | Editor and workspace tests |
| Build, test and compiler-error navigation, PTY shell, Git status, Blood LSP and C language service | Release `--smoke` |
| Bundle metadata and local code signature | `plutil -lint packaging/Info.plist` and `codesign --verify --strict build/Bloodcode.app` |

These checks cover specific behavior. Both buttons in the native trust dialog were exercised on a temporary project. Broader accessibility testing is still needed. Resource exhaustion, malicious project tools, dependency provenance beyond the pinned downloads and multi-process races require separate review before distribution.
