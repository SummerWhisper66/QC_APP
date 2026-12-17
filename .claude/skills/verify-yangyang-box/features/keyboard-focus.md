# Keyboard focus and navigation

The launcher is operable by keyboard: focus reaches the sidebar list, Tab moves in visual order to the primary and exit buttons, and arrow keys change the selected tool.

## Sub-features

- `focus-list` — the sidebar list can take focus.
- `focus-tab-order` — Tab goes `navList → primaryButton → exitButton`.
- `focus-arrow-select` — Down arrow in the sidebar moves the selection from `图片导入Word` to `图片导入Excel` and refreshes the detail panel.

## How to get to it (user POV)

- Click the sidebar or press Tab until the sidebar has focus.
- Press Tab to move to the primary button `打开 <工具名>`, then Tab again to `退出程序`.
- Press Up/Down inside the sidebar to change tools.

## Driving it with verify.py

Preconditions:

- `verify.py doctor` reports all `[PASS]`.

- **Tab order.** Run `PYTHONIOENCODING=utf-8 .conda/python.exe .claude/skills/verify-yangyang-box/verify.py drive keyboard-focus`. `焦点可在侧栏获得`, `Tab 从侧栏到主按钮` and `Tab 从主按钮到退出按钮` print `[PASS]`.
- **Arrow selection.** `侧栏方向键可切换选中项` prints `[PASS]` with `import_to_word->import_to_excel`.
- **Proof.** `证据目录: .verify-evidence/keyboard-focus-<ts>` contains `result.json` (`"failed": false`), `01-focus-primary.png`, `02-focus-exit.png` showing the visible focus border.

## Gotchas

- Offscreen windows accept logical focus; the launcher must be shown and `activateWindow()` called before Tab simulation (the harness does both).
- Focus visuals are drawn via QSS `:focus` borders (Qt has no CSS outline); if a stylesheet change removes those borders the screenshots will no longer show the ring even though focus moves.