#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
对话框管理模块
负责处理各种用户交互对话框
"""

import os
import sys
from pathlib import Path
from typing import List, Tuple, Dict
from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, 
                            QMessageBox, QListWidget, QListWidgetItem, QTreeWidget, 
                            QTreeWidgetItem, QButtonGroup, QRadioButton, QFileDialog, QCheckBox, QSplitter, QTextEdit)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QFont

try:
    from logger_config import get_logger
except ImportError:
    # 如果直接导入失败，尝试从当前目录导入
    current_dir = os.path.dirname(os.path.abspath(__file__))
    if current_dir not in sys.path:
        sys.path.insert(0, current_dir)
    from logger_config import get_logger

logger = get_logger()


class DialogManager:
    """对话框管理器"""
    
    def __init__(self, parent_widget, config_manager, style_manager):
        self.parent = parent_widget
        self.config_manager = config_manager
        self.style_manager = style_manager
        
    def show_processing_mode_dialog(self, title: str, message: str, options: List[Tuple[str, str]]) -> int:
        """显示处理模式选择对话框"""
        dialog = QDialog(self.parent)
        dialog.setWindowTitle(title)
        dialog.setModal(True)
        dialog.resize(500, 400)
        dialog.setStyleSheet(self.style_manager.get_dialog_stylesheet())
        
        layout = QVBoxLayout()
        
        # 添加消息文本
        message_label = QLabel(message)
        message_label.setWordWrap(True)
        layout.addWidget(message_label)
        
        # 添加选项
        button_group = QButtonGroup()
        radio_buttons = []
        
        for i, (option_text, description) in enumerate(options):
            radio = QRadioButton(f"{option_text}: {description}")
            if i == 0:  # 默认选择第一个选项
                radio.setChecked(True)
            button_group.addButton(radio, i)
            radio_buttons.append(radio)
            layout.addWidget(radio)
        
        # 添加按钮
        button_layout = QHBoxLayout()
        ok_button = QPushButton("确定")
        cancel_button = QPushButton("取消")
        
        button_layout.addStretch()
        button_layout.addWidget(ok_button)
        button_layout.addWidget(cancel_button)
        layout.addLayout(button_layout)
        
        dialog.setLayout(layout)
        
        # 连接信号
        result = [-1]  # 使用列表来存储结果，以便在闭包中修改
        
        def on_ok():
            result[0] = button_group.checkedId()
            dialog.accept()
        
        def on_cancel():
            result[0] = -1
            dialog.reject()
        
        ok_button.clicked.connect(on_ok)
        cancel_button.clicked.connect(on_cancel)
        
        # 显示对话框
        if dialog.exec_() == QDialog.Accepted:
            return result[0]
        else:
            return -1

    def browse_folder_dialog(self, title: str, current_path: str = "") -> str:
        """显示文件夹选择对话框"""
        dialog = QFileDialog()
        dialog.setFileMode(QFileDialog.Directory)
        dialog.setOption(QFileDialog.ShowDirsOnly, True)
        dialog.setOption(QFileDialog.DontUseNativeDialog, False)
        dialog.setWindowTitle(title)
        dialog.setViewMode(QFileDialog.Detail)
        
        if current_path and os.path.exists(current_path):
            dialog.setDirectory(current_path)
        
        if dialog.exec_():
            selected_folders = dialog.selectedFiles()
            if selected_folders:
                return selected_folders[0]
        return ""

    def select_multiple_images_from_folder(self, folder: str, image_files: List[str]) -> List[str]:
        """从当前文件夹中选择多张图片"""
        if not image_files:
            self.show_info_message("提示", "当前文件夹中没有找到图片文件。")
            return []
        
        # 创建选择对话框
        dialog = QDialog(self.parent)
        dialog.setWindowTitle("选择要处理的图片")
        dialog.setModal(True)
        dialog.resize(600, 500)
        dialog.setStyleSheet(self.style_manager.get_dialog_stylesheet())
        
        layout = QVBoxLayout()
        
        # 添加说明
        info_label = QLabel(f"从当前文件夹中选择要处理的图片（共 {len(image_files)} 张）：")
        layout.addWidget(info_label)
        
        # 创建图片列表
        list_widget = QListWidget()
        list_widget.setSelectionMode(QListWidget.MultiSelection)
        
        for image_path in image_files:
            item = QListWidgetItem(os.path.basename(image_path))
            item.setData(Qt.UserRole, image_path)  # 存储完整路径
            list_widget.addItem(item)
        
        layout.addWidget(list_widget)
        
        # 添加操作按钮
        button_layout = QHBoxLayout()
        select_all_button = QPushButton("全选")
        clear_all_button = QPushButton("清空")
        ok_button = QPushButton("确定")
        cancel_button = QPushButton("取消")
        
        button_layout.addWidget(select_all_button)
        button_layout.addWidget(clear_all_button)
        button_layout.addStretch()
        button_layout.addWidget(ok_button)
        button_layout.addWidget(cancel_button)
        layout.addLayout(button_layout)
        
        dialog.setLayout(layout)
        
        # 连接信号
        def select_all():
            for i in range(list_widget.count()):
                list_widget.item(i).setSelected(True)
        
        def clear_all():
            list_widget.clearSelection()
        
        select_all_button.clicked.connect(select_all)
        clear_all_button.clicked.connect(clear_all)
        ok_button.clicked.connect(dialog.accept)
        cancel_button.clicked.connect(dialog.reject)
        
        # 显示对话框
        if dialog.exec_() == QDialog.Accepted:
            selected_items = list_widget.selectedItems()
            if selected_items:
                return [item.data(Qt.UserRole) for item in selected_items]
            else:
                self.show_info_message("提示", "请至少选择一张图片。")
        
        return []

    def select_multiple_images_from_subfolders(self, folder: str, subfolder_info: Dict) -> List[str]:
        """从子文件夹中选择多张图片"""
        # 创建选择对话框
        dialog = QDialog(self.parent)
        dialog.setWindowTitle("选择要处理的图片")
        dialog.setModal(True)
        dialog.resize(700, 600)
        dialog.setStyleSheet(self.style_manager.get_dialog_stylesheet())
        
        layout = QVBoxLayout()
        
        # 添加说明
        info_label = QLabel(f"从子文件夹中选择要处理的图片（共 {subfolder_info['total_images']} 张）：")
        layout.addWidget(info_label)
        
        # 创建树形图片列表
        tree_widget = QTreeWidget()
        tree_widget.setHeaderLabel("图片文件")
        tree_widget.setSelectionMode(QTreeWidget.MultiSelection)
        
        # 获取支持的格式
        supported_formats = tuple('.' + fmt.lower() for fmt in ['jpg', 'jpeg', 'png', 'bmp', 'tiff', 'webp'])
        
        # 遍历子文件夹
        for subfolder_name in subfolder_info['folder_counts']:
            subfolder_path = os.path.join(folder, subfolder_name)
            if not os.path.isdir(subfolder_path):
                continue
            
            # 创建文件夹节点
            folder_item = QTreeWidgetItem([f"📂 {subfolder_name} ({subfolder_info['folder_counts'][subfolder_name]} 张)"])
            tree_widget.addTopLevelItem(folder_item)
            
            # 添加图片文件
            try:
                for file in os.listdir(subfolder_path):
                    file_path = os.path.join(subfolder_path, file)
                    if os.path.isfile(file_path) and file.lower().endswith(supported_formats):
                        image_item = QTreeWidgetItem([f"🖼️ {file}"])
                        image_item.setData(0, Qt.UserRole, file_path)  # 存储完整路径
                        folder_item.addChild(image_item)
            except Exception as e:
                logger.warning(f"无法访问子文件夹 {subfolder_path}: {e}")
                continue
        
        tree_widget.expandAll()
        layout.addWidget(tree_widget)
        
        # 添加操作按钮
        button_layout = QHBoxLayout()
        select_all_button = QPushButton("全选")
        clear_all_button = QPushButton("清空")
        ok_button = QPushButton("确定")
        cancel_button = QPushButton("取消")
        
        button_layout.addWidget(select_all_button)
        button_layout.addWidget(clear_all_button)
        button_layout.addStretch()
        button_layout.addWidget(ok_button)
        button_layout.addWidget(cancel_button)
        layout.addLayout(button_layout)
        
        dialog.setLayout(layout)
        
        # 连接信号
        def select_all():
            def select_all_items(item):
                if item.data(0, Qt.UserRole):  # 如果是图片文件
                    item.setSelected(True)
                for i in range(item.childCount()):
                    select_all_items(item.child(i))
            
            for i in range(tree_widget.topLevelItemCount()):
                select_all_items(tree_widget.topLevelItem(i))
        
        def clear_all():
            tree_widget.clearSelection()
        
        select_all_button.clicked.connect(select_all)
        clear_all_button.clicked.connect(clear_all)
        ok_button.clicked.connect(dialog.accept)
        cancel_button.clicked.connect(dialog.reject)
        
        # 显示对话框
        if dialog.exec_() == QDialog.Accepted:
            selected_items = tree_widget.selectedItems()
            selected_paths = []
            
            for item in selected_items:
                path = item.data(0, Qt.UserRole)
                if path:  # 只添加图片文件，不添加文件夹
                    selected_paths.append(path)
            
            if selected_paths:
                return selected_paths
            else:
                self.show_info_message("提示", "请至少选择一张图片。")
        
        return []

    def select_multiple_images_from_all(self, folder: str, current_images: List[str], subfolder_info: Dict) -> List[str]:
        """从当前文件夹和子文件夹中选择多张图片"""
        # 创建选择对话框
        dialog = QDialog(self.parent)
        dialog.setWindowTitle("选择要处理的图片")
        dialog.setModal(True)
        dialog.resize(700, 600)
        dialog.setStyleSheet(self.style_manager.get_dialog_stylesheet())
        
        layout = QVBoxLayout()
        
        # 添加说明
        total_images = len(current_images) + subfolder_info['total_images']
        info_label = QLabel(f"选择要处理的图片（共 {total_images} 张）：")
        layout.addWidget(info_label)
        
        # 创建树形图片列表
        tree_widget = QTreeWidget()
        tree_widget.setHeaderLabel("图片文件")
        tree_widget.setSelectionMode(QTreeWidget.MultiSelection)
        
        # 获取支持的格式
        supported_formats = tuple('.' + fmt.lower() for fmt in ['jpg', 'jpeg', 'png', 'bmp', 'tiff', 'webp'])
        
        # 添加当前文件夹的图片
        if current_images:
            current_folder_item = QTreeWidgetItem([f"📁 当前文件夹 ({len(current_images)} 张)"])
            tree_widget.addTopLevelItem(current_folder_item)
            
            for image_path in current_images:
                image_item = QTreeWidgetItem([f"🖼️ {os.path.basename(image_path)}"])
                image_item.setData(0, Qt.UserRole, image_path)
                current_folder_item.addChild(image_item)
        
        # 添加子文件夹的图片
        if subfolder_info['has_images']:
            for subfolder_name in subfolder_info['folder_counts']:
                subfolder_path = os.path.join(folder, subfolder_name)
                if not os.path.isdir(subfolder_path):
                    continue
                
                # 创建文件夹节点
                folder_item = QTreeWidgetItem([f"📂 {subfolder_name} ({subfolder_info['folder_counts'][subfolder_name]} 张)"])
                tree_widget.addTopLevelItem(folder_item)
                
                # 添加图片文件
                try:
                    for file in os.listdir(subfolder_path):
                        file_path = os.path.join(subfolder_path, file)
                        if os.path.isfile(file_path) and file.lower().endswith(supported_formats):
                            image_item = QTreeWidgetItem([f"🖼️ {file}"])
                            image_item.setData(0, Qt.UserRole, file_path)
                            folder_item.addChild(image_item)
                except Exception as e:
                    logger.warning(f"无法访问子文件夹 {subfolder_path}: {e}")
                    continue
        
        tree_widget.expandAll()
        layout.addWidget(tree_widget)
        
        # 添加操作按钮
        button_layout = QHBoxLayout()
        select_all_button = QPushButton("全选")
        clear_all_button = QPushButton("清空")
        ok_button = QPushButton("确定")
        cancel_button = QPushButton("取消")
        
        button_layout.addWidget(select_all_button)
        button_layout.addWidget(clear_all_button)
        button_layout.addStretch()
        button_layout.addWidget(ok_button)
        button_layout.addWidget(cancel_button)
        layout.addLayout(button_layout)
        
        dialog.setLayout(layout)
        
        # 连接信号
        def select_all():
            def select_all_items(item):
                if item.data(0, Qt.UserRole):  # 如果是图片文件
                    item.setSelected(True)
                for i in range(item.childCount()):
                    select_all_items(item.child(i))
            
            for i in range(tree_widget.topLevelItemCount()):
                select_all_items(tree_widget.topLevelItem(i))
        
        def clear_all():
            tree_widget.clearSelection()
        
        select_all_button.clicked.connect(select_all)
        clear_all_button.clicked.connect(clear_all)
        ok_button.clicked.connect(dialog.accept)
        cancel_button.clicked.connect(dialog.reject)
        
        # 显示对话框
        if dialog.exec_() == QDialog.Accepted:
            selected_items = tree_widget.selectedItems()
            selected_paths = []
            
            for item in selected_items:
                path = item.data(0, Qt.UserRole)
                if path:  # 只添加图片文件，不添加文件夹
                    selected_paths.append(path)
            
            if selected_paths:
                return selected_paths
            else:
                self.show_info_message("提示", "请至少选择一张图片。")
        
        return []

    def show_info_message(self, title: str, message: str):
        """显示信息消息框"""
        QMessageBox.information(self.parent, title, message)

    def show_warning_message(self, title: str, message: str):
        """显示警告消息框"""
        QMessageBox.warning(self.parent, title, message)

    def show_error_message(self, title: str, message: str):
        """显示错误消息框"""
        QMessageBox.critical(self.parent, title, message)

    def show_question_dialog(self, title: str, message: str, buttons=QMessageBox.Yes | QMessageBox.No, 
                           default_button=QMessageBox.No) -> int:
        """显示问题对话框"""
        return QMessageBox.question(self.parent, title, message, buttons, default_button)

    def show_ratio_help(self):
        """显示宽高比选项的帮助信息"""
        message = (
            "保持原始比例:\n"
            "- 勾选此选项: 图片将按照原始宽高比进行缩放，不会变形\n"
            "- 取消勾选: 图片将被拉伸至指定的宽度和高度，可能会变形\n\n"
            "图片处理效果:\n"
            "- 当勾选时: 图片会保持原样，但可能无法刚好满足目标尺寸\n"
            "- 当不勾选时: 图片将强制调整为目标尺寸，但可能变形"
        )
        self.show_info_message("保持原始比例说明", message) 