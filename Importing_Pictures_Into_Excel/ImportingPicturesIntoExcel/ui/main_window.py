"""
主UI窗口模块
实现图片导入Excel应用程序的主界面
"""

import os
import sys
from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QLineEdit, QPushButton, QProgressBar, QComboBox,
    QCheckBox, QRadioButton, QButtonGroup, QSpinBox, QDoubleSpinBox,
    QFileDialog, QStatusBar, QGroupBox, QFrame, QSizePolicy, QApplication,
    QScrollArea
)
from PyQt5.QtCore import Qt, QThread, pyqtSignal, QTimer
from PyQt5.QtGui import QPixmap, QPainter, QIcon, QFont, QPalette, QBrush

from ..config.constants import *
from ..utils.logger import get_logger
from ..dialogs.message_dialogs import MessageDialogs, show_help_dialog
from ..core.image_processor import ImageProcessor
from ..core.excel_processor import ExcelProcessor
from .styles import StyleManager


class ProcessingWorker(QThread):
    """处理工作线程"""
    progress_updated = pyqtSignal(int)
    status_updated = pyqtSignal(str)
    progress_text_updated = pyqtSignal(str)  # 新增信号，用于传递文本进度
    finished = pyqtSignal(bool, str)
    
    def __init__(self, config):
        super().__init__()
        self.config = config
        self.image_processor = ImageProcessor()
        self.excel_processor = ExcelProcessor()
        self.logger = get_logger()
    
    def run(self):
        """执行处理流程"""
        try:
            # 根据配置决定是否跳过图片处理
            if not self.config.get("image_processing_skipped", False):
                self.status_updated.emit("正在处理图片...")
                
                # 定义图片处理的回调
                def image_progress_callback(current, total, percentage):
                    self.progress_updated.emit(percentage // 2) # 图片处理占总进度的0-50%
                    self.progress_text_updated.emit(f"{current}/{total}")

                # 正常处理图片
                self.image_processor.process_images(
                    input_folder=self.config["input_folder"],
                    output_folder=self.config["compressed_folder"],
                    target_width=self.config["target_width"],
                    target_height=self.config["target_height"],
                    quality=self.config["image_quality"],
                    force_resize=self.config["force_resize"],
                    thread_count=self.config["thread_count"],
                    progress_callback=image_progress_callback,
                    files_to_skip=self.config.get("files_to_skip")
                )
                
                if self.image_processor.is_processing_stopped():
                    self.finished.emit(False, "处理已取消")
                    return
                
                # 图片来源是压缩后的文件夹
                image_source_folder = self.config["compressed_folder"]
            else:
                # 跳过图片处理，直接进入Excel创建
                self.status_updated.emit("图片处理已跳过，正在创建Excel...")
                self.progress_updated.emit(50)  # 手动将进度推至50%
                # *** BUG修复：当跳过处理时，图片来源必须是原始输入文件夹 ***
                image_source_folder = self.config["input_folder"]

            self.status_updated.emit("正在创建Excel文档...")
            
            # --- Excel处理部分 ---
            
            # 定义Excel创建的回调
            def excel_progress_callback(current, total, percentage):
                self.progress_updated.emit(50 + percentage // 2) # Excel创建占总进度的50-100%
                self.status_updated.emit(f"正在插入图片到Excel... ({current}/{total})")
                self.progress_text_updated.emit(f"{current}/{total}")

            # --- BUG修复: 递归收集所有图片文件夹 ---
            image_folders = {}
            input_folder = self.config["input_folder"]
            
            if os.path.exists(input_folder):
                # *** BUG修复：当跳过处理时，确保从原始输入路径构建工作表 ***
                source_for_excel = image_source_folder if self.config.get("image_processing_skipped", False) else self.config.get("compressed_folder", image_source_folder)
                self._collect_image_folders_recursively(input_folder, input_folder, source_for_excel, image_folders)
                
                # 检查根目录是否直接包含图片 (独立于子文件夹检查)
                root_images_source_path = os.path.join(source_for_excel)
                try:
                    if os.path.exists(root_images_source_path):
                        root_images = [f for f in os.listdir(root_images_source_path) 
                                       if os.path.isfile(os.path.join(root_images_source_path, f)) and 
                                       self.image_processor.is_image_file(f)]
                        if root_images:
                            # 检查输入文件夹的根目录是否真的有图片
                            input_root_images = [f for f in os.listdir(input_folder)
                                                 if os.path.isfile(os.path.join(input_folder, f)) and
                                                 self.image_processor.is_image_file(f)]
                            if input_root_images:
                                # 使用输入文件夹的名称作为工作表名
                                worksheet_name = os.path.basename(os.path.normpath(input_folder))
                                image_folders[worksheet_name] = root_images_source_path
                                self.logger.info(f"根目录包含图片，将创建工作表: '{worksheet_name}'")
                except Exception as e:
                    self.logger.warning(f"检查根目录图片时出错: {e}")

                if not image_folders:
                    self.logger.warning("未在输入目录中找到任何包含图片的文件夹。")
                    self.finished.emit(False, "未找到任何要处理的图片。")
                    return
                    
                self.logger.info(f"将为以下工作表创建Excel: {list(image_folders.keys())}")
            else:
                self.logger.error(f"输入文件夹不存在: {input_folder}")
                self.finished.emit(False, f"输入文件夹不存在: {input_folder}")
                return
            
            excel_path = self.excel_processor.create_excel_with_images(
                image_folders=image_folders,
                output_path=self.config["excel_output_folder"],
                images_per_row=self.config["images_per_row"],
                images_per_column=self.config["images_per_column"],
                layout_mode=self.config["layout_mode"],
                cell_width_cm=self.config["cell_width"],
                cell_height_cm=self.config["cell_height"],
                horizontal_spacing_cm=self.config["horizontal_spacing"],
                vertical_spacing_cm=self.config["vertical_spacing"],
                excel_name=self.config["excel_name"],
                column_width_coefficient=self.config["column_width_coefficient"],
                progress_callback=excel_progress_callback,
                stop_check=self.image_processor.is_processing_stopped
            )

            if self.image_processor.is_processing_stopped() or excel_path is None:
                self.finished.emit(False, "处理已取消")
                return

            self.progress_updated.emit(100)
            self.progress_text_updated.emit("") # 处理完成，清空文本
            self.status_updated.emit("处理完成")
            self.finished.emit(True, f"处理完成！Excel文件已保存到：{excel_path}")
            
        except Exception as e:
            self.logger.exception("处理过程中发生错误")
            self.finished.emit(False, f"处理失败：{str(e)}")
    
    def _collect_image_folders_recursively(self, current_path, base_path, image_source_folder, folders_dict):
        """
        递归地收集所有包含图片的文件夹，并生成用于Excel工作表的名称。

        Args:
            current_path (str): 当前正在扫描的目录。
            base_path (str): 用户选择的顶级输入目录，用于计算相对路径。
            image_source_folder (str): 压缩后（或原始）图片所在的根目录。
            folders_dict (dict): 用于存储结果的字典。
        """
        # 检查当前路径是否是一个目录
        if not os.path.isdir(current_path):
            return

        # 检查当前目录是否包含图片文件
        has_images = any(self.image_processor.is_image_file(f) for f in os.listdir(current_path) if os.path.isfile(os.path.join(current_path, f)))
        
        if has_images:
            # 计算工作表名称（基于相对路径）
            relative_path = os.path.relpath(current_path, base_path)
            # 只处理子文件夹，根目录的图片在主函数中单独处理
            if relative_path != ".":
                # 将路径分隔符替换为下划线，创建工作表名
                worksheet_name = relative_path.replace(os.sep, '_')
                
                # 对应的图片源文件夹路径
                source_path = os.path.join(image_source_folder, relative_path)
                
                if os.path.exists(source_path):
                    folders_dict[worksheet_name] = source_path
                else:
                    self.logger.warning(f"源文件夹不存在，跳过: {source_path}")

        # 递归扫描子文件夹
        for item in os.listdir(current_path):
            item_path = os.path.join(current_path, item)
            if os.path.isdir(item_path):
                self._collect_image_folders_recursively(item_path, base_path, image_source_folder, folders_dict)

    def stop_processing(self):
        """停止处理"""
        self.image_processor.stop_processing()


class MainWindow(QMainWindow):
    """主窗口类"""
    
    def __init__(self):
        super().__init__()
        self.logger = get_logger()
        self.image_processor = ImageProcessor()
        self.excel_processor = ExcelProcessor()
        self.processing_worker = None
        self.style_manager = StyleManager()  # 初始化样式管理器
        
        self.init_ui()
        self.setup_window_properties()
        self.center_window()
        
        # 初始化宽高比显示
        self.update_aspect_ratio()
        
        self.logger.info("主窗口初始化完成")
    
    def init_ui(self):
        """初始化UI界面"""
        # 设置中央窗口部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 主布局
        main_layout = QVBoxLayout(central_widget)
        main_layout.setSpacing(0)  # 零间距，让标题和滚动区域紧密结合
        main_layout.setContentsMargins(0, 0, 0, 0)  # 零边距
        
        # 创建应用程序标题
        self.create_app_title(main_layout)
        
        # 创建滚动区域
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        
        # 滚动区域内容widget
        scroll_content = QWidget()
        scroll_layout = QVBoxLayout(scroll_content)
        scroll_layout.setSpacing(12)  # 紧凑间距
        scroll_layout.setContentsMargins(20, 15, 20, 20)  # 紧凑边距
        
        # 创建各个组件区域
        self.create_path_section(scroll_layout)
        self.create_image_settings_section(scroll_layout)
        self.create_excel_settings_section(scroll_layout)
        self.create_advanced_settings_section(scroll_layout)
        self.create_control_section(scroll_layout)
        self.create_progress_section(scroll_layout)
        self.create_copyright_section(scroll_layout)
        
        # 设置滚动区域
        scroll_area.setWidget(scroll_content)
        main_layout.addWidget(scroll_area)
        
        # 创建状态栏
        self.create_status_bar()
        
        # 设置样式
        self.apply_styles()
    
    def create_app_title(self, main_layout):
        """创建应用程序标题"""
        # 标题容器
        title_container = QWidget()
        title_container.setFixedHeight(60)  # 固定高度
        title_container.setStyleSheet("""
            QWidget {
                background: qlineargradient(x1: 0, y1: 0, x2: 0, y2: 1, 
                                          stop: 0 #3A7BD5, stop: 1 #2C5282);
                border-bottom: 2px solid #1A365D;
            }
        """)
        
        # 标题布局
        title_layout = QHBoxLayout(title_container)
        title_layout.setContentsMargins(20, 10, 20, 10)
        
        # 应用程序标题 - 居中显示
        title_label = QLabel("图片批量导入Excel应用程序")
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet("""
            QLabel {
                color: white;
                font-size: 20px;
                font-weight: bold;
                background: transparent;
                border: none;
            }
        """)
        title_layout.addWidget(title_label)
        
        main_layout.addWidget(title_container)
    
    def create_path_section(self, main_layout):
        """创建路径设置区域"""
        path_group = QGroupBox("路径设置")
        path_group.setMinimumHeight(180)  # 紧凑布局适配
        path_layout = QGridLayout(path_group)
        
        # 紧凑布局的内边距和间距
        path_layout.setContentsMargins(15, 0, 15, 15)  # 减少顶部边距
        path_layout.setHorizontalSpacing(15)  # 紧凑水平间距
        path_layout.setVerticalSpacing(12)    # 紧凑垂直间距
        
        # 设置列宽度比例，给文本框更多空间
        path_layout.setColumnStretch(0, 0)  # 标签列固定宽度
        path_layout.setColumnStretch(1, 1)  # 文本框列可伸缩
        path_layout.setColumnStretch(2, 0)  # 按钮列固定宽度
        
        # 图片输入文件夹
        input_label = QLabel("图片输入文件夹：")
        input_label.setMinimumWidth(150)
        input_label.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)  # 左对齐
        path_layout.addWidget(input_label, 0, 0)
        
        self.input_folder_edit = QLineEdit()
        self.input_folder_edit.setPlaceholderText("请选择包含图片的文件夹")
        self.input_folder_edit.setMinimumWidth(450)
        self.input_folder_edit.setMinimumHeight(28)
        path_layout.addWidget(self.input_folder_edit, 0, 1)
        
        input_browse_btn = QPushButton("浏览")
        input_browse_btn.setFixedWidth(90)
        input_browse_btn.setMinimumHeight(28)
        input_browse_btn.clicked.connect(self.browse_input_folder)
        path_layout.addWidget(input_browse_btn, 0, 2)
        
        # Excel输出文件夹
        excel_label = QLabel("Excel输出文件夹：")
        excel_label.setMinimumWidth(150)
        excel_label.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)  # 左对齐
        path_layout.addWidget(excel_label, 1, 0)
        
        self.excel_output_folder_edit = QLineEdit()
        self.excel_output_folder_edit.setPlaceholderText("请选择Excel文件保存位置")
        self.excel_output_folder_edit.setMinimumWidth(450)
        self.excel_output_folder_edit.setMinimumHeight(28)
        path_layout.addWidget(self.excel_output_folder_edit, 1, 1)
        
        excel_browse_btn = QPushButton("浏览")
        excel_browse_btn.setFixedWidth(90)
        excel_browse_btn.setMinimumHeight(28)
        excel_browse_btn.clicked.connect(self.browse_excel_output_folder)
        path_layout.addWidget(excel_browse_btn, 1, 2)
        
        # 指定图片压缩保存路径
        self.use_compressed_path_cb = QCheckBox("指定图片压缩保存路径")
        self.use_compressed_path_cb.setMinimumWidth(150)
        self.use_compressed_path_cb.stateChanged.connect(self.toggle_compressed_path)
        path_layout.addWidget(self.use_compressed_path_cb, 2, 0)
        
        self.compressed_folder_edit = QLineEdit()
        self.compressed_folder_edit.setPlaceholderText("请选择压缩图片保存位置")
        self.compressed_folder_edit.setMinimumWidth(450)
        self.compressed_folder_edit.setMinimumHeight(28)
        self.compressed_folder_edit.setEnabled(False)
        path_layout.addWidget(self.compressed_folder_edit, 2, 1)
        
        self.compressed_browse_btn = QPushButton("浏览")
        self.compressed_browse_btn.setFixedWidth(90)
        self.compressed_browse_btn.setMinimumHeight(28)
        self.compressed_browse_btn.clicked.connect(self.browse_compressed_folder)
        self.compressed_browse_btn.setEnabled(False)
        path_layout.addWidget(self.compressed_browse_btn, 2, 2)
        
        main_layout.addWidget(path_group)
    
    def create_image_settings_section(self, main_layout):
        """创建图片设置区域"""
        image_group = QGroupBox("图片设置")
        image_group.setMinimumHeight(150)  # 紧凑布局适配
        image_layout = QGridLayout(image_group)
        
        # 紧凑布局间距
        image_layout.setHorizontalSpacing(15)
        image_layout.setVerticalSpacing(12)  # 紧凑垂直间距
        image_layout.setContentsMargins(15, 0, 15, 15)  # 减少顶部边距
        
        # 目标图片尺寸
        width_label = QLabel("目标图片宽度：")
        width_label.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        image_layout.addWidget(width_label, 0, 0)
        
        self.target_width_spin = QSpinBox()
        self.target_width_spin.setRange(1, MAX_TARGET_WIDTH)
        self.target_width_spin.setValue(DEFAULT_TARGET_WIDTH)
        self.target_width_spin.setSuffix(" px")
        self.target_width_spin.setMinimumWidth(120)
        self.target_width_spin.setMinimumHeight(28)  # 统一高度
        self.target_width_spin.setKeyboardTracking(True)  # 启用键盘追踪
        self.target_width_spin.valueChanged.connect(self.on_target_width_changed)
        image_layout.addWidget(self.target_width_spin, 0, 1)
        
        height_label = QLabel("目标图片高度：")
        height_label.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        image_layout.addWidget(height_label, 0, 2)
        
        self.target_height_spin = QSpinBox()
        self.target_height_spin.setRange(1, MAX_TARGET_HEIGHT)
        self.target_height_spin.setValue(DEFAULT_TARGET_HEIGHT)
        self.target_height_spin.setSuffix(" px")
        self.target_height_spin.setMinimumWidth(240)
        self.target_height_spin.setMinimumHeight(28)  # 统一高度
        self.target_height_spin.setKeyboardTracking(True)  # 启用键盘追踪
        self.target_height_spin.valueChanged.connect(self.on_target_height_changed)
        image_layout.addWidget(self.target_height_spin, 0, 3)
        
        # 宽高比显示
        ratio_label = QLabel("宽高比：")
        ratio_label.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        image_layout.addWidget(ratio_label, 1, 0)
        
        self.aspect_ratio_label = QLabel("4:3")
        self.aspect_ratio_label.setStyleSheet(self.style_manager.get_component_style("aspect_ratio_label"))
        image_layout.addWidget(self.aspect_ratio_label, 1, 1)
        
        # 图片质量
        quality_label = QLabel("图片压缩质量：")
        quality_label.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        image_layout.addWidget(quality_label, 1, 2)
        
        self.image_quality_combo = QComboBox()
        for quality in IMAGE_QUALITY_OPTIONS:
            self.image_quality_combo.addItem(f"{quality}%", quality)
        self.image_quality_combo.setCurrentText(f"{DEFAULT_IMAGE_QUALITY}%")
        self.image_quality_combo.setMinimumWidth(240)  # 宽度增长2倍：120px→240px
        self.image_quality_combo.setMinimumHeight(28)  # 恢复合理高度以完全显示
        image_layout.addWidget(self.image_quality_combo, 1, 3)
        
        # 强制按照目标尺寸压缩
        self.force_resize_cb = QCheckBox("强制按照目标尺寸压缩图片")
        self.force_resize_cb.setToolTip("勾选后将强制调整到目标尺寸，可能改变图片比例")
        image_layout.addWidget(self.force_resize_cb, 2, 0, 1, 2)
        
        # 支持的图片格式
        format_label = QLabel("图片格式：")
        format_label.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        image_layout.addWidget(format_label, 2, 2)
        
        self.image_format_combo = QComboBox()
        for format_name, format_ext in SUPPORTED_IMAGE_FORMATS:
            self.image_format_combo.addItem(format_name, format_ext)
        self.image_format_combo.setMinimumWidth(280)  # 宽度增长2倍：140px→280px
        self.image_format_combo.setMinimumHeight(28)  # 恢复合理高度以完全显示
        image_layout.addWidget(self.image_format_combo, 2, 3)
        
        main_layout.addWidget(image_group)
    
    def create_excel_settings_section(self, main_layout):
        """创建Excel设置区域"""
        excel_group = QGroupBox("Excel设置")
        excel_group.setMinimumHeight(240)  # 调整高度适应同行布局
        excel_layout = QGridLayout(excel_group)
        
        # 紧凑布局间距
        excel_layout.setHorizontalSpacing(15)
        excel_layout.setVerticalSpacing(12)  # 紧凑垂直间距
        excel_layout.setContentsMargins(15, 0, 15, 15)  # 减少顶部边距
        
        # *** 关键：设置列宽比例，确保左右对称 ***
        excel_layout.setColumnStretch(0, 0)  # 标签列固定宽度
        excel_layout.setColumnStretch(1, 1)  # 左侧输入框列可伸缩
        excel_layout.setColumnStretch(2, 0)  # 标签列固定宽度  
        excel_layout.setColumnStretch(3, 1)  # 右侧输入框列可伸缩，与左侧一致
        
        # 插入模式选择
        layout_label = QLabel("插入模式：")
        layout_label.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        excel_layout.addWidget(layout_label, 0, 0)
        
        self.layout_button_group = QButtonGroup()
        self.row_layout_rb = QRadioButton("按行插入")
        self.row_layout_rb.setChecked(True)
        self.column_layout_rb = QRadioButton("按列插入")
        
        self.layout_button_group.addButton(self.row_layout_rb)
        self.layout_button_group.addButton(self.column_layout_rb)
        
        # 连接单选框信号到切换函数
        self.row_layout_rb.toggled.connect(self.toggle_layout_mode)
        self.column_layout_rb.toggled.connect(self.toggle_layout_mode)
        
        # 分别放置单选框到对应的列，与下方输入框对齐
        excel_layout.addWidget(self.row_layout_rb, 0, 1)    # 与"每行图片数量"输入框对齐
        excel_layout.addWidget(self.column_layout_rb, 0, 3)  # 与"每列图片数量"输入框对齐
        
        # 每行/每列图片数量
        self.row_label = QLabel("每行图片数量：")
        self.row_label.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        excel_layout.addWidget(self.row_label, 1, 0)
        
        self.images_per_row_spin = QSpinBox()
        self.images_per_row_spin.setRange(1, MAX_IMAGES_PER_ROW)
        self.images_per_row_spin.setValue(DEFAULT_IMAGES_PER_ROW)
        self.images_per_row_spin.setMinimumWidth(180)  # 统一宽度
        self.images_per_row_spin.setMinimumHeight(28)
        excel_layout.addWidget(self.images_per_row_spin, 1, 1)
        
        self.column_label = QLabel("每列图片数量：")
        self.column_label.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        excel_layout.addWidget(self.column_label, 1, 2)
        
        self.images_per_column_spin = QSpinBox()
        self.images_per_column_spin.setRange(1, MAX_IMAGES_PER_COLUMN)
        self.images_per_column_spin.setValue(DEFAULT_IMAGES_PER_COLUMN)
        self.images_per_column_spin.setMinimumWidth(180)  # 统一宽度
        self.images_per_column_spin.setMinimumHeight(28)
        # 默认按行插入，所以禁用每列图片数量
        self.images_per_column_spin.setEnabled(False)
        excel_layout.addWidget(self.images_per_column_spin, 1, 3)
        
        # Excel中图片尺寸
        cell_width_label = QLabel("插入图片宽度：")
        cell_width_label.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        excel_layout.addWidget(cell_width_label, 2, 0)
        
        self.cell_width_spin = QDoubleSpinBox()
        self.cell_width_spin.setRange(0.1, MAX_CELL_IMAGE_WIDTH)
        self.cell_width_spin.setValue(DEFAULT_CELL_IMAGE_WIDTH)
        self.cell_width_spin.setSuffix(" cm")
        self.cell_width_spin.setDecimals(2)
        self.cell_width_spin.setMinimumWidth(180)  # 统一宽度
        self.cell_width_spin.setMinimumHeight(28)
        excel_layout.addWidget(self.cell_width_spin, 2, 1)
        
        cell_height_label = QLabel("插入图片高度：")
        cell_height_label.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        excel_layout.addWidget(cell_height_label, 2, 2)
        
        self.cell_height_spin = QDoubleSpinBox()
        self.cell_height_spin.setRange(0.1, MAX_CELL_IMAGE_HEIGHT)
        self.cell_height_spin.setValue(DEFAULT_CELL_IMAGE_HEIGHT)
        self.cell_height_spin.setSuffix(" cm")
        self.cell_height_spin.setDecimals(2)
        self.cell_height_spin.setMinimumWidth(180)  # 统一宽度
        self.cell_height_spin.setMinimumHeight(28)
        excel_layout.addWidget(self.cell_height_spin, 2, 3)
        
        # *** 新增：图片间距控制 ***
        h_spacing_label = QLabel("图片水平间距：")
        h_spacing_label.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        h_spacing_label.setToolTip("控制图片之间的水平间距，避免重叠")
        excel_layout.addWidget(h_spacing_label, 3, 0)
        
        self.horizontal_spacing_spin = QDoubleSpinBox()
        self.horizontal_spacing_spin.setRange(0.0, MAX_IMAGE_SPACING)
        self.horizontal_spacing_spin.setValue(DEFAULT_IMAGE_SPACING_HORIZONTAL)
        self.horizontal_spacing_spin.setSuffix(" cm")
        self.horizontal_spacing_spin.setDecimals(2)
        self.horizontal_spacing_spin.setSingleStep(0.1)
        self.horizontal_spacing_spin.setToolTip("图片之间的水平间距（厘米）")
        self.horizontal_spacing_spin.setMinimumWidth(180)  # 统一宽度
        self.horizontal_spacing_spin.setMinimumHeight(28)
        excel_layout.addWidget(self.horizontal_spacing_spin, 3, 1)
        
        v_spacing_label = QLabel("图片垂直间距：")
        v_spacing_label.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        v_spacing_label.setToolTip("控制图片之间的垂直间距，避免重叠")
        excel_layout.addWidget(v_spacing_label, 3, 2)
        
        self.vertical_spacing_spin = QDoubleSpinBox()
        self.vertical_spacing_spin.setRange(0.0, MAX_IMAGE_SPACING)
        self.vertical_spacing_spin.setValue(DEFAULT_IMAGE_SPACING_VERTICAL)
        self.vertical_spacing_spin.setSuffix(" cm")
        self.vertical_spacing_spin.setDecimals(2)
        self.vertical_spacing_spin.setSingleStep(0.1)
        self.vertical_spacing_spin.setToolTip("图片之间的垂直间距（厘米）")
        self.vertical_spacing_spin.setMinimumWidth(180)  # 统一宽度
        self.vertical_spacing_spin.setMinimumHeight(28)
        excel_layout.addWidget(self.vertical_spacing_spin, 3, 3)
        
        # *** 新增：定义Excel名称和列宽转换系数（同一行显示） ***
        excel_name_label = QLabel("定义Excel名称：")
        excel_name_label.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        excel_name_label.setToolTip("设置生成的Excel文件名称（不含扩展名）")
        excel_layout.addWidget(excel_name_label, 4, 0)
        
        self.excel_name_edit = QLineEdit()
        self.excel_name_edit.setText(DEFAULT_EXCEL_NAME)
        self.excel_name_edit.setPlaceholderText("请输入Excel文件名称")
        self.excel_name_edit.setToolTip("Excel文件名称（不含.xlsx扩展名）")
        self.excel_name_edit.setMinimumWidth(180)  # 统一宽度
        self.excel_name_edit.setMinimumHeight(28)
        excel_layout.addWidget(self.excel_name_edit, 4, 1)
        
        coefficient_label = QLabel("列宽转换系数：")
        coefficient_label.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        coefficient_label.setToolTip("调整Excel列宽转换系数，控制图片间距精度")
        excel_layout.addWidget(coefficient_label, 4, 2)
        
        self.column_width_coefficient_spin = QDoubleSpinBox()
        self.column_width_coefficient_spin.setRange(MIN_COLUMN_WIDTH_COEFFICIENT, MAX_COLUMN_WIDTH_COEFFICIENT)
        self.column_width_coefficient_spin.setValue(DEFAULT_COLUMN_WIDTH_COEFFICIENT)
        self.column_width_coefficient_spin.setDecimals(1)
        self.column_width_coefficient_spin.setSingleStep(0.5)
        self.column_width_coefficient_spin.setToolTip("列宽转换系数，影响图片水平间距效果")
        self.column_width_coefficient_spin.setMinimumWidth(180)  # 统一宽度
        self.column_width_coefficient_spin.setMinimumHeight(28)
        excel_layout.addWidget(self.column_width_coefficient_spin, 4, 3)
        
        main_layout.addWidget(excel_group)
    
    def create_advanced_settings_section(self, main_layout):
        """创建高级设置区域"""
        advanced_group = QGroupBox("高级设置")
        advanced_group.setMinimumHeight(100)  # 紧凑布局适配
        advanced_layout = QHBoxLayout(advanced_group)
        
        # 紧凑布局间距和边距
        advanced_layout.setSpacing(15)
        advanced_layout.setContentsMargins(15, 0, 15, 15)  # 减少顶部边距
        
        # 处理线程数
        thread_label = QLabel("处理线程数：")
        thread_label.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        advanced_layout.addWidget(thread_label)
        
        self.thread_count_combo = QComboBox()
        for count in THREAD_COUNT_OPTIONS:
            self.thread_count_combo.addItem(f"{count} 线程", count)
        self.thread_count_combo.setCurrentText(f"{DEFAULT_THREAD_COUNT} 线程")
        self.thread_count_combo.setMinimumWidth(260)  # 宽度增长2倍：130px→260px
        self.thread_count_combo.setMinimumHeight(28)  # 恢复合理高度以完全显示
        advanced_layout.addWidget(self.thread_count_combo)
        
        advanced_layout.addStretch()
        
        # Help按钮 - 移动到高级设置区域
        self.help_btn = QPushButton("Help")
        self.help_btn.setFixedSize(80, 35)
        self.help_btn.clicked.connect(self.show_help)
        advanced_layout.addWidget(self.help_btn)
        
        main_layout.addWidget(advanced_group)
    
    def create_control_section(self, main_layout):
        """创建控制按钮区域"""
        control_layout = QHBoxLayout()
        
        # 居中显示开始和停止按钮
        control_layout.addStretch()
        
        # 开始处理按钮
        self.start_btn = QPushButton("开始处理")
        self.start_btn.setFixedSize(120, 35)
        self.start_btn.clicked.connect(self.start_processing)
        control_layout.addWidget(self.start_btn)
        
        # 停止处理按钮
        self.stop_btn = QPushButton("停止处理")
        self.stop_btn.setFixedSize(120, 35)
        self.stop_btn.clicked.connect(self.stop_processing)
        self.stop_btn.setEnabled(False)
        control_layout.addWidget(self.stop_btn)
        
        control_layout.addStretch()
        
        main_layout.addLayout(control_layout)
    
    def create_progress_section(self, main_layout):
        """创建进度显示区域"""
        progress_group = QGroupBox("处理进度")
        progress_group.setMinimumHeight(80)  # 紧凑布局适配
        progress_layout = QVBoxLayout(progress_group)
        progress_layout.setContentsMargins(15, 0, 15, 15)  # 减少顶部边距

        # 使用水平布局来放置进度条和文本
        progress_bar_layout = QHBoxLayout()
        
        # 进度条
        self.progress_bar = QProgressBar()
        self.progress_bar.setTextVisible(True)
        self.progress_bar.setFormat("%p%")
        self.progress_bar.setMinimumHeight(25)
        progress_bar_layout.addWidget(self.progress_bar)

        # 新增：进度文本标签
        self.progress_text_label = QLabel("")
        self.progress_text_label.setMinimumWidth(100)
        self.progress_text_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        progress_bar_layout.addWidget(self.progress_text_label)

        progress_layout.addLayout(progress_bar_layout)
        main_layout.addWidget(progress_group)
    
    def create_copyright_section(self, main_layout):
        """创建版权信息区域"""
        copyright_label = QLabel(COPYRIGHT_INFO)
        copyright_label.setAlignment(Qt.AlignLeft | Qt.AlignBottom)
        copyright_label.setStyleSheet("color: #666666; font-size: 10pt;")
        main_layout.addWidget(copyright_label)
    
    def create_status_bar(self):
        """创建状态栏"""
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("就绪")

        # 新增：在状态栏右侧添加永久性的进度文本标签
        self.status_bar_progress_label = QLabel("")
        self.status_bar_progress_label.setMinimumWidth(120)
        self.status_bar_progress_label.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        self.status_bar.addPermanentWidget(self.status_bar_progress_label)
    
    def setup_window_properties(self):
        """设置窗口属性"""
        # 设置窗口标题，包含版本号
        window_title = f"{APP_NAME} v{APP_VERSION}"
        self.setWindowTitle(window_title)
        self.setMinimumSize(WINDOW_MIN_WIDTH, WINDOW_MIN_HEIGHT)
        self.resize(WINDOW_WIDTH, WINDOW_HEIGHT)
        
        # 设置窗口图标
        try:
            if os.path.exists(ICON_PATH):
                self.setWindowIcon(QIcon(ICON_PATH))
                self.logger.info(f"图标加载成功: {ICON_PATH}")
            else:
                self.logger.warning(f"图标文件未找到: {ICON_PATH}")
        except Exception as e:
            self.logger.warning(f"设置窗口图标失败: {str(e)}")
    
    def center_window(self):
        """窗口居中显示"""
        screen = QApplication.desktop().screenGeometry()
        window = self.geometry()
        x = (screen.width() - window.width()) // 2
        y = (screen.height() - window.height()) // 2
        self.move(x, y)
    
    def apply_styles(self):
        """应用CSS样式"""
        # 使用样式管理器获取完整的样式表
        complete_style = self.style_manager.get_main_window_style()
        self.setStyleSheet(complete_style)
        self.logger.debug("样式已应用到主窗口")
    
    def paintEvent(self, event):
        """绘制背景图片"""
        painter = QPainter(self)
        
        try:
            # 检查背景图片路径是否存在
            if os.path.exists(BACKGROUND_IMAGE_PATH):
                # 加载背景图片
                background = QPixmap(BACKGROUND_IMAGE_PATH)
                if not background.isNull():
                    # 缩放背景图片以适应窗口大小
                    scaled_background = background.scaled(
                        self.size(),
                        Qt.KeepAspectRatioByExpanding,
                        Qt.SmoothTransformation
                    )
                    painter.drawPixmap(0, 0, scaled_background)
                    # 只在第一次加载时记录日志，避免频繁记录
                    if not hasattr(self, '_bg_image_loaded'):
                        self.logger.info(f"背景图片加载成功: {BACKGROUND_IMAGE_PATH}")
                        self._bg_image_loaded = True
                else:
                    if not hasattr(self, '_bg_image_error_logged'):
                        self.logger.warning(f"背景图片文件无效: {BACKGROUND_IMAGE_PATH}")
                        self._bg_image_error_logged = True
            else:
                if not hasattr(self, '_bg_image_error_logged'):
                    self.logger.warning(f"背景图片文件未找到: {BACKGROUND_IMAGE_PATH}")
                    self._bg_image_error_logged = True
        except Exception as e:
            if not hasattr(self, '_bg_image_error_logged'):
                self.logger.warning(f"绘制背景图片失败: {str(e)}")
                self._bg_image_error_logged = True
        
        painter.end()
        super().paintEvent(event)
    
    # 事件处理方法
    def browse_input_folder(self):
        """浏览图片输入文件夹"""
        folder = QFileDialog.getExistingDirectory(self, "选择图片输入文件夹", "")
        if folder:
            self.input_folder_edit.setText(folder)
    
    def browse_excel_output_folder(self):
        """浏览Excel输出文件夹"""
        folder = QFileDialog.getExistingDirectory(self, "选择Excel输出文件夹", "")
        if folder:
            self.excel_output_folder_edit.setText(folder)
    
    def browse_compressed_folder(self):
        """浏览压缩图片保存文件夹"""
        folder = QFileDialog.getExistingDirectory(self, "选择压缩图片保存文件夹", "")
        if folder:
            self.compressed_folder_edit.setText(folder)
    
    def toggle_compressed_path(self, state):
        """切换压缩路径设置"""
        enabled = state == Qt.Checked
        self.compressed_folder_edit.setEnabled(enabled)
        self.compressed_browse_btn.setEnabled(enabled)
    
    def update_aspect_ratio(self):
        """更新宽高比显示"""
        width = self.target_width_spin.value()
        height = self.target_height_spin.value()
        ratio = self.excel_processor.calculate_aspect_ratio(width, height)
        self.aspect_ratio_label.setText(ratio)
    
    def toggle_layout_mode(self):
        """切换插入模式（按行/按列）"""
        if self.row_layout_rb.isChecked():
            # 按行插入：启用每行图片数量，禁用每列图片数量
            self.images_per_row_spin.setEnabled(True)
            self.images_per_column_spin.setEnabled(False)
            self.row_label.setStyleSheet(self.style_manager.get_dynamic_label_style(enabled=True))
            self.column_label.setStyleSheet(self.style_manager.get_dynamic_label_style(enabled=False))
        else:
            # 按列插入：禁用每行图片数量，启用每列图片数量
            self.images_per_row_spin.setEnabled(False)
            self.images_per_column_spin.setEnabled(True)
            self.row_label.setStyleSheet(self.style_manager.get_dynamic_label_style(enabled=False))
            self.column_label.setStyleSheet(self.style_manager.get_dynamic_label_style(enabled=True))
    
    def show_help(self):
        """显示帮助对话框"""
        show_help_dialog(self)
    
    def start_processing(self):
        """开始处理"""
        try:
            # 1. 首先验证所有输入框是否有效
            if not self.validate_inputs():
                return
            
            # 2. 收集配置参数
            config = self.collect_processing_config()
            if config is None:
                return

            # 3. 执行所有逻辑上的预检查
            if not self.run_pre_checks(config):
                self.logger.warning("预检查未通过，处理被中止。")
                return
            
            # 4. 所有检查通过，开始创建并启动处理线程
            self.processing_worker = ProcessingWorker(config)
            self.processing_worker.progress_updated.connect(self.update_progress)
            self.processing_worker.status_updated.connect(self.update_status)
            self.processing_worker.progress_text_updated.connect(self.update_progress_text)
            self.processing_worker.finished.connect(self.on_processing_finished)
            
            # 更新UI状态
            self.start_btn.setEnabled(False)
            self.stop_btn.setEnabled(True)
            self.progress_bar.setValue(0)
            self.update_progress_text("")
            self.status_bar.showMessage("正在初始化处理...")
            
            # 启动工作线程
            self.processing_worker.start()
            self.logger.info("开始处理任务")
            
        except Exception as e:
            self.logger.exception("启动处理任务时发生错误")
            MessageDialogs.show_error(self, "启动失败", f"启动处理任务时发生错误：{str(e)}")
            self.reset_processing_state()
    
    def stop_processing(self):
        """停止处理（请求后台线程协作式停止，不阻塞界面）"""
        if self.processing_worker and self.processing_worker.isRunning():
            self.processing_worker.stop_processing()
            self.stop_btn.setEnabled(False)
            self.status_bar.showMessage("正在停止处理...")

    def closeEvent(self, event):
        """关闭前等待后台线程安全结束，避免销毁运行中的 QThread"""
        if self.processing_worker and self.processing_worker.isRunning():
            self.processing_worker.stop_processing()
            if not self.processing_worker.wait(5000):
                MessageDialogs.show_warning(self, "正在停止", "后台任务正在停止，请稍候再关闭窗口。")
                event.ignore()
                return
        event.accept()
    
    def update_progress(self, value):
        """更新进度条"""
        self.progress_bar.setValue(value)
    
    def update_status(self, message):
        """更新状态信息"""
        self.status_bar.showMessage(message)
    
    def run_pre_checks(self, config):
        """运行所有前置检查"""
        self.logger.info("开始执行前置检查...")

        # 1. 文件夹结构扫描与确认
        try:
            structure_info = self.image_processor.scan_folder_structure(config["input_folder"])
            if structure_info["total_images"] == 0:
                MessageDialogs.show_warning(self, "未发现图片", "在指定的输入文件夹及其子文件夹中未找到任何支持的图片文件。")
                return False

            dialog_title = "确认文件夹结构"
            dialog_message = (
                f"共发现 {structure_info['total_images']} 张图片，分布如下：\n\n"
                f"{structure_info['structure_description']}\n\n"
                "是否继续处理？"
            )
            
            # 使用Question类型的对话框
            confirmed = MessageDialogs.show_question(self, dialog_title, dialog_message)
            if not confirmed:
                self.logger.info("用户取消了处理。")
                self.update_status("操作已取消")
                return False
        except Exception as e:
            self.logger.exception("扫描文件夹结构时出错")
            MessageDialogs.show_error(self, "扫描失败", f"扫描文件夹结构时发生错误: {e}")
            return False

        # 2. 检查图片尺寸与目标尺寸的关系
        if not config.get("image_processing_skipped", False):
            try:
                size_check_result = self.image_processor.check_image_sizes(
                    input_folder=config["input_folder"],
                    target_width=config["target_width"],
                    target_height=config["target_height"]
                )
                
                status = size_check_result["status"]
                
                if status == "empty":
                    MessageDialogs.show_warning(self, "未发现图片", "未找到任何支持的图片文件。")
                    return False
                
                elif status == "all_smaller_or_equal":
                    MessageDialogs.show_warning(self, "图片尺寸警告", 
                                                "所有图片的尺寸都小于或等于目标尺寸。\n\n"
                                                "程序不会放大图片，因此没有可处理的图片。\n"
                                                "请重新设置更小的目标尺寸。")
                    return False

                elif status == "all_equal":
                    if not MessageDialogs.show_question(self, "图片尺寸提示",
                                                        "所有图片的尺寸都等于目标尺寸。\n\n"
                                                        "图片将不会被压缩，是否直接插入Excel？"):
                        self.logger.info("用户取消了等尺寸图片的插入操作。")
                        return False
                    self.logger.info("图片尺寸与目标相同，将跳过图片文件处理步骤。")
                    config['image_processing_skipped'] = True

                elif status == "mixed":
                    if not MessageDialogs.show_skip_mixed_size_dialog(self, size_check_result["smaller_or_equal"]):
                        self.logger.info("用户选择不跳过小尺寸图片，取消处理。")
                        return False
                    config["files_to_skip"] = size_check_result["smaller_or_equal"]
                
            except Exception as e:
                self.logger.exception("检查图片尺寸时出错")
                MessageDialogs.show_error(self, "检查失败", f"检查图片尺寸时发生错误: {e}")
                return False
        
        # 3. 检查路径冲突 (仅当需要处理图片时)
        if not config.get("image_processing_skipped", False):
            if config["input_folder"] == config.get("compressed_folder"):
                if not MessageDialogs.show_path_conflict_dialog(self):
                    self.logger.info("用户取消了路径冲突操作。")
                    return False
        
        # 4. 检查是否强制调整尺寸并警告 (仅当需要处理图片且用户勾选了此项时)
        if not config.get("image_processing_skipped", False) and config["force_resize"]:
            if not MessageDialogs.show_force_resize_warning(self):
                self.logger.info("用户取消了强制调整尺寸操作。")
                return False

        self.logger.info("所有前置检查通过。")
        return True

    def validate_inputs(self):
        """验证所有用户输入是否有效"""
        # 检查图片输入文件夹
        input_folder = self.input_folder_edit.text().strip()
        if not input_folder:
            MessageDialogs.show_error(self, "输入错误", "请选择图片输入文件夹！")
            return False
        
        if not os.path.exists(input_folder):
            MessageDialogs.show_error(self, "路径错误", "图片输入文件夹不存在！")
            return False
        
        # 检查Excel输出文件夹
        excel_output_folder = self.excel_output_folder_edit.text().strip()
        if not excel_output_folder:
            MessageDialogs.show_error(self, "输入错误", "请选择Excel输出文件夹！")
            return False
        
        if not os.path.exists(excel_output_folder):
            MessageDialogs.show_error(self, "路径错误", "Excel输出文件夹不存在！")
            return False
        
        # 检查压缩图片保存路径（如果启用）
        if self.use_compressed_path_cb.isChecked():
            compressed_folder = self.compressed_folder_edit.text().strip()
            if not compressed_folder:
                MessageDialogs.show_error(self, "输入错误", "已勾选指定图片压缩保存路径，但未设置路径！")
                return False
            
            if not os.path.exists(compressed_folder):
                try:
                    os.makedirs(compressed_folder, exist_ok=True)
                except Exception as e:
                    MessageDialogs.show_error(self, "路径错误", f"无法创建压缩图片保存文件夹：{str(e)}")
                    return False
        
        return True
    
    def collect_processing_config(self):
        """收集处理配置"""
        # *** BUG修复：添加路径验证和日志记录，确保使用最新路径 ***
        input_folder = self.input_folder_edit.text().strip()
        excel_output_folder = self.excel_output_folder_edit.text().strip()
        
        # 记录当前配置的路径，用于调试
        self.logger.info(f"收集配置 - 图片输入文件夹: {input_folder}")
        self.logger.info(f"收集配置 - Excel输出文件夹: {excel_output_folder}")
        
        # 获取Excel文件名称（处理空值情况）
        excel_name = self.excel_name_edit.text().strip()
        if not excel_name:
            excel_name = DEFAULT_EXCEL_NAME
        
        config = {
            "input_folder": input_folder,
            "excel_output_folder": excel_output_folder,
            "target_width": self.target_width_spin.value(),
            "target_height": self.target_height_spin.value(),
            "image_quality": self.image_quality_combo.currentData(),
            "force_resize": self.force_resize_cb.isChecked(),
            "thread_count": self.thread_count_combo.currentData(),
            "layout_mode": "row" if self.row_layout_rb.isChecked() else "column",
            "images_per_row": self.images_per_row_spin.value(),
            "images_per_column": self.images_per_column_spin.value(),
            "cell_width": self.cell_width_spin.value(),
            "cell_height": self.cell_height_spin.value(),
            "horizontal_spacing": self.horizontal_spacing_spin.value(),
            "vertical_spacing": self.vertical_spacing_spin.value(),
            "excel_name": excel_name,  # 新增：Excel文件名称
            "column_width_coefficient": self.column_width_coefficient_spin.value(),  # 新增：列宽转换系数
        }
        
        # 记录新的配置参数
        self.logger.info(f"收集配置 - Excel文件名称: {excel_name}")
        self.logger.info(f"收集配置 - 列宽转换系数: {config['column_width_coefficient']}")
        
        # 处理压缩图片保存路径
        if self.use_compressed_path_cb.isChecked():
            compressed_folder = self.compressed_folder_edit.text().strip()
            config["compressed_folder"] = compressed_folder
            self.logger.info(f"收集配置 - 图片压缩保存路径: {compressed_folder}")
        else:
            # 如果没有指定压缩路径，询问用户是否覆盖原图
            if MessageDialogs.show_question(self, "确认操作", "没有指定图片压缩保存路径，是否要覆盖原图？"):
                config["compressed_folder"] = config["input_folder"]
                self.logger.info("收集配置 - 将覆盖原图")
            else:
                MessageDialogs.show_error(self, "操作取消", "请指定图片压缩保存路径")
                return None
        
        return config
    
    def on_processing_finished(self, success, message):
        """处理完成回调"""
        self.reset_processing_state()

        if success:
            MessageDialogs.show_info(self, "处理完成", message)
            self.logger.info(f"处理任务完成: {message}")
        elif message == "处理已取消":
            self.status_bar.showMessage("处理已停止")
            self.logger.info("处理任务已取消")
        else:
            MessageDialogs.show_error(self, "处理失败", message)
            self.logger.error(f"处理任务失败: {message}")
    
    def reset_processing_state(self):
        """重置处理状态"""
        self.start_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)
        self.progress_bar.setValue(0)
        self.status_bar.showMessage("就绪")
        self.update_progress_text("")
    
    def on_target_width_changed(self, value):
        """目标宽度变化时，更新宽高比"""
        self.logger.debug(f"目标宽度更新为: {value}")
        self.update_aspect_ratio()

    def on_target_height_changed(self, value):
        """目标高度变化时，更新宽高比"""
        self.logger.debug(f"目标高度更新为: {value}")
        self.update_aspect_ratio()

    def update_progress_text(self, text):
        """更新进度计数文本"""
        self.progress_text_label.setText(text)
        self.status_bar_progress_label.setText(text) 