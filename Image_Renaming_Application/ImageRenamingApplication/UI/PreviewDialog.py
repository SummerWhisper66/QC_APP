#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
预览对话框
Preview Dialog
"""

import os
from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                            QPushButton, QListWidget, QTextEdit, QFrame,
                            QScrollArea, QSizePolicy)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QIcon
from UI.Styles import AppStyles

class PreviewDialog(QDialog):
    """预览对话框类"""
    
    def __init__(self, parent=None, language_manager=None):
        super().__init__(parent)
        self.language_manager = language_manager
        self.initUI()
        
    def initUI(self):
        """初始化用户界面"""
        # 设置窗口属性
        self.setWindowTitle(self.language_manager.getText("preview_title") if self.language_manager else "重命名预览")
        self.setModal(True)
        self.resize(800, 600)
        self.setMinimumSize(600, 400)
        
        # 设置窗口图标
        if self.parent():
            self.setWindowIcon(self.parent().windowIcon())
        
        # 主布局
        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(15)
        main_layout.setContentsMargins(20, 20, 20, 20)
        
        # 创建标题区域
        self.createTitleSection(main_layout)
        
        # 创建信息区域
        self.createInfoSection(main_layout)
        
        # 创建预览列表区域
        self.createPreviewSection(main_layout)
        
        # 创建按钮区域
        self.createButtonSection(main_layout)
        
        # 应用样式
        self.applyStyles()
    
    def createTitleSection(self, layout):
        """创建标题区域"""
        title_text = self.language_manager.getText("preview_result_title") if self.language_manager else "重命名预览结果"
        self.title_label = QLabel(title_text)
        self.title_label.setAlignment(Qt.AlignCenter)
        self.title_label.setObjectName("titleLabel")
        layout.addWidget(self.title_label)
    
    def createInfoSection(self, layout):
        """创建信息区域"""
        info_frame = QFrame()
        info_frame.setFrameStyle(QFrame.StyledPanel)
        info_frame.setObjectName("infoFrame")
        info_layout = QVBoxLayout(info_frame)
        info_layout.setSpacing(8)
        
        # 处理信息标签
        self.info_label = QLabel()
        self.info_label.setWordWrap(True)
        self.info_label.setObjectName("infoLabel")
        info_layout.addWidget(self.info_label)
        
        # 统计信息标签
        self.stats_label = QLabel()
        self.stats_label.setObjectName("statsLabel")
        info_layout.addWidget(self.stats_label)
        
        layout.addWidget(info_frame)
    
    def createPreviewSection(self, layout):
        """创建预览列表区域"""
        # 预览标题
        preview_title_text = self.language_manager.getText("file_rename_table") if self.language_manager else "文件重命名对照表："
        preview_title = QLabel(preview_title_text)
        preview_title.setObjectName("sectionLabel")
        layout.addWidget(preview_title)
        
        # 预览列表
        self.preview_list = QListWidget()
        self.preview_list.setObjectName("previewList")
        self.preview_list.setAlternatingRowColors(True)
        layout.addWidget(self.preview_list)
    
    def createButtonSection(self, layout):
        """创建按钮区域"""
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        # 确认继续按钮
        confirm_text = self.language_manager.getText("confirm_and_start") if self.language_manager else "确认并开始重命名"
        self.confirm_btn = QPushButton(confirm_text)
        self.confirm_btn.setFixedSize(150, 40)
        self.confirm_btn.setObjectName("confirmButton")
        self.confirm_btn.clicked.connect(self.accept)
        button_layout.addWidget(self.confirm_btn)
        
        # 取消按钮
        cancel_text = self.language_manager.getText("cancel") if self.language_manager else "取消"
        self.cancel_btn = QPushButton(cancel_text)
        self.cancel_btn.setFixedSize(80, 40)
        self.cancel_btn.setObjectName("cancelButton")
        self.cancel_btn.clicked.connect(self.reject)
        button_layout.addWidget(self.cancel_btn)
        
        button_layout.addStretch()
        layout.addLayout(button_layout)
    
    def applyStyles(self):
        """应用样式"""
        self.setStyleSheet("""
            QDialog {
                background: rgba(255, 255, 255, 0.95);
                border: 2px solid #3498db;
                border-radius: 10px;
            }
            
            QLabel#titleLabel {
                font-size: 18px;
                font-weight: bold;
                color: #2c3e50;
                padding: 10px;
                background: qlineargradient(
                    x1: 0, y1: 0, x2: 0, y2: 1,
                    stop: 0 #3498db,
                    stop: 1 #2980b9
                );
                color: white;
                border-radius: 8px;
                margin-bottom: 10px;
            }
            
            QFrame#infoFrame {
                background: rgba(236, 240, 241, 0.8);
                border: 1px solid #bdc3c7;
                border-radius: 8px;
                padding: 10px;
            }
            
            QLabel#infoLabel {
                font-size: 12px;
                color: #34495e;
                line-height: 1.4;
            }
            
            QLabel#statsLabel {
                font-size: 11px;
                color: #7f8c8d;
                font-style: italic;
            }
            
            QLabel#sectionLabel {
                font-size: 14px;
                font-weight: bold;
                color: #2c3e50;
                margin-top: 10px;
                margin-bottom: 5px;
            }
            
            QListWidget#previewList {
                background: rgba(255, 255, 255, 0.9);
                border: 1px solid #bdc3c7;
                border-radius: 6px;
                padding: 5px;
                font-family: 'Courier New', monospace;
                font-size: 11px;
                alternate-background-color: rgba(189, 195, 199, 0.3);
            }
            
            QListWidget#previewList::item {
                padding: 3px 8px;
                border-bottom: 1px solid rgba(189, 195, 199, 0.5);
            }
            
            QListWidget#previewList::item:selected {
                background: rgba(52, 152, 219, 0.3);
                color: #2c3e50;
            }
            
            QPushButton#confirmButton {
                background: qlineargradient(
                    x1: 0, y1: 0, x2: 0, y2: 1,
                    stop: 0 rgba(39, 174, 96, 0.8),
                    stop: 1 rgba(34, 153, 84, 0.8)
                );
                color: white;
                border: none;
                border-radius: 6px;
                font-size: 12px;
                font-weight: bold;
            }
            
            QPushButton#confirmButton:hover {
                background: qlineargradient(
                    x1: 0, y1: 0, x2: 0, y2: 1,
                    stop: 0 rgba(39, 174, 96, 0.9),
                    stop: 1 rgba(34, 153, 84, 0.9)
                );
            }
            
            QPushButton#confirmButton:pressed {
                background: qlineargradient(
                    x1: 0, y1: 0, x2: 0, y2: 1,
                    stop: 0 rgba(34, 153, 84, 0.9),
                    stop: 1 rgba(39, 174, 96, 0.9)
                );
            }
            
            QPushButton#cancelButton {
                background: rgba(149, 165, 166, 0.8);
                color: white;
                border: none;
                border-radius: 6px;
                font-size: 12px;
            }
            
            QPushButton#cancelButton:hover {
                background: rgba(149, 165, 166, 0.9);
            }
            
            QPushButton#cancelButton:pressed {
                background: rgba(127, 140, 141, 0.9);
            }
        """)
    
    def showPreview(self, input_folder, output_folder, sort_type, prefix, 
                   start_number, copy_files, preview_list, total_files):
        """
        显示预览对话框
        
        Args:
            input_folder (str): 输入文件夹
            output_folder (str): 输出文件夹
            sort_type: 排序类型
            prefix (str): 文件名前缀
            start_number (int): 起始编号
            copy_files (bool): 是否复制文件
            preview_list (list): 预览列表
            total_files (int): 总文件数
            
        Returns:
            bool: 用户是否确认继续
        """
        # 设置处理信息
        in_place_rename = input_folder == output_folder
        
        if in_place_rename:
            operation_text = self.language_manager.getText("inplace_rename_operation") if self.language_manager else "原地重命名"
            operation_type_label = self.language_manager.getText("operation_type") if self.language_manager else "操作类型："
            folder_label = self.language_manager.getText("folder") if self.language_manager else "文件夹："
            sort_method_label = self.language_manager.getText("sort_method_label") if self.language_manager else "排序方式："
            file_prefix_label = self.language_manager.getText("file_prefix_label") if self.language_manager else "文件名前缀："
            start_number_label = self.language_manager.getText("start_number_label") if self.language_manager else "起始编号："
            warning_text = self.language_manager.getText("inplace_warning") if self.language_manager else "注意：原文件名将被直接替换！"
            
            info_text = (f"<b>{operation_type_label}</b>{operation_text}<br>"
                        f"<b>{folder_label}</b>{input_folder}<br>"
                        f"<b>{sort_method_label}</b>{sort_type.value}<br>"
                        f"<b>{file_prefix_label}</b>{prefix}<br>"
                        f"<b>{start_number_label}</b>{start_number}<br><br>"
                        f"<font color='#e74c3c'><b>{warning_text}</b></font>")
        else:
            copy_text = self.language_manager.getText("copy_files_operation") if self.language_manager else "复制文件"
            move_text = self.language_manager.getText("move_files_operation") if self.language_manager else "移动文件"
            operation_text = copy_text if copy_files else move_text
            operation_type_label = self.language_manager.getText("operation_type") if self.language_manager else "操作类型："
            source_folder_label = self.language_manager.getText("source_folder") if self.language_manager else "源文件夹："
            target_folder_label = self.language_manager.getText("target_folder") if self.language_manager else "目标文件夹："
            sort_method_label = self.language_manager.getText("sort_method_label") if self.language_manager else "排序方式："
            file_prefix_label = self.language_manager.getText("file_prefix_label") if self.language_manager else "文件名前缀："
            start_number_label = self.language_manager.getText("start_number_label") if self.language_manager else "起始编号："
            
            info_text = (f"<b>{operation_type_label}</b>{operation_text}<br>"
                        f"<b>{source_folder_label}</b>{input_folder}<br>"
                        f"<b>{target_folder_label}</b>{output_folder}<br>"
                        f"<b>{sort_method_label}</b>{sort_type.value}<br>"
                        f"<b>{file_prefix_label}</b>{prefix}<br>"
                        f"<b>{start_number_label}</b>{start_number}")
        
        self.info_label.setText(info_text)
        
        # 设置统计信息
        preview_count = len(preview_list)
        if preview_count > 0:
            if self.language_manager:
                stats_text = self.language_manager.getText("preview_stats").format(preview_count, total_files)
            else:
                stats_text = f"预览显示前 {preview_count} 个文件，共计 {total_files} 个文件将被处理"
            self.stats_label.setText(stats_text)
        else:
            no_files_text = self.language_manager.getText("no_image_files_found") if self.language_manager else "没有找到可处理的图片文件"
            self.stats_label.setText(no_files_text)
        
        # 设置预览列表
        self.preview_list.clear()
        if preview_list:
            for old_name, new_name in preview_list:
                # 使用更清晰的格式显示
                item_text = f"{old_name}  →  {new_name}"
                self.preview_list.addItem(item_text)
            
            # 如果还有更多文件，添加提示
            if total_files > preview_count:
                self.preview_list.addItem("")
                remaining_count = total_files - preview_count
                if self.language_manager:
                    more_files_text = self.language_manager.getText("more_files_hint").format(remaining_count)
                else:
                    more_files_text = f"... 以及其他 {remaining_count} 个文件"
                self.preview_list.addItem(more_files_text)
        else:
            no_files_text = self.language_manager.getText("no_image_files_in_folder") if self.language_manager else "该文件夹中没有图片文件"
            self.preview_list.addItem(no_files_text)
            self.confirm_btn.setEnabled(False)
        
        # 显示对话框并返回结果
        return self.exec_() == QDialog.Accepted

    @staticmethod
    def showPreviewDialog(parent, input_folder, output_folder, sort_type, 
                         prefix, start_number, copy_files, preview_list, total_files):
        """
        静态方法：显示预览对话框
        
        Returns:
            bool: 用户是否确认继续
        """
        # 获取父窗口的语言管理器
        language_manager = None
        if hasattr(parent, 'language_manager'):
            language_manager = parent.language_manager
            
        dialog = PreviewDialog(parent, language_manager)
        return dialog.showPreview(input_folder, output_folder, sort_type, 
                                prefix, start_number, copy_files, 
                                preview_list, total_files) 