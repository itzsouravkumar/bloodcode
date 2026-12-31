# Bloodcode security policy

## Report a vulnerability privately

Keep technical details out of public issues, comments and pull requests. If GitHub shows **Report a vulnerability** on the [Bloodcode Security tab](https://github.com/itzsouravkumar/bloodcode/security), use that private form.

If no private form is available, [request a private contact](https://github.com/itzsouravkumar/bloodcode/issues/new?template=contact.md) using only the supplied message. This request is public. Wait for the repository owner to confirm a private channel before sharing any details.

Include the affected version or commit, OS and architecture, whether the folder was trusted, a minimal synthetic example, the expected boundary and the observed impact. Remove access tokens, personal paths, private source and unrelated logs. Share only what is necessary to reproduce the problem.

For issues reproducible in the Blood compiler, runtime or upstream packages independently, follow [Blood’s security policy](https://github.com/anomalyco/blood/security/policy). Bloodcode has a separate maintainer. If the cause is unclear, start with the project where you observed the behavior.

## Preview coverage

The current preview and main branch are the reference points for triage. Include reports affecting older downloads if people may still be exposed. There is no guaranteed backport schedule or response time.

Examples in scope include a tool starting without approval, writes outside the intended destination, sensitive information appearing in generated reports and changes to a distributed artifact. Please use disposable projects and accounts you control.

## Before running a build

Bloodcode runs with your account’s permissions. The preview has no independent security audit. Workspace approval controls when developer tools start. It does not sandbox them.

Compare the file with [published checksums](docs/downloads/SHA256SUMS.txt) from a trusted checkout. Use `shasum -a 256 Bloodcode-macos-arm64.dmg` or `sha256sum Bloodcode-linux-arm64.tar.gz` as appropriate. A matching digest checks file contents. Anyone able to replace both the download and the checksum could still deceive that check.

The Mac preview is ad hoc signed without notarization. Review [Apple’s guidance](https://support.apple.com/en-us/102445) if an app is blocked. Leave it blocked if its origin or integrity is uncertain.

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
