# WordToWord预览对话框
# -*- coding: utf-8 -*-

"""
预览对话框模块，显示文件匹配关系预览
"""

import os
from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel,
                             QTableWidget, QTableWidgetItem, QPushButton,
                             QGroupBox, QTextEdit, QHeaderView, QAbstractItemView)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont

from ...utils.constants import ScenarioType


class PreviewDialog(QDialog):
    """预览对话框类"""
    
    def __init__(self, preview_info, parent=None):
        super().__init__(parent)
        self.preview_info = preview_info
        self.init_ui()
        self.load_preview_data()
    
    def init_ui(self):
        """初始化用户界面"""
        self.setWindowTitle("匹配关系预览")
        self.setModal(True)
        self.resize(800, 600)
        
        # 创建主布局
        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(15)
        main_layout.setContentsMargins(20, 20, 20, 20)
        
        # 创建场景信息组
        self.create_scenario_info_group(main_layout)
        
        # 创建文件匹配表格组
        self.create_matching_table_group(main_layout)
        
        # 创建统计信息组
        self.create_statistics_group(main_layout)
        
        # 创建按钮组
        self.create_button_group(main_layout)
    
    def create_scenario_info_group(self, parent_layout):
        """创建场景信息组"""
        group = QGroupBox("检测到的文档结构场景")
        group.setFont(QFont("Microsoft YaHei", 10, QFont.Bold))
        layout = QVBoxLayout(group)
        
        scenario_type = self.preview_info.get('scenario_type', ScenarioType.UNKNOWN)
        scenario_descriptions = {
            ScenarioType.SCENARIO_ONE: "场景一：简单一级标题匹配\n文件名直接对应目标文档中的一级标题",
            ScenarioType.UNKNOWN: "未知场景\n无法自动识别文档结构，可能需要手动调整"
        }
        
        scenario_text = scenario_descriptions.get(scenario_type, "未知场景")
        scenario_label = QLabel(scenario_text)
        scenario_label.setWordWrap(True)
        scenario_label.setStyleSheet("padding: 10px; background-color: #f0f0f0; border-radius: 5px;")
        
        layout.addWidget(scenario_label)
        parent_layout.addWidget(group)
    
    def create_matching_table_group(self, parent_layout):
        """创建文件匹配表格组"""
        group = QGroupBox("文件匹配关系")
        group.setFont(QFont("Microsoft YaHei", 10, QFont.Bold))
        layout = QVBoxLayout(group)
        
        # 创建表格
        self.matching_table = QTableWidget()
        self.matching_table.setColumnCount(4)
        self.matching_table.setHorizontalHeaderLabels(["源文件", "目标位置", "文件类型", "状态"])
        
        # 设置表格属性
        self.matching_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.matching_table.setAlternatingRowColors(True)
        self.matching_table.horizontalHeader().setStretchLastSection(True)
        self.matching_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeToContents)
        
        layout.addWidget(self.matching_table)
        parent_layout.addWidget(group)
    
    def create_statistics_group(self, parent_layout):
        """创建统计信息组"""
        group = QGroupBox("统计信息")
        group.setFont(QFont("Microsoft YaHei", 10, QFont.Bold))
        layout = QVBoxLayout(group)
        
        self.stats_label = QLabel()
        self.stats_label.setWordWrap(True)
        self.stats_label.setStyleSheet("padding: 10px; background-color: #e8f5e8; border-radius: 5px;")
        
        layout.addWidget(self.stats_label)
        parent_layout.addWidget(group)
    
    def create_button_group(self, parent_layout):
        """创建按钮组"""
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        self.confirm_btn = QPushButton("确认匹配关系")
        self.confirm_btn.setFixedSize(120, 35)
        self.confirm_btn.clicked.connect(self.accept)
        
        self.cancel_btn = QPushButton("取消")
        self.cancel_btn.setFixedSize(80, 35)
        self.cancel_btn.clicked.connect(self.reject)
        
        # 设置按钮样式
        button_style = """
        QPushButton {
            background-color: #4CAF50;
            border: none;
            color: white;
            font-size: 12px;
            font-weight: bold;
            border-radius: 4px;
        }
        QPushButton:hover {
            background-color: #45a049;
        }
        QPushButton:pressed {
            background-color: #3d8b40;
        }
        """
        
        self.confirm_btn.setStyleSheet(button_style)
        self.cancel_btn.setStyleSheet(button_style.replace("#4CAF50", "#f44336").replace("#45a049", "#da190b").replace("#3d8b40", "#b71c1c"))
        
        button_layout.addWidget(self.confirm_btn)
        button_layout.addWidget(self.cancel_btn)
        parent_layout.addLayout(button_layout)
    
    def load_preview_data(self):
        """加载预览数据"""
        if not self.preview_info or not self.preview_info.get('preview_ready', False):
            return
        
        matching_info = self.preview_info.get('matching_info', {})
        source_files = self.preview_info.get('source_files', [])
        
        # 填充表格
        self.matching_table.setRowCount(len(source_files))
        
        for row, file_path in enumerate(source_files):
            file_info = matching_info.get(file_path, {})
            
            # 源文件名
            file_name = file_info.get('base_name', os.path.basename(file_path))
            self.matching_table.setItem(row, 0, QTableWidgetItem(file_name))
            
            # 目标位置
            target_location = file_info.get('target_location', '未匹配')
            self.matching_table.setItem(row, 1, QTableWidgetItem(target_location))
            
            # 文件类型
            file_type = "主文件" if file_info.get('is_main_file', True) else "子文件"
            self.matching_table.setItem(row, 2, QTableWidgetItem(file_type))
            
            # 状态
            status = "已匹配" if target_location != '未匹配' else "未匹配"
            status_item = QTableWidgetItem(status)
            if status == "已匹配":
                status_item.setBackground(Qt.green)
            else:
                status_item.setBackground(Qt.yellow)
            self.matching_table.setItem(row, 3, status_item)
        
        # 更新统计信息
        self.update_statistics()
    
    def update_statistics(self):
        """更新统计信息"""
        total_files = self.preview_info.get('file_count', 0)
        matched_files = 0
        unmatched_files = 0
        
        # 统计匹配情况
        for row in range(self.matching_table.rowCount()):
            status_item = self.matching_table.item(row, 3)
            if status_item and status_item.text() == "已匹配":
                matched_files += 1
            else:
                unmatched_files += 1
        
        # 显示统计信息
        match_rate = (matched_files / total_files * 100) if total_files else 0.0
        stats_text = f"""
        总文件数: {total_files}
        已匹配文件: {matched_files}
        未匹配文件: {unmatched_files}
        匹配率: {match_rate:.1f}% (如果有未匹配文件，将插入到文档末尾)
        """
        
        self.stats_label.setText(stats_text.strip())
