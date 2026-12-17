---
name: verify-yangyang-box
description: "Verifies the 羊阳DIY盒子 PyQt5 desktop launcher (launcher navigation, opening/switching tool windows, exit, keyboard focus) by driving the real Qt widgets offscreen with QtTest and saving screenshots. Use when checking whether a change to 应用程序入口.py, launcher.qss or the tool registry broke launcher behavior."
---

# Verify 羊阳DIY盒子 (desktop launcher)

A Windows-only PyQt5 desktop toolbox. Main surface: the launcher window (`应用程序入口.py` / `ApplicationLauncher`) which shows a left tool navigation list and a right detail panel, and opens the 7 bundled tool windows in the same process. Secondary surfaces: the 7 tool windows themselves (not covered by this map yet). Everything runs in one process with one `QApplication`.

## Launch

Scripted verification has no long-lived server — `verify.py drive <feature>` starts the real `ApplicationLauncher` offscreen (`QT_QPA_PLATFORM=offscreen`) and exits when the feature's steps finish. Always run from the repo root:

```bash
PYTHONIOENCODING=utf-8 .conda/python.exe .claude/skills/verify-yangyang-box/verify.py drive launcher-shell
```

A run is usable when its output is all `[PASS]` lines and it prints `证据目录: <path>`. For a manual look on a real desktop, run `.conda/python.exe 应用程序入口.py` (or double-click `启动应用程序.bat`) and wait for a window titled `羊阳DIY盒子` — close it yourself after checking; do not run the manual launch at the same time as a scripted drive.

## Doctor

Run this first whenever a drive fails or the checkout looks off:

```bash
PYTHONIOENCODING=utf-8 .conda/python.exe .claude/skills/verify-yangyang-box/verify.py doctor
```

Requires all lines `[PASS]`: `.conda` Python interpreter, `应用程序入口.py` / `launcher.qss` / background image / icon / `build_exe.spec` present, `PyQt5` + `QtTest` importable, Qt `qoffscreen.dll` platform plugin present, Windows fonts dir readable, `.verify-evidence/` writable.

## Drive

Harness: `verify.py` uses `QtTest.QTest.mouseClick` / `keyClick` on the real widgets, addressed by stable handles — object names `navList`, `primaryButton`, `exitButton` on the launcher, and visible Chinese labels from `APP_SPECS` / `APP_DETAILS`. See [features/README.md](./features/README.md) for the feature map. Commands per feature:

- `verify.py drive launcher-shell` — default selection, all 7 nav items update the detail panel, 820×560 minimum size still lays out.
- `verify.py drive open-and-switch` — clicking `打开` creates and shows a tool window, button/status switch to `切换到 <工具名>` / `窗口已打开`, second click reuses the same window, another tool opens independently.
- `verify.py drive exit-box` — clicking `退出程序` quits the event loop (`< 3.5s`) with all registered windows cleared.
- `verify.py drive keyboard-focus` — focus reaches `navList`, Tab moves `navList → primaryButton → exitButton`, Down arrow changes the selected nav item.

## Evidence

Each run writes to `.verify-evidence/<feature>-<YYYYMMDD-HHMMSS>/` (git-ignored) and prints the path. Contents: `result.json` (every step, PASS/FAIL, detail string) and PNG screenshots grabbed from the launcher window after the key action (`01-initial.png`, `02-compress-selected.png`, `03-min-size.png`, `01-opened-word.png`, …).

Proof standards: a feature is proven only when `result.json` has `"failed": false` and every step reports `ok: true`, and the screenshots exist in the printed directory. Screenshots are `widget.grab()` of the launcher — the window title bar (OS chrome) is not included, so the panel title `羊阳DIY盒子` inside the window is the identity proof. Do not edit `result.json` or delete screenshots to make a run look better; a FAIL step is the finding.

## Cleanup

All driving happens inside the `verify.py` process you started; when it returns, nothing is left running. `open-and-switch` ends with `os._exit` on purpose so the spawned tool windows are not closed gracefully (their closeEvent can rewrite `config.json` in the tool package). Never kill processes by name — only the process you launched. Cleanup does not touch `.verify-evidence/`; proof artifacts stay there.

## Helpers

- [verify.py](./verify.py) — `doctor` and `drive <feature>` commands shown above; must be run with `.conda/python.exe` from the repo root.
- [features/](./features/README.md) — maintained feature map: one file per user-facing feature with entry points, exact drive commands and gotchas.