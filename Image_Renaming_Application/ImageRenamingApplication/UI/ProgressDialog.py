#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
进度对话框模块
Progress Dialog Module
"""

from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                            QProgressBar, QPushButton, QTextEdit)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QIcon, QFont
import os

class ProgressDialog(QDialog):
    """进度对话框类"""
    
    # 定义信号
    cancelRequested = pyqtSignal()
    
    def __init__(self, parent=None, title="处理进度"):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setModal(True)
        self.setFixedSize(500, 350)
        self.setWindowFlags(Qt.Dialog | Qt.WindowTitleHint)
        
        # 设置图标
        self.setWindowIcon()
        
        # 初始化UI
        self.initUI()
        
        # 初始化状态
        self.is_cancelled = False
    
    def setWindowIcon(self):
        """设置窗口图标"""
        try:
            icon_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 
                                    'icon', '白猫.png')
            if os.path.exists(icon_path):
                super().setWindowIcon(QIcon(icon_path))
        except Exception:
            pass
    
    def initUI(self):
        """初始化用户界面"""
        layout = QVBoxLayout()
        layout.setSpacing(15)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # 创建标题标签
        self.title_label = QLabel("正在处理文件...")
        self.title_label.setAlignment(Qt.AlignCenter)
        title_font = QFont()
        title_font.setPointSize(14)
        title_font.setBold(True)
        self.title_label.setFont(title_font)
        self.title_label.setStyleSheet("""
            QLabel {
                color: #2c3e50;
                padding: 10px;
                background-color: rgba(52, 152, 219, 0.1);
                border-radius: 5px;
            }
        """)
        layout.addWidget(self.title_label)
        
        # 创建当前操作标签
        self.current_operation_label = QLabel("准备开始...")
        self.current_operation_label.setAlignment(Qt.AlignCenter)
        self.current_operation_label.setStyleSheet("""
            QLabel {
                color: #34495e;
                font-size: 12px;
                padding: 5px;
            }
        """)
        layout.addWidget(self.current_operation_label)
        
        # 创建进度条
        self.progress_bar = QProgressBar()
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(True)
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                border: 2px solid #bdc3c7;
                border-radius: 8px;
                text-align: center;
                font-weight: bold;
                font-size: 12px;
                height: 25px;
            }
            QProgressBar::chunk {
                background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #3498db, stop:1 #2980b9);
                border-radius: 6px;
            }
        """)
        layout.addWidget(self.progress_bar)
        
        # 创建统计信息标签
        self.stats_label = QLabel("已处理: 0/0 文件")
        self.stats_label.setAlignment(Qt.AlignCenter)
        self.stats_label.setStyleSheet("""
            QLabel {
                color: #7f8c8d;
                font-size: 11px;
                padding: 5px;
            }
        """)
        layout.addWidget(self.stats_label)
        
        # 创建详细信息区域
        details_label = QLabel("处理详情:")
        details_label.setStyleSheet("font-weight: bold; color: #2c3e50;")
        layout.addWidget(details_label)
        
        self.details_text = QTextEdit()
        self.details_text.setMaximumHeight(120)
        self.details_text.setReadOnly(True)
        self.details_text.setStyleSheet("""
            QTextEdit {
                background-color: #f8f9fa;
                border: 1px solid #dee2e6;
                border-radius: 5px;
                font-family: 'Consolas', monospace;
                font-size: 10px;
                color: #495057;
            }
        """)
        layout.addWidget(self.details_text)
        
        # 创建按钮区域
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        self.cancel_button = QPushButton("取消")
        self.cancel_button.setFixedSize(80, 35)
        self.cancel_button.setStyleSheet("""
            QPushButton {
                background-color: #e74c3c;
                color: white;
                font-weight: bold;
                border: none;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #c0392b;
            }
            QPushButton:pressed {
                background-color: #a93226;
            }
            QPushButton:disabled {
                background-color: #95a5a6;
            }
        """)
        self.cancel_button.clicked.connect(self.onCancelClicked)
        button_layout.addWidget(self.cancel_button)
        
        self.close_button = QPushButton("关闭")
        self.close_button.setFixedSize(80, 35)
        self.close_button.setVisible(False)  # 初始时隐藏
        self.close_button.setStyleSheet("""
            QPushButton {
                background-color: #27ae60;
                color: white;
                font-weight: bold;
                border: none;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #2ecc71;
            }
            QPushButton:pressed {
                background-color: #229954;
            }
        """)
        self.close_button.clicked.connect(self.accept)
        button_layout.addWidget(self.close_button)
        
        button_layout.addStretch()
        layout.addLayout(button_layout)
        
        self.setLayout(layout)
    
    def updateProgress(self, value: int):
        """
        更新进度条
        
        Args:
            value (int): 进度值 (0-100)
        """
        self.progress_bar.setValue(value)
        
        # 如果进度完成，显示关闭按钮
        if value >= 100:
            self.onProcessingCompleted()
    
    def updateCurrentOperation(self, operation: str):
        """
        更新当前操作
        
        Args:
            operation (str): 当前操作描述
        """
        self.current_operation_label.setText(operation)
    
    def updateStats(self, processed: int, total: int):
        """
        更新统计信息
        
        Args:
            processed (int): 已处理数量
            total (int): 总数量
        """
        self.stats_label.setText(f"已处理: {processed}/{total} 文件")
    
    def addDetailMessage(self, message: str):
        """
        添加详细信息
        
        Args:
            message (str): 详细信息
        """
        self.details_text.append(message)
        # 自动滚动到底部
        scrollbar = self.details_text.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())
    
    def clearDetails(self):
        """清空详细信息"""
        self.details_text.clear()
    
    def onCancelClicked(self):
        """取消按钮点击事件"""
        self.is_cancelled = True
        self.cancel_button.setEnabled(False)
        self.cancel_button.setText("取消中...")
        self.updateCurrentOperation("正在取消处理...")
        self.cancelRequested.emit()
    
    def onProcessingCompleted(self):
        """处理完成时的处理"""
        self.cancel_button.setVisible(False)
        self.close_button.setVisible(True)
        self.title_label.setText("处理完成！")
        self.title_label.setStyleSheet("""
            QLabel {
                color: #27ae60;
                padding: 10px;
                background-color: rgba(39, 174, 96, 0.1);
                border-radius: 5px;
                font-weight: bold;
            }
        """)
    
    def onProcessingError(self, error_message: str):
        """处理出错时的处理"""
        self.cancel_button.setVisible(False)
        self.close_button.setVisible(True)
        self.title_label.setText("处理出错！")
        self.title_label.setStyleSheet("""
            QLabel {
                color: #e74c3c;
                padding: 10px;
                background-color: rgba(231, 76, 60, 0.1);
                border-radius: 5px;
                font-weight: bold;
            }
        """)
        self.updateCurrentOperation(f"错误: {error_message}")
    
    def setTitle(self, title: str):
        """
        设置对话框标题
        
        Args:
            title (str): 标题
        """
        self.title_label.setText(title)
    
    def isCancelled(self) -> bool:
        """
        检查是否被取消
        
        Returns:
            bool: 是否被取消
        """
        return self.is_cancelled
    
    def reset(self):
        """重置对话框状态"""
        self.is_cancelled = False
        self.progress_bar.setValue(0)
        self.current_operation_label.setText("准备开始...")
        self.stats_label.setText("已处理: 0/0 文件")
        self.details_text.clear()
        self.cancel_button.setVisible(True)
        self.cancel_button.setEnabled(True)
        self.cancel_button.setText("取消")
        self.close_button.setVisible(False)
        self.title_label.setText("正在处理文件...")
        self.title_label.setStyleSheet("""
            QLabel {
                color: #2c3e50;
                padding: 10px;
                background-color: rgba(52, 152, 219, 0.1);
                border-radius: 5px;
            }
        """)
    
    def closeEvent(self, event):
        """关闭事件处理"""
        if not self.is_cancelled and self.cancel_button.isVisible():
            # 如果还在处理中，阻止关闭
            event.ignore()
            self.onCancelClicked()
        else:
            event.accept() 