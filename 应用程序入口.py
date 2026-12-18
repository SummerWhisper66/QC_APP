#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
应用程序入口文件 - 统一管理所有应用程序
Application Launcher - Unified Management for All Applications

作者: MiemieY
版本: 1.0.0
日期: 2025.01.13
"""

import sys
import os
import importlib
import traceback

# 设置Qt插件路径（必须在导入PyQt5之前设置）
# 修复Qt平台插件找不到的问题
if hasattr(sys, 'frozen'):
    # 如果是打包后的exe文件
    os.environ['QT_PLUGIN_PATH'] = os.path.join(getattr(sys, '_MEIPASS', ''), 'PyQt5', 'Qt5', 'plugins')
else:
    # 开发环境，自动检测PyQt5插件路径
    try:
        import PyQt5
        pyqt5_path = os.path.dirname(PyQt5.__file__)
        plugin_path = os.path.join(pyqt5_path, 'Qt5', 'plugins')
        if os.path.exists(plugin_path):
            os.environ['QT_PLUGIN_PATH'] = plugin_path
    except ImportError:
        pass

from PyQt5.QtWidgets import (QApplication, QWidget, QPushButton, QVBoxLayout,
                             QHBoxLayout, QLabel, QMessageBox, QListWidget,
                             QListWidgetItem, QFrame, QAbstractItemView)
from PyQt5.QtCore import Qt, QEvent, QSize
from PyQt5.QtGui import QPixmap, QIcon, QPalette, QBrush, QFontDatabase

# 产品显示名/交付名的唯一来源（build_exe.spec、脚本、README 由 check_repo_consistency.py 校验一致）
APP_NAME = "羊阳DIY盒子"


# 子应用注册表：新增子应用时在此登记，并同步 build_exe.spec 与打包说明
# dirs: 需要加入 sys.path 的子应用目录（相对项目根/打包后的 _MEIPASS）
# module / class: 动态导入的模块与窗口类（子应用内部必须使用包限定或相对导入）
APP_SPECS = {
    'import_to_word': {
        'title': '图片导入Word',
        'dirs': ['Importing_Pictures_Into_Word'],
        'module': 'ImageToWord.ui',
        'class': 'ImportingPicturesIntoWordApp',
    },
    'import_to_excel': {
        'title': '图片导入Excel',
        'dirs': ['Importing_Pictures_Into_Excel'],
        'module': 'ImportingPicturesIntoExcel.ui.main_window',
        'class': 'MainWindow',
    },
    'compress_image': {
        'title': '图片压缩',
        'dirs': ['Image_Compress_Application'],
        'module': 'CompressPictures.main_window',
        'class': 'ImageResizerApp',
    },
    'crop_image': {
        'title': '图片裁剪',
        'dirs': ['Image_Cropping_Application'],
        'module': 'ImageCroppingApplication.ui.main_window',
        'class': 'MainWindow',
    },
    'rename_image': {
        'title': '图片重命名',
        'dirs': ['Image_Renaming_Application'],
        'module': 'ImageRenamingApplication.UI.MainWindow',
        'class': 'MainWindow',
    },
    'word_to_word': {
        'title': 'Word文档合并',
        'dirs': ['Word_To_Word_Application'],
        'module': 'WordToWord.ui.main_window',
        'class': 'MainWindow',
    },
    'calculator': {
        'title': '计算器工具',
        'dirs': ['Calculator_Tools'],
        'module': 'CalculatorTools.ui.main_window',
        'class': 'MainWindow',
        'stylesheet': ('Calculator_Tools', 'CalculatorTools/style.qss'),
    },
}

# 启动器右侧说明区文案：键与 APP_SPECS 一致
# label 沿用原启动器按钮文字（与 APP_SPECS 的 title 存在「压缩图片/图片压缩」等历史差异，不改 APP_SPECS）
APP_DETAILS = {
    'import_to_word': {
        'label': '图片导入Word',
        'desc': '把文件夹图片批量缩放后填入 Word 表格文档',
        'note': '仅支持 PNG/JPG/JPEG；目标尺寸大于原图时不放大，只按原比例压缩',
        'tip': '',
    },
    'import_to_excel': {
        'label': '图片导入Excel',
        'desc': '图片批量压缩后按行/列布局插入生成 Excel',
        'note': '目标尺寸大于原图会被拒绝放大；勾选「强制压缩」可能使图片变形',
        'tip': '处理耗时可能较长，期间请勿关闭程序',
    },
    'compress_image': {
        'label': '压缩图片',
        'desc': '批量压缩图片尺寸与文件大小到输出文件夹',
        'note': '目标尺寸大于原图会提示改用放大工具；输出与输入同文件夹会覆盖原图',
        'tip': '建议处理前备份原始图片',
    },
    'crop_image': {
        'label': '裁剪图片',
        'desc': '按尺寸或在画布选区批量裁剪图片到输出夹',
        'note': '圆形等形状裁剪会把 JPEG 自动转为 PNG；输出同输入需确认覆盖',
        'tip': '',
    },
    'rename_image': {
        'label': '图片重命名',
        'desc': '按排序规则给文件夹图片批量加前缀编号改名',
        'note': '执行前可先「预览排序」确认；输入输出同文件夹时变为原地重命名',
        'tip': '',
    },
    'word_to_word': {
        'label': 'Word文档合并',
        'desc': '把多个 Word 里的表格（含图片）合并进目标 Word',
        'note': '源与目标须为 .docx；不含表格的源文档会被跳过',
        'tip': '建议处理前备份目标文档',
    },
    'calculator': {
        'label': '计算器工具',
        'desc': '四则运算，另含比例、分数运算、多项求和窗口',
        'note': '比例换算中比值必须为正数、除数不能为零',
        'tip': '',
    },
}

# launcher.qss 缺失时的最小兜底样式（保证界面仍可读可用，不崩溃）
FALLBACK_QSS = (
    'QFrame#launcherPanel { background-color: #FFFFFF; border: 1px solid #DCE0E5; '
    'border-radius: 10px; }'
    'QPushButton#primaryButton { background-color: #C2185B; color: #FFFFFF; '
    'border-radius: 8px; min-height: 44px; }'
)


class ApplicationLauncher(QWidget):
    """羊阳DIY盒子 主窗口"""

    def __init__(self):
        super().__init__()
        self.app_windows = {}  # 存储打开的应用程序窗口
        self._background_path = None
        self.init_ui()
        self.center_window()
        self.apply_styles()

    def init_ui(self):
        """初始化用户界面"""
        # 设置窗口属性
        self.setWindowTitle(APP_NAME)
        self.resize(900, 620)
        self.setMinimumSize(820, 560)

        # 设置窗口图标
        icon_path = os.path.join(os.path.dirname(__file__), 'icon', '00002.png')
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))

        # 设置背景图片
        bg_path = os.path.join(os.path.dirname(__file__), 'Background_Image', '00065-3853250584.png')
        if os.path.exists(bg_path):
            self.set_background(bg_path)

        # 创建控件与布局
        self.create_buttons()
        self.create_layout()
        self._apply_base_font()

        # 键盘焦点顺序：侧栏 → 打开按钮 → 退出按钮
        QWidget.setTabOrder(self.nav_list, self.primary_button)
        QWidget.setTabOrder(self.primary_button, self.exit_button)

        # 默认选中第一个工具（只选中并显示说明，不启动）
        if self.nav_list.count() > 0:
            self.nav_list.setCurrentRow(0)

    def create_buttons(self):
        """创建侧栏导航列表、打开按钮与退出按钮"""
        self.nav_list = QListWidget()
        self.nav_list.setObjectName("navList")
        self.nav_list.setSelectionMode(QAbstractItemView.SingleSelection)
        self.nav_list.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.nav_list.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        for app_name, spec in APP_SPECS.items():
            label = APP_DETAILS.get(app_name, {}).get('label', spec['title'])
            item = QListWidgetItem(label)
            item.setData(Qt.ItemDataRole.UserRole, app_name)
            item.setSizeHint(QSize(0, 44))
            self.nav_list.addItem(item)
        self.nav_list.currentItemChanged.connect(self._on_current_item_changed)
        self.nav_list.itemDoubleClicked.connect(self._on_item_double_clicked)

        self.primary_button = QPushButton("打开")
        self.primary_button.setObjectName("primaryButton")
        self.primary_button.setMinimumWidth(220)
        self.primary_button.clicked.connect(self._open_selected)

        self.exit_button = QPushButton("退出程序")
        self.exit_button.setObjectName("exitButton")
        self.exit_button.clicked.connect(self.exit_program)

    def create_layout(self):
        """创建「面板 + 侧栏 + 说明区 + 页脚」布局"""
        root_layout = QVBoxLayout(self)
        root_layout.setContentsMargins(24, 24, 24, 24)
        root_layout.setSpacing(0)

        self.panel = QFrame()
        self.panel.setObjectName("launcherPanel")
        panel_layout = QVBoxLayout(self.panel)
        panel_layout.setContentsMargins(20, 20, 20, 20)
        panel_layout.setSpacing(0)

        self.title_label = QLabel(APP_NAME)
        self.title_label.setObjectName("titleLabel")
        panel_layout.addWidget(self.title_label)
        panel_layout.addSpacing(12)

        divider = QFrame()
        divider.setObjectName("headerDivider")
        divider.setFrameShape(QFrame.NoFrame)
        panel_layout.addWidget(divider)
        panel_layout.addSpacing(16)

        body_layout = QHBoxLayout()
        body_layout.setSpacing(20)
        self.nav_list.setFixedWidth(210)
        body_layout.addWidget(self.nav_list)

        detail_layout = QVBoxLayout()
        detail_layout.setSpacing(0)

        self.detail_title = QLabel()
        self.detail_title.setObjectName("detailTitle")
        self.detail_title.setTextFormat(Qt.TextFormat.PlainText)
        detail_layout.addWidget(self.detail_title)
        detail_layout.addSpacing(10)

        self.detail_desc = QLabel()
        self.detail_desc.setObjectName("detailDesc")
        self.detail_desc.setTextFormat(Qt.TextFormat.PlainText)
        self.detail_desc.setWordWrap(True)
        detail_layout.addWidget(self.detail_desc)
        detail_layout.addSpacing(12)

        self.detail_note = QLabel()
        self.detail_note.setObjectName("detailNote")
        self.detail_note.setTextFormat(Qt.TextFormat.PlainText)
        self.detail_note.setWordWrap(True)
        detail_layout.addWidget(self.detail_note)
        detail_layout.addSpacing(8)

        self.detail_tip = QLabel()
        self.detail_tip.setObjectName("detailTip")
        self.detail_tip.setTextFormat(Qt.TextFormat.PlainText)
        self.detail_tip.setWordWrap(True)
        detail_layout.addWidget(self.detail_tip)
        detail_layout.addStretch(1)

        self.status_label = QLabel()
        self.status_label.setObjectName("statusLabel")
        self.status_label.setTextFormat(Qt.TextFormat.PlainText)
        self.status_label.hide()
        detail_layout.addWidget(self.status_label)
        detail_layout.addSpacing(8)

        button_row = QHBoxLayout()
        button_row.addWidget(self.primary_button)
        button_row.addStretch(1)
        detail_layout.addLayout(button_row)

        body_layout.addLayout(detail_layout, 1)
        panel_layout.addLayout(body_layout, 1)
        panel_layout.addSpacing(16)

        footer_layout = QHBoxLayout()
        footer_label = QLabel("Copyright: MiemieY | 2025.01.13")
        footer_label.setObjectName("footerLabel")
        footer_layout.addWidget(footer_label)
        footer_layout.addStretch(1)
        footer_layout.addWidget(self.exit_button)
        panel_layout.addLayout(footer_layout)

        root_layout.addWidget(self.panel)

    def set_background(self, image_path):
        """设置背景图片（保留原 QPalette 铺满方式，窗口缩放时重新缩放铺满）"""
        self._background_path = image_path
        self._update_background()

    def _update_background(self):
        if not self._background_path:
            return
        pixmap = QPixmap(self._background_path)
        if pixmap.isNull():
            return
        pixmap = pixmap.scaled(self.size(), Qt.AspectRatioMode.KeepAspectRatioByExpanding,
                               Qt.TransformationMode.SmoothTransformation)
        palette = QPalette()
        palette.setBrush(QPalette.Background, QBrush(pixmap))
        self.setPalette(palette)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._update_background()

    def center_window(self):
        """将窗口居中显示"""
        screen = QApplication.primaryScreen()
        if screen is None:
            return
        screen_geometry = screen.availableGeometry()
        window_geometry = self.frameGeometry()
        x_pos = (screen_geometry.width() - window_geometry.width()) // 2
        y_pos = (screen_geometry.height() - window_geometry.height()) // 2
        self.move(x_pos, y_pos)

    def apply_styles(self):
        """应用启动器样式（从 launcher.qss 加载，仅作用于启动器窗口自身）"""
        self.setStyleSheet(self._load_qss())

    def _load_qss(self):
        """读取 launcher.qss:兼容开发态(__file__)与打包态(sys._MEIPASS)"""
        base_path = os.path.dirname(os.path.abspath(__file__))
        if getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS'):
            base_path = getattr(sys, '_MEIPASS', base_path)
        qss_path = os.path.join(base_path, 'launcher.qss')
        try:
            with open(qss_path, 'r', encoding='utf-8') as f:
                return f.read()
        except OSError as e:
            print(f"未找到启动器样式文件 {qss_path}，使用内置兜底样式: {e}")
            return FALLBACK_QSS

    def _apply_base_font(self):
        """按可用性选择中文字族（不内置字体文件）"""
        available = set(QFontDatabase().families())
        for family in ("Microsoft YaHei UI", "Microsoft YaHei", "Segoe UI"):
            if family in available:
                font = self.font()
                font.setFamily(family)
                self.setFont(font)
                break

    def _current_app_name(self):
        item = self.nav_list.currentItem()
        return item.data(Qt.ItemDataRole.UserRole) if item is not None else None

    def select_app(self, app_name):
        """按注册表键选中对应导航项（纯 UI 选中，不启动）"""
        for row in range(self.nav_list.count()):
            item = self.nav_list.item(row)
            if item is not None and item.data(Qt.ItemDataRole.UserRole) == app_name:
                self.nav_list.setCurrentRow(row)
                return

    def _on_current_item_changed(self, current, previous):
        self._refresh_detail()

    def _on_item_double_clicked(self, item):
        self._open_selected()

    def _open_selected(self):
        """右侧主按钮：启动（或切换到）当前选中的子应用"""
        app_name = self._current_app_name()
        if not app_name:
            return
        self.launch_app(app_name)
        win = self.app_windows.get(app_name)
        if win is not None:
            win.installEventFilter(self)
        self._refresh_detail()

    def eventFilter(self, obj, event):
        """监听子窗口显示/隐藏/关闭，刷新「已打开」状态（只读监听，不改子窗口行为）"""
        if event.type() in (QEvent.Type.Hide, QEvent.Type.Show, QEvent.Type.Close):
            if obj in self.app_windows.values():
                self._refresh_detail()
        return super().eventFilter(obj, event)

    def _refresh_detail(self):
        """刷新右侧说明区与「已打开」状态"""
        app_name = self._current_app_name()
        if app_name is None:
            return
        spec = APP_SPECS[app_name]
        detail = APP_DETAILS.get(app_name, {})
        label = str(detail.get('label') or spec.get('title') or '')
        self.detail_title.setText(label)
        self.detail_desc.setText(detail.get('desc', ''))
        note = detail.get('note', '')
        self.detail_note.setText("注意：" + note if note else "")
        tip = detail.get('tip', '')
        self.detail_tip.setText("⚠ " + tip if tip else "")
        self.detail_tip.setVisible(bool(tip))
        win = self.app_windows.get(app_name)
        opened = win is not None and win.isVisible()
        self.status_label.setText("窗口已打开" if opened else "")
        self.status_label.setVisible(opened)
        self.primary_button.setText(("切换到 " if opened else "打开 ") + label)

    def close_app_window(self, app_name):
        """关闭指定的应用程序窗口"""
        if app_name in self.app_windows and self.app_windows[app_name] is not None:
            try:
                self.app_windows[app_name].close()
                self.app_windows[app_name].deleteLater()
            except Exception as e:
                # 静默处理关闭窗口时的异常，避免影响其他窗口的关闭
                print(f"关闭窗口 {app_name} 时出错: {e}")
            finally:
                self.app_windows[app_name] = None

    def launch_app(self, app_name):
        """按注册表启动指定的子应用；若窗口已打开则激活置前"""
        spec = APP_SPECS[app_name]

        # 如果窗口已存在且正在显示，则不重复创建
        if app_name in self.app_windows and self.app_windows[app_name] is not None:
            try:
                if self.app_windows[app_name].isVisible():
                    self.app_windows[app_name].raise_()
                    self.app_windows[app_name].activateWindow()
                    return
            except Exception as e:
                # 窗口对象可能已失效，重置为None以便重新创建
                print(f"激活窗口 {app_name} 时出错: {e}")
                self.app_windows[app_name] = None

        try:
            # 在打包后的exe中，使用sys._MEIPASS来找到数据文件
            if hasattr(sys, 'frozen') and hasattr(sys, '_MEIPASS'):
                base_path = getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))
            else:
                base_path = os.path.dirname(os.path.abspath(__file__))

            for sub_dir in spec['dirs']:
                app_dir = os.path.join(base_path, sub_dir)
                if app_dir not in sys.path:
                    sys.path.insert(0, app_dir)

            # 动态导入：路径在运行时才加入 sys.path，linter无法静态解析
            module = importlib.import_module(spec['module'])
            window = getattr(module, spec['class'])()

            # 可选：启动时加载子应用样式表
            if spec.get('stylesheet'):
                style_path = os.path.join(base_path, *spec['stylesheet'])
                if os.path.exists(style_path):
                    with open(style_path, 'r', encoding='utf-8') as f:
                        window.setStyleSheet(f.read())

            window.show()
            self.app_windows[app_name] = window
        except Exception as e:
            QMessageBox.critical(self, "错误", f"启动{spec['title']}应用程序失败:\n{str(e)}")

    def exit_program(self):
        """退出程序"""
        # 关闭所有打开的应用程序窗口
        for app_name in list(self.app_windows.keys()):
            self.close_app_window(app_name)

        # 退出程序
        QApplication.quit()


def main():
    """主函数"""
    try:
        # 仅开启高分屏图片采样（让背景图/图标在缩放下更清晰，不改变窗口逻辑尺寸）
        QApplication.setAttribute(Qt.ApplicationAttribute.AA_UseHighDpiPixmaps, True)
        app = QApplication(sys.argv)
        app.setApplicationName(APP_NAME)
        app.setApplicationVersion("1.0.0")
        app.setOrganizationName("MiemieY")

        window = ApplicationLauncher()
        window.show()

        return app.exec_()
    except Exception as e:
        print(f"程序启动失败: {e}")
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(main())