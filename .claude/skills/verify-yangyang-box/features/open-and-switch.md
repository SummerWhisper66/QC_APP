# Open and switch tools

From the right panel a user opens the selected tool in its own window; if that tool is already open the primary button switches to `切换到 <工具名>` and clicks bring the existing window forward instead of creating another one.

## Sub-features

- `open-first` — clicking `打开 图片导入Word` creates and shows the tool window; button becomes `切换到 图片导入Word`; status line shows `窗口已打开`.
- `open-reuse` — clicking again activates the same window object (no rebuild).
- `open-second-tool` — selecting `计算器工具` and clicking `打开 计算器工具` opens an independent second window; button text follows the selected tool.
- `open-state-on-return` — returning to an already-open tool shows its opened state again.

## How to get to it (user POV)

- Select a tool in the left list, then click the primary button `打开 <工具名>` (or double-click the nav item, which runs the same open action).
- Click the same primary button again to return to the already-open window.

## Driving it with verify.py

Preconditions:

- `verify.py doctor` reports all `[PASS]`.
- Do not run a manual desktop instance at the same time.

- **Open first tool.** Run `PYTHONIOENCODING=utf-8 .conda/python.exe .claude/skills/verify-yangyang-box/verify.py drive open-and-switch`. `点击打开后子窗口已创建并显示`, `主按钮变为「切换到 图片导入Word」` and `显示「窗口已打开」状态行` print `[PASS]`.
- **Reuse existing window.** The next step clicks the button again; `再次点击为切换到原窗口而非重建` prints `[PASS]`.
- **Open second tool.** The run selects row 7 (`计算器工具`) and clicks `打开 计算器工具`; `打开另一个工具（计算器工具）成功` and `切换到计算器后按钮文案跟随` print `[PASS]`.
- **Return to first tool.** `回到已打开的图片导入Word仍显示已打开` prints `[PASS]`.
- **Proof.** `证据目录: .verify-evidence/open-and-switch-<ts>` contains `result.json` (`"failed": false`), `01-opened-word.png`, `02-opened-calculator.png`.

## Gotchas

- The harness ends this feature with `os._exit(0)` on purpose: closing tool windows gracefully triggers their closeEvent and can rewrite `config.json` inside the tool packages.
- Tool logs (`*.log`) are written into the tool package directory on open and are git-ignored.
- Opening a tool imports its package into the current process (`sys.path` gets the tool directory prepended); a tool import error surfaces as a `QMessageBox` and fails the open step.
- The map covers only opening/switching; it does not drive each tool's own image/Word processing workflow.