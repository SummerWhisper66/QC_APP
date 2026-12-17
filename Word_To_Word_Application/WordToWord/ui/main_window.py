# WordToWord主窗口
# -*- coding: utf-8 -*-

"""
主窗口UI模块，提供用户界面和交互功能
"""

import os
import sys
from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                             QLabel, QLineEdit, QPushButton, QProgressBar,
                             QStatusBar, QGroupBox, QTextEdit, QFileDialog,
                             QMessageBox, QApplication, QListWidget, QListWidgetItem,
                             QCheckBox, QSplitter)
from PyQt5.QtCore import Qt, QThread, pyqtSignal, QTimer
from PyQt5.QtGui import QFont, QPixmap, QPalette, QBrush, QIcon

from ..core.document_processor import DocumentProcessor
from ..utils.constants import APP_NAME, COPYRIGHT_INFO, WINDOW_MIN_WIDTH, WINDOW_MIN_HEIGHT
from ..utils.logger import logger


class ProcessingThread(QThread):
    """文档处理线程"""
    
    progress_updated = pyqtSignal(int, int, str)  # current, total, message
    status_updated = pyqtSignal(str)  # status message
    processing_finished = pyqtSignal(dict)  # results
    
    def __init__(self, processor, target_documents=None):
        super().__init__()
        self.processor = processor
        self.target_documents = target_documents or []
        self._stop_requested = False

    def request_stop(self):
        """请求协作式停止（在文件边界安全退出，不强行终止线程）"""
        self._stop_requested = True

    def run(self):
        """运行处理线程"""
        try:
            # 设置回调函数
            self.processor.set_progress_callback(self.progress_updated.emit)
            self.processor.set_status_callback(self.status_updated.emit)
            self.processor.set_cancel_check(lambda: self._stop_requested)

            if len(self.target_documents) <= 1:
                # 单个目标文档处理
                results = self.processor.process_documents()
                self.processing_finished.emit(results)
            else:
                # 批量目标文档处理
                results = self.process_batch_targets()
                self.processing_finished.emit(results)

        except Exception as e:
            logger.error(f"处理线程发生错误: {str(e)}")
            error_result = {
                'processing_success': False,
                'error_message': str(e),
                'total_files': 0,
                'success_count': 0,
                'failed_count': 0,
                'skipped_count': 0,
                'batch_results': []
            }
            self.processing_finished.emit(error_result)

    def process_batch_targets(self):
        """处理批量目标文档"""
        batch_results = []
        total_targets = len(self.target_documents)
        overall_success = 0
        overall_failed = 0
        overall_skipped = 0

        for i, target_doc in enumerate(self.target_documents):
            if self._stop_requested:
                logger.info("用户停止处理，中止剩余目标文档")
                break
            try:
                # 更新整体进度
                self.status_updated.emit(f"正在处理目标文档 {i+1}/{total_targets}: {os.path.basename(target_doc)}")

                # 设置当前目标文档
                if not self.processor.set_target_document(target_doc):
                    logger.error(f"无法设置目标文档: {target_doc}")
                    batch_results.append({
                        'target_document': target_doc,
                        'processing_success': False,
                        'error_message': '无法访问目标文档',
                        'success_count': 0,
                        'failed_count': 0,
                        'skipped_count': 0
                    })
                    continue

                # 处理当前目标文档
                result = self.processor.process_documents()
                result['target_document'] = target_doc
                batch_results.append(result)

                # 累计统计
                overall_success += result.get('success_count', 0)
                overall_failed += result.get('failed_count', 0)
                overall_skipped += result.get('skipped_count', 0)

            except Exception as e:
                logger.error(f"处理目标文档 {target_doc} 时发生错误: {str(e)}")
                batch_results.append({
                    'target_document': target_doc,
                    'processing_success': False,
                    'error_message': str(e),
                    'success_count': 0,
                    'failed_count': 0,
                    'skipped_count': 0
                })

        if self._stop_requested:
            return {
                'processing_success': False,
                'is_batch_mode': True,
                'total_targets': total_targets,
                'success_count': overall_success,
                'failed_count': overall_failed,
                'skipped_count': overall_skipped,
                'batch_results': batch_results,
                'error_message': '用户已停止处理'
            }

        return {
            'processing_success': overall_success > 0,
            'is_batch_mode': True,
            'total_targets': total_targets,
            'success_count': overall_success,
            'failed_count': overall_failed,
            'skipped_count': overall_skipped,
            'batch_results': batch_results
        }


class MainWindow(QMainWindow):
    """主窗口类"""
    
    def __init__(self):
        super().__init__()
        self.processor = DocumentProcessor()
        self.processing_thread = None
        self.preview_info = None
        
        self.init_ui()
        self.setup_connections()
        self.load_styles()
        
        logger.info("主窗口初始化完成")
    
    def init_ui(self):
        """初始化用户界面"""
        self.setWindowTitle(APP_NAME)
        self.setMinimumSize(WINDOW_MIN_WIDTH, WINDOW_MIN_HEIGHT)
        self.resize(1000, 700)
        
        # 设置窗口图标
        self.set_window_icon()
        
        # 创建中央部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 创建主布局
        main_layout = QVBoxLayout(central_widget)
        main_layout.setSpacing(10)
        main_layout.setContentsMargins(20, 20, 20, 20)
        
        # 创建各个组件
        self.create_file_selection_group(main_layout)
        self.create_operation_buttons_group(main_layout)
        self.create_progress_group(main_layout)
        self.create_log_group(main_layout)
        
        # 创建状态栏
        self.create_status_bar()
        
        # 创建版权信息标签
        self.create_copyright_label(main_layout)
    
    def set_window_icon(self):
        """设置窗口图标"""
        icon_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 
                                'WordToWord', 'icon', '羊.png')
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))
    
    def create_file_selection_group(self, parent_layout):
        """创建文件选择组"""
        group = QGroupBox("文件选择")
        group.setFont(QFont("Microsoft YaHei", 10, QFont.Bold))
        layout = QVBoxLayout(group)

        # 源文件夹选择
        source_layout = QHBoxLayout()
        source_layout.addWidget(QLabel("源文件夹:"))
        self.source_folder_edit = QLineEdit()
        self.source_folder_edit.setPlaceholderText("选择包含Word文档的源文件夹...")
        self.source_browse_btn = QPushButton("浏览")
        self.source_browse_btn.setFixedWidth(80)

        source_layout.addWidget(self.source_folder_edit)
        source_layout.addWidget(self.source_browse_btn)
        layout.addLayout(source_layout)

        # 源文档选择区域
        self.create_document_selection_area(layout)

        # 目标文档选择
        target_layout = QHBoxLayout()
        target_layout.addWidget(QLabel("目标文档:"))
        self.target_doc_edit = QLineEdit()
        self.target_doc_edit.setPlaceholderText("选择要合并到的目标Word文档...")
        self.target_browse_btn = QPushButton("浏览")
        self.target_browse_btn.setFixedWidth(60)
        self.target_batch_btn = QPushButton("批量选择")
        self.target_batch_btn.setFixedWidth(80)

        target_layout.addWidget(self.target_doc_edit)
        target_layout.addWidget(self.target_browse_btn)
        target_layout.addWidget(self.target_batch_btn)
        layout.addLayout(target_layout)

        # 目标文档列表（用于批量处理）
        self.target_doc_list = QListWidget()
        self.target_doc_list.setMaximumHeight(100)
        self.target_doc_list.setVisible(False)
        self.target_doc_list.setStyleSheet("""
            QListWidget {
                border: 1px solid #ccc;
                border-radius: 4px;
                background-color: #f9f9f9;
            }
            QListWidget::item {
                padding: 3px;
                border-bottom: 1px solid #eee;
            }
        """)
        layout.addWidget(self.target_doc_list)

        parent_layout.addWidget(group)

    def create_document_selection_area(self, parent_layout):
        """创建文档选择区域"""
        # 文档选择标题和控制按钮
        doc_header_layout = QHBoxLayout()
        doc_header_layout.addWidget(QLabel("源文档选择:"))
        doc_header_layout.addStretch()

        # 文档计数标签
        self.doc_count_label = QLabel("已选择 0/0 个文档")
        self.doc_count_label.setStyleSheet("color: #666; font-size: 12px;")
        doc_header_layout.addWidget(self.doc_count_label)

        # 全选/全不选按钮
        self.select_all_btn = QPushButton("全选")
        self.select_all_btn.setFixedWidth(60)
        self.select_all_btn.setEnabled(False)
        doc_header_layout.addWidget(self.select_all_btn)

        self.select_none_btn = QPushButton("全不选")
        self.select_none_btn.setFixedWidth(60)
        self.select_none_btn.setEnabled(False)
        doc_header_layout.addWidget(self.select_none_btn)

        parent_layout.addLayout(doc_header_layout)

        # 文档列表
        self.document_list = QListWidget()
        self.document_list.setMaximumHeight(150)
        self.document_list.setStyleSheet("""
            QListWidget {
                border: 1px solid #ccc;
                border-radius: 4px;
                background-color: #f9f9f9;
            }
            QListWidget::item {
                padding: 5px;
                border-bottom: 1px solid #eee;
            }
            QListWidget::item:hover {
                background-color: #e6f3ff;
            }
        """)
        parent_layout.addWidget(self.document_list)
    
    def create_operation_buttons_group(self, parent_layout):
        """创建操作按钮组"""
        group = QGroupBox("操作")
        group.setFont(QFont("Microsoft YaHei", 10, QFont.Bold))
        layout = QHBoxLayout(group)
        
        self.preview_btn = QPushButton("预览匹配关系")
        self.preview_btn.setFixedHeight(40)
        self.preview_btn.setEnabled(False)
        
        self.start_btn = QPushButton("开始处理")
        self.start_btn.setFixedHeight(40)
        self.start_btn.setEnabled(False)
        
        self.stop_btn = QPushButton("停止处理")
        self.stop_btn.setFixedHeight(40)
        self.stop_btn.setEnabled(False)
        
        layout.addWidget(self.preview_btn)
        layout.addWidget(self.start_btn)
        layout.addWidget(self.stop_btn)
        layout.addStretch()
        
        parent_layout.addWidget(group)
    
    def create_progress_group(self, parent_layout):
        """创建进度组"""
        group = QGroupBox("处理进度")
        group.setFont(QFont("Microsoft YaHei", 10, QFont.Bold))
        layout = QVBoxLayout(group)
        
        # 进度条
        self.progress_bar = QProgressBar()
        self.progress_bar.setFixedHeight(25)
        self.progress_bar.setVisible(False)
        layout.addWidget(self.progress_bar)
        
        # 进度标签
        self.progress_label = QLabel("准备就绪")
        self.progress_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.progress_label)
        
        parent_layout.addWidget(group)
    
    def create_log_group(self, parent_layout):
        """创建日志组"""
        group = QGroupBox("处理日志")
        group.setFont(QFont("Microsoft YaHei", 10, QFont.Bold))
        layout = QVBoxLayout(group)
        
        self.log_text = QTextEdit()
        self.log_text.setMaximumHeight(200)
        self.log_text.setReadOnly(True)
        layout.addWidget(self.log_text)
        
        parent_layout.addWidget(group)
    
    def create_status_bar(self):
        """创建状态栏"""
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("准备就绪")
    
    def create_copyright_label(self, parent_layout):
        """创建版权信息标签"""
        copyright_label = QLabel(COPYRIGHT_INFO)
        copyright_label.setAlignment(Qt.AlignLeft | Qt.AlignBottom)
        copyright_label.setStyleSheet("color: #666666; font-size: 10px;")
        parent_layout.addWidget(copyright_label)
    
    def setup_connections(self):
        """设置信号连接"""
        self.source_browse_btn.clicked.connect(self.browse_source_folder)
        self.target_browse_btn.clicked.connect(self.browse_target_document)
        self.target_batch_btn.clicked.connect(self.browse_target_documents_batch)
        self.preview_btn.clicked.connect(self.preview_matching)
        self.start_btn.clicked.connect(self.start_processing)
        self.stop_btn.clicked.connect(self.stop_processing)

        # 文档选择相关
        self.select_all_btn.clicked.connect(self.select_all_documents)
        self.select_none_btn.clicked.connect(self.select_none_documents)

        # 文本框变化时检查按钮状态
        self.source_folder_edit.textChanged.connect(self.check_button_states)
        self.target_doc_edit.textChanged.connect(self.check_button_states)
        self.source_folder_edit.textChanged.connect(self.load_source_documents)
    
    def load_styles(self):
        """加载样式"""
        # 设置背景图片
        self.set_background_image()
        
        # 设置按钮样式
        button_style = """
        QPushButton {
            background-color: #4CAF50;
            border: none;
            color: white;
            padding: 8px 16px;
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
        QPushButton:disabled {
            background-color: #cccccc;
            color: #666666;
        }
        """
        
        self.preview_btn.setStyleSheet(button_style)
        self.start_btn.setStyleSheet(button_style)
        self.stop_btn.setStyleSheet(button_style.replace("#4CAF50", "#f44336").replace("#45a049", "#da190b").replace("#3d8b40", "#b71c1c"))
        self.source_browse_btn.setStyleSheet(button_style.replace("#4CAF50", "#2196F3").replace("#45a049", "#1976D2").replace("#3d8b40", "#1565C0"))
        self.target_browse_btn.setStyleSheet(button_style.replace("#4CAF50", "#2196F3").replace("#45a049", "#1976D2").replace("#3d8b40", "#1565C0"))
    
    def set_background_image(self):
        """设置背景图片"""
        bg_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))),
                              'WordToWord', 'BackgroundImage', '00006-1155431150.png')
        if os.path.exists(bg_path):
            palette = QPalette()
            pixmap = QPixmap(bg_path)
            palette.setBrush(QPalette.Background, QBrush(pixmap))
            self.setPalette(palette)

    def browse_source_folder(self):
        """浏览源文件夹"""
        folder = QFileDialog.getExistingDirectory(self, "选择源文件夹", "")
        if folder:
            self.source_folder_edit.setText(folder)
            self.log_message(f"选择源文件夹: {folder}")

    def browse_target_document(self):
        """浏览目标文档"""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "选择目标Word文档", "", "Word文档 (*.docx);;所有文件 (*)")
        if file_path:
            self.target_doc_edit.setText(file_path)
            self.target_doc_list.setVisible(False)
            self.log_message(f"选择目标文档: {file_path}")

    def browse_target_documents_batch(self):
        """批量选择目标文档"""
        file_paths, _ = QFileDialog.getOpenFileNames(
            self, "批量选择目标Word文档", "", "Word文档 (*.docx);;所有文件 (*)")
        if file_paths:
            # 清空单个文档选择
            self.target_doc_edit.clear()

            # 显示批量文档列表
            self.target_doc_list.clear()
            self.target_doc_list.setVisible(True)

            for file_path in file_paths:
                item = QListWidgetItem(file_path)
                self.target_doc_list.addItem(item)

            self.log_message(f"选择了 {len(file_paths)} 个目标文档进行批量处理")

    def get_target_documents(self):
        """获取目标文档列表"""
        if self.target_doc_list.isVisible() and self.target_doc_list.count() > 0:
            # 批量模式
            target_docs = []
            for i in range(self.target_doc_list.count()):
                item = self.target_doc_list.item(i)
                target_docs.append(item.text())
            return target_docs
        else:
            # 单个文档模式
            single_doc = self.target_doc_edit.text().strip()
            return [single_doc] if single_doc else []

    def load_source_documents(self):
        """加载源文件夹中的Word文档"""
        folder = self.source_folder_edit.text().strip()
        if not folder or not os.path.exists(folder):
            self.document_list.clear()
            self.update_document_count()
            self.select_all_btn.setEnabled(False)
            self.select_none_btn.setEnabled(False)
            return

        try:
            # 扫描文件夹中的Word文档
            word_files = []
            for file_name in os.listdir(folder):
                if file_name.lower().endswith('.docx') and not file_name.startswith('~$'):
                    word_files.append(file_name)

            # 清空列表并添加文档
            self.document_list.clear()
            for file_name in sorted(word_files):
                item = QListWidgetItem()
                checkbox = QCheckBox(file_name)
                checkbox.setChecked(True)  # 默认全选
                checkbox.stateChanged.connect(self.update_document_count)

                self.document_list.addItem(item)
                self.document_list.setItemWidget(item, checkbox)

            # 更新按钮状态和计数
            has_docs = len(word_files) > 0
            self.select_all_btn.setEnabled(has_docs)
            self.select_none_btn.setEnabled(has_docs)
            self.update_document_count()

            if has_docs:
                self.log_message(f"找到 {len(word_files)} 个Word文档")
            else:
                self.log_message("文件夹中没有找到Word文档")

        except Exception as e:
            logger.error(f"加载源文档失败: {str(e)}")
            QMessageBox.warning(self, "错误", f"加载源文档失败: {str(e)}")

    def select_all_documents(self):
        """全选文档"""
        for i in range(self.document_list.count()):
            item = self.document_list.item(i)
            checkbox = self.document_list.itemWidget(item)
            if checkbox:
                checkbox.setChecked(True)

    def select_none_documents(self):
        """全不选文档"""
        for i in range(self.document_list.count()):
            item = self.document_list.item(i)
            checkbox = self.document_list.itemWidget(item)
            if checkbox:
                checkbox.setChecked(False)

    def update_document_count(self):
        """更新文档计数显示"""
        total_count = self.document_list.count()
        selected_count = 0

        for i in range(total_count):
            item = self.document_list.item(i)
            checkbox = self.document_list.itemWidget(item)
            if checkbox and checkbox.isChecked():
                selected_count += 1

        self.doc_count_label.setText(f"已选择 {selected_count}/{total_count} 个文档")

        # 更新预览和开始按钮状态
        self.check_button_states()

    def get_selected_documents(self):
        """获取选中的文档列表"""
        selected_docs = []
        for i in range(self.document_list.count()):
            item = self.document_list.item(i)
            checkbox = self.document_list.itemWidget(item)
            if checkbox and checkbox.isChecked():
                selected_docs.append(checkbox.text())
        return selected_docs

    def check_button_states(self):
        """检查按钮状态"""
        source_valid = bool(self.source_folder_edit.text().strip())
        target_docs = self.get_target_documents()
        target_valid = len(target_docs) > 0 and all(doc.strip() for doc in target_docs)
        has_selected_docs = len(self.get_selected_documents()) > 0

        self.preview_btn.setEnabled(source_valid and target_valid and has_selected_docs)
        # start_btn的状态在预览后设置

    def preview_matching(self):
        """预览匹配关系"""
        source_folder = self.source_folder_edit.text().strip()
        target_docs = self.get_target_documents()
        selected_docs = self.get_selected_documents()

        if not source_folder or not target_docs:
            QMessageBox.warning(self, "警告", "请先选择源文件夹和目标文档")
            return

        if not selected_docs:
            QMessageBox.warning(self, "警告", "请至少选择一个源文档")
            return

        try:
            self.log_message("开始预览匹配关系...")
            self.status_bar.showMessage("正在分析文档...")

            # 设置处理器
            if not self.processor.set_source_folder(source_folder):
                QMessageBox.critical(self, "错误", "无法访问源文件夹或文件夹中没有Word文档")
                return

            # 使用第一个目标文档进行预览分析
            first_target_doc = target_docs[0]
            if not self.processor.set_target_document(first_target_doc):
                QMessageBox.critical(self, "错误", f"无法访问目标文档: {first_target_doc}")
                return

            # 设置选中的文档
            self.processor.set_selected_documents(selected_docs)

            # 分析场景
            scenario_type = self.processor.analyze_scenario()

            # 获取预览信息
            self.preview_info = self.processor.get_preview_info()

            # 添加批量处理信息
            self.preview_info['target_documents'] = target_docs
            self.preview_info['is_batch_mode'] = len(target_docs) > 1

            if self.preview_info['preview_ready']:
                # 检查是否有缺失的标题
                if self.preview_info.get('has_missing_titles', False):
                    missing_titles = self.preview_info.get('missing_titles', {})
                    if not self.confirm_missing_titles(missing_titles):
                        self.log_message("用户取消了标题创建，预览中止")
                        self.status_bar.showMessage("预览已取消")
                        self.start_btn.setEnabled(False)
                        self.preview_info = None
                        return

                self.show_preview_dialog()
                self.start_btn.setEnabled(True)

                if len(target_docs) > 1:
                    self.log_message(f"预览完成，将处理 {len(selected_docs)} 个源文档到 {len(target_docs)} 个目标文档")
                else:
                    self.log_message(f"预览完成，将处理 {len(selected_docs)} 个选中文档")
            else:
                QMessageBox.warning(self, "警告", "无法生成预览信息，请检查文件和文档")

            self.status_bar.showMessage("预览完成")

        except Exception as e:
            error_msg = f"预览时发生错误: {str(e)}"
            logger.error(error_msg)
            QMessageBox.critical(self, "错误", error_msg)
            self.status_bar.showMessage("预览失败")

    def confirm_missing_titles(self, missing_titles_info):
        """确认缺失标题创建"""
        try:
            # 添加调试信息
            logger.debug(f"确认缺失标题，数据类型: {type(missing_titles_info)}")
            logger.debug(f"缺失标题数据: {missing_titles_info}")

            # 确保数据是字典类型
            if not isinstance(missing_titles_info, dict):
                logger.error(f"缺失标题信息应该是字典类型，但收到: {type(missing_titles_info)}")
                return False

            from .dialogs.title_missing_dialog import show_title_missing_dialog
            return show_title_missing_dialog(missing_titles_info, self)

        except Exception as e:
            logger.error(f"确认缺失标题时发生错误: {str(e)}")
            return False

    def show_preview_dialog(self):
        """显示预览对话框"""
        from .dialogs.preview_dialog import PreviewDialog
        dialog = PreviewDialog(self.preview_info, self)
        dialog.exec_()

    def start_processing(self):
        """开始处理"""
        if not self.preview_info or not self.preview_info['preview_ready']:
            QMessageBox.warning(self, "警告", "请先预览匹配关系")
            return

        # 获取目标文档列表
        target_docs = self.preview_info.get('target_documents', [])
        is_batch_mode = self.preview_info.get('is_batch_mode', False)

        # 确认对话框
        if is_batch_mode:
            confirm_msg = f"即将处理 {self.preview_info['file_count']} 个源文档到 {len(target_docs)} 个目标文档，是否继续？"
        else:
            confirm_msg = f"即将处理 {self.preview_info['file_count']} 个文档，是否继续？"

        reply = QMessageBox.question(
            self, "确认处理",
            confirm_msg,
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )

        if reply != QMessageBox.Yes:
            return

        # 开始处理
        self.set_processing_state(True)
        if is_batch_mode:
            self.log_message(f"开始批量处理文档到 {len(target_docs)} 个目标文档...")
        else:
            self.log_message("开始批量处理文档...")

        # 创建并启动处理线程
        self.processing_thread = ProcessingThread(self.processor, target_docs)
        self.processing_thread.progress_updated.connect(self.update_progress)
        self.processing_thread.status_updated.connect(self.update_status)
        self.processing_thread.processing_finished.connect(self.processing_finished)
        self.processing_thread.start()

    def stop_processing(self):
        """停止处理（协作式：在当前文件处理完后安全停止，不强制终止线程）"""
        if self.processing_thread and self.processing_thread.isRunning():
            self.processing_thread.request_stop()
            self.stop_btn.setEnabled(False)
            self.log_message("正在停止处理，等待当前文件完成后结束...")
            self.status_bar.showMessage("正在停止处理...")

    def set_processing_state(self, processing: bool):
        """设置处理状态"""
        self.preview_btn.setEnabled(not processing)
        self.start_btn.setEnabled(not processing)
        self.stop_btn.setEnabled(processing)
        self.source_browse_btn.setEnabled(not processing)
        self.target_browse_btn.setEnabled(not processing)

        if processing:
            self.progress_bar.setVisible(True)
            self.progress_bar.setValue(0)
        else:
            self.progress_bar.setVisible(False)

    def update_progress(self, current: int, total: int, message: str):
        """更新进度"""
        if total > 0:
            progress = int((current / total) * 100)
            self.progress_bar.setValue(progress)

        self.progress_label.setText(f"{message} ({current}/{total})")
        self.log_message(f"[{current}/{total}] {message}")

    def update_status(self, message: str):
        """更新状态"""
        self.status_bar.showMessage(message)
        self.log_message(message)

    def processing_finished(self, results: dict):
        """处理完成"""
        self.set_processing_state(False)

        if results.get('error_message') == '用户已停止处理':
            self.status_bar.showMessage("处理已停止")
            self.log_message("用户已停止处理，目标文档未保存")
            return

        # 显示结果
        self.show_results_dialog(results)

        # 更新状态
        if results.get('processing_success', False):
            self.status_bar.showMessage("处理完成")

            if results.get('is_batch_mode', False):
                # 批量模式
                total_targets = results.get('total_targets', 0)
                self.log_message(f"批量处理完成！处理了 {total_targets} 个目标文档")
                self.log_message(f"总计 - 成功: {results['success_count']}, 失败: {results['failed_count']}, 跳过: {results['skipped_count']}")
            else:
                # 单个模式
                self.log_message(f"处理完成！成功: {results['success_count']}, 失败: {results['failed_count']}, 跳过: {results['skipped_count']}")
        else:
            self.status_bar.showMessage("处理失败")
            self.log_message(f"处理失败: {results.get('error_message', '未知错误')}")

    def show_results_dialog(self, results: dict):
        """显示结果对话框"""
        from .dialogs.results_dialog import ResultsDialog
        dialog = ResultsDialog(results, self)
        dialog.exec_()

    def log_message(self, message: str):
        """记录日志消息"""
        from datetime import datetime
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_text.append(f"[{timestamp}] {message}")

        # 自动滚动到底部
        scrollbar = self.log_text.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())

    def closeEvent(self, event):
        """窗口关闭事件"""
        if self.processing_thread and self.processing_thread.isRunning():
            reply = QMessageBox.question(
                self, "确认退出",
                "正在处理文档，确定要退出吗？",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No
            )

            if reply == QMessageBox.Yes:
                self.processing_thread.request_stop()
                if not self.processing_thread.wait(5000):
                    QMessageBox.information(self, "正在停止", "当前文件仍在处理中，请稍候再关闭窗口。")
                    event.ignore()
                    return
                event.accept()
            else:
                event.ignore()
        else:
            event.accept()

        logger.info("主窗口已关闭")
