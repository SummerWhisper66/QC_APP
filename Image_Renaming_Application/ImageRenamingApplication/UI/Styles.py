#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
UI样式模块
UI Styles Module
"""

class AppStyles:
    """应用程序样式类"""
    
    # 主题色彩配置
    PRIMARY_COLOR = "#3498db"      # 主色调 - 蓝色
    SECONDARY_COLOR = "#2c3e50"    # 辅助色 - 深蓝灰
    SUCCESS_COLOR = "#27ae60"      # 成功色 - 绿色
    WARNING_COLOR = "#f39c12"      # 警告色 - 橙色
    DANGER_COLOR = "#e74c3c"       # 危险色 - 红色
    
    @staticmethod
    def getMainWindowStyle():
        """获取主窗口样式"""
        return """
            QMainWindow {
                background: transparent;
            }
        """
    
    @staticmethod
    def getTitleLabelStyle():
        """获取标题标签样式"""
        return """
            QLabel {
                font-size: 26px;
                font-weight: bold;
                color: #2c3e50;
                margin: 15px 0;
                padding: 15px;
                background: rgba(255, 255, 255, 0.5);
                border: 2px solid rgba(52, 152, 219, 0.3);
                border-radius: 12px;
            }
        """
    
    @staticmethod
    def getCompactTitleLabelStyle():
        """获取紧凑标题标签样式"""
        return """
            QLabel {
                font-size: 14px;
                font-weight: bold;
                color: #2c3e50;
                margin: 3px 0;
                padding: 12px 8px;
                background: rgba(255, 255, 255, 0.5);
                border: 2px solid rgba(52, 152, 219, 0.3);
                border-radius: 8px;
                line-height: 1.0;
            }
        """
    
    @staticmethod
    def getGroupBoxStyle():
        """获取分组框样式"""
        return """
            QGroupBox {
                font-weight: bold;
                font-size: 14px;
                color: #2c3e50;
                background: rgba(255, 255, 255, 0.5);
                border: 2px solid rgba(52, 152, 219, 0.2);
                border-radius: 10px;
                margin-top: 10px;
                padding-top: 12px;
                margin-bottom: 5px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 15px;
                top: 3px;
                padding: 4px 8px;
                background: rgba(52, 152, 219, 0.5);
                color: white;
                border-radius: 6px;
                font-weight: bold;
                font-size: 13px;
            }
        """
    
    @staticmethod
    def getCompactGroupBoxStyle():
        """获取紧凑组框样式 - 专用于重命名设置区域"""
        return """
            QGroupBox {
                background: rgba(255, 255, 255, 0.5);
                border: 2px solid rgba(52, 152, 219, 0.2);
                border-radius: 8px;
                margin: 5px 0px;
                padding-top: 15px;
                font-weight: bold;
                font-size: 14px;
                color: #2c3e50;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 15px;
                top: 5px;
                padding: 0px 8px 0px 8px;
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                          stop:0 rgba(52, 152, 219, 0.5), 
                                          stop:1 rgba(52, 152, 219, 0.3));
                color: white;
                border-radius: 6px;
            }
        """
    
    @staticmethod
    def getLineEditStyle():
        """获取文本输入框样式"""
        return """
            QLineEdit {
                background: rgba(255, 255, 255, 0.5);
                border: 2px solid rgba(52, 152, 219, 0.3);
                border-radius: 8px;
                padding: 8px 12px;
                font-size: 13px;
                color: #2c3e50;
                selection-background-color: #3498db;
            }
            QLineEdit:focus {
                border: 2px solid #3498db;
                background: rgba(255, 255, 255, 0.5);
            }
            QLineEdit:hover {
                border: 2px solid rgba(52, 152, 219, 0.5);
                background: rgba(255, 255, 255, 0.5);
            }
        """
    
    @staticmethod
    def getButtonStyle():
        """获取普通按钮样式"""
        return """
            QPushButton {
                background: rgba(52, 152, 219, 0.5);
                color: white;
                font-weight: bold;
                font-size: 13px;
                border: none;
                border-radius: 8px;
                padding: 10px 15px;
                min-width: 80px;
            }
            QPushButton:hover {
                background: rgba(52, 152, 219, 0.7);
            }
            QPushButton:pressed {
                background: rgba(41, 128, 185, 0.5);
            }
            QPushButton:disabled {
                background: rgba(149, 165, 166, 0.5);
                color: #bdc3c7;
            }
        """
    
    @staticmethod
    def getSuccessButtonStyle():
        """获取成功按钮样式"""
        return """
            QPushButton {
                background: rgba(39, 174, 96, 0.5);
                color: white;
                font-weight: bold;
                font-size: 13px;
                border: none;
                border-radius: 8px;
                padding: 8px 15px;
                min-width: 120px;
            }
            QPushButton:hover {
                background: rgba(39, 174, 96, 0.7);
            }
            QPushButton:pressed {
                background: rgba(34, 153, 84, 0.5);
            }
            QPushButton:disabled {
                background: rgba(149, 165, 166, 0.5);
                color: #bdc3c7;
            }
        """
    
    @staticmethod
    def getDangerButtonStyle():
        """获取危险按钮样式"""
        return """
            QPushButton {
                background: rgba(231, 76, 60, 0.5);
                color: white;
                font-weight: bold;
                font-size: 13px;
                border: none;
                border-radius: 8px;
                padding: 8px 15px;
                min-width: 120px;
            }
            QPushButton:hover {
                background: rgba(231, 76, 60, 0.7);
            }
            QPushButton:pressed {
                background: rgba(192, 57, 43, 0.5);
            }
            QPushButton:disabled {
                background: rgba(149, 165, 166, 0.5);
                color: #bdc3c7;
            }
        """
    
    @staticmethod
    def getComboBoxStyle():
        """获取下拉框样式"""
        return """
            QComboBox {
                background: rgba(255, 255, 255, 0.5);
                border: 2px solid rgba(52, 152, 219, 0.3);
                border-radius: 8px;
                padding: 8px 12px;
                font-size: 13px;
                color: #2c3e50;
                min-width: 150px;
            }
            QComboBox:hover {
                border: 2px solid rgba(52, 152, 219, 0.5);
                background: rgba(255, 255, 255, 0.5);
            }
            QComboBox:focus {
                border: 2px solid #3498db;
            }
            QComboBox::drop-down {
                border: none;
                width: 30px;
            }
            QComboBox::down-arrow {
                image: none;
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-top: 5px solid #2c3e50;
            }
            QComboBox QAbstractItemView {
                background: rgba(255, 255, 255, 0.5);
                border: 2px solid #3498db;
                border-radius: 8px;
                selection-background-color: #3498db;
                selection-color: white;
            }
        """
    
    @staticmethod
    def getSpinBoxStyle():
        """获取数字输入框样式"""
        return """
            QSpinBox {
                background: rgba(255, 255, 255, 0.5);
                border: 2px solid rgba(52, 152, 219, 0.3);
                border-radius: 8px;
                padding: 8px 12px;
                font-size: 13px;
                color: #2c3e50;
                min-width: 80px;
            }
            QSpinBox:hover {
                border: 2px solid rgba(52, 152, 219, 0.5);
                background: rgba(255, 255, 255, 0.5);
            }
            QSpinBox:focus {
                border: 2px solid #3498db;
            }
        """
    
    @staticmethod
    def getCheckBoxStyle():
        """获取复选框样式"""
        return """
            QCheckBox {
                font-size: 13px;
                color: #2c3e50;
                font-weight: bold;
                spacing: 8px;
            }
            QCheckBox::indicator {
                width: 18px;
                height: 18px;
                border: 2px solid rgba(52, 152, 219, 0.5);
                border-radius: 4px;
                background: rgba(255, 255, 255, 0.5);
            }
            QCheckBox::indicator:hover {
                border: 2px solid #3498db;
                background: rgba(52, 152, 219, 0.1);
            }
            QCheckBox::indicator:checked {
                background: #3498db;
                border: 2px solid #3498db;
            }
            QCheckBox:disabled {
                color: #7f8c8d;
            }
            QCheckBox::indicator:disabled {
                border: 2px solid #bdc3c7;
                background: #ecf0f1;
            }
        """
    
    @staticmethod
    def getListWidgetStyle():
        """获取列表控件样式"""
        return """
            QListWidget {
                background: rgba(255, 255, 255, 0.5);
                border: 2px solid rgba(52, 152, 219, 0.2);
                border-radius: 8px;
                font-family: 'Consolas', 'Microsoft YaHei', monospace;
                font-size: 12px;
                color: #2c3e50;
                padding: 5px;
                outline: none;
            }
            QListWidget::item {
                padding: 6px 10px;
                border: none;
                border-bottom: 1px solid rgba(52, 152, 219, 0.1);
            }
            QListWidget::item:hover {
                background: rgba(52, 152, 219, 0.1);
                border-radius: 4px;
            }
            QListWidget::item:selected {
                background: rgba(52, 152, 219, 0.5);
                color: white;
                border-radius: 4px;
            }
        """
    
    @staticmethod
    def getProgressBarStyle():
        """获取进度条样式"""
        return """
            QProgressBar {
                border: 2px solid rgba(52, 152, 219, 0.3);
                border-radius: 8px;
                text-align: center;
                font-weight: bold;
                font-size: 12px;
                color: #2c3e50;
                background: rgba(255, 255, 255, 0.5);
                height: 24px;
            }
            QProgressBar::chunk {
                background: rgba(52, 152, 219, 0.5);
                border-radius: 6px;
                margin: 1px;
            }
        """
    
    @staticmethod
    def getLabelStyle():
        """获取普通标签样式"""
        return """
            QLabel {
                color: #2c3e50;
                font-size: 13px;
                font-weight: bold;
                padding: 2px 5px;
            }
        """
    
    @staticmethod
    def getStatusLabelStyle():
        """获取状态标签样式"""
        return """
            QLabel {
                background: rgba(255, 255, 255, 0.5);
                border: 2px solid rgba(52, 152, 219, 0.2);
                border-radius: 8px;
                padding: 8px 15px;
                font-weight: bold;
                font-size: 13px;
                color: #2c3e50;
                text-align: center;
            }
        """
    
    @staticmethod
    def getCompactStatusLabelStyle():
        """获取紧凑状态标签样式"""
        return """
            QLabel {
                background: rgba(255, 255, 255, 0.5);
                border: 2px solid rgba(52, 152, 219, 0.3);
                border-radius: 6px;
                padding: 4px 8px;
                font-weight: bold;
                font-size: 11px;
                color: #2c3e50;
                text-align: center;
            }
        """
    
    @staticmethod
    def getStatusBarStyle():
        """获取状态栏样式"""
        return """
            QStatusBar {
                background: rgba(255, 255, 255, 0.5);
                border-top: 2px solid rgba(52, 152, 219, 0.2);
                color: #2c3e50;
                font-weight: bold;
                padding: 2px 5px;
                margin: 0px;
            }
        """
    
    @staticmethod
    def getCopyrightLabelStyle():
        """获取版权信息标签样式"""
        return """
            QLabel {
                color: #2c3e50;
                font-size: 10px;
                font-weight: bold;
                padding: 1px 10px;
                background: rgba(255, 255, 255, 0.3);
                border: 1px solid rgba(52, 152, 219, 0.2);
                border-radius: 3px;
                margin: 0px;
                line-height: 1.0;
            }
        """ 