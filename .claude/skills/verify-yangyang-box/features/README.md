# Launcher shell and detail panel

The launcher window (`羊阳DIY盒子`) shows a left navigation list of the 7 tools and a right panel with the selected tool's title, purpose, note and primary action; selecting an item never launches it by itself.

## Sub-features

- `shell-identity` — window title and in-panel title both read `羊阳DIY盒子`.
- `shell-default` — startup selects the first item (`图片导入Word`) and the primary button reads `打开 图片导入Word`; the `窗口已打开` status line is hidden.
- `shell-detail-sync` — clicking each of the 7 nav items updates title / purpose / `注意：…` note / optional `⚠ …` tip / button label from `APP_DETAILS`.
- `shell-min-size` — at the 820×560 minimum the detail labels keep at least 400 px width (no clipping).

## How to get to it (user POV)

- Start the app: `.conda/python.exe 应用程序入口.py` (window opens; desktop manual check) or the scripted drive below.
- Click any tool name in the left list.

## Driving it with verify.py

Preconditions:

- `verify.py doctor` reports all `[PASS]`.
- No other scripted drive is running.

- **Default state.** Run `PYTHONIOENCODING=utf-8 .conda/python.exe .claude/skills/verify-yangyang-box/verify.py drive launcher-shell`. Every line prints `[PASS]`; the first lines confirm titles `羊阳DIY盒子`, 7 nav items, selected key `import_to_word`, button `打开 图片导入Word`, status hidden.
- **Select every tool.** The same run clicks each nav item center; each of the 7 `点选第 N 项「<label>」说明区刷新` steps must print `[PASS]`.
- **Shrink to minimum.** The run resizes to 820×560; `最小尺寸 820x560 可用` prints `[PASS]` with `detail_w=500` (≥ 400).
- **Proof.** The run prints `证据目录: .verify-evidence/launcher-shell-<ts>` containing `result.json` (`"failed": false`) and `01-initial.png`, `02-compress-selected.png`, `03-min-size.png`.

## Gotchas

- `result.json` and console output contain `⚠` (U+26A0); without `PYTHONIOENCODING=utf-8` a GBK console raises `UnicodeEncodeError` while printing the tip text.
- Offscreen mode has no OS title bar in screenshots; identity proof is the in-window title label, not the window chrome.
- Texts come from `APP_DETAILS` in `应用程序入口.py`; if a label/note changes, update `verify.py` expectations and the feature map together.
- `open-and-switch` leaves tool windows open deliberately; do not run it in a shared process with this feature.