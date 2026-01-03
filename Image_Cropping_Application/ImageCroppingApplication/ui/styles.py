# -*- coding: utf-8 -*-
"""
UI样式定义模块
UI Styles Module

Author: MiemieY
Date: 2025.01.14

Description:
    定义应用程序的CSS样式，提供美观的UI界面
"""


# 主窗口样式
MAIN_WINDOW_STYLE = """
QMainWindow {
    background: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:1,
                stop:0 #2C3E50, stop:0.5 #34495E, stop:1 #2C3E50);
}

QWidget {
    font-family: "Microsoft YaHei", "SimHei", Arial, sans-serif;
    font-size: 11pt;
    color: #ECF0F1;
}
"""

# 分组框样式
GROUP_BOX_STYLE = """
QGroupBox {
    font-weight: bold;
    font-size: 12pt;
    color: #ECF0F1;
    border: 2px solid #34495E;
    border-radius: 8px;
    margin-top: 1ex;
    padding-top: 10px;
    background-color: rgba(52, 73, 94, 0.3);
}

QGroupBox::title {
    subcontrol-origin: margin;
    left: 10px;
    padding: 0 8px 0 8px;
    color: #F1C40F;
    background-color: rgba(0, 0, 0, 0.4);
    border-radius: 4px;
}
"""

# 按钮样式
BUTTON_STYLE = """
QPushButton {
    background-color: #3498DB;
    border: none;
    color: white;
    padding: 10px 20px;
    text-align: center;
    font-size: 12pt;
    font-weight: bold;
    border-radius: 6px;
    min-width: 80px;
    min-height: 30px;
}

QPushButton:hover {
    background-color: #2980B9;
    border: 1px solid #1F618D;
}

QPushButton:pressed {
    background-color: #21618C;
    border: 1px solid #1A5490;
}

QPushButton:disabled {
    background-color: #95A5A6;
    color: #BDC3C7;
}
"""

# 浏览按钮样式
BROWSE_BUTTON_STYLE = """
QPushButton {
    background-color: #27AE60;
    border: none;
    color: white;
    padding: 8px 16px;
    font-size: 11pt;
    font-weight: bold;
    border-radius: 4px;
    min-width: 60px;
}

QPushButton:hover {
    background-color: #229954;
}

QPushButton:pressed {
    background-color: #1E8449;
}
"""

# 开始按钮样式
START_BUTTON_STYLE = """
QPushButton {
    background-color: #E74C3C;
    border: none;
    color: white;
    padding: 12px 30px;
    font-size: 14pt;
    font-weight: bold;
    border-radius: 8px;
    min-height: 40px;
}

QPushButton:hover {
    background-color: #C0392B;
}

QPushButton:pressed {
    background-color: #A93226;
}

QPushButton:disabled {
    background-color: #95A5A6;
    color: #BDC3C7;
}
"""

# 画布按钮样式
CANVAS_BUTTON_STYLE = """
QPushButton {
    background-color: #3498DB;
    border: none;
    color: white;
    padding: 10px 20px;
    font-size: 12pt;
    font-weight: bold;
    border-radius: 6px;
    min-width: 100px;
}

QPushButton:hover {
    background-color: #2980B9;
}

QPushButton:pressed {
    background-color: #21618C;
}
"""

# 添加裁剪区域按钮样式（绿色）
ADD_CROP_BUTTON_STYLE = """
QPushButton {
    background-color: #27AE60;
    border: none;
    color: white;
    padding: 10px 20px;
    font-size: 12pt;
    font-weight: bold;
    border-radius: 6px;
    min-width: 100px;
}

QPushButton:hover {
    background-color: #229954;
}

QPushButton:pressed {
    background-color: #1E8449;
}
"""

# 自定义绘制按钮样式（橙色）
CUSTOM_DRAW_BUTTON_STYLE = """
QPushButton {
    background-color: #E67E22;
    border: none;
    color: white;
    padding: 10px 20px;
    font-size: 12pt;
    font-weight: bold;
    border-radius: 6px;
    min-width: 100px;
}

QPushButton:hover {
    background-color: #D35400;
}

QPushButton:pressed {
    background-color: #A04000;
}
"""

# Help按钮样式
HELP_BUTTON_STYLE = """
QPushButton {
    background-color: #F39C12;
    border: none;
    color: white;
    padding: 6px 12px;
    font-size: 10pt;
    font-weight: bold;
    border-radius: 4px;
    min-width: 50px;
}

QPushButton:hover {
    background-color: #E67E22;
    border: 1px solid #D68910;
}

QPushButton:pressed {
    background-color: #D35400;
    border: 1px solid #B7472A;
}
"""

# 输入框样式
LINE_EDIT_STYLE = """
QLineEdit {
    background-color: rgba(255, 255, 255, 0.9);
    border: 2px solid #BDC3C7;
    border-radius: 4px;
    padding: 8px;
    font-size: 11pt;
    color: #2C3E50;
    selection-background-color: #3498DB;
}

QLineEdit:focus {
    border: 2px solid #3498DB;
    background-color: white;
}

QLineEdit:disabled {
    background-color: #ECF0F1;
    color: #95A5A6;
    border: 2px solid #D5DBDB;
}
"""

# 标签样式
LABEL_STYLE = """
QLabel {
    color: #ECF0F1;
    font-size: 11pt;
    font-weight: normal;
    padding: 2px;
}
"""

# 标题标签样式
TITLE_LABEL_STYLE = """
QLabel {
    color: #FFFFFF;
    font-size: 16pt;
    font-weight: bold;
    padding: 10px;
    text-align: center;
    background-color: transparent;
}
"""

# 数值输入框样式
SPIN_BOX_STYLE = """
QSpinBox {
    background-color: rgba(255, 255, 255, 0.9);
    border: 2px solid #BDC3C7;
    border-radius: 4px;
    padding: 6px;
    font-size: 11pt;
    color: #2C3E50;
    min-width: 80px;
}

QSpinBox:focus {
    border: 2px solid #3498DB;
    background-color: white;
}

QSpinBox::up-button {
    background-color: #3498DB;
    border: none;
    border-radius: 2px;
    width: 16px;
}

QSpinBox::up-button:hover {
    background-color: #2980B9;
}

QSpinBox::down-button {
    background-color: #3498DB;
    border: none;
    border-radius: 2px;
    width: 16px;
}

QSpinBox::down-button:hover {
    background-color: #2980B9;
}

QSpinBox::up-arrow {
    width: 8px;
    height: 8px;
    border: none;
}

QSpinBox::down-arrow {
    width: 8px;
    height: 8px;
    border: none;
}
"""

# 进度条样式
PROGRESS_BAR_STYLE = """
QProgressBar {
    background-color: rgba(189, 195, 199, 0.3);
    border: 2px solid #BDC3C7;
    border-radius: 8px;
    text-align: center;
    font-size: 11pt;
    font-weight: bold;
    color: #2C3E50;
    min-height: 20px;
}

QProgressBar::chunk {
    background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 0,
                stop: 0 #27AE60, stop: 0.5 #2ECC71, stop: 1 #27AE60);
    border-radius: 6px;
    margin: 2px;
}
"""

# 状态栏样式
STATUS_BAR_STYLE = """
QStatusBar {
    background-color: rgba(44, 62, 80, 0.9);
    border-top: 1px solid #34495E;
    color: #ECF0F1;
    font-size: 10pt;
    padding: 2px;
}

QStatusBar::item {
    border: none;
}
"""

# 版权标签样式
COPYRIGHT_LABEL_STYLE = """
QLabel {
    color: rgba(236, 240, 241, 0.7);
    font-size: 9pt;
    font-style: italic;
    padding: 5px;
    background-color: transparent;
}
"""

# 对话框样式
DIALOG_STYLE = """
QDialog {
    background-color: #34495E;
    color: #ECF0F1;
    border-radius: 10px;
}

QDialog QLabel {
    color: #ECF0F1;
    font-size: 11pt;
}
"""

# 消息框样式
MESSAGE_BOX_STYLE = """
QMessageBox {
    background-color: #34495E;
    color: #ECF0F1;
}

QMessageBox QLabel {
    color: #ECF0F1;
    font-size: 11pt;
    max-width: 600px;
    min-width: 350px;
}

QMessageBox QPushButton {
    background-color: #3498DB;
    border: none;
    color: white;
    padding: 8px 16px;
    font-size: 10pt;
    font-weight: bold;
    border-radius: 4px;
    min-width: 60px;
}

QMessageBox QPushButton:hover {
    background-color: #2980B9;
}

QMessageBox QPushButton:pressed {
    background-color: #21618C;
}
"""

# 画布视图样式
GRAPHICS_VIEW_STYLE = """
QGraphicsView {
    background-color: #2C3E50;
    border: 2px solid #34495E;
    border-radius: 8px;
    padding: 5px;
}
"""

# 组合框样式
COMBO_BOX_STYLE = """
QComboBox {
    background-color: rgba(255, 255, 255, 0.9);
    border: 2px solid #BDC3C7;
    border-radius: 4px;
    padding: 6px;
    font-size: 11pt;
    color: #2C3E50;
    min-width: 120px;
}

QComboBox:focus {
    border: 2px solid #3498DB;
    background-color: white;
}

QComboBox::drop-down {
    border: none;
    background-color: #3498DB;
    border-radius: 2px;
    width: 20px;
}

QComboBox::down-arrow {
    width: 8px;
    height: 8px;
    border: none;
}

QComboBox QAbstractItemView {
    background-color: white;
    border: 1px solid #BDC3C7;
    border-radius: 4px;
    color: #2C3E50;
    selection-background-color: #3498DB;
    selection-color: white;
}
"""

# 工具提示样式
TOOLTIP_STYLE = """
QToolTip {
    background-color: #2C3E50;
    color: #ECF0F1;
    border: 1px solid #34495E;
    border-radius: 4px;
    padding: 8px;
    font-size: 10pt;
}
"""


def get_complete_stylesheet():
    """
    获取完整的样式表
    
    Returns:
        str: 完整的CSS样式字符串
    """
    return f"""
    {MAIN_WINDOW_STYLE}
    {GROUP_BOX_STYLE}
    {BUTTON_STYLE}
    {LINE_EDIT_STYLE}
    {LABEL_STYLE}
    {SPIN_BOX_STYLE}
    {PROGRESS_BAR_STYLE}
    {STATUS_BAR_STYLE}
    {COMBO_BOX_STYLE}
    {TOOLTIP_STYLE}
    """


def apply_button_style(button, style_type="default"):
    """
    为按钮应用特定样式
    
    Args:
        button: QPushButton实例
        style_type (str): 样式类型 ("default", "browse", "start", "canvas", "help", "add_crop", "custom_draw")
    """
    style_map = {
        "default": BUTTON_STYLE,
        "browse": BROWSE_BUTTON_STYLE,
        "start": START_BUTTON_STYLE,
        "canvas": CANVAS_BUTTON_STYLE,
        "help": HELP_BUTTON_STYLE,
        "add_crop": ADD_CROP_BUTTON_STYLE,
        "custom_draw": CUSTOM_DRAW_BUTTON_STYLE
    }
    
    style = style_map.get(style_type, BUTTON_STYLE)
    button.setStyleSheet(style) 