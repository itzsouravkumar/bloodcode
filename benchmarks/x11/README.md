# Virtual display comparison

The Blood driver uses actual editor windows, injected XTest events, pixel reads and inotify in a disposable, isolated ARM64 Linux guest. It requires Docker, a private X server and generated fixtures. Never connect the guest to a host display, personal profiles or sensitive mounts. VS Code runs with --no-sandbox inside this isolated test guest because of container limitations. This setup is unsuitable for working on real projects. The macOS host did not grant Accessibility.

## Test setup

1. Allocate 4 virtual CPUs and 3500 MiB in an Ubuntu 26.04 ARM64 container. The measured environment used LinuxKit 7.0.12 and Mesa 26.2.4 software rendering. Install Xvfb, Openbox, libxtst-dev, libx11-dev, the editor dependencies and fonts. Use an unprivileged tester account with a private home at /home/tester. Use only official binaries or your own builds. Disconnect external networking for the tests.
2. Build Bloodcode as in [the platform guide](../../PLATFORMS.md) and provide its executable at /tmp/bloodcode with the renderer on the library path. Build the driver from this directory with `blood build --release -o /tmp/xbench`. The other paths are /opt/zed.app/libexec/zed-editor (1.33.0) and /opt/VSCode-linux-arm64/code (1.151.1).
3. Set DISPLAY=:87, BC_XVFB=private-test, XDG_SESSION_TYPE=x11, ZED_ALLOW_EMULATED_GPU=1 and XDG_RUNTIME_DIR to a private runtime directory. Start `Xvfb :87 -screen 0 1400x900x24 -nolisten tcp` and Openbox. Set Openbox to maximize all windows, and bind Alt+F10 to Maximize. The display size is fixed. The editors can choose different client areas, fonts and animation policies. A pilot showed a narrower Zed window.
4. Prepare isolated post-onboarding profiles. For VS Code set workbench.startupEditor, window.restoreWindows and update.mode to none, telemetry.telemetryLevel to off and security.workspace.trust.startupPrompt to never. Keep the workspace restricted. Before each VS Code tree run use an independent /home/tester/code with the same User/settings.json and User/globalStorage baseline. Zed receives its Stay in Restricted Mode shortcut before measurement of typing.
5. Run each editor separately. In round one set BC_NEEDLE=bcfirst and run Bloodcode, Zed, VSCode in that order. In round two use bcother and rotate left by one. In round three use bcthird and rotate left by two. For each editor run both tasks in order, retaining stderr and exit status. Leave two seconds between processes.

```sh
/tmp/xbench Bloodcode --tree 2>Bloodcode-tree-1.csv
/tmp/xbench Bloodcode --text 2>Bloodcode-text-1.csv
```

## Updated comparison

The updated comparison used the same guest limits, versions, display, driver, workload and timing thresholds. Before the scored rounds each editor received one directory warm-up. The VS Code warm-up read the directories but did not verify the edited target. Zed and Bloodcode passed. These setup attempts are included as [VS Code](../results/v3/linux/warmup-VSCode.csv), [Zed](../results/v3/linux/warmup-Zed.csv) and [Bloodcode](../results/v3/linux/warmup-Bloodcode.csv). None contributes to the scores. Networking was disconnected for the measurements.

For every scored VS Code launch, including the text task, copy the same post-onboarding settings and globalStorage into an otherwise empty user data directory. This avoids reusing a live process or session lock. Bloodcode and Zed retained their guest profiles. These differences affect startup and directory timing. [Input hashes](../results/v3/linux/matched.sha256) identify the two vendor archives, the updated Linux archive (v3.tar.gz) and the Blood test driver (xbench-fixed). The [status file](../results/v3/linux/status.txt) records the order, editor, task and exit code. Each of the three rotations uses a new needle, as described above. Use `./build/report --updated-interaction` from the project root to validate the scored logs.

All 18 scored tasks exited successfully. In [VS Code tree round three](../results/v3/linux/VSCode-tree-3.csv), directory reads first appeared after the Quick Open command. That trial only establishes a lower bound of six seconds for passive discovery. The summary reader originally required all 20 reads before the picker. It now accepts verified runs with later reads but reports a median only if two out of three reads occur before six seconds. This preserves both the late observation and the exact median. No scored launch was replaced.

## Reading and checking the results

The text fixture has 6,000 mixed lines. The driver clicks at (605,370), warms up two insert/delete cycles, and checks 800 ms of idle noise. It samples 3,072 alternate pixels of a 192 × 64 region at (704,338) to the right of the caret. Each measured pair inserts x and removes it. The clock starts immediately before key dispatch. The first sample with at least 40 changed pixels stops it. After another 125 ms the driver checks whether the original region was changed or restored as expected. It sleeps 1 ms between polls. Scheduling, sampling overhead, font metrics and unrelated repaints affect this estimate.

Each launch also includes three 3-second scroll runs targeting 60 wheel ticks per second. A frame means the sampled region changed by at least 40 pixels. In scroll rows the changed_pixels column holds the wheel count. Frame rows give timestamps within the run. The observer can miss updates and cannot measure hardware presentation. The reported gap excludes the time before the first and after the last observed change.

The tree fixture contains 20 subdirectories with 50 files each. Time starts before spawning the editor. Directory read events come from inotify IN_ACCESS. The driver records the first event per directory, then requests Quick Open at 6 seconds. It types the unique seven-letter filename stem, opens it, inserts x, saves, and requires the expected changed file in d19. This verifies the path later in the run. It does not determine the earliest usable Quick Open time or semantic index completion.

## Earlier comparison and exclusions

Inspect the [original run log](../results/v2/linux/initial/status.txt). Zed text failed in all three rounds with its trust prompt open. Two VS Code tree attempts had no directory reads with a reused profile. The report uses all three replacement runs for each affected task, including a replacement for the successful VS Code tree trial. The retries followed the original rotation as separate batches, so run order and profile state may affect results. Earlier development pilots, including a discarded guest session, are excluded. [The report reader](../report/src/observed.blood) selects files by task and verifies the expected observations. Keep new data in a separate checkout and update the manifest and reader for a new run.
