# WordToWord错误对话框
# -*- coding: utf-8 -*-

"""
错误对话框模块，显示异常情况和错误信息
"""

from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                             QPushButton, QTextEdit, QGroupBox)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QIcon
from PyQt5.QtWidgets import QMessageBox


class ErrorDialog(QDialog):
    """错误对话框类"""
    
    def __init__(self, title, message, details=None, parent=None):
        super().__init__(parent)
        self.title = title
        self.message = message
        self.details = details
        self.init_ui()
    
    def init_ui(self):
        """初始化用户界面"""
        self.setWindowTitle(self.title)
        self.setModal(True)
        self.resize(500, 400)
        
        # 创建主布局
        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(15)
        main_layout.setContentsMargins(20, 20, 20, 20)
        
        # 创建错误信息组
        self.create_message_group(main_layout)
        
        # 创建详细信息组（如果有）
        if self.details:
            self.create_details_group(main_layout)
        
        # 创建按钮组
        self.create_button_group(main_layout)
    
    def create_message_group(self, parent_layout):
        """创建错误信息组"""
        group = QGroupBox("错误信息")
        group.setFont(QFont("Microsoft YaHei", 10, QFont.Bold))
        layout = QVBoxLayout(group)
        
        # 错误消息标签
        message_label = QLabel(self.message)
        message_label.setWordWrap(True)
        message_label.setStyleSheet("""
            padding: 15px;
            background-color: #ffe8e8;
            border: 1px solid #ffcccc;
            border-radius: 5px;
            color: #cc0000;
            font-size: 12px;
        """)
        
        layout.addWidget(message_label)
        parent_layout.addWidget(group)
    
    def create_details_group(self, parent_layout):
        """创建详细信息组"""
        group = QGroupBox("详细信息")
        group.setFont(QFont("Microsoft YaHei", 10, QFont.Bold))
        layout = QVBoxLayout(group)
        
        # 详细信息文本框
        self.details_text = QTextEdit()
        self.details_text.setReadOnly(True)
        self.details_text.setFont(QFont("Consolas", 9))
        self.details_text.setText(self.details)
        self.details_text.setMaximumHeight(200)
        
        layout.addWidget(self.details_text)
        parent_layout.addWidget(group)
    
    def create_button_group(self, parent_layout):
        """创建按钮组"""
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        self.ok_btn = QPushButton("确定")
        self.ok_btn.setFixedSize(80, 35)
        self.ok_btn.clicked.connect(self.accept)
        self.ok_btn.setDefault(True)
        
        # 设置按钮样式
        button_style = """
        QPushButton {
            background-color: #f44336;
            border: none;
            color: white;
            font-size: 12px;
            font-weight: bold;
            border-radius: 4px;
        }
        QPushButton:hover {
            background-color: #da190b;
        }
        QPushButton:pressed {
            background-color: #b71c1c;
        }
        """
        
        self.ok_btn.setStyleSheet(button_style)
        
        button_layout.addWidget(self.ok_btn)
        parent_layout.addLayout(button_layout)


def show_error_dialog(title, message, details=None, parent=None):
    """
    显示错误对话框的便捷函数
    
    Args:
        title (str): 对话框标题
        message (str): 错误消息
        details (str, optional): 详细信息
        parent (QWidget, optional): 父窗口
    """
    dialog = ErrorDialog(title, message, details, parent)
    dialog.exec_()


def show_warning_dialog(title, message, parent=None):
    """
    显示警告对话框的便捷函数
    
    Args:
        title (str): 对话框标题
        message (str): 警告消息
        parent (QWidget, optional): 父窗口
    """
    QMessageBox.warning(parent, title, message)


def show_info_dialog(title, message, parent=None):
    """
    显示信息对话框的便捷函数
    
    Args:
        title (str): 对话框标题
        message (str): 信息消息
        parent (QWidget, optional): 父窗口
    """
    QMessageBox.information(parent, title, message)


def show_question_dialog(title, message, parent=None):
    """
    显示询问对话框的便捷函数
    
    Args:
        title (str): 对话框标题
        message (str): 询问消息
        parent (QWidget, optional): 父窗口
        
    Returns:
        bool: 用户是否选择了"是"
    """
    reply = QMessageBox.question(parent, title, message, 
                                QMessageBox.Yes | QMessageBox.No,
                                QMessageBox.No)
    return reply == QMessageBox.Yes
