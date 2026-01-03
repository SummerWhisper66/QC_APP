#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
消息框模块
Message Box Module
"""

from PyQt5.QtWidgets import QMessageBox, QWidget
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QIcon
import os

class MessageBox:
    """消息框工具类"""
    
    @staticmethod
    def _setupMessageBox(msg_box: QMessageBox, parent: QWidget = None):
        """设置消息框的通用属性"""
        # 设置图标
        try:
            icon_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 
                                    'icon', '白猫.png')
            if os.path.exists(icon_path):
                msg_box.setWindowIcon(QIcon(icon_path))
        except Exception:
            pass
        
        # 设置样式
        msg_box.setStyleSheet("""
            QMessageBox {
                background-color: #f8f9fa;
                font-size: 14px;
            }
            QMessageBox QLabel {
                color: #2c3e50;
                font-size: 14px;
                padding: 10px;
            }
            QMessageBox QPushButton {
                background-color: #3498db;
                color: white;
                font-weight: bold;
                border: none;
                border-radius: 5px;
                padding: 8px 20px;
                margin: 5px;
                min-width: 80px;
            }
            QMessageBox QPushButton:hover {
                background-color: #2980b9;
            }
            QMessageBox QPushButton:pressed {
                background-color: #21618c;
            }
        """)
    
    @staticmethod
    def information(parent: QWidget, title: str, message: str) -> bool:
        """显示信息消息框"""
        msg_box = QMessageBox(parent)
        msg_box.setIcon(QMessageBox.Information)
        msg_box.setWindowTitle(title)
        msg_box.setText(message)
        msg_box.setStandardButtons(QMessageBox.Ok)
        
        MessageBox._setupMessageBox(msg_box, parent)
        
        result = msg_box.exec_()
        return result == QMessageBox.Ok
    
    @staticmethod
    def warning(parent: QWidget, title: str, message: str) -> bool:
        """显示警告消息框"""
        msg_box = QMessageBox(parent)
        msg_box.setIcon(QMessageBox.Warning)
        msg_box.setWindowTitle(title)
        msg_box.setText(message)
        msg_box.setStandardButtons(QMessageBox.Ok)
        
        MessageBox._setupMessageBox(msg_box, parent)
        
        result = msg_box.exec_()
        return result == QMessageBox.Ok
    
    @staticmethod
    def error(parent: QWidget, title: str, message: str) -> bool:
        """显示错误消息框"""
        msg_box = QMessageBox(parent)
        msg_box.setIcon(QMessageBox.Critical)
        msg_box.setWindowTitle(title)
        msg_box.setText(message)
        msg_box.setStandardButtons(QMessageBox.Ok)
        
        MessageBox._setupMessageBox(msg_box, parent)
        
        result = msg_box.exec_()
        return result == QMessageBox.Ok
    
    @staticmethod
    def question(parent: QWidget, title: str, message: str) -> bool:
        """显示问题消息框"""
        msg_box = QMessageBox(parent)
        msg_box.setIcon(QMessageBox.Question)
        msg_box.setWindowTitle(title)
        msg_box.setText(message)
        msg_box.setStandardButtons(QMessageBox.Yes | QMessageBox.No)
        msg_box.setDefaultButton(QMessageBox.No)
        
        # 尝试从父窗口获取语言管理器来设置按钮文本
        try:
            if hasattr(parent, 'language_manager') and parent.language_manager:
                ok_text = parent.language_manager.getText("ok")
                cancel_text = parent.language_manager.getText("cancel_button")
                msg_box.button(QMessageBox.Yes).setText(ok_text)
                msg_box.button(QMessageBox.No).setText(cancel_text)
            else:
                # 默认中文按钮文字
                msg_box.button(QMessageBox.Yes).setText("确定")
                msg_box.button(QMessageBox.No).setText("取消")
        except Exception:
            # 如果出现任何错误，使用默认文字
            msg_box.button(QMessageBox.Yes).setText("确定")
            msg_box.button(QMessageBox.No).setText("取消")
        
        MessageBox._setupMessageBox(msg_box, parent)
        
        result = msg_box.exec_()
        return result == QMessageBox.Yes 