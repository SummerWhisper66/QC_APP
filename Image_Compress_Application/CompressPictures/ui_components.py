#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
UI组件模块
负责创建和管理所有UI组件
"""

import os
import sys
from typing import Optional
from PyQt5.QtWidgets import (QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, 
                           QPushButton, QFileDialog, QProgressBar, QComboBox, 
                           QCheckBox, QSpinBox, QGroupBox, QRadioButton, QButtonGroup)
from PyQt5.QtCore import Qt, QTimer

try:
    from logger_config import get_logger
except ImportError:
    # 如果直接导入失败，尝试从当前目录导入
    current_dir = os.path.dirname(os.path.abspath(__file__))
    if current_dir not in sys.path:
        sys.path.insert(0, current_dir)
    from logger_config import get_logger

logger = get_logger()


class UIComponentManager:
    """UI组件管理器"""
    
    def __init__(self, parent_widget, config_manager):
        self.parent = parent_widget
        self.config_manager = config_manager
        self.main_layout = QVBoxLayout()
        
    def create_language_section(self):
        """创建语言选择部分"""
        layout = QHBoxLayout()
        
        # 创建语言标签和下拉框
        self.parent.language_label = QLabel(self.config_manager.get_text("language_label"))
        self.parent.language_combo = QComboBox()
        self.parent.language_combo.addItems(self.config_manager.get_available_languages())
        self.parent.language_combo.setCurrentText(self.config_manager.get_current_language())
        
        # 将控件添加到布局中，并设置居中对齐
        layout.addStretch()
        layout.addWidget(self.parent.language_label)
        layout.addWidget(self.parent.language_combo)
        layout.addStretch()
        
        self.main_layout.addLayout(layout)
        return layout

    def create_folder_section(self):
        """创建文件夹设置部分"""
        self.parent.folder_group = QGroupBox(self.config_manager.get_text("folder_settings.group_title"))
        layout = QVBoxLayout()
        
        # 输入文件夹
        input_layout = QHBoxLayout()
        self.parent.input_label = QLabel(self.config_manager.get_text("folder_settings.input_folder"))
        self.parent.input_folder_edit = QLineEdit()
        self.parent.input_folder_edit.setPlaceholderText(
            self.config_manager.get_text("folder_settings.input_placeholder")
        )
        input_btn = QPushButton(self.config_manager.get_text("folder_settings.browse_button"))
        
        input_layout.addWidget(self.parent.input_label)
        input_layout.addWidget(self.parent.input_folder_edit)
        input_layout.addWidget(input_btn)
        
        # 输出文件夹
        output_layout = QHBoxLayout()
        self.parent.output_label = QLabel(self.config_manager.get_text("folder_settings.output_folder"))
        self.parent.output_folder_edit = QLineEdit()
        self.parent.output_folder_edit.setPlaceholderText(
            self.config_manager.get_text("folder_settings.output_placeholder")
        )
        output_btn = QPushButton(self.config_manager.get_text("folder_settings.browse_button"))
        
        output_layout.addWidget(self.parent.output_label)
        output_layout.addWidget(self.parent.output_folder_edit)
        output_layout.addWidget(output_btn)
        
        # 处理子文件夹选项
        subfolder_layout = QHBoxLayout()
        self.parent.process_subfolders_check = QCheckBox(
            self.config_manager.get_text("processing_options.process_subfolders")
        )
        
        # 添加处理预览标签
        self.parent.processing_preview_label = QLabel("")
        self.parent.processing_preview_label.setStyleSheet("color: #FFA500; font-weight: bold;")
        self.parent.processing_preview_label.setWordWrap(True)
        
        subfolder_layout.addWidget(self.parent.process_subfolders_check)
        subfolder_layout.addStretch()
        
        layout.addLayout(input_layout)
        layout.addLayout(output_layout)
        layout.addLayout(subfolder_layout)
        layout.addWidget(self.parent.processing_preview_label)
        
        self.parent.folder_group.setLayout(layout)
        self.main_layout.addWidget(self.parent.folder_group)
        
        # 存储按钮引用以便连接信号
        self.parent.input_btn = input_btn
        self.parent.output_btn = output_btn
        
        return self.parent.folder_group

    def create_size_section(self):
        """创建尺寸设置部分"""
        self.parent.size_group = QGroupBox(self.config_manager.get_text("size_settings.group_title"))
        layout = QVBoxLayout()
        
        # 宽度设置
        width_layout = QHBoxLayout()
        self.parent.width_label = QLabel(self.config_manager.get_text("size_settings.width_label"))
        self.parent.width_edit = QSpinBox()
        self.parent.width_edit.setRange(1, 10000)
        width_layout.addWidget(self.parent.width_label)
        width_layout.addWidget(self.parent.width_edit)
        
        # 高度设置
        height_layout = QHBoxLayout()
        self.parent.height_label = QLabel(self.config_manager.get_text("size_settings.height_label"))
        self.parent.height_edit = QSpinBox()
        self.parent.height_edit.setRange(1, 10000)
        height_layout.addWidget(self.parent.height_label)
        height_layout.addWidget(self.parent.height_edit)
        
        # 比例显示
        self.parent.ratio_label = QLabel()
        
        layout.addLayout(width_layout)
        layout.addLayout(height_layout)
        layout.addWidget(self.parent.ratio_label)
        
        self.parent.size_group.setLayout(layout)
        self.main_layout.addWidget(self.parent.size_group)
        
        return self.parent.size_group

    def create_options_section(self):
        """创建处理选项部分"""
        self.parent.options_group = QGroupBox(self.config_manager.get_text("processing_options.group_title"))
        layout = QVBoxLayout()
        
        # 格式选择
        format_layout = QHBoxLayout()
        self.parent.format_label = QLabel(self.config_manager.get_text("processing_options.format_label"))
        self.parent.format_combo = QComboBox()
        self.parent.format_combo.addItems(['JPEG', 'PNG', 'BMP'])
        format_layout.addWidget(self.parent.format_label)
        format_layout.addWidget(self.parent.format_combo)
        
        # 质量设置
        quality_layout = QHBoxLayout()
        self.parent.quality_label = QLabel(self.config_manager.get_text("processing_options.quality_label"))
        
        # 添加质量下拉框
        self.parent.quality_combo = QComboBox()
        self.parent.quality_combo.addItems(['100%', '90%', '85%', '80%', '75%', '70%', '60%', '50%'])
        self.parent.quality_combo.setCurrentIndex(2)  # 默认选择85%
        
        # 自定义质量选项
        self.parent.custom_quality_radio = QRadioButton(
            self.config_manager.get_text("processing_options.custom_quality")
        )
        
        # 质量输入框
        self.parent.quality_spin = QSpinBox()
        self.parent.quality_spin.setRange(1, 100)
        self.parent.quality_spin.setEnabled(False)  # 默认禁用
        
        quality_layout.addWidget(self.parent.quality_label)
        quality_layout.addWidget(self.parent.quality_combo)
        quality_layout.addWidget(self.parent.custom_quality_radio)
        quality_layout.addWidget(self.parent.quality_spin)
        
        # 保持比例选项
        ratio_layout = QHBoxLayout()
        self.parent.maintain_ratio_check = QCheckBox(
            self.config_manager.get_text("processing_options.maintain_ratio")
        )
        self.parent.maintain_ratio_help = QPushButton("?")
        self.parent.maintain_ratio_help.setFixedSize(20, 20)
        
        ratio_layout.addWidget(self.parent.maintain_ratio_check)
        ratio_layout.addWidget(self.parent.maintain_ratio_help)
        ratio_layout.addStretch()
        
        layout.addLayout(format_layout)
        layout.addLayout(quality_layout)
        layout.addLayout(ratio_layout)
        
        self.parent.options_group.setLayout(layout)
        self.main_layout.addWidget(self.parent.options_group)
        
        return self.parent.options_group

    def create_progress_section(self):
        """创建进度显示部分"""
        self.parent.progress_group = QGroupBox(self.config_manager.get_text("progress_section.group_title"))
        layout = QVBoxLayout()
        
        self.parent.progress_bar = QProgressBar()
        self.parent.progress_bar.setMaximum(100)
        self.parent.progress_bar.setValue(0)
        layout.addWidget(self.parent.progress_bar)
        
        # 当前处理文件标签
        if hasattr(self.parent, 'current_file_label'):
            layout.addWidget(self.parent.current_file_label)
        
        # 详细进度信息
        if hasattr(self.parent, 'detailed_progress_label'):
            layout.addWidget(self.parent.detailed_progress_label)
        
        self.parent.progress_group.setLayout(layout)
        self.main_layout.addWidget(self.parent.progress_group)
        
        return self.parent.progress_group

    def create_control_section(self):
        """创建控制按钮部分"""
        layout = QHBoxLayout()
        
        # 开始按钮
        self.parent.start_button = QPushButton("开始处理")
        self.parent.start_button.setFixedSize(200, 30)
        
        layout.addWidget(self.parent.start_button, alignment=Qt.AlignCenter)
        
        # 取消按钮（在处理时显示）
        if hasattr(self.parent, 'cancel_button'):
            self.parent.cancel_button.setFixedSize(100, 30)
            self.parent.cancel_button.setVisible(False)  # 初始隐藏
            layout.addWidget(self.parent.cancel_button, alignment=Qt.AlignCenter)
        
        self.main_layout.addLayout(layout)
        return layout

    def create_status_section(self):
        """创建状态栏部分"""
        # 版权信息
        self.parent.status_label = QLabel("Copyright: MiemieY咩咩羊 | 2025.01.13")
        self.parent.status_label.setStyleSheet("color: white; font-size: 10pt;")
        self.parent.status_label.setAlignment(Qt.AlignLeft | Qt.AlignBottom)
        self.main_layout.addWidget(self.parent.status_label)
        return self.parent.status_label

    def setup_status_timer(self):
        """设置状态更新定时器"""
        self.parent.status_timer = QTimer()
        self.parent.status_timer.timeout.connect(self.parent._update_status_display)
        self.parent.status_timer.start(1000)  # 每秒更新一次状态

    def update_ui_texts(self):
        """更新所有UI文本（用于语言切换）"""
        try:
            # 更新语言标签
            if hasattr(self.parent, 'language_label'):
                self.parent.language_label.setText(self.config_manager.get_text("language_label"))
            
            # 更新文件夹设置组
            if hasattr(self.parent, 'folder_group'):
                self.parent.folder_group.setTitle(self.config_manager.get_text("folder_settings.group_title"))
                self.parent.input_label.setText(self.config_manager.get_text("folder_settings.input_folder"))
                self.parent.input_folder_edit.setPlaceholderText(
                    self.config_manager.get_text("folder_settings.input_placeholder")
                )
                self.parent.output_label.setText(self.config_manager.get_text("folder_settings.output_folder"))
                self.parent.output_folder_edit.setPlaceholderText(
                    self.config_manager.get_text("folder_settings.output_placeholder")
                )
                # 更新浏览按钮文本
                if hasattr(self.parent, 'input_btn'):
                    self.parent.input_btn.setText(self.config_manager.get_text("folder_settings.browse_button"))
                if hasattr(self.parent, 'output_btn'):
                    self.parent.output_btn.setText(self.config_manager.get_text("folder_settings.browse_button"))
                # 更新处理预览标签
                if hasattr(self.parent, 'update_processing_preview'):
                    self.parent.update_processing_preview()
            
            # 更新尺寸设置组
            if hasattr(self.parent, 'size_group'):
                self.parent.size_group.setTitle(self.config_manager.get_text("size_settings.group_title"))
                self.parent.width_label.setText(self.config_manager.get_text("size_settings.width_label"))
                self.parent.height_label.setText(self.config_manager.get_text("size_settings.height_label"))
                # 更新比例标签
                if hasattr(self.parent, 'update_ratio'):
                    self.parent.update_ratio()
            
            # 更新处理选项组
            if hasattr(self.parent, 'options_group'):
                self.parent.options_group.setTitle(self.config_manager.get_text("processing_options.group_title"))
                self.parent.format_label.setText(self.config_manager.get_text("processing_options.format_label"))
                self.parent.quality_label.setText(self.config_manager.get_text("processing_options.quality_label"))
                self.parent.custom_quality_radio.setText(
                    self.config_manager.get_text("processing_options.custom_quality")
                )
                self.parent.maintain_ratio_check.setText(
                    self.config_manager.get_text("processing_options.maintain_ratio")
                )
                self.parent.process_subfolders_check.setText(
                    self.config_manager.get_text("processing_options.process_subfolders")
                )
            
            # 更新进度组
            if hasattr(self.parent, 'progress_group'):
                self.parent.progress_group.setTitle(self.config_manager.get_text("progress_section.group_title"))
                # 更新当前文件标签的等待状态文本
                if hasattr(self.parent, 'current_file_label') and self.parent.current_file_label.text() in ["等待开始...", "Waiting to start..."]:
                    self.parent.current_file_label.setText(self.config_manager.get_text("progress_section.waiting_status"))
            
            # 更新控制按钮
            if hasattr(self.parent, 'start_button'):
                self.parent.start_button.setText(self.config_manager.get_text("control_section.start_button"))
            
            # 更新状态栏
            if hasattr(self.parent, 'status_label'):
                self.parent.status_label.setText(self.config_manager.get_text("status_section.copyright"))
                
            logger.debug("UI文本更新完成")
            
        except Exception as e:
            logger.error(f"更新UI文本失败: {e}")

    def get_main_layout(self):
        """获取主布局"""
        return self.main_layout 