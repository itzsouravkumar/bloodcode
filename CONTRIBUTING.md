# Contributing to Bloodcode

Bloodcode is an independent editor built with [Blood](https://github.com/anomalyco/blood). This guide covers work in the editor repository. The language project has its own review process.

## Start with the right channel

| What you found | Where to take it |
|---|---|
| An editor bug, confusing interaction or missing shortcut | Search [open and closed Bloodcode issues](https://github.com/itzsouravkumar/bloodcode/issues?q=is%3Aissue) and add a minimal example |
| An idea for an editor workflow | Use the [idea template](https://github.com/itzsouravkumar/bloodcode/issues/new?template=idea.md) and describe the task |
| Unintended access, execution or exposure of private data | Follow the [private reporting guide](SECURITY.md) |
| A problem in Blood that also occurs outside the editor | Follow the upstream process below |

If you are unsure which component failed, start here. A short recording of an editor interaction or a five-line test file often helps more than a large repository. Remove private paths, tokens and customer code first.

## Reproduce a bug

Start with an empty temporary folder. Record the editor revision, OS, architecture, exact input, steps, expected result and actual result. For language tools include the executable name and version. Explain whether you allowed tools for the folder. If the report already exists, add only new evidence.

## Make a change

On an Apple Silicon development machine with Xcode Command Line Tools, Git and make, run these commands from a trusted checkout. Other targets have separate [build instructions](PLATFORMS.md).

```sh
make sources deps
.toolchain/sdk/blood --version
make check test lint
make run
```

The project pins Blood 0.0.28. Keep unrelated SDK upgrades and generated artifacts out of a focused change. Discuss changes to file formats, trust decisions or keyboard conventions before writing a large patch.

| Working on | Start here | How to check it |
|---|---|---|
| Text editing | `src/editor` | Add a small regression test including undo and Unicode where relevant |
| Opening, saving and search | `src/workspace` | Exercise missing files, conflicts and untrusted paths in a disposable project |
| Layout and input | `src/ui` | Try narrow and wide windows, keyboard navigation and both themes |
| Tool integration | `src/tools` | Run `make verify` in a desktop session and check denied trust as well as allowed trust |
| Website or guides | `site/src` and root Markdown | Run `make website` and inspect the generated pages under `docs/` |
| Benchmark reader | `benchmarks/report` | Run `make benchmark-check charts` and inspect the source samples |

Keep the editor and site generator in Blood. Document any additional native dependency, its license and which targets need it. For fixes, show the failure on the old revision and the same check passing on the new one. Report which checks you ran and which targets remain untested.

## Performance evidence

Keep workload, build mode and observation points fixed. Record revisions, trial counts and the order of runs. Preserve failed runs with explanations. Compare identical outputs before comparing timings. Report regressions alongside improvements. A visible window can precede a usable document, and directory reads do not establish semantic index completion. See the [measurement protocol](BENCHMARKS.md).

## Working with the Blood maintainers

Read [Blood’s current contribution rules](https://github.com/anomalyco/blood/blob/dev/CONTRIBUTING.md) before contacting upstream. They currently accept issue reports and ideas and decline outside pull requests.

1. Search both open and closed upstream issues. Check a suspected bug against their latest release or dev branch in a separate reproduction. Keep Bloodcode’s SDK pin intact.
2. Reproduce without Bloodcode. Include the smallest standalone example, tool version, OS, architecture and diagnostic. Include the Clang version for code generation problems.
3. Use the appropriate [upstream issue form](https://github.com/anomalyco/blood/issues/new/choose). Describe the observed behavior or unmet need. Omit patches, fork links proposing fixes and instructions for editing upstream code.
4. Review each issue yourself. Avoid automated batches. For security reports, use [Blood’s private process](https://github.com/anomalyco/blood/security/policy).

See the [project idea](IDEA.md) for the design rationale and a suggested directory entry.
