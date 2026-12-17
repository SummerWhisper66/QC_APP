#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""羊阳DIY盒子验证驱动脚本（Qt offscreen 模式，无窗口弹出，可在任意终端运行）。

用法（在仓库根目录执行）：
    .conda/python.exe .claude/skills/verify-yangyang-box/verify.py doctor
    .conda/python.exe .claude/skills/verify-yangyang-box/verify.py drive <feature>

feature 取值：launcher-shell | open-and-switch | exit-box | keyboard-focus
证据（截图 + result.json）写到仓库根目录 .verify-evidence/<feature>-<时间戳>/。
"""
import argparse
import importlib.util
import json
import os
import sys
import time
import traceback
from pathlib import Path

SKILL_DIR = Path(__file__).resolve().parent
ROOT = SKILL_DIR.parents[2]
APP_NAME = "羊阳DIY盒子"
EVIDENCE_ROOT = ROOT / ".verify-evidence"
EXPECTED_LABELS = [
    "图片导入Word",
    "图片导入Excel",
    "压缩图片",
    "裁剪图片",
    "图片重命名",
    "Word文档合并",
    "计算器工具",
]
FEATURES = ("launcher-shell", "open-and-switch", "exit-box", "keyboard-focus")


def _configure_offscreen_env():
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    fonts = Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts"
    if fonts.is_dir():
        os.environ.setdefault("QT_QPA_FONTDIR", str(fonts))


def _qt():
    from PyQt5 import QtCore, QtGui, QtTest, QtWidgets
    return QtCore, QtGui, QtTest, QtWidgets


def _load_launcher_module():
    spec = importlib.util.spec_from_file_location(
        "launcher_entry", str(ROOT / "应用程序入口.py")
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# --------------------------------------------------------------------------
# doctor：只读检查，回答「这份工作区值不值得驱动」
# --------------------------------------------------------------------------
def cmd_doctor():
    ok = True

    def report(name, passed, detail=""):
        nonlocal ok
        ok = ok and passed
        print(f"[{'PASS' if passed else 'FAIL'}] {name}{(' - ' + detail) if detail else ''}")

    py = ROOT / ".conda" / "python.exe"
    if not py.exists():
        py = ROOT / ".conda" / "Scripts" / "python.exe"
    report("Python 解释器", py.exists(), str(py))

    for rel in (
        "应用程序入口.py",
        "launcher.qss",
        "Background_Image/00065-3853250584.png",
        "icon/00002.png",
        "build_exe.spec",
    ):
        report(f"仓库文件 {rel}", (ROOT / rel).exists())

    try:
        import PyQt5
        from PyQt5 import QtTest  # noqa: F401
        report("PyQt5 + QtTest 可导入", True, getattr(PyQt5, "__file__", ""))
        offscreen = Path(PyQt5.__file__).parent / "Qt5" / "plugins" / "platforms" / "qoffscreen.dll"
        report("Qt offscreen 平台插件", offscreen.exists(), str(offscreen))
    except Exception as exc:  # noqa: BLE001
        report("PyQt5 + QtTest 可导入", False, repr(exc))

    fonts = Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts"
    report("Windows 字体目录", fonts.is_dir(), str(fonts))

    try:
        EVIDENCE_ROOT.mkdir(exist_ok=True)
        probe = EVIDENCE_ROOT / ".write-probe"
        probe.write_text("ok", encoding="utf-8")
        probe.unlink()
        report("证据目录可写", True, str(EVIDENCE_ROOT))
    except Exception as exc:  # noqa: BLE001
        report("证据目录可写", False, repr(exc))

    return 0 if ok else 1


# --------------------------------------------------------------------------
# drive：用 QtTest 模拟真实鼠标/键盘事件驱动真实窗口
# --------------------------------------------------------------------------
class Run:
    def __init__(self, feature):
        self.feature = feature
        self.evidence = EVIDENCE_ROOT / f"{feature}-{time.strftime('%Y%m%d-%H%M%S')}"
        self.evidence.mkdir(parents=True, exist_ok=True)
        self.steps = []
        self.failed = False

    def step(self, name, condition, detail=""):
        detail = "" if detail is None else str(detail)
        entry = {"step": name, "ok": bool(condition), "detail": detail}
        self.steps.append(entry)
        print(f"[{'PASS' if condition else 'FAIL'}] {name}{(' - ' + detail) if detail else ''}")
        if not condition:
            self.failed = True
        return bool(condition)

    def shot(self, widget, filename):
        path = self.evidence / filename
        widget.grab().save(str(path))
        return path

    def save(self):
        (self.evidence / "result.json").write_text(
            json.dumps(
                {"feature": self.feature, "failed": self.failed, "steps": self.steps},
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )
        print(f"证据目录: {self.evidence}")


def _click_nav(QtCore, QtTest, launcher, row):
    QtTest.QTest.mouseClick(
        launcher.nav_list.viewport(),
        QtCore.Qt.LeftButton,
        QtCore.Qt.NoModifier,
        launcher.nav_list.visualItemRect(launcher.nav_list.item(row)).center(),
    )
    QtTest.QTest.qWait(80)


def _click_button(QtCore, QtTest, button):
    QtTest.QTest.mouseClick(button, QtCore.Qt.LeftButton)
    QtTest.QTest.qWait(120)


def _drive_launcher_shell(run, QtCore, QtTest, QtWidgets, mod, app, launcher):
    run.step("窗口标题为 羊阳DIY盒子", launcher.windowTitle() == APP_NAME, launcher.windowTitle())
    run.step("面板标题为 羊阳DIY盒子", launcher.title_label.text() == APP_NAME, launcher.title_label.text())
    run.step("侧栏共 7 个工具", launcher.nav_list.count() == 7, launcher.nav_list.count())
    run.step(
        "启动默认选中第一项",
        launcher._current_app_name() == "import_to_word",
        launcher._current_app_name(),
    )
    run.step(
        "初始主按钮为「打开 图片导入Word」",
        launcher.primary_button.text() == "打开 图片导入Word",
        launcher.primary_button.text(),
    )
    run.step("初始不显示已打开状态", not launcher.status_label.isVisible())
    run.shot(launcher, "01-initial.png")

    for row, app_name in enumerate(mod.APP_SPECS.keys()):
        _click_nav(QtCore, QtTest, launcher, row)
        detail = mod.APP_DETAILS[app_name]
        label = detail["label"]
        title_ok = launcher.detail_title.text() == label
        desc_ok = launcher.detail_desc.text() == detail["desc"]
        note_ok = launcher.detail_note.text() == "注意：" + detail["note"]
        tip_ok = (
            launcher.detail_tip.text() == "⚠ " + detail["tip"]
            and launcher.detail_tip.isVisible()
            if detail["tip"]
            else not launcher.detail_tip.isVisible()
        )
        btn_ok = launcher.primary_button.text() == "打开 " + label
        run.step(
            f"点选第 {row + 1} 项「{label}」说明区刷新",
            title_ok and desc_ok and note_ok and tip_ok and btn_ok,
            f"title={launcher.detail_title.text()} btn={launcher.primary_button.text()}",
        )

    _click_nav(QtCore, QtTest, launcher, 2)
    run.shot(launcher, "02-compress-selected.png")

    launcher.resize(820, 560)
    QtTest.QTest.qWait(150)
    run.step(
        "最小尺寸 820x560 可用",
        launcher.width() == 820
        and launcher.height() == 560
        and launcher.detail_desc.width() >= 400,
        f"window={launcher.width()}x{launcher.height()} detail_w={launcher.detail_desc.width()}",
    )
    run.shot(launcher, "03-min-size.png")


def _drive_open_and_switch(run, QtCore, QtTest, QtWidgets, mod, app, launcher):
    _click_nav(QtCore, QtTest, launcher, 0)
    _click_button(QtCore, QtTest, launcher.primary_button)
    QtTest.QTest.qWait(300)
    win = launcher.app_windows.get("import_to_word")
    run.step("点击打开后子窗口已创建并显示", win is not None and win.isVisible())
    run.step(
        "主按钮变为「切换到 图片导入Word」",
        launcher.primary_button.text() == "切换到 图片导入Word",
        launcher.primary_button.text(),
    )
    run.step(
        "显示「窗口已打开」状态行",
        launcher.status_label.isVisible() and launcher.status_label.text() == "窗口已打开",
        launcher.status_label.text(),
    )
    run.shot(launcher, "01-opened-word.png")
    first_id = id(win)

    _click_button(QtCore, QtTest, launcher.primary_button)
    QtTest.QTest.qWait(150)
    again = launcher.app_windows.get("import_to_word")
    run.step("再次点击为切换到原窗口而非重建", again is not None and id(again) == first_id)

    _click_nav(QtCore, QtTest, launcher, 6)
    _click_button(QtCore, QtTest, launcher.primary_button)
    QtTest.QTest.qWait(300)
    calc = launcher.app_windows.get("calculator")
    run.step("打开另一个工具（计算器工具）成功", calc is not None and calc.isVisible())
    run.step(
        "切换到计算器后按钮文案跟随",
        launcher.primary_button.text() == "切换到 计算器工具",
        launcher.primary_button.text(),
    )
    run.shot(launcher, "02-opened-calculator.png")

    _click_nav(QtCore, QtTest, launcher, 0)
    run.step(
        "回到已打开的图片导入Word仍显示已打开",
        launcher.status_label.isVisible() and launcher.primary_button.text() == "切换到 图片导入Word",
        launcher.primary_button.text(),
    )


def _drive_exit_box(run, QtCore, QtTest, QtWidgets, mod, app, launcher):
    QtCore.QTimer.singleShot(150, lambda: _click_button(QtCore, QtTest, launcher.exit_button))
    guard = QtCore.QTimer()
    guard.setSingleShot(True)
    guard.timeout.connect(app.quit)
    guard.start(4000)
    started = time.time()
    app.exec_()
    elapsed = time.time() - started
    run.step("点击「退出程序」后事件循环退出", elapsed < 3.5, f"elapsed={elapsed:.2f}s")
    run.step("退出后已登记窗口全部关闭", all(v is None for v in launcher.app_windows.values()))


def _drive_keyboard_focus(run, QtCore, QtTest, QtWidgets, mod, app, launcher):
    launcher.activateWindow()
    QtTest.QTest.qWait(80)
    launcher.nav_list.setFocus()
    QtTest.QTest.qWait(80)
    run.step("焦点可在侧栏获得", app.focusWidget() is launcher.nav_list, type(app.focusWidget()).__name__)

    QtTest.QTest.keyClick(launcher.nav_list, QtCore.Qt.Key_Tab)
    QtTest.QTest.qWait(80)
    run.step(
        "Tab 从侧栏到主按钮",
        app.focusWidget() is launcher.primary_button,
        type(app.focusWidget()).__name__,
    )
    run.shot(launcher, "01-focus-primary.png")

    QtTest.QTest.keyClick(launcher.primary_button, QtCore.Qt.Key_Tab)
    QtTest.QTest.qWait(80)
    run.step(
        "Tab 从主按钮到退出按钮",
        app.focusWidget() is launcher.exit_button,
        type(app.focusWidget()).__name__,
    )
    run.shot(launcher, "02-focus-exit.png")

    launcher.nav_list.setFocus()
    QtTest.QTest.qWait(60)
    before = launcher._current_app_name()
    QtTest.QTest.keyClick(launcher.nav_list, QtCore.Qt.Key_Down)
    QtTest.QTest.qWait(80)
    after = launcher._current_app_name()
    run.step("侧栏方向键可切换选中项", before == "import_to_word" and after == "import_to_excel", f"{before}->{after}")


DRIVERS = {
    "launcher-shell": _drive_launcher_shell,
    "open-and-switch": _drive_open_and_switch,
    "exit-box": _drive_exit_box,
    "keyboard-focus": _drive_keyboard_focus,
}


def cmd_drive(feature):
    if feature not in DRIVERS:
        print(f"未知 feature: {feature}（可选: {', '.join(FEATURES)}）")
        return 2
    _configure_offscreen_env()
    QtCore, QtGui, QtTest, QtWidgets = _qt()
    run = Run(feature)
    app = QtWidgets.QApplication(sys.argv[:1])
    mod = _load_launcher_module()
    launcher = mod.ApplicationLauncher()
    launcher.show()
    QtTest.QTest.qWait(150)
    code = 0
    try:
        DRIVERS[feature](run, QtCore, QtTest, QtWidgets, mod, app, launcher)
    except Exception:  # noqa: BLE001
        run.failed = True
        traceback.print_exc()
        try:
            run.shot(launcher, "failure.png")
        except Exception:  # noqa: BLE001
            pass
    run.save()
    if run.failed:
        code = 1
    if feature == "open-and-switch":
        # 直接结束本进程，避免销毁子窗口触发其 closeEvent 回写各子应用 config.json
        sys.stdout.flush()
        sys.stderr.flush()
        os._exit(code)
    return code


def main():
    parser = argparse.ArgumentParser(description="羊阳DIY盒子验证驱动")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("doctor")
    p_drive = sub.add_parser("drive")
    p_drive.add_argument("feature", choices=FEATURES)
    args = parser.parse_args()
    if args.cmd == "doctor":
        return cmd_doctor()
    return cmd_drive(args.feature)


if __name__ == "__main__":
    sys.exit(main())