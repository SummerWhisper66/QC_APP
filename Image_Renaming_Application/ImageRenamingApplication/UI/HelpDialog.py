#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
帮助对话框模块
Help Dialog Module
"""

import os
import sys
from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                           QPushButton, QScrollArea, QWidget, QFrame)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QIcon
from .Styles import AppStyles

class HelpDialog(QDialog):
    """帮助对话框类"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.initUI()
    
    def initUI(self):
        """初始化用户界面"""
        self.setWindowTitle("排序算法帮助")
        self.setFixedSize(800, 600)
        self.setModal(True)
        
        # 设置窗口图标
        try:
            icon_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 
                                   'icon', '白猫.png')
            if os.path.exists(icon_path):
                self.setWindowIcon(QIcon(icon_path))
        except:
            pass
        
        # 创建主布局
        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(15)
        main_layout.setContentsMargins(20, 20, 20, 20)
        
        # 标题
        title_label = QLabel("排序算法详细说明")
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet("""
            QLabel {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                                          stop:0 rgba(52, 152, 219, 0.7), 
                                          stop:1 rgba(52, 152, 219, 0.5));
                color: white;
                font-size: 18px;
                font-weight: bold;
                padding: 12px;
                border-radius: 8px;
                margin-bottom: 10px;
            }
        """)
        main_layout.addWidget(title_label)
        
        # 创建滚动区域
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setStyleSheet("""
            QScrollArea {
                border: 2px solid rgba(52, 152, 219, 0.3);
                border-radius: 8px;
                background: rgba(255, 255, 255, 0.8);
            }
            QScrollBar:vertical {
                background: rgba(52, 152, 219, 0.1);
                width: 12px;
                border-radius: 6px;
            }
            QScrollBar::handle:vertical {
                background: rgba(52, 152, 219, 0.5);
                border-radius: 6px;
            }
        """)
        
        # 创建内容区域
        content_widget = QWidget()
        content_layout = QVBoxLayout(content_widget)
        content_layout.setSpacing(10)
        
        # 添加各个排序算法的说明
        self.addSortingHelp(content_layout)
        
        scroll_area.setWidget(content_widget)
        main_layout.addWidget(scroll_area)
        
        # 按钮区域
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        close_btn = QPushButton("关闭")
        close_btn.setFixedSize(100, 35)
        close_btn.setStyleSheet(AppStyles.getButtonStyle())
        close_btn.clicked.connect(self.accept)
        button_layout.addWidget(close_btn)
        
        main_layout.addLayout(button_layout)
    
    def addSortingHelp(self, layout):
        """添加排序算法帮助内容"""
        # 排序算法说明数据
        sorting_help_data = [
            {
                "type": "按文件名排序",
                "description": "按照文件名的字典序（字母顺序）进行排序",
                "details": "这是最基本的排序方式，严格按照ASCII码值顺序排列。需要注意的是，数字会按字符比较，可能出现意想不到的结果。",
                "example_before": ["file10.jpg", "file2.jpg", "file1.jpg", "fileA.jpg"],
                "example_after": ["file1.jpg", "file10.jpg", "file2.jpg", "fileA.jpg"],
                "use_case": "适用于文件名规范、不包含数字序列的情况"
            },
            {
                "type": "按自然文件名排序",
                "description": "按照自然排序规则进行排序，智能处理数字序列",
                "details": "这是推荐的排序方式，能够正确处理文件名中的数字序列，让排序结果更符合人类的直觉。",
                "example_before": ["file10.jpg", "file2.jpg", "file1.jpg", "file20.jpg"],
                "example_after": ["file1.jpg", "file2.jpg", "file10.jpg", "file20.jpg"],
                "use_case": "推荐用于大多数情况，特别是文件名包含数字的场景"
            },
            {
                "type": "按创建时间排序",
                "description": "按照文件的创建时间进行排序",
                "details": "根据文件在系统中的创建时间戳排序。最早创建的文件排在前面。",
                "example_before": ["拍摄于昨天.jpg", "拍摄于今天.jpg", "拍摄于上周.jpg"],
                "example_after": ["拍摄于上周.jpg", "拍摄于昨天.jpg", "拍摄于今天.jpg"],
                "use_case": "适用于需要按照文件创建顺序重命名的场景"
            },
            {
                "type": "按修改时间排序",
                "description": "按照文件的最后修改时间进行排序",
                "details": "根据文件的最后修改时间戳排序。最近修改过的文件可能排序有变化。",
                "example_before": ["编辑过的.jpg", "原始文件.jpg", "最近修改.jpg"],
                "example_after": ["原始文件.jpg", "编辑过的.jpg", "最近修改.jpg"],
                "use_case": "适用于需要按照文件修改历史重命名的场景"
            },
            {
                "type": "按文件大小排序",
                "description": "按照文件大小进行排序",
                "details": "根据文件的字节大小排序。小文件排在前面，大文件排在后面。",
                "example_before": ["大图片10MB.jpg", "小图片100KB.jpg", "中等5MB.jpg"],
                "example_after": ["小图片100KB.jpg", "中等5MB.jpg", "大图片10MB.jpg"],
                "use_case": "适用于需要按照文件大小组织的场景，如存储管理"
            },
            {
                "type": "按文件扩展名排序",
                "description": "按照文件扩展名进行排序",
                "details": "首先按照文件扩展名分组，相同扩展名内部再按文件名排序。",
                "example_before": ["photo.png", "document.pdf", "image.jpg", "text.txt"],
                "example_after": ["image.jpg", "document.pdf", "photo.png", "text.txt"],
                "use_case": "适用于混合文件类型需要按类型分组的场景"
            }
        ]
        
        # 为每个排序算法创建说明卡片
        for i, help_data in enumerate(sorting_help_data):
            self.createHelpCard(layout, help_data, i + 1)
    
    def createHelpCard(self, layout, help_data, index):
        """创建单个帮助卡片"""
        # 主框架
        card_frame = QFrame()
        card_frame.setStyleSheet("""
            QFrame {
                background: rgba(255, 255, 255, 0.9);
                border: 2px solid rgba(52, 152, 219, 0.3);
                border-radius: 10px;
                margin: 5px;
                padding: 10px;
            }
        """)
        
        card_layout = QVBoxLayout(card_frame)
        card_layout.setSpacing(8)
        
        # 标题行
        title_layout = QHBoxLayout()
        
        # 序号和名称
        title_label = QLabel(f"{index}. {help_data['type']}")
        title_label.setStyleSheet("""
            QLabel {
                color: #2c3e50;
                font-size: 16px;
                font-weight: bold;
                padding: 5px;
            }
        """)
        title_layout.addWidget(title_label)
        title_layout.addStretch()
        
        card_layout.addLayout(title_layout)
        
        # 描述
        desc_label = QLabel(help_data['description'])
        desc_label.setStyleSheet("""
            QLabel {
                color: #34495e;
                font-size: 14px;
                padding: 5px;
                font-weight: bold;
            }
        """)
        desc_label.setWordWrap(True)
        card_layout.addWidget(desc_label)
        
        # 详细说明
        detail_label = QLabel(help_data['details'])
        detail_label.setStyleSheet("""
            QLabel {
                color: #7f8c8d;
                font-size: 13px;
                padding: 5px;
                line-height: 1.4;
            }
        """)
        detail_label.setWordWrap(True)
        card_layout.addWidget(detail_label)
        
        # 示例区域
        example_frame = QFrame()
        example_frame.setStyleSheet("""
            QFrame {
                background: rgba(52, 152, 219, 0.1);
                border: 1px solid rgba(52, 152, 219, 0.3);
                border-radius: 6px;
                padding: 8px;
                margin: 5px 0px;
            }
        """)
        
        example_layout = QVBoxLayout(example_frame)
        example_layout.setSpacing(5)
        
        # 示例标题
        example_title = QLabel("📋 排序示例:")
        example_title.setStyleSheet("""
            QLabel {
                color: #2c3e50;
                font-size: 13px;
                font-weight: bold;
            }
        """)
        example_layout.addWidget(example_title)
        
        # 排序前
        before_label = QLabel(f"排序前: {' → '.join(help_data['example_before'])}")
        before_label.setStyleSheet("""
            QLabel {
                color: #e74c3c;
                font-size: 12px;
                font-family: 'Consolas', 'Microsoft YaHei', monospace;
                padding: 2px 5px;
            }
        """)
        before_label.setWordWrap(True)
        example_layout.addWidget(before_label)
        
        # 排序后
        after_label = QLabel(f"排序后: {' → '.join(help_data['example_after'])}")
        after_label.setStyleSheet("""
            QLabel {
                color: #27ae60;
                font-size: 12px;
                font-family: 'Consolas', 'Microsoft YaHei', monospace;
                padding: 2px 5px;
            }
        """)
        after_label.setWordWrap(True)
        example_layout.addWidget(after_label)
        
        card_layout.addWidget(example_frame)
        
        # 使用场景
        usecase_label = QLabel(f"💡 推荐使用场景: {help_data['use_case']}")
        usecase_label.setStyleSheet("""
            QLabel {
                color: #8e44ad;
                font-size: 13px;
                font-style: italic;
                padding: 5px;
                background: rgba(142, 68, 173, 0.1);
                border-radius: 4px;
            }
        """)
        usecase_label.setWordWrap(True)
        card_layout.addWidget(usecase_label)
        
        layout.addWidget(card_frame)
    
    @staticmethod
    def showHelpDialog(parent=None):
        """显示帮助对话框"""
        dialog = HelpDialog(parent)
        dialog.exec_() 