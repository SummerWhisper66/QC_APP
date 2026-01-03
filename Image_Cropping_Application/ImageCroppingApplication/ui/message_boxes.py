# -*- coding: utf-8 -*-
"""
消息框组件模块
Message Boxes Module

Author: MiemieY
Date: 2025.01.14

Description:
    提供各种类型的消息框组件，统一管理弹框样式和行为
"""

from PyQt5.QtWidgets import (QMessageBox, QWidget, QDialog, QVBoxLayout, QHBoxLayout, 
                             QTextBrowser, QPushButton, QTextEdit)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QIcon, QPixmap
from .styles import MESSAGE_BOX_STYLE


class BaseMessageBox(QMessageBox):
    """
    基础消息框类
    提供统一的样式和基本功能
    """
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet(MESSAGE_BOX_STYLE)
        self.setWindowFlags(Qt.Dialog | Qt.WindowTitleHint | Qt.WindowCloseButtonHint)
    
    def set_custom_icon(self, icon_path):
        """设置自定义图标"""
        try:
            icon = QIcon(icon_path)
            self.setWindowIcon(icon)
            
            # 设置消息框图标
            pixmap = QPixmap(icon_path)
            scaled_pixmap = pixmap.scaled(48, 48, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            self.setIconPixmap(scaled_pixmap)
        except Exception:
            pass


class InfoMessageBox(BaseMessageBox):
    """
    信息消息框
    用于显示一般性信息
    """
    
    def __init__(self, title, message, parent=None):
        super().__init__(parent)
        # 移除图标设置以避免大面积留白
        self.setIcon(QMessageBox.NoIcon)
        self.setWindowTitle(title)
        self.setText(message)
        self.setStandardButtons(QMessageBox.Ok)
        self.button(QMessageBox.Ok).setText("确定")
    
    @staticmethod
    def show_info(title, message, parent=None):
        """
        显示信息消息框的静态方法
        
        Args:
            title (str): 标题
            message (str): 消息内容
            parent (QWidget): 父窗口
        
        Returns:
            int: 按钮返回值
        """
        msg_box = InfoMessageBox(title, message, parent)
        return msg_box.exec_()


class WarningMessageBox(BaseMessageBox):
    """
    警告消息框
    用于显示警告信息
    """
    
    def __init__(self, title, message, parent=None):
        super().__init__(parent)
        # 移除图标设置以避免大面积留白
        self.setIcon(QMessageBox.NoIcon)
        self.setWindowTitle(title)
        self.setText(message)
        self.setStandardButtons(QMessageBox.Ok)
        self.button(QMessageBox.Ok).setText("确定")
    
    @staticmethod
    def show_warning(title, message, parent=None):
        """
        显示警告消息框的静态方法
        
        Args:
            title (str): 标题
            message (str): 消息内容
            parent (QWidget): 父窗口
        
        Returns:
            int: 按钮返回值
        """
        msg_box = WarningMessageBox(title, message, parent)
        return msg_box.exec_()


class ErrorMessageBox(BaseMessageBox):
    """
    错误消息框
    用于显示错误信息
    """
    
    def __init__(self, title, message, details=None, parent=None):
        super().__init__(parent)
        # 移除图标设置以避免大面积留白
        self.setIcon(QMessageBox.NoIcon)
        self.setWindowTitle(title)
        self.setText(message)
        
        if details:
            self.setDetailedText(details)
        
        self.setStandardButtons(QMessageBox.Ok)
        self.button(QMessageBox.Ok).setText("确定")
    
    @staticmethod
    def show_error(title, message, details=None, parent=None):
        """
        显示错误消息框的静态方法
        
        Args:
            title (str): 标题
            message (str): 消息内容
            details (str): 详细错误信息
            parent (QWidget): 父窗口
        
        Returns:
            int: 按钮返回值
        """
        msg_box = ErrorMessageBox(title, message, details, parent)
        return msg_box.exec_()


class ConfirmMessageBox(QDialog):
    """
    确认消息框
    用于需要用户确认的操作
    """
    
    def __init__(self, title, message, parent=None):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setWindowFlags(Qt.Dialog | Qt.WindowTitleHint | Qt.WindowCloseButtonHint)
        self.setStyleSheet(MESSAGE_BOX_STYLE)
        
        # 设置对话框尺寸
        self.setMinimumWidth(600)
        self.setMaximumWidth(800)
        self.setMinimumHeight(200)
        
        # 创建布局
        layout = QVBoxLayout(self)
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # 创建文本显示区域
        self.text_edit = QTextEdit()
        self.text_edit.setPlainText(message)
        self.text_edit.setReadOnly(True)
        self.text_edit.setMaximumHeight(300)
        self.text_edit.setMinimumHeight(120)
        
        # 设置文本编辑器样式
        self.text_edit.setStyleSheet("""
            QTextEdit {
                background-color: rgba(52, 73, 94, 0.3);
                border: 1px solid #34495E;
                border-radius: 4px;
                padding: 10px;
                font-size: 11pt;
                color: #ECF0F1;
                font-family: "Microsoft YaHei", "SimHei", Arial, sans-serif;
            }
        """)
        
        layout.addWidget(self.text_edit)
        
        # 创建按钮布局
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        # 创建按钮
        self.yes_button = QPushButton("是")
        self.no_button = QPushButton("否")
        
        # 设置按钮样式
        button_style = """
            QPushButton {
                background-color: #3498DB;
                border: none;
                color: white;
                padding: 8px 20px;
                font-size: 10pt;
                font-weight: bold;
                border-radius: 4px;
                min-width: 60px;
            }
            QPushButton:hover {
                background-color: #2980B9;
            }
            QPushButton:pressed {
                background-color: #21618C;
            }
        """
        
        self.yes_button.setStyleSheet(button_style)
        self.no_button.setStyleSheet(button_style)
        
        # 设置默认按钮
        self.no_button.setDefault(True)
        
        # 连接信号
        self.yes_button.clicked.connect(self.accept)
        self.no_button.clicked.connect(self.reject)
        
        button_layout.addWidget(self.yes_button)
        button_layout.addWidget(self.no_button)
        
        layout.addLayout(button_layout)
        
        # 调整大小
        self.adjustSize()
        
        # 居中显示
        if parent:
            self.move(
                parent.x() + (parent.width() - self.width()) // 2,
                parent.y() + (parent.height() - self.height()) // 2
            )
    
    @staticmethod
    def show_confirm(title, message, parent=None):
        """
        显示确认消息框的静态方法
        
        Args:
            title (str): 标题
            message (str): 消息内容
            parent (QWidget): 父窗口
        
        Returns:
            bool: True表示用户选择"是"，False表示选择"否"
        """
        dialog = ConfirmMessageBox(title, message, parent)
        result = dialog.exec_()
        return result == QDialog.Accepted


class ProgressMessageBox(BaseMessageBox):
    """
    带进度条的消息框
    用于显示处理进度
    """
    
    def __init__(self, title, message, parent=None):
        super().__init__(parent)
        # 移除图标设置以避免大面积留白
        self.setIcon(QMessageBox.NoIcon)
        self.setWindowTitle(title)
        self.setText(message)
        self.setStandardButtons(QMessageBox.Cancel)
        self.button(QMessageBox.Cancel).setText("取消")
        
        # 设置为非模态对话框
        self.setWindowModality(Qt.NonModal)
    
    def update_message(self, message):
        """更新消息内容"""
        self.setText(message)
    
    @staticmethod
    def show_progress(title, message, parent=None):
        """
        显示进度消息框的静态方法
        
        Args:
            title (str): 标题
            message (str): 消息内容
            parent (QWidget): 父窗口
        
        Returns:
            ProgressMessageBox: 消息框实例
        """
        msg_box = ProgressMessageBox(title, message, parent)
        msg_box.show()
        return msg_box


class HelpDialog(QDialog):
    """
    自定义帮助对话框
    使用QTextBrowser确保内容完整显示，带滚动条
    """
    
    def __init__(self, title, message, parent=None):
        super().__init__(parent)
        
        # 设置窗口属性
        self.setWindowTitle(title)
        self.setModal(True)
        
        # 宽度和高度都将根据内容自适应调整
        
        # 创建主布局，减少边距和间距以优化空间利用
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(15, 15, 15, 15)
        main_layout.setSpacing(10)
        
        # 创建文本浏览器用于显示HTML内容
        self.text_browser = QTextBrowser()
        self.text_browser.setHtml(message)
        self.text_browser.setOpenExternalLinks(False)
        
        # 设置文本浏览器样式，优化空间利用
        self.text_browser.setStyleSheet("""
            QTextBrowser {
                border: 1px solid #BDC3C7;
                border-radius: 8px;
                padding: 12px;
                background-color: #FFFFFF;
                font-size: 12px;
                line-height: 1.3;
                color: #2C3E50;
            }
            QScrollBar:vertical {
                border: 1px solid #BDC3C7;
                background: #ECF0F1;
                width: 15px;
                border-radius: 7px;
            }
            QScrollBar::handle:vertical {
                background: #3498DB;
                border-radius: 7px;
                min-height: 20px;
            }
            QScrollBar::handle:vertical:hover {
                background: #2980B9;
            }
            QScrollBar::handle:vertical:pressed {
                background: #21618C;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                border: none;
                background: none;
            }
        """)
        
        # 创建确定按钮
        self.ok_button = QPushButton("确定")
        self.ok_button.setFixedSize(100, 35)
        self.ok_button.clicked.connect(self.accept)
        self.ok_button.setStyleSheet("""
            QPushButton {
                background-color: #3498DB;
                color: white;
                border: none;
                border-radius: 6px;
                font-size: 12px;
                font-weight: bold;
                padding: 8px 16px;
            }
            QPushButton:hover {
                background-color: #2980B9;
            }
            QPushButton:pressed {
                background-color: #21618C;
            }
        """)
        
        # 创建按钮布局，居中显示
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        button_layout.addWidget(self.ok_button)
        button_layout.addStretch()
        
        # 添加到主布局
        main_layout.addWidget(self.text_browser)
        main_layout.addLayout(button_layout)
        
        self.setLayout(main_layout)
        
        # 设置对话框整体样式
        self.setStyleSheet("""
            QDialog {
                background-color: #F8F9FA;
                border-radius: 10px;
            }
        """)
        
        # 根据内容调整对话框高度，避免留白
        self._adjust_dialog_size()
    
    def _adjust_dialog_size(self):
        """根据内容自动调整对话框宽度和高度，彻底消除留白"""
        # 确保文本浏览器已经设置了HTML内容
        self.text_browser.document().adjustSize()
        
        # 获取文本内容的实际尺寸
        content_size = self.text_browser.document().size()
        content_width = content_size.width()
        content_height = content_size.height()
        
        # 计算所需的总宽度
        # 包括：内容宽度 + 文本内边距 + 主布局边距 + 边框和滚动条空间
        text_padding_horizontal = 24  # 文本浏览器左右内边距（各12px）
        layout_margins_horizontal = 30  # 主布局左右边距（各15px）
        border_and_scrollbar = 25  # 边框和可能的滚动条空间
        
        total_width = int(content_width + text_padding_horizontal + 
                         layout_margins_horizontal + border_and_scrollbar)
        
        # 设置宽度限制
        min_width = 400  # 最小宽度，确保对话框不会太窄
        max_width = 800  # 最大宽度，确保在大屏幕上不会太宽
        
        # 限制宽度范围
        optimal_width = max(min_width, min(total_width, max_width))
        
        # 计算所需的总高度
        # 包括：内容高度 + 文本内边距 + 按钮高度 + 布局间距 + 边距
        button_height = 35  # 按钮高度
        text_padding_vertical = 24  # 文本浏览器上下内边距（各12px）
        layout_margins_vertical = 30  # 主布局上下边距（各15px）
        layout_spacing = 10  # 布局间距
        border_extra = 20  # 边框和额外空间
        
        total_height = int(content_height + text_padding_vertical + button_height + 
                          layout_margins_vertical + layout_spacing + border_extra)
        
        # 设置高度限制
        min_height = 250  # 最小高度
        max_height = 600  # 最大高度，适合大多数屏幕
        
        # 限制高度范围
        optimal_height = max(min_height, min(total_height, max_height))
        
        # 设置对话框固定尺寸
        self.setFixedSize(optimal_width, optimal_height)
        
        # 如果内容超过最大尺寸，确保文本浏览器可以滚动
        if total_width > max_width or total_height > max_height:
            # 计算文本浏览器的可用空间
            available_width = optimal_width - layout_margins_horizontal - border_and_scrollbar
            available_height = optimal_height - (button_height + layout_margins_vertical + 
                                               layout_spacing + border_extra)
            
            # 如果内容超出，设置文本浏览器的最大尺寸以启用滚动
            if total_width > max_width:
                self.text_browser.setMaximumWidth(available_width)
            if total_height > max_height:
                self.text_browser.setMaximumHeight(available_height)
    
    @staticmethod
    def show_help_dialog(title, message, parent=None):
        """
        显示帮助对话框的静态方法
        
        Args:
            title (str): 标题
            message (str): 帮助内容（支持HTML格式）
            parent (QWidget): 父窗口
        
        Returns:
            bool: True表示用户点击了确定
        """
        dialog = HelpDialog(title, message, parent)
        return dialog.exec_() == QDialog.Accepted


class HelpMessageBox(BaseMessageBox):
    """
    帮助消息框（保留向后兼容性）
    用于显示帮助信息，支持HTML格式
    """
    
    def __init__(self, title, message, parent=None):
        super().__init__(parent)
        # 移除图标设置以避免大面积留白
        self.setIcon(QMessageBox.NoIcon)
        self.setWindowTitle(title)
        self.setTextFormat(Qt.RichText)  # 启用HTML格式
        self.setText(message)
        self.setStandardButtons(QMessageBox.Ok)
        self.button(QMessageBox.Ok).setText("确定")
        
        # 设置非常大的尺寸以显示帮助内容，确保所有文字都能显示
        self.setMinimumSize(1000, 800)
        self.resize(1100, 900)
    
    @staticmethod
    def show_help(title, message, parent=None):
        """
        显示帮助消息框的静态方法
        
        Args:
            title (str): 标题
            message (str): 帮助内容（支持HTML格式）
            parent (QWidget): 父窗口
        
        Returns:
            int: 按钮返回值
        """
        msg_box = HelpMessageBox(title, message, parent)
        return msg_box.exec_()


class CustomMessageBox(BaseMessageBox):
    """
    自定义消息框
    提供更多的定制选项
    """
    
    def __init__(self, title, message, buttons=None, default_button=None, parent=None):
        super().__init__(parent)
        # 移除图标设置以避免大面积留白
        self.setIcon(QMessageBox.NoIcon)
        self.setWindowTitle(title)
        self.setText(message)
        
        # 设置按钮
        if buttons:
            self.setStandardButtons(buttons)
        else:
            self.setStandardButtons(QMessageBox.Ok)
        
        # 设置默认按钮
        if default_button:
            self.setDefaultButton(default_button)
        
        # 设置中文按钮文本
        self._set_chinese_button_text()
    
    def _set_chinese_button_text(self):
        """设置中文按钮文本"""
        button_text_map = {
            QMessageBox.Ok: "确定",
            QMessageBox.Cancel: "取消",
            QMessageBox.Yes: "是",
            QMessageBox.No: "否",
            QMessageBox.Apply: "应用",
            QMessageBox.Reset: "重置",
            QMessageBox.Close: "关闭",
            QMessageBox.Save: "保存",
            QMessageBox.Discard: "丢弃",
            QMessageBox.Open: "打开",
            QMessageBox.Retry: "重试",
            QMessageBox.Ignore: "忽略",
            QMessageBox.Abort: "中止"
        }
        
        for button_type, text in button_text_map.items():
            button = self.button(button_type)
            if button:
                button.setText(text)
    
    def add_custom_button(self, text, role=QMessageBox.ActionRole):
        """
        添加自定义按钮
        
        Args:
            text (str): 按钮文本
            role: 按钮角色
        
        Returns:
            QPushButton: 按钮实例
        """
        return self.addButton(text, role)
    
    @staticmethod
    def show_custom(title, message, buttons=None, default_button=None, parent=None):
        """
        显示自定义消息框的静态方法
        
        Args:
            title (str): 标题
            message (str): 消息内容
            buttons: 按钮组合
            default_button: 默认按钮
            parent (QWidget): 父窗口
        
        Returns:
            int: 按钮返回值
        """
        msg_box = CustomMessageBox(title, message, buttons, default_button, parent)
        return msg_box.exec_()


# 便捷函数
def show_info(title, message, parent=None):
    """显示信息消息框"""
    return InfoMessageBox.show_info(title, message, parent)


def show_warning(title, message, parent=None):
    """显示警告消息框"""
    return WarningMessageBox.show_warning(title, message, parent)


def show_error(title, message, details=None, parent=None):
    """显示错误消息框"""
    return ErrorMessageBox.show_error(title, message, details, parent)


def show_confirm(title, message, parent=None):
    """显示确认消息框"""
    return ConfirmMessageBox.show_confirm(title, message, parent)


def show_help(title, message, parent=None):
    """显示帮助消息框"""
    return HelpDialog.show_help_dialog(title, message, parent)


def show_custom(title, message, buttons=None, default_button=None, parent=None):
    """显示自定义消息框"""
    return CustomMessageBox.show_custom(title, message, buttons, default_button, parent) 