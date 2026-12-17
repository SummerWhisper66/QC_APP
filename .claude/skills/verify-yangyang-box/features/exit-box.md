# Exit the box

The `退出程序` button in the footer runs the launcher's exit path: it closes any registered tool windows and quits the Qt event loop.

## Sub-features

- `exit-button` — clicking `退出程序` stops the event loop.
- `exit-clears-windows` — after exit, every entry in the launcher's window registry is cleared (`None`).

## How to get to it (user POV)

- Click the `退出程序` button at the bottom-right of the launcher window.

## Driving it with verify.py

Preconditions:

- `verify.py doctor` reports all `[PASS]`.
- Start from a fresh process; no tool windows opened by a previous step.

- **Exit.** Run `PYTHONIOENCODING=utf-8 .conda/python.exe .claude/skills/verify-yangyang-box/verify.py drive exit-box`. `点击「退出程序」后事件循环退出` prints `[PASS]` with `elapsed=` under 3.5 s, and `退出后已登记窗口全部关闭` prints `[PASS]`.
- **Proof.** `证据目录: .verify-evidence/exit-box-<ts>` contains `result.json` (`"failed": false`, both steps `ok: true`). No screenshots are expected for this feature (the window is gone).

## Gotchas

- Exiting with tool windows open would run those tools' closeEvent and can rewrite their `config.json`; the scripted proof runs with no tool windows open. If you need to prove open-tool exit, restore or isolate `config.json` first.
- The launcher calls `QApplication.quit()`, so the drive runs the event loop (`app.exec_()`) with a 4 s guard timer; a hang shows up as a FAIL with `elapsed=4.0x`.