# WordToWord结果对话框
# -*- coding: utf-8 -*-

"""
结果对话框模块，显示批量处理结果
"""

import os
from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                             QTableWidget, QTableWidgetItem, QPushButton,
                             QGroupBox, QTextEdit, QHeaderView, QAbstractItemView,
                             QTabWidget, QWidget)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QColor

from ...utils.constants import ProcessStatus


class ResultsDialog(QDialog):
    """结果对话框类"""
    
    def __init__(self, results, parent=None):
        super().__init__(parent)
        self.results = results
        self.init_ui()
        self.load_results_data()
    
    def init_ui(self):
        """初始化用户界面"""
        self.setWindowTitle("处理结果")
        self.setModal(True)
        self.resize(900, 700)
        
        # 创建主布局
        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(15)
        main_layout.setContentsMargins(20, 20, 20, 20)
        
        # 创建总体结果组
        self.create_summary_group(main_layout)
        
        # 创建选项卡组件
        self.create_tabs(main_layout)
        
        # 创建按钮组
        self.create_button_group(main_layout)
    
    def create_summary_group(self, parent_layout):
        """创建总体结果组"""
        group = QGroupBox("处理结果汇总")
        group.setFont(QFont("Microsoft YaHei", 10, QFont.Bold))
        layout = QVBoxLayout(group)
        
        # 创建汇总标签
        self.summary_label = QLabel()
        self.summary_label.setWordWrap(True)
        self.summary_label.setStyleSheet("padding: 15px; border-radius: 5px; font-size: 12px;")
        
        layout.addWidget(self.summary_label)
        parent_layout.addWidget(group)
    
    def create_tabs(self, parent_layout):
        """创建选项卡"""
        self.tab_widget = QTabWidget()
        
        # 详细结果选项卡
        self.create_details_tab()
        
        # 错误信息选项卡
        self.create_errors_tab()
        
        parent_layout.addWidget(self.tab_widget)
    
    def create_details_tab(self):
        """创建详细结果选项卡"""
        details_widget = QWidget()
        layout = QVBoxLayout(details_widget)
        
        # 创建详细结果表格
        self.details_table = QTableWidget()
        self.details_table.setColumnCount(5)
        self.details_table.setHorizontalHeaderLabels(["文件名", "状态", "插入位置", "表格数量", "详细信息"])
        
        # 设置表格属性
        self.details_table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.details_table.setAlternatingRowColors(True)
        self.details_table.horizontalHeader().setStretchLastSection(True)
        self.details_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeToContents)
        
        layout.addWidget(self.details_table)
        self.tab_widget.addTab(details_widget, "详细结果")
    
    def create_errors_tab(self):
        """创建错误信息选项卡"""
        errors_widget = QWidget()
        layout = QVBoxLayout(errors_widget)
        
        # 创建错误信息文本框
        self.errors_text = QTextEdit()
        self.errors_text.setReadOnly(True)
        self.errors_text.setFont(QFont("Consolas", 9))
        
        layout.addWidget(self.errors_text)
        self.tab_widget.addTab(errors_widget, "错误信息")
    
    def create_button_group(self, parent_layout):
        """创建按钮组"""
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        self.close_btn = QPushButton("关闭")
        self.close_btn.setFixedSize(80, 35)
        self.close_btn.clicked.connect(self.accept)
        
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
        
        self.close_btn.setStyleSheet(button_style)
        
        button_layout.addWidget(self.close_btn)
        parent_layout.addLayout(button_layout)
    
    def load_results_data(self):
        """加载结果数据"""
        if not self.results:
            return
        
        # 更新汇总信息
        self.update_summary()
        
        # 更新详细结果表格
        self.update_details_table()
        
        # 更新错误信息
        self.update_errors_text()
    
    def update_summary(self):
        """更新汇总信息"""
        is_batch_mode = self.results.get('is_batch_mode', False)
        success_count = self.results.get('success_count', 0)
        failed_count = self.results.get('failed_count', 0)
        skipped_count = self.results.get('skipped_count', 0)
        processing_success = self.results.get('processing_success', False)

        if is_batch_mode:
            # 批量模式
            total_targets = self.results.get('total_targets', 0)
            total_operations = success_count + failed_count + skipped_count
            success_rate = (success_count / total_operations * 100) if total_operations > 0 else 0

            summary_text = f"""
            处理模式: 批量目标文档处理
            处理状态: {'成功' if processing_success else '失败'}
            目标文档数: {total_targets}
            总操作数: {total_operations}
            成功处理: {success_count}
            处理失败: {failed_count}
            跳过文件: {skipped_count}
            成功率: {success_rate:.1f}%
            """
        else:
            # 单个模式
            total_files = self.results.get('total_files', 0)
            success_rate = (success_count / total_files * 100) if total_files > 0 else 0

            summary_text = f"""
            处理模式: 单个目标文档处理
            处理状态: {'成功' if processing_success else '失败'}
            总文件数: {total_files}
            成功处理: {success_count}
            处理失败: {failed_count}
            跳过文件: {skipped_count}
            成功率: {success_rate:.1f}%
            """

        # 设置背景颜色
        if processing_success:
            bg_color = "#e8f5e8"  # 绿色背景
        else:
            bg_color = "#ffe8e8"  # 红色背景

        self.summary_label.setText(summary_text.strip())
        self.summary_label.setStyleSheet(f"padding: 15px; background-color: {bg_color}; border-radius: 5px; font-size: 12px;")
    
    def update_details_table(self):
        """更新详细结果表格"""
        is_batch_mode = self.results.get('is_batch_mode', False)

        if is_batch_mode:
            # 批量模式：显示每个目标文档的处理结果
            batch_results = self.results.get('batch_results', [])

            # 计算总行数（所有目标文档的文件结果）
            total_rows = 0
            for batch_result in batch_results:
                file_results = batch_result.get('file_results', {})
                total_rows += len(file_results)

            self.details_table.setRowCount(total_rows)

            current_row = 0
            for batch_result in batch_results:
                target_doc = batch_result.get('target_document', '')
                target_name = os.path.basename(target_doc)
                file_results = batch_result.get('file_results', {})

                for file_path, result in file_results.items():
                    # 文件名
                    file_name = os.path.basename(file_path)
                    self.details_table.setItem(current_row, 0, QTableWidgetItem(file_name))

                    # 状态
                    status = result.get('status', ProcessStatus.NOT_STARTED)
                    status_item = QTableWidgetItem(status)

                    # 根据状态设置颜色
                    if status == ProcessStatus.COMPLETED:
                        status_item.setBackground(QColor(200, 255, 200))  # 浅绿色
                    elif status == ProcessStatus.FAILED:
                        status_item.setBackground(QColor(255, 200, 200))  # 浅红色
                    elif status == ProcessStatus.SKIPPED:
                        status_item.setBackground(QColor(255, 255, 200))  # 浅黄色

                    self.details_table.setItem(current_row, 1, status_item)

                    # 插入位置（包含目标文档信息）
                    insertion_point = result.get('insertion_point', '')
                    if insertion_point:
                        insertion_text = f"{target_name} - 段落 {insertion_point}"
                    else:
                        insertion_text = f"{target_name} - 未插入"
                    self.details_table.setItem(current_row, 2, QTableWidgetItem(insertion_text))

                    # 表格数量
                    tables_inserted = result.get('tables_inserted', 0)
                    self.details_table.setItem(current_row, 3, QTableWidgetItem(str(tables_inserted)))

                    # 详细信息
                    message = result.get('message', '')
                    self.details_table.setItem(current_row, 4, QTableWidgetItem(message))

                    current_row += 1
        else:
            # 单个模式：原有逻辑
            file_results = self.results.get('file_results', {})

            self.details_table.setRowCount(len(file_results))

            for row, (file_path, result) in enumerate(file_results.items()):
                # 文件名
                file_name = os.path.basename(file_path)
                self.details_table.setItem(row, 0, QTableWidgetItem(file_name))

                # 状态
                status = result.get('status', ProcessStatus.NOT_STARTED)
                status_item = QTableWidgetItem(status)

                # 根据状态设置颜色
                if status == ProcessStatus.COMPLETED:
                    status_item.setBackground(QColor(200, 255, 200))  # 浅绿色
                elif status == ProcessStatus.FAILED:
                    status_item.setBackground(QColor(255, 200, 200))  # 浅红色
                elif status == ProcessStatus.SKIPPED:
                    status_item.setBackground(QColor(255, 255, 200))  # 浅黄色

                self.details_table.setItem(row, 1, status_item)

                # 插入位置
                insertion_point = result.get('insertion_point', '')
                if insertion_point:
                    insertion_text = f"段落 {insertion_point}"
                else:
                    insertion_text = "未插入"
                self.details_table.setItem(row, 2, QTableWidgetItem(insertion_text))

                # 表格数量
                tables_inserted = result.get('tables_inserted', 0)
                self.details_table.setItem(row, 3, QTableWidgetItem(str(tables_inserted)))

                # 详细信息
                message = result.get('message', '')
                self.details_table.setItem(row, 4, QTableWidgetItem(message))
    
    def update_errors_text(self):
        """更新错误信息"""
        error_messages = []
        
        # 添加总体错误信息
        if not self.results.get('processing_success', False):
            error_msg = self.results.get('error_message', '')
            if error_msg:
                error_messages.append(f"总体错误: {error_msg}")
        
        # 添加文件级别的错误信息
        file_results = self.results.get('file_results', {})
        for file_path, result in file_results.items():
            if result.get('status') == ProcessStatus.FAILED:
                file_name = os.path.basename(file_path)
                message = result.get('message', '未知错误')
                error_messages.append(f"{file_name}: {message}")
        
        if error_messages:
            self.errors_text.setText('\n\n'.join(error_messages))
        else:
            self.errors_text.setText("没有错误信息")
