# -*- coding: utf-8 -*-
"""
主窗口模块
Main Window Module

Author: MiemieY
Date: 2025.01.14

Description:
    应用程序的主窗口界面，集成所有功能
"""

import os
from typing import Optional
from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QPushButton, QLineEdit, QSpinBox, QProgressBar,
    QGroupBox, QStatusBar, QFileDialog, QApplication,
    QSizePolicy, QFrame, QCheckBox, QComboBox, QRadioButton, QButtonGroup
)
from PyQt5.QtCore import Qt, QTimer, pyqtSignal
from PyQt5.QtGui import QPixmap, QPainter, QIcon, QFont

from utils.logger import LoggerMixin
from utils.helpers import calculate_aspect_ratio, get_image_files
from core.image_processor import ImageProcessorThread
from core.crop_shapes import CropRegion
from .canvas_dialog import CanvasDialog
from .message_boxes import show_info, show_warning, show_error, show_confirm
from .styles import (
    get_complete_stylesheet, apply_button_style,
    COPYRIGHT_LABEL_STYLE, TITLE_LABEL_STYLE
)


class MainWindow(QMainWindow, LoggerMixin):
    """
    主窗口类
    图片批量裁剪应用程序的主界面
    """
    
    def __init__(self):
        super().__init__()
        
        # 设置窗口基本属性
        self.setWindowTitle("图片批量裁剪应用程序 v1.2.2")
        self.setMinimumSize(1000, 750)
        self.resize(1200, 800)
        
        # 初始化变量
        self.current_crop_region: Optional[CropRegion] = None
        self.processing_thread: Optional[ImageProcessorThread] = None
        self.background_pixmap: Optional[QPixmap] = None
        self.overwrite_confirmed = False  # 覆盖确认状态标志
        
        # 设置应用程序图标
        self.set_application_icon()
        
        # 加载背景图片
        self.load_background_image()
        
        # 设置UI
        self.setup_ui()
        self.setup_status_bar()
        self.setup_connections()
        
        # 应用样式
        self.apply_styles()
        
        # 居中显示
        self.center_window()
        
        self.log_info("主窗口初始化完成")
    
    def set_application_icon(self):
        """设置应用程序图标"""
        try:
            icon_path = os.path.join(
                os.path.dirname(os.path.dirname(__file__)), 
                'icon', '羊.png'
            )
            if os.path.exists(icon_path):
                self.setWindowIcon(QIcon(icon_path))
                self.log_info(f"成功设置应用程序图标: {icon_path}")
        except Exception as e:
            self.log_warning(f"设置应用程序图标失败: {e}")
    
    def load_background_image(self):
        """加载背景图片"""
        try:
            bg_path = os.path.join(
                os.path.dirname(os.path.dirname(__file__)),
                'BackgroundImage', '00073-3021638028.png'
            )
            if os.path.exists(bg_path):
                self.background_pixmap = QPixmap(bg_path)
                self.log_info(f"成功加载背景图片: {bg_path}")
            else:
                self.log_warning(f"背景图片不存在: {bg_path}")
        except Exception as e:
            self.log_warning(f"加载背景图片失败: {e}")
    
    def setup_ui(self):
        """设置用户界面"""
        # 创建中央widget
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 主布局
        main_layout = QVBoxLayout(central_widget)
        main_layout.setSpacing(12)
        main_layout.setContentsMargins(15, 15, 15, 15)
        
        # 标题
        title_label = QLabel("图片批量裁剪应用程序")
        title_label.setStyleSheet(TITLE_LABEL_STYLE)
        title_label.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(title_label)
        
        # 文件夹选择组
        folder_group = self.create_folder_group()
        main_layout.addWidget(folder_group)
        
        # 裁剪设置组
        crop_group = self.create_crop_settings_group()
        main_layout.addWidget(crop_group)
        
        # 进度和控制组
        progress_group = self.create_progress_group()
        main_layout.addWidget(progress_group)
        
        # 弹性空间
        main_layout.addStretch()
        
        # 版权信息
        copyright_label = QLabel("Copyright: MiemieY | 2025.06.26")
        copyright_label.setStyleSheet(COPYRIGHT_LABEL_STYLE)
        copyright_label.setAlignment(Qt.AlignLeft | Qt.AlignBottom)
        main_layout.addWidget(copyright_label)
    
    def create_folder_group(self):
        """创建文件夹选择组"""
        group = QGroupBox("文件夹设置")
        layout = QGridLayout(group)
        layout.setSpacing(8)
        layout.setContentsMargins(10, 15, 10, 10)
        
        # 输入文件夹
        layout.addWidget(QLabel("输入文件夹:"), 0, 0)
        
        self.input_folder_edit = QLineEdit()
        self.input_folder_edit.setPlaceholderText("选择包含图片的文件夹...")
        self.input_folder_edit.setMinimumHeight(30)
        layout.addWidget(self.input_folder_edit, 0, 1)
        
        self.input_browse_button = QPushButton("浏览")
        apply_button_style(self.input_browse_button, "browse")
        self.input_browse_button.setMinimumWidth(80)
        layout.addWidget(self.input_browse_button, 0, 2)
        
        # 输出文件夹
        layout.addWidget(QLabel("输出文件夹:"), 1, 0)
        
        self.output_folder_edit = QLineEdit()
        self.output_folder_edit.setPlaceholderText("选择处理后图片的保存位置...")
        self.output_folder_edit.setMinimumHeight(30)
        layout.addWidget(self.output_folder_edit, 1, 1)
        
        self.output_browse_button = QPushButton("浏览")
        apply_button_style(self.output_browse_button, "browse")
        self.output_browse_button.setMinimumWidth(80)
        layout.addWidget(self.output_browse_button, 1, 2)
        
        # 文件统计
        self.file_count_label = QLabel("图片文件: 0 个")
        self.file_count_label.setStyleSheet("QLabel { color: #95A5A6; font-style: italic; }")
        layout.addWidget(self.file_count_label, 2, 1)
        
        # 设置列拉伸比例
        layout.setColumnStretch(1, 1)  # 文件路径输入框占据更多空间
        
        return group
    
    def create_crop_settings_group(self):
        """创建裁剪设置组"""
        group = QGroupBox("裁剪设置")
        group.setMinimumHeight(220)  # 增加最小高度确保完整显示
        # 改为网格布局以实现与文件夹设置区域一致的对齐
        layout = QGridLayout(group)
        layout.setVerticalSpacing(12)  # 增加垂直间距防止按钮被挤压
        layout.setHorizontalSpacing(8)
        layout.setContentsMargins(10, 15, 10, 15)  # 增加底部边距
        
        # 第一行：裁剪模式选择，与文件夹设置保持一致的对齐
        layout.addWidget(QLabel("裁剪模式:"), 0, 0)
        
        # 创建单选按钮容器
        mode_widget = QWidget()
        mode_layout = QHBoxLayout(mode_widget)
        mode_layout.setContentsMargins(0, 0, 0, 0)
        mode_layout.setSpacing(15)
        
        # 创建单选按钮组
        self.crop_mode_group = QButtonGroup()
        
        self.size_mode_radio = QRadioButton("按尺寸裁剪")
        self.size_mode_radio.setChecked(True)
        self.crop_mode_group.addButton(self.size_mode_radio, 0)
        mode_layout.addWidget(self.size_mode_radio)
        
        self.region_mode_radio = QRadioButton("按区域裁剪")
        self.crop_mode_group.addButton(self.region_mode_radio, 1)
        mode_layout.addWidget(self.region_mode_radio)
        
        mode_layout.addStretch()
        layout.addWidget(mode_widget, 0, 1, 1, -1)  # 跨多列显示
        
        # 第二行：目标宽度，与文件夹设置保持一致的对齐
        layout.addWidget(QLabel("目标宽度:"), 1, 0)
        
        # 创建尺寸设置容器
        size_widget = QWidget()
        size_layout = QHBoxLayout(size_widget)
        size_layout.setContentsMargins(0, 0, 0, 0)
        size_layout.setSpacing(10)
        
        # 宽度设置
        self.width_spinbox = QSpinBox()
        self.width_spinbox.setRange(1, 10000)
        self.width_spinbox.setValue(1920)
        self.width_spinbox.setSuffix(" px")
        self.width_spinbox.setMinimumWidth(120)
        self.width_spinbox.setMaximumWidth(150)
        size_layout.addWidget(self.width_spinbox)
        
        # 高度设置
        size_layout.addWidget(QLabel("目标高度:"))
        self.height_spinbox = QSpinBox()
        self.height_spinbox.setRange(1, 10000)
        self.height_spinbox.setValue(1080)
        self.height_spinbox.setSuffix(" px")
        self.height_spinbox.setMinimumWidth(120)
        self.height_spinbox.setMaximumWidth(150)
        size_layout.addWidget(self.height_spinbox)
        
        # 处理线程数设置
        size_layout.addWidget(QLabel("处理线程数:"))
        self.thread_spinbox = QSpinBox()
        self.thread_spinbox.setRange(1, 8)
        self.thread_spinbox.setValue(4)
        self.thread_spinbox.setToolTip("设置并行处理的线程数量")
        self.thread_spinbox.setMinimumWidth(80)
        self.thread_spinbox.setMaximumWidth(100)
        size_layout.addWidget(self.thread_spinbox)
        
        # 宽高比显示
        self.aspect_ratio_label = QLabel("宽高比: 16:9")
        self.aspect_ratio_label.setStyleSheet("QLabel { color: #F39C12; font-weight: bold; background-color: rgba(0, 0, 0, 0.3); padding: 4px; border-radius: 4px; }")
        size_layout.addWidget(self.aspect_ratio_label)
        
        # Help按钮
        self.help_button = QPushButton("Help")
        apply_button_style(self.help_button, "help")
        self.help_button.setToolTip("查看处理线程数的帮助说明")
        self.help_button.setMinimumWidth(60)
        self.help_button.setMaximumWidth(80)
        self.help_button.setMinimumHeight(25)
        size_layout.addWidget(self.help_button)
        
        size_layout.addStretch()
        layout.addWidget(size_widget, 1, 1, 1, -1)  # 跨多列显示
        self.size_frame = size_widget  # 保持引用以供模式切换使用
        
        # 第三行：区域设置，与上面保持一致的对齐
        region_label = QLabel("裁剪区域:")
        layout.addWidget(region_label, 2, 0)
        
        # 创建区域设置容器，确保有足够高度
        region_widget = QWidget()
        region_widget.setMinimumHeight(50)  # 设置最小高度确保按钮完整显示
        region_layout = QHBoxLayout(region_widget)
        region_layout.setContentsMargins(0, 5, 0, 5)  # 增加上下边距
        region_layout.setSpacing(10)
        
        self.canvas_button = QPushButton("打开画布")
        self.canvas_button.setToolTip("点击打开画布，选择裁剪区域")
        # 设置较小尺寸确保按钮能够完整显示
        self.canvas_button.setFixedSize(100, 32)
        # 超强力样式设置，确保圆角在所有情况下都生效
        canvas_style = """
            QPushButton {
                background-color: #3498DB !important;
                border: 2px solid #3498DB !important;
                color: white !important;
                padding: 6px 15px !important;
                text-align: center !important;
                font-size: 11pt !important;
                font-weight: bold !important;
                border-radius: 6px !important;
                border-top-left-radius: 6px !important;
                border-top-right-radius: 6px !important;
                border-bottom-left-radius: 6px !important;
                border-bottom-right-radius: 6px !important;
                min-width: 70px !important;
                min-height: 25px !important;
                outline: none !important;
                margin: 0px !important;
            }
            QPushButton:hover {
                background-color: #2980B9 !important;
                border: 2px solid #21618C !important;
                border-radius: 6px !important;
                border-top-left-radius: 6px !important;
                border-top-right-radius: 6px !important;
                border-bottom-left-radius: 6px !important;
                border-bottom-right-radius: 6px !important;
            }
            QPushButton:pressed {
                background-color: #21618C !important;
                border: 2px solid #1A5490 !important;
                border-radius: 6px !important;
                border-top-left-radius: 6px !important;
                border-top-right-radius: 6px !important;
                border-bottom-left-radius: 6px !important;
                border-bottom-right-radius: 6px !important;
            }
            QPushButton:disabled {
                background-color: #95A5A6 !important;
                color: #BDC3C7 !important;
                border-radius: 6px !important;
                border-top-left-radius: 6px !important;
                border-top-right-radius: 6px !important;
                border-bottom-left-radius: 6px !important;
                border-bottom-right-radius: 6px !important;
            }
        """
        self.canvas_button.setStyleSheet(canvas_style)
        region_layout.addWidget(self.canvas_button)
        
        self.region_info_label = QLabel("未选择裁剪区域")
        self.region_info_label.setStyleSheet("QLabel { color: white; font-style: italic; }")
        region_layout.addWidget(self.region_info_label)
        
        region_layout.addStretch()
        layout.addWidget(region_widget, 2, 1, 1, -1)  # 跨多列显示
        self.region_frame = region_widget  # 保持引用以供模式切换使用
        
        # 设置行和列的拉伸比例，确保布局正确
        layout.setRowMinimumHeight(2, 50)  # 设置第2行最小高度确保按钮完整显示
        layout.setColumnStretch(1, 1)  # 控件区域占据更多空间
        
        return group
    
    def create_progress_group(self):
        """创建进度和控制组"""
        group = QGroupBox("处理进度与控制")
        layout = QVBoxLayout(group)
        layout.setSpacing(10)
        layout.setContentsMargins(10, 15, 10, 10)
        
        # 进度条
        progress_layout = QHBoxLayout()
        progress_layout.setSpacing(8)
        
        # 添加标签
        progress_label = QLabel("处理进度:")
        progress_layout.addWidget(progress_label)
        
        # 添加左侧弹性空间（比例为1，实现居中）
        progress_layout.addStretch(1)
        
        # 创建进度条容器，使用固定比例来控制宽度
        progress_container = QWidget()
        progress_container_layout = QHBoxLayout(progress_container)
        progress_container_layout.setContentsMargins(0, 0, 0, 0)
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setMinimum(0)
        self.progress_bar.setMaximum(100)
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(True)
        self.progress_bar.setMinimumHeight(25)
        
        progress_container_layout.addWidget(self.progress_bar)
        
        # 将进度条容器添加到主布局，设置拉伸因子为4（在1:4:1的比例中占4/6=2/3）
        progress_layout.addWidget(progress_container, 4)
        
        # 添加右侧弹性空间（比例为1，实现居中）
        progress_layout.addStretch(1)
        
        layout.addLayout(progress_layout)
        
        # 状态信息
        self.status_label = QLabel("准备就绪")
        self.status_label.setStyleSheet("QLabel { color: #27AE60; font-weight: bold; }")
        layout.addWidget(self.status_label)
        
        # 控制按钮
        button_layout = QHBoxLayout()
        button_layout.setSpacing(10)
        
        # 添加左侧弹性空间，实现按钮居中
        button_layout.addStretch()
        
        self.start_button = QPushButton("开始裁剪")
        self.start_button.setToolTip("开始批量裁剪处理")
        # 设置固定尺寸确保两个按钮大小一致
        self.start_button.setFixedSize(120, 40)
        # 超强力样式设置，确保圆角在所有情况下都生效
        start_style = """
            QPushButton {
                background-color: #E74C3C !important;
                border: 2px solid #E74C3C !important;
                color: white !important;
                padding: 10px 20px !important;
                text-align: center !important;
                font-size: 12pt !important;
                font-weight: bold !important;
                border-radius: 6px !important;
                border-top-left-radius: 6px !important;
                border-top-right-radius: 6px !important;
                border-bottom-left-radius: 6px !important;
                border-bottom-right-radius: 6px !important;
                min-width: 80px !important;
                min-height: 30px !important;
                outline: none !important;
                margin: 0px !important;
            }
            QPushButton:hover {
                background-color: #C0392B !important;
                border: 2px solid #A93226 !important;
                border-radius: 6px !important;
                border-top-left-radius: 6px !important;
                border-top-right-radius: 6px !important;
                border-bottom-left-radius: 6px !important;
                border-bottom-right-radius: 6px !important;
            }
            QPushButton:pressed {
                background-color: #A93226 !important;
                border: 2px solid #922B21 !important;
                border-radius: 6px !important;
                border-top-left-radius: 6px !important;
                border-top-right-radius: 6px !important;
                border-bottom-left-radius: 6px !important;
                border-bottom-right-radius: 6px !important;
            }
            QPushButton:disabled {
                background-color: #95A5A6 !important;
                color: #BDC3C7 !important;
                border-radius: 6px !important;
                border-top-left-radius: 6px !important;
                border-top-right-radius: 6px !important;
                border-bottom-left-radius: 6px !important;
                border-bottom-right-radius: 6px !important;
            }
        """
        self.start_button.setStyleSheet(start_style)
        button_layout.addWidget(self.start_button)
        
        self.stop_button = QPushButton("停止处理")
        self.stop_button.setEnabled(False)
        # 设置固定尺寸确保两个按钮大小一致
        self.stop_button.setFixedSize(120, 40)
        # 超强力样式设置，确保圆角在所有情况下都生效
        stop_style = """
            QPushButton {
                background-color: #3498DB !important;
                border: 2px solid #3498DB !important;
                color: white !important;
                padding: 10px 20px !important;
                text-align: center !important;
                font-size: 12pt !important;
                font-weight: bold !important;
                border-radius: 6px !important;
                border-top-left-radius: 6px !important;
                border-top-right-radius: 6px !important;
                border-bottom-left-radius: 6px !important;
                border-bottom-right-radius: 6px !important;
                min-width: 80px !important;
                min-height: 30px !important;
                outline: none !important;
                margin: 0px !important;
            }
            QPushButton:hover {
                background-color: #2980B9 !important;
                border: 2px solid #1F618D !important;
                border-radius: 6px !important;
                border-top-left-radius: 6px !important;
                border-top-right-radius: 6px !important;
                border-bottom-left-radius: 6px !important;
                border-bottom-right-radius: 6px !important;
            }
            QPushButton:pressed {
                background-color: #21618C !important;
                border: 2px solid #1A5490 !important;
                border-radius: 6px !important;
                border-top-left-radius: 6px !important;
                border-top-right-radius: 6px !important;
                border-bottom-left-radius: 6px !important;
                border-bottom-right-radius: 6px !important;
            }
            QPushButton:disabled {
                background-color: #95A5A6 !important;
                color: #BDC3C7 !important;
                border-radius: 6px !important;
                border-top-left-radius: 6px !important;
                border-top-right-radius: 6px !important;
                border-bottom-left-radius: 6px !important;
                border-bottom-right-radius: 6px !important;
            }
        """
        self.stop_button.setStyleSheet(stop_style)
        button_layout.addWidget(self.stop_button)
        
        # 添加右侧弹性空间，实现按钮居中
        button_layout.addStretch()
        
        layout.addLayout(button_layout)
        
        return group
    
    def setup_status_bar(self):
        """设置状态栏"""
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        
        # 添加永久显示的小部件
        self.status_bar.showMessage("准备就绪")
        
        # 添加文件计数信息
        self.files_processed_label = QLabel("已处理: 0/0")
        self.status_bar.addPermanentWidget(self.files_processed_label)
    
    def setup_connections(self):
        """设置信号连接"""
        # 文件夹浏览
        self.input_browse_button.clicked.connect(self.browse_input_folder)
        self.output_browse_button.clicked.connect(self.browse_output_folder)
        
        # 文件夹路径变化
        self.input_folder_edit.textChanged.connect(self.on_input_folder_changed)
        
        # 裁剪模式切换
        self.size_mode_radio.toggled.connect(self.on_crop_mode_changed)
        self.region_mode_radio.toggled.connect(self.on_crop_mode_changed)
        
        # 尺寸变化
        self.width_spinbox.valueChanged.connect(self.update_aspect_ratio)
        self.height_spinbox.valueChanged.connect(self.update_aspect_ratio)
        
        # 画布按钮
        self.canvas_button.clicked.connect(self.open_canvas_dialog)
        
        # Help按钮
        self.help_button.clicked.connect(self.show_thread_help)
        
        # 控制按钮
        self.start_button.clicked.connect(self.start_processing)
        self.stop_button.clicked.connect(self.stop_processing)
        
        # 初始化UI状态
        self.on_crop_mode_changed()
        self.update_aspect_ratio()
    
    def apply_styles(self):
        """应用样式"""
        self.setStyleSheet(get_complete_stylesheet())
        # 注意：三个主要按钮的样式已在创建时直接设置，避免在此重复设置导致冲突
        
        # 强制刷新按钮样式，确保圆角生效
        QTimer.singleShot(100, self._force_refresh_button_styles)
    
    def _force_refresh_button_styles(self):
        """强制刷新按钮样式，确保圆角在所有环境下都能正确显示"""
        # 强制重新设置画布按钮样式
        if hasattr(self, 'canvas_button'):
            self.canvas_button.style().unpolish(self.canvas_button)
            self.canvas_button.style().polish(self.canvas_button)
            self.canvas_button.update()
        
        # 强制重新设置开始按钮样式
        if hasattr(self, 'start_button'):
            self.start_button.style().unpolish(self.start_button)
            self.start_button.style().polish(self.start_button)
            self.start_button.update()
        
        # 强制重新设置停止按钮样式
        if hasattr(self, 'stop_button'):
            self.stop_button.style().unpolish(self.stop_button)
            self.stop_button.style().polish(self.stop_button)
            self.stop_button.update()
    
    def center_window(self):
        """窗口居中显示"""
        frame_geometry = self.frameGeometry()
        desktop = QApplication.desktop()
        center_point = desktop.availableGeometry().center()
        frame_geometry.moveCenter(center_point)
        self.move(frame_geometry.topLeft())
    
    def paintEvent(self, event):
        """绘制背景"""
        if self.background_pixmap:
            painter = QPainter(self)
            # 缩放背景图片以适应窗口大小
            scaled_pixmap = self.background_pixmap.scaled(
                self.size(), Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation
            )
            painter.drawPixmap(0, 0, scaled_pixmap)
        super().paintEvent(event)
    
    def browse_input_folder(self):
        """浏览输入文件夹"""
        folder = QFileDialog.getExistingDirectory(
            self, "选择输入文件夹", self.input_folder_edit.text()
        )
        if folder:
            self.input_folder_edit.setText(folder)
            self.log_info(f"选择输入文件夹: {folder}")
    
    def browse_output_folder(self):
        """浏览输出文件夹"""
        folder = QFileDialog.getExistingDirectory(
            self, "选择输出文件夹", self.output_folder_edit.text()
        )
        if folder:
            self.output_folder_edit.setText(folder)
            self.log_info(f"选择输出文件夹: {folder}")
    
    def on_input_folder_changed(self):
        """输入文件夹变化处理"""
        folder = self.input_folder_edit.text()
        if folder and os.path.exists(folder):
            # 统计图片文件数量
            image_files = get_image_files(folder)
            count = len(image_files)
            self.file_count_label.setText(f"图片文件: {count} 个")
            
            if count > 0:
                self.file_count_label.setStyleSheet("QLabel { color: #27AE60; font-weight: bold; }")
            else:
                self.file_count_label.setStyleSheet("QLabel { color: #E74C3C; font-weight: bold; }")
        else:
            self.file_count_label.setText("图片文件: 0 个")
            self.file_count_label.setStyleSheet("QLabel { color: white; font-style: italic; }")
    
    def on_crop_mode_changed(self):
        """裁剪模式变化处理"""
        if self.size_mode_radio.isChecked():
            # 按尺寸裁剪模式
            # 启用所有尺寸相关控件
            self.width_spinbox.setEnabled(True)
            self.height_spinbox.setEnabled(True)
            self.thread_spinbox.setEnabled(True)
            self.aspect_ratio_label.setEnabled(True)
            self.help_button.setEnabled(True)
            
            self.region_frame.setEnabled(False)
            self.current_crop_region = None
            self.update_crop_region_info()
            self.log_info("切换到按尺寸裁剪模式")
            # 更新状态栏消息
            self.status_bar.showMessage("请设置目标宽度和高度，然后点击开始裁剪")
        elif self.region_mode_radio.isChecked():
            # 按区域裁剪模式
            # 不禁用整个size_frame，而是单独禁用相关控件，保持Help按钮可用
            self.width_spinbox.setEnabled(False)
            self.height_spinbox.setEnabled(False)
            self.thread_spinbox.setEnabled(True)  # 保持线程数设置可用
            self.aspect_ratio_label.setEnabled(False)
            # Help按钮保持启用状态，因为它对两种模式都有用
            self.help_button.setEnabled(True)
            
            self.region_frame.setEnabled(True)
            self.log_info("切换到按区域裁剪模式")
            # 提示用户点击打开画布
            if not self.current_crop_region:
                self.status_bar.showMessage("请点击'打开画布'按钮选择裁剪区域")
            else:
                # 如果已经选择了裁剪区域，显示相应信息
                self.status_bar.showMessage("裁剪区域已选择，可以开始裁剪")
    
    def update_aspect_ratio(self):
        """更新宽高比显示"""
        width = self.width_spinbox.value()
        height = self.height_spinbox.value()
        ratio_w, ratio_h = calculate_aspect_ratio(width, height)
        self.aspect_ratio_label.setText(f"宽高比: {ratio_w}:{ratio_h}")
    
    def open_canvas_dialog(self):
        """打开画布对话框"""
        try:
            dialog = CanvasDialog(self)
            dialog.crop_region_selected.connect(self.on_crop_region_selected)
            
            if dialog.exec_() == dialog.Accepted:
                crop_region = dialog.get_selected_crop_region()
                if crop_region:
                    self.current_crop_region = crop_region
                    self.update_crop_region_info()
                    # 如果用户选择了区域但没有勾选按区域裁剪，自动切换
                    if not self.region_mode_radio.isChecked():
                        self.region_mode_radio.setChecked(True)
                        self.on_crop_mode_changed()
                        self.log_info("自动切换到按区域裁剪模式")
                    self.status_bar.showMessage("裁剪区域选择完成")
        except Exception as e:
            self.log_error(f"打开画布对话框失败: {e}")
            from .message_boxes import show_error
            show_error("画布错误", f"无法打开画布对话框:\n{e}", self)
    
    def on_crop_region_selected(self, crop_region: CropRegion):
        """裁剪区域选择处理"""
        self.current_crop_region = crop_region
        self.update_crop_region_info()
        self.log_info(f"选择裁剪区域: {crop_region}")
    
    def update_crop_region_info(self):
        """更新裁剪区域信息显示"""
        if self.current_crop_region:
            info = (f"{self.current_crop_region.shape_type.value} "
                   f"({self.current_crop_region.width}×{self.current_crop_region.height})")
            self.region_info_label.setText(info)
            self.region_info_label.setStyleSheet("QLabel { color: #27AE60; font-weight: bold; }")
        else:
            self.region_info_label.setText("未选择裁剪区域")
            self.region_info_label.setStyleSheet("QLabel { color: white; font-style: italic; }")
    
    def show_thread_help(self):
        """显示处理线程数帮助信息"""
        help_message = """
<h3>✂️ 按尺寸裁剪工作原理</h3>
<p><b>按尺寸裁剪</b>采用<b>智能居中裁剪算法</b>，确保批量处理后的图片既保持原图核心内容，又具有统一的输出尺寸。</p>

<h4>🎯 核心策略：</h4>
<p><b>居中裁剪 + 智能缩放</b> - 始终保留图片的中心区域，这是最重要的内容区域。</p>

<h4>📐 处理流程：</h4>
<ol>
<li><b>比例分析：</b>计算原图与目标图的宽高比</li>
<li><b>智能裁剪：</b>根据比例差异选择裁剪策略</li>
<li><b>居中定位：</b>计算保留区域的居中位置</li>
<li><b>精确缩放：</b>将裁剪后的图片缩放到目标尺寸</li>
</ol>

<h4>✂️ 裁剪策略：</h4>
<table border="1" style="border-collapse: collapse; width: 100%; margin: 10px 0;">
<tr style="background-color: #f0f0f0;"><th>原图类型</th><th>裁剪方式</th><th>保留区域</th></tr>
<tr><td><b>横图</b> (宽>高)</td><td>裁剪左右两边</td><td>中心竖条区域</td></tr>
<tr><td><b>竖图</b> (高>宽)</td><td>裁剪上下两边</td><td>中心横条区域</td></tr>
<tr><td><b>方图</b> (宽=高)</td><td>按目标比例裁剪</td><td>对应形状的中心区域</td></tr>
</table>

<h4>💡 实例说明：</h4>
<p><b>示例：</b>目标尺寸 1920×1080 (宽高比 16:9)</p>
<ul>
<li><b>横图 2400×1600：</b>保留中心 2400×1350 区域，缩放到 1920×1080</li>
<li><b>竖图 1200×1800：</b>保留中心 1200×675 区域，缩放到 1920×1080</li>
<li><b>方图 1500×1500：</b>保留中心 1500×844 区域，缩放到 1920×1080</li>
</ul>

<h4>✅ 算法优势：</h4>
<ul>
<li><b>保护主体：</b>重要内容通常位于图片中心，优先保留</li>
<li><b>避免变形：</b>先按比例裁剪，再精确缩放，确保不变形</li>
<li><b>统一输出：</b>所有图片最终都是完全相同的尺寸</li>
<li><b>智能适配：</b>自动处理各种尺寸比例的原图</li>
</ul>

<div style="border-top: 2px solid #3498DB; margin: 20px 0; padding-top: 15px;">
<h3>📋 处理线程数说明</h3>
</div>

<p><b>处理线程数</b>用来控制<b>并行处理图片的线程数量</b>，主要用于提升批量裁剪处理的性能和效率。</p>

<h4>🔧 具体功能：</h4>
<ul>
<li><b>多线程并行处理：</b>当线程数 > 1 时，同时处理多张图片</li>
<li><b>单线程顺序处理：</b>当线程数 = 1 时，逐张处理图片</li>
<li><b>性能优化：</b>多线程可大大提高处理速度</li>
<li><b>资源控制：</b>避免创建过多线程占用系统资源</li>
</ul>

<h4>💡 设置建议：</h4>
<ul>
<li><b>默认值：</b>4 个线程</li>
<li><b>建议范围：</b>1-8 个线程</li>
<li><b>最佳设置：</b>一般设置为CPU核心数或稍小</li>
<li><b>4核CPU：</b>建议设置为3-4个线程</li>
<li><b>8核CPU：</b>建议设置为6-8个线程</li>
</ul>

<h4>⚡ 性能对比：</h4>
<table border="1" style="border-collapse: collapse; width: 100%;">
<tr><th>线程数</th><th>处理方式</th><th>适用场景</th></tr>
<tr><td>1</td><td>单线程顺序处理</td><td>系统资源有限、小批量处理</td></tr>
<tr><td>2-4</td><td>中等并行度</td><td>一般家用电脑、中等批量</td></tr>
<tr><td>4-8</td><td>高并行度</td><td>高性能电脑、大批量处理</td></tr>
</table>

<p><b>注意：</b>线程数并不是越多越好，过多的线程可能会因为资源竞争而降低性能。</p>
        """.strip()
        
        from .message_boxes import show_help
        show_help("HELP", help_message, self)
        self.log_info("显示处理线程数帮助信息")
    
    def _format_long_path(self, path: str, max_line_length: int = 35) -> str:
        """
        格式化长路径，使其能够在消息框中正确换行显示
        
        Args:
            path (str): 原始路径
            max_line_length (int): 每行最大字符数
        
        Returns:
            str: 格式化后的路径
        """
        # 如果路径不长，直接返回
        if len(path) <= max_line_length:
            return path
        
        # 按路径分隔符分割
        import os
        parts = path.split(os.sep)
        
        if len(parts) <= 1:
            # 如果无法按分隔符分割，则强制换行
            lines = []
            for i in range(0, len(path), max_line_length):
                lines.append(path[i:i + max_line_length])
            return "\n".join(lines)
        
        # 对于长路径，采用更激进的分行策略
        lines = []
        current_line = ""
        
        for i, part in enumerate(parts):
            if i == 0:
                # 驱动器部分
                current_line = part + os.sep
            else:
                # 检查是否需要换行
                test_line = current_line + part
                if i < len(parts) - 1:
                    test_line += os.sep
                
                # 如果当前行已经有内容且加入新部分会超长，则换行
                if len(test_line) > max_line_length and len(current_line.strip()) > 0:
                    lines.append(current_line.rstrip(os.sep))
                    current_line = part
                    if i < len(parts) - 1:
                        current_line += os.sep
                else:
                    current_line = test_line
        
        # 添加最后一行
        if current_line.strip():
            lines.append(current_line.rstrip(os.sep))
        
        return "\n".join(lines)

    def validate_settings(self) -> bool:
        """验证设置"""
        # 重置覆盖确认状态
        self.overwrite_confirmed = False
        
        # 检查输入文件夹
        input_folder = self.input_folder_edit.text()
        if not input_folder or not os.path.exists(input_folder):
            show_warning("设置错误", "请选择有效的输入文件夹", self)
            return False
        
        # 检查输出文件夹
        output_folder = self.output_folder_edit.text()
        if not output_folder:
            show_warning("设置错误", "请选择输出文件夹", self)
            return False
        
        # 检查输入文件夹和输出文件夹是否相同
        # 使用规范化路径进行比较，避免路径格式差异导致的误判
        normalized_input = os.path.normpath(os.path.abspath(input_folder))
        normalized_output = os.path.normpath(os.path.abspath(output_folder))
        
        if normalized_input == normalized_output:
            # 输入文件夹和输出文件夹相同，询问用户是否要覆盖原图
            # 对长路径进行智能换行处理
            formatted_path = self._format_long_path(input_folder)
            
            confirm_message = (
                "检测到输入文件夹和输出文件夹相同！\n\n"
                "当前选择的文件夹:\n"
                f"{formatted_path}\n\n"
                "继续处理将会用裁剪后的图片覆盖原始图片。\n"
                "原始图片一旦被覆盖将无法恢复！\n\n"
                "是否确认要覆盖原始图片？\n\n"
                "• 选择\"是\"：继续处理，覆盖原图\n"
                "• 选择\"否\"：返回重新选择文件夹"
            )
            
            from .message_boxes import show_confirm
            if not show_confirm("确认覆盖原图", confirm_message, self):
                self.log_info("用户取消覆盖原图操作，返回重新选择文件夹")
                # 用户选择否，给出提示信息
                self.status_bar.showMessage("请重新选择不同的输出文件夹")
                self.overwrite_confirmed = False
                return False
            else:
                self.log_info("用户确认覆盖原图操作")
                # 用户选择是，在状态栏给出警告提示
                self.status_bar.showMessage("警告：将覆盖原始图片")
                self.overwrite_confirmed = True
        
        # 检查图片文件
        image_files = get_image_files(input_folder)
        if not image_files:
            show_warning("设置错误", "输入文件夹中没有找到支持的图片文件", self)
            return False
        
        # 检查裁剪模式
        if self.region_mode_radio.isChecked() and not self.current_crop_region:
            show_warning("设置错误", "按区域裁剪模式需要先选择裁剪区域", self)
            return False
        
        return True
    
    def _need_format_conversion_warning(self) -> bool:
        """
        检查是否需要显示格式转换警告
        
        Returns:
            bool: True表示用户取消了操作，False表示继续处理
        """
        # 只有在按区域裁剪模式下才需要检查
        if not self.region_mode_radio.isChecked() or not self.current_crop_region:
            return False
        
        # 导入CropShapeType以检查形状类型
        try:
            from ..core.crop_shapes import CropShapeType
        except ImportError:
            # 如果相对导入失败，尝试绝对导入
            try:
                from core.crop_shapes import CropShapeType
            except ImportError:
                from ImageCroppingApplication.core.crop_shapes import CropShapeType
        
        # 检查是否是会产生透明背景的形状类型
        transparent_shapes = [
            CropShapeType.CIRCLE,    # 圆形
            CropShapeType.TRIANGLE,  # 三角形
            CropShapeType.DIAMOND,   # 菱形
            CropShapeType.CUSTOM     # 自定义形状
        ]
        
        if self.current_crop_region.shape_type not in transparent_shapes:
            return False
        
        # 获取输入文件夹中的JPEG文件数量
        input_folder = self.input_folder_edit.text()
        try:
            from ..utils.helpers import get_image_files
        except ImportError:
            # 如果相对导入失败，尝试绝对导入
            try:
                from utils.helpers import get_image_files
            except ImportError:
                from ImageCroppingApplication.utils.helpers import get_image_files
        
        image_files = get_image_files(input_folder)
        
        # 统计JPEG文件数量
        jpeg_files = [f for f in image_files if f.lower().endswith(('.jpg', '.jpeg'))]
        jpeg_count = len(jpeg_files)
        total_count = len(image_files)
        
        if jpeg_count == 0:
            # 没有JPEG文件，无需转换提示
            return False
        
        # 显示格式转换提示
        shape_name_map = {
            CropShapeType.CIRCLE: "圆形",
            CropShapeType.TRIANGLE: "三角形", 
            CropShapeType.DIAMOND: "菱形",
            CropShapeType.CUSTOM: "自定义形状"
        }
        
        current_shape_name = shape_name_map.get(self.current_crop_region.shape_type, "特殊形状")
        
        warning_message = (
            f"📋 格式转换提醒\n\n"
            f"您选择了「{current_shape_name}」裁剪模式，该模式会创建透明背景效果。\n\n"
            f"📊 文件统计:\n"
            f"• 总图片文件: {total_count} 个\n"
            f"• JPEG文件: {jpeg_count} 个\n"
            f"• 其他格式: {total_count - jpeg_count} 个\n\n"
            f"⚠️ 重要说明:\n"
            f"• JPEG格式不支持透明背景，{jpeg_count} 个JPEG文件将自动转换为PNG格式\n"
            f"• PNG文件通常比JPEG文件更大，可能占用更多存储空间\n"
            f"• 转换后的PNG文件将完美保留透明背景效果，无白边\n\n"
            f"💡 优势:\n"
            f"• 完美的{current_shape_name}裁剪效果\n"
            f"• 无白边，真正的透明背景\n"
            f"• 适合用于设计和合成工作\n\n"
            f"是否继续处理？"
        )
        
        try:
            from .message_boxes import show_confirm
        except ImportError:
            # 如果相对导入失败，尝试绝对导入
            try:
                from ui.message_boxes import show_confirm
            except ImportError:
                from ImageCroppingApplication.ui.message_boxes import show_confirm
        
        if not show_confirm("格式转换提醒", warning_message, self):
            self.log_info(f"用户在格式转换提醒中选择取消，当前选择: {current_shape_name}裁剪，涉及{jpeg_count}个JPEG文件")
            return True
        else:
            self.log_info(f"用户确认格式转换提醒，当前选择: {current_shape_name}裁剪，{jpeg_count}个JPEG文件将转换为PNG")
            return False
    
    def start_processing(self):
        """开始处理"""
        if not self.validate_settings():
            return
        
        # 检查是否需要格式转换的提示
        if self._need_format_conversion_warning():
            return
        
        # 确认开始处理
        if not show_confirm("开始处理", "确定要开始批量裁剪处理吗？", self):
            return
        
        # 获取设置
        input_folder = self.input_folder_edit.text()
        output_folder = self.output_folder_edit.text()
        max_workers = self.thread_spinbox.value()
        
        # 根据模式设置参数
        if self.size_mode_radio.isChecked():
            # 按尺寸裁剪
            target_width = self.width_spinbox.value()
            target_height = self.height_spinbox.value()
            crop_region = None
        else:
            # 按区域裁剪
            target_width = None
            target_height = None
            crop_region = self.current_crop_region
        
        # 创建处理线程
        self.processing_thread = ImageProcessorThread(
            input_folder=input_folder,
            output_folder=output_folder,
            target_width=target_width,
            target_height=target_height,
            crop_region=crop_region,
            max_workers=max_workers,
            allow_overwrite=self.overwrite_confirmed
        )
        
        # 连接信号
        self.processing_thread.progress_updated.connect(self.on_progress_updated)
        self.processing_thread.file_processed.connect(self.on_file_processed)
        self.processing_thread.processing_completed.connect(self.on_processing_completed)
        self.processing_thread.error_occurred.connect(self.on_error_occurred)
        self.processing_thread.status_updated.connect(self.on_status_updated)
        
        # 更新UI状态
        self.start_button.setEnabled(False)
        self.stop_button.setEnabled(True)
        self.progress_bar.setValue(0)
        self.status_label.setText("正在处理...")
        self.status_label.setStyleSheet("QLabel { color: #F39C12; font-weight: bold; }")
        
        # 启动线程
        self.processing_thread.start()
        
        self.log_info("开始批量处理")
    
    def stop_processing(self):
        """停止处理"""
        if self.processing_thread and self.processing_thread.is_running():
            if show_confirm("停止处理", "确定要停止当前的处理吗？", self):
                self.processing_thread.stop()
                self.processing_thread.wait()  # 等待线程结束
                
                # 更新UI状态
                self.start_button.setEnabled(True)
                self.stop_button.setEnabled(False)
                self.status_label.setText("处理已停止")
                self.status_label.setStyleSheet("QLabel { color: #E74C3C; font-weight: bold; }")
                
                self.log_info("用户停止处理")
    
    def on_progress_updated(self, progress: int):
        """进度更新处理"""
        self.progress_bar.setValue(progress)
        self.status_bar.showMessage(f"处理进度: {progress}%")
    
    def on_file_processed(self, file_path: str, success: bool):
        """文件处理完成处理"""
        if success:
            self.log_info(f"成功处理文件: {os.path.basename(file_path)}")
        else:
            self.log_error(f"处理文件失败: {os.path.basename(file_path)}")
    
    def on_processing_completed(self, total_files: int, successful_files: int):
        """处理完成处理"""
        # 更新UI状态
        self.start_button.setEnabled(True)
        self.stop_button.setEnabled(False)
        self.progress_bar.setValue(100)
        
        # 更新状态
        if successful_files == total_files:
            self.status_label.setText("处理完成")
            self.status_label.setStyleSheet("QLabel { color: #27AE60; font-weight: bold; }")
            self.status_bar.showMessage("所有文件处理完成")
        else:
            self.status_label.setText(f"处理完成 ({successful_files}/{total_files})")
            self.status_label.setStyleSheet("QLabel { color: #F39C12; font-weight: bold; }")
            self.status_bar.showMessage(f"处理完成，成功 {successful_files} 个，失败 {total_files - successful_files} 个")
        
        # 更新文件计数
        self.files_processed_label.setText(f"已处理: {successful_files}/{total_files}")
        
        # 显示完成消息
        show_info(
            "处理完成", 
            f"批量裁剪处理完成！\n\n"
            f"总文件数: {total_files}\n"
            f"成功处理: {successful_files}\n"
            f"失败数量: {total_files - successful_files}",
            self
        )
        
        self.log_info(f"批量处理完成: {successful_files}/{total_files}")
    
    def on_error_occurred(self, error_message: str):
        """错误发生处理"""
        self.start_button.setEnabled(True)
        self.stop_button.setEnabled(False)
        self.status_label.setText("处理出错")
        self.status_label.setStyleSheet("QLabel { color: #E74C3C; font-weight: bold; }")
        
        show_error("处理错误", f"处理过程中发生错误:\n{error_message}", parent=self)
        self.log_error(f"处理错误: {error_message}")
    
    def on_status_updated(self, status_message: str):
        """状态更新处理"""
        self.status_bar.showMessage(status_message)
    
    def closeEvent(self, event):
        """窗口关闭事件"""
        # 如果正在处理，询问是否确认关闭
        if self.processing_thread and self.processing_thread.is_running():
            if show_confirm("确认退出", "正在处理文件，确定要退出应用程序吗？", self):
                self.processing_thread.stop()
                self.processing_thread.wait()
                event.accept()
            else:
                event.ignore()
        else:
            event.accept()
        
        self.log_info("应用程序关闭") 