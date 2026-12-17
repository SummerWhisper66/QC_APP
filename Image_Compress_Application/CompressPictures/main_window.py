#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
主窗口模块 - 重构版
协调所有管理器的主窗口类
"""

import sys
import os
from pathlib import Path
from PyQt5.QtWidgets import QWidget, QMessageBox, QApplication
from PyQt5.QtCore import Qt, QTimer

from .config_manager import ConfigManager
from .style_manager import StyleManager
from .ui_components import UIComponentManager
from .file_manager import FileManager
from .dialog_manager import DialogManager
from .processing_manager import ProcessingManager
from .CompressImagesCore import ImageProcessor, ProcessingConfig, UserFriendlyErrorHandler
from .UnifiedWorker import UnifiedProcessingWorker, TaskType, TaskConfig, AdvancedProgressManager
from .logger_config import get_logger

logger = get_logger()


class ImageResizerApp(QWidget):
    """图片压缩应用主窗口 - 重构版"""
    
    def __init__(self):
        super().__init__()
        
        # 初始化管理器
        self._init_managers()
        
        # 加载配置（在使用config_manager之前）
        if not self.config_manager.load_config_file():
            QMessageBox.critical(self, "错误", "无法加载配置文件")
            sys.exit(1)
        
        # 初始化优化组件（在配置加载之后）
        self._init_optimized_components()
        
        # 更新file_manager的处理器引用（稍后设置）
        
        # 设置窗口属性
        self._setup_window()
        
        # 初始化处理器
        if not self.processing_manager.initialize_processor():
            QMessageBox.critical(self, "错误", "无法初始化处理器")
            sys.exit(1)
        
        # 更新file_manager的处理器引用
        self.file_manager.processor = self.processing_manager.processor
        
        # 初始化UI
        self._init_ui()
        
        # 设置样式和主题
        self._setup_styles()
        
        # 连接信号
        self._connect_signals()
        
        # 设置状态更新定时器
        self._setup_status_timer()
        
        # 初始化UI文本（确保所有文本都使用正确的语言）
        self.ui_manager.update_ui_texts()
        
        logger.info("重构版UI初始化完成")

    def _init_optimized_components(self):
        """初始化优化组件"""
        try:
            # 创建状态显示标签
            from PyQt5.QtWidgets import QLabel, QPushButton
            
            self.current_file_label = QLabel(self.config_manager.get_text("progress_section.waiting_status"))
            self.current_file_label.setObjectName("current_file_label")
            self.current_file_label.setWordWrap(True)
            
            # 创建详细进度信息标签
            self.detailed_progress_label = QLabel("")
            self.detailed_progress_label.setObjectName("detailed_progress_label")
            
            # 创建取消按钮
            self.cancel_button = QPushButton("取消")
            self.cancel_button.setObjectName("cancel_button")
            self.cancel_button.setEnabled(False)
            
            # 初始化优化变量
            self.progress_manager = None
            self.current_worker = None
            
        except Exception as e:
            logger.error(f"初始化优化组件失败: {e}")
            # 创建默认组件以防止错误
            from PyQt5.QtWidgets import QLabel, QPushButton
            self.current_file_label = QLabel("等待开始...")  # 使用默认文本，稍后在语言更新时会修正
            self.detailed_progress_label = QLabel("")
            self.cancel_button = QPushButton("取消")
            self.progress_manager = None
            self.current_worker = None

    def _init_managers(self):
        """初始化管理器"""
        self.config_manager = ConfigManager()
        self.style_manager = StyleManager(self)
        self.ui_manager = UIComponentManager(self, self.config_manager)
        self.file_manager = FileManager(None)  # 处理器稍后设置
        self.dialog_manager = DialogManager(self, self.config_manager, self.style_manager)
        self.processing_manager = ProcessingManager(self, self.config_manager, self.file_manager, self.dialog_manager)

    def _setup_window(self):
        """设置窗口属性"""
        # 设置窗口标题
        self.setWindowTitle(self.config_manager.get_text("window_title"))
        self.setObjectName("main_window")
        
        # 设置窗口大小
        window_config = self.config_manager.get_window_config()
        self.setGeometry(100, 100, window_config['width'], window_config['height'])
        self.setMinimumSize(window_config['min_width'], window_config['min_height'])
        
        # 设置窗口图标
        self.style_manager.setup_window_icon()

    def _init_ui(self):
        """初始化UI"""
        # 创建各个UI部分
        self.ui_manager.create_language_section()
        self.ui_manager.create_folder_section()
        self.ui_manager.create_size_section()
        self.ui_manager.create_options_section()
        self.ui_manager.create_progress_section()
        self.ui_manager.create_control_section()
        self.ui_manager.create_status_section()
        
        # 设置主布局
        self.setLayout(self.ui_manager.get_main_layout())
        
        # 设置初始值
        self._set_initial_values()

    def _set_initial_values(self):
        """设置初始值"""
        try:
            default_settings = self.config_manager.get_default_settings()
            
            # 设置尺寸默认值
            self.width_edit.setValue(default_settings.get("target_size", {}).get("width", 800))
            self.height_edit.setValue(default_settings.get("target_size", {}).get("height", 600))
            
            # 设置质量默认值
            self.quality_spin.setValue(default_settings.get("quality", 85))
            
            # 设置格式默认值
            format_value = default_settings.get("format", "JPEG")
            if format_value in ['JPEG', 'PNG', 'BMP']:
                self.format_combo.setCurrentText(format_value)
            
            # 设置复选框默认值
            self.maintain_ratio_check.setChecked(default_settings.get("maintain_aspect_ratio", True))
            self.process_subfolders_check.setChecked(default_settings.get("process_subfolders", False))
            
            # 更新比例显示
            self.update_ratio()
            
        except Exception as e:
            logger.error(f"设置初始值失败: {e}")

    def _setup_styles(self):
        """设置样式和主题"""
        # 设置背景
        bg_config = self.config_manager.get_background_config()
        self.style_manager.set_background(bg_config)
        
        # 加载CSS样式
        self.style_manager.load_stylesheet()
        
        # 设置组件样式
        self.style_manager.setup_component_styles()
        
        # 设置白色标签
        self.style_manager.set_white_labels()
        
        # 居中窗口
        self.style_manager.center_window()

    def _connect_signals(self):
        """连接信号"""
        try:
            # 语言切换
            self.language_combo.currentTextChanged.connect(self.change_language)
            
            # 文件夹相关信号
            self.input_btn.clicked.connect(self.browse_input_folder)
            self.output_btn.clicked.connect(self.browse_output_folder)
            self.input_folder_edit.textChanged.connect(self.validate_input_path)
            self.output_folder_edit.textChanged.connect(self.validate_output_path)
            
            # 尺寸相关信号
            self.width_edit.valueChanged.connect(self.update_ratio)
            self.height_edit.valueChanged.connect(self.update_ratio)
            
            # 质量相关信号
            self.quality_combo.currentIndexChanged.connect(self.on_quality_changed)
            self.custom_quality_radio.toggled.connect(self.toggle_quality_input)
            
            # 比例相关信号
            self.maintain_ratio_check.stateChanged.connect(self.on_ratio_changed)
            self.maintain_ratio_help.clicked.connect(self.dialog_manager.show_ratio_help)
            
            # 子文件夹相关信号
            self.process_subfolders_check.stateChanged.connect(self.update_processing_preview)
            self.input_folder_edit.textChanged.connect(self.update_processing_preview)
            
            # 控制按钮信号
            self.start_button.clicked.connect(self.start_processing)
            self.cancel_button.clicked.connect(self._cancel_processing)
            
        except Exception as e:
            logger.error(f"连接信号失败: {e}")

    def _setup_status_timer(self):
        """设置状态更新定时器"""
        self.status_timer = QTimer()
        self.status_timer.timeout.connect(self._update_status_display)
        self.status_timer.start(1000)  # 每秒更新一次状态

    # =============================================================================
    # 事件处理方法
    # =============================================================================
    
    def change_language(self, new_language: str):
        """切换语言"""
        if self.config_manager.change_language(new_language):
            self.ui_manager.update_ui_texts()
            self.setWindowTitle(self.config_manager.get_text("window_title"))

    def browse_input_folder(self):
        """浏览输入文件夹"""
        # 检查是否已经在特定图片模式或子文件夹模式
        if self.processing_manager.multiple_images_mode or self.processing_manager.subfolders_only_mode:
            reply = self.dialog_manager.show_question_dialog(
                "确认重新选择",
                "您当前已经选择了特定的处理模式。\n\n"
                "重新选择输入文件夹将清除当前的设置。\n\n"
                "是否继续？"
            )
            if reply != QMessageBox.Yes:
                return
            
            # 用户确认后，重置所有特殊模式
            self.processing_manager.reset_processing_modes()
        
        folder = self.dialog_manager.browse_folder_dialog("选择输入文件夹")
        if folder:
            folder = self.file_manager.normalize_path(folder)
            self.input_folder_edit.setText(folder)
            
            # 检查文件夹中的图片并提供选择选项
            self.check_folder_and_offer_options(folder)

    def browse_output_folder(self):
        """浏览输出文件夹"""
        folder = self.dialog_manager.browse_folder_dialog("选择输出文件夹")
        if folder:
            folder = self.file_manager.normalize_path(folder)
            self.output_folder_edit.setText(folder)

    def validate_input_path(self, path: str):
        """验证输入路径"""
        is_valid, normalized_path = self.file_manager.validate_input_path(path)
        if is_valid and normalized_path != path:
            self.input_folder_edit.setText(normalized_path)
        elif not is_valid:
            self.input_folder_edit.setStyleSheet("color: red;")
        else:
            self.input_folder_edit.setStyleSheet("")

    def validate_output_path(self, path: str):
        """验证输出路径"""
        is_valid, normalized_path = self.file_manager.validate_output_path(path)
        if is_valid and normalized_path != path:
            self.output_folder_edit.setText(normalized_path)
        elif not is_valid:
            self.output_folder_edit.setStyleSheet("color: red;")
        else:
            self.output_folder_edit.setStyleSheet("")

    def update_ratio(self):
        """更新比例标签"""
        width = self.width_edit.value()
        height = self.height_edit.value()
        
        # 计算比例（简化版）
        from math import gcd
        ratio_gcd = gcd(width, height)
        ratio_w = width // ratio_gcd
        ratio_h = height // ratio_gcd
        
        if hasattr(self, 'maintain_ratio_check') and not self.maintain_ratio_check.isChecked():
            template = self.config_manager.get_text("size_settings.force_ratio")
            ratio_text = template.format(ratio_w, ratio_h)
        else:
            template = self.config_manager.get_text("size_settings.maintain_ratio")
            ratio_text = template.format(ratio_w, ratio_h)
            
        self.ratio_label.setText(ratio_text)

    def on_quality_changed(self, index):
        """处理质量下拉框变化事件"""
        if not self.custom_quality_radio.isChecked():
            quality_text = self.quality_combo.currentText()
            quality_value = int(quality_text.replace('%', ''))
            self.quality_spin.setValue(quality_value)

    def toggle_quality_input(self, checked):
        """切换质量输入模式"""
        self.quality_combo.setEnabled(not checked)
        self.quality_spin.setEnabled(checked)
        
        if checked:
            self.quality_spin.setFocus()
        else:
            self.on_quality_changed(self.quality_combo.currentIndex())

    def on_ratio_changed(self, state):
        """当宽高比选项改变时更新描述"""
        self.update_ratio()

    def update_processing_preview(self):
        """更新处理预览标签"""
        input_path = self.file_manager.normalize_path(self.input_folder_edit.text())
        if not input_path or not os.path.exists(input_path):
            self.processing_preview_label.setText("")
            return
        
        # 简化的预览更新
        if self.process_subfolders_check.isChecked():
            preview_text = self.config_manager.get_text("folder_settings.preview_subfolders")
            self.processing_preview_label.setText(preview_text)
        else:
            preview_text = self.config_manager.get_text("folder_settings.preview_current")
            self.processing_preview_label.setText(preview_text)

    def check_folder_and_offer_options(self, folder: str):
        """检查文件夹并提供选择选项"""
        try:
            # 获取支持的格式
            supported_formats = tuple('.' + fmt.lower() for fmt in ['jpg', 'jpeg', 'png', 'bmp', 'tiff', 'webp'])
            
            # 获取当前文件夹中的图片
            current_images = self.file_manager.get_images_in_folder(folder, include_subfolders=False)
            
            # 检查子文件夹
            subfolder_info = self.file_manager.check_subfolders_for_images(folder)
            
            total_images = len(current_images) + subfolder_info['total_images']
            
            if total_images == 0:
                self.dialog_manager.show_info_message(
                    "提示",
                    "选择的文件夹中没有找到支持的图片文件，子文件夹中也没有找到图片文件。\n"
                    f"支持的格式：jpg, jpeg, png, bmp, tiff, webp\n\n"
                    "请选择包含图片文件的文件夹。"
                )
                self.input_folder_edit.clear()
                return
            
            # 根据情况显示不同的选择对话框
            self._handle_folder_selection(folder, current_images, subfolder_info, total_images)
            
        except Exception as e:
            logger.error(f"检查文件夹时出错: {e}")
            self.dialog_manager.show_warning_message("错误", f"无法访问文件夹内容：{str(e)}")

    def _handle_folder_selection(self, folder: str, current_images: list, subfolder_info: dict, total_images: int):
        """处理文件夹选择逻辑"""
        if current_images and not subfolder_info['has_images']:
            # 只有当前文件夹有图片
            self._handle_current_folder_only(current_images)
        elif not current_images and subfolder_info['has_images']:
            # 只有子文件夹有图片
            self._handle_subfolders_only(folder, subfolder_info)
        else:
            # 当前文件夹和子文件夹都有图片
            self._handle_both_folders(folder, current_images, subfolder_info, total_images)

    def _handle_current_folder_only(self, current_images: list):
        """处理仅当前文件夹有图片的情况"""
        reply = self.dialog_manager.show_processing_mode_dialog(
            "选择处理模式",
            f"检测到当前文件夹中有 {len(current_images)} 张图片。\n\n您希望：",
            [
                ("批量处理", "批量处理当前文件夹中的所有图片"),
                ("选择特定图片", "从当前文件夹中选择特定的图片进行处理")
            ]
        )
        
        if reply == 0:  # 批量处理
            self.process_subfolders_check.setChecked(False)
            self.dialog_manager.show_info_message(
                "设置已更新",
                f"将批量处理当前文件夹中的 {len(current_images)} 个图片文件。"
            )
        elif reply == 1:  # 选择特定图片
            selected = self.dialog_manager.select_multiple_images_from_folder("", current_images)
            if selected:
                self.processing_manager.setup_multiple_images_mode(selected)

    def _handle_subfolders_only(self, folder: str, subfolder_info: dict):
        """处理仅子文件夹有图片的情况"""
        reply = self.dialog_manager.show_processing_mode_dialog(
            "检测到子文件夹中的图片",
            f"检测到子文件夹中有 {subfolder_info['total_images']} 张图片。\n\n您希望：",
            [
                ("处理子文件夹", "批量处理所有子文件夹中的图片文件"),
                ("选择特定图片", "从子文件夹中选择特定的图片进行处理"),
                ("重新选择", "重新选择包含图片文件的文件夹")
            ]
        )
        
        if reply == 0:  # 处理子文件夹
            self.process_subfolders_check.setChecked(True)
            self.dialog_manager.show_info_message(
                "设置已更新",
                "已自动勾选'处理子文件夹'选项。"
            )
        elif reply == 1:  # 选择特定图片
            selected = self.dialog_manager.select_multiple_images_from_subfolders(folder, subfolder_info)
            if selected:
                self.processing_manager.setup_multiple_images_mode(selected)
        elif reply == 2:  # 重新选择
            self.input_folder_edit.clear()

    def _handle_both_folders(self, folder: str, current_images: list, subfolder_info: dict, total_images: int):
        """处理当前文件夹和子文件夹都有图片的情况"""
        reply = self.dialog_manager.show_processing_mode_dialog(
            "选择处理范围",
            f"检测到文件夹中的图片：\n\n"
            f"📁 当前文件夹：{len(current_images)} 个图片文件\n"
            f"📂 子文件夹：{subfolder_info['total_images']} 个图片文件\n"
            f"📊 总计：{total_images} 个图片文件\n\n您希望：",
            [
                ("处理所有图片", "处理所有图片（包括子文件夹中的图片）"),
                ("仅处理当前文件夹", "仅处理当前文件夹中的图片"),
                ("仅处理所有子文件夹", "仅处理所有子文件夹中的图片"),
                ("选择特定图片", "从所有图片中选择特定的图片进行处理")
            ]
        )
        
        if reply == 0:  # 处理所有图片
            self.process_subfolders_check.setChecked(True)
            self.dialog_manager.show_info_message(
                "设置已更新",
                f"将处理总计 {total_images} 个图片文件。"
            )
        elif reply == 1:  # 仅处理当前文件夹
            self.process_subfolders_check.setChecked(False)
            self.dialog_manager.show_info_message(
                "设置已更新",
                f"将仅处理当前文件夹中的 {len(current_images)} 个图片文件。"
            )
        elif reply == 2:  # 仅处理所有子文件夹
            self.processing_manager.setup_subfolders_only_mode(folder, subfolder_info)
        elif reply == 3:  # 选择特定图片
            selected = self.dialog_manager.select_multiple_images_from_all(folder, current_images, subfolder_info)
            if selected:
                self.processing_manager.setup_multiple_images_mode(selected)

    def start_processing(self):
        """开始处理"""
        try:
            # 更新配置
            if not self.processing_manager.update_config_from_ui():
                return
            
            # 智能冲突检测
            if self.processing_manager.detect_processing_conflicts():
                return
            
            # 验证输入
            if not self.processing_manager.validate_processing_inputs():
                return
            
            # 检查尺寸冲突
            if not self.processing_manager.check_size_conflicts():
                return
            
            # 检查覆盖冲突
            if not self.processing_manager.check_overwrite_conflicts():
                return
            
            # 确保输出文件夹存在
            output_folder = self.file_manager.normalize_path(self.output_folder_edit.text())
            try:
                os.makedirs(output_folder, exist_ok=True)
            except Exception as e:
                self.dialog_manager.show_error_message("错误", f"无法创建输出文件夹: {str(e)}")
                return
            
            # 更新UI状态
            self._start_processing_ui()
            
            # 创建任务配置
            task_config = self.processing_manager.create_task_config()
            if not task_config:
                self._reset_ui_state()
                return
            
            # 初始化进度管理器
            total_files = self.processing_manager.estimate_total_files(task_config)
            self.progress_manager = AdvancedProgressManager(total_files)
            
            # 创建并启动工作器
            self.current_worker = UnifiedProcessingWorker(task_config)
            self._connect_worker_signals()
            self.current_worker.start()
            
            logger.info(f"开始处理 - 任务类型: {task_config.task_type.value}")
            
        except Exception as e:
            error_msg = UserFriendlyErrorHandler.get_user_message(e)
            self.dialog_manager.show_error_message("错误", f"启动处理失败：{error_msg}")
            logger.error(f"启动处理失败: {e}")
            self._reset_ui_state()

    def _start_processing_ui(self):
        """开始处理时的UI更新"""
        self.start_button.setVisible(False)
        self.cancel_button.setEnabled(True)
        self.cancel_button.setVisible(True)
        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(0)
        self.current_file_label.setText(self.config_manager.get_text("progress_section.preparing"))

    def _connect_worker_signals(self):
        """连接工作器信号"""
        if self.current_worker:
            self.current_worker.progress_signal.connect(self.update_progress)
            self.current_worker.status_signal.connect(self._update_status)
            self.current_worker.file_signal.connect(self._update_current_file)
            self.current_worker.finished_signal.connect(self.on_processing_finished)
            self.current_worker.error_signal.connect(self.on_processing_error)
            self.current_worker.finished.connect(self._on_worker_thread_finished)

    def _cancel_processing(self):
        """取消处理"""
        if self.current_worker and self.current_worker.isRunning():
            reply = self.dialog_manager.show_question_dialog(
                "确认取消", 
                "确定要取消当前处理吗？已处理的文件将保留。"
            )
            
            if reply == QMessageBox.Yes:
                self.current_worker.cancel()
                self.cancel_button.setEnabled(False)
                self.current_file_label.setText("正在取消，请稍候...")
                logger.info("用户请求取消处理")

    def _on_worker_thread_finished(self):
        """工作线程真正结束后：若为取消则重置 UI，避免与下一次任务并发"""
        worker = self.sender()
        if worker is not None and getattr(worker, 'is_cancelled', False):
            self._reset_ui_state()
            self.current_file_label.setText(self.config_manager.get_text("progress_section.cancelled"))
            logger.info("用户取消了处理")

    def closeEvent(self, event):
        """关闭窗口前等待后台线程安全结束，避免销毁运行中的 QThread"""
        if self.current_worker and self.current_worker.isRunning():
            self.current_worker.cancel()
            if not self.current_worker.wait(3000):
                self.dialog_manager.show_warning_message("正在取消", "后台任务正在停止，请稍候再关闭窗口。")
                event.ignore()
                return
        event.accept()

    def _reset_ui_state(self):
        """重置UI状态"""
        self.start_button.setEnabled(True)
        self.start_button.setText("开始处理")
        self.start_button.setVisible(True)
        
        self.cancel_button.setEnabled(False)
        self.cancel_button.setVisible(False)
            
        self.progress_bar.setVisible(False)
        self.progress_bar.setValue(0)
        
        self.current_file_label.setText(self.config_manager.get_text("progress_section.waiting_status"))
        self.detailed_progress_label.setText("")

    def update_progress(self, value):
        """更新进度条"""
        self.progress_bar.setValue(value)

    def _update_status(self, status: str):
        """更新状态信息"""
        if hasattr(self, 'status_label'):
            self.status_label.setText(status)

    def _update_current_file(self, filename: str):
        """更新当前处理文件"""
        text_template = self.config_manager.get_text("progress_section.processing")
        self.current_file_label.setText(text_template.format(filename))

    def _update_status_display(self):
        """更新状态显示"""
        if (self.progress_manager and 
            self.current_worker and 
            self.current_worker.isRunning()):
            try:
                progress_info = self.progress_manager.update_progress(
                    self.progress_bar.value(),
                    self.current_file_label.text()
                )
                
                # 格式化时间
                elapsed = int(progress_info['elapsed_time'])
                remaining = int(progress_info['remaining_time'])
                
                elapsed_str = f"{elapsed//60:02d}:{elapsed%60:02d}"
                remaining_str = f"{remaining//60:02d}:{remaining%60:02d}"
                
                detail_text = (
                    f"已完成: {progress_info['completed']}/{progress_info['total']} | "
                    f"已用时间: {elapsed_str} | "
                    f"剩余时间: {remaining_str} | "
                    f"速度: {progress_info['speed']:.1f} 文件/秒"
                )
                
                self.detailed_progress_label.setText(detail_text)
                
            except Exception as e:
                logger.error(f"更新状态显示失败: {e}")

    def on_processing_finished(self, stats):
        """处理完成"""
        self._reset_ui_state()
        duration = stats['end_time'] - stats['start_time']
        
        # 构建详细的完成消息
        message = f"🎉 图片压缩处理完成！\n\n"
        message += f"📊 处理统计：\n"
        message += f"• 总文件数：{stats['total_files']} 个\n"
        message += f"• 成功处理：{stats['processed_files']} 个\n"
        message += f"• 处理失败：{stats['failed_files']} 个\n"
        message += f"• 处理耗时：{duration:.2f} 秒\n"
        
        # 添加输出位置信息
        output_folder = self.file_manager.normalize_path(self.output_folder_edit.text())
        message += f"\n📁 压缩后的图片已保存到：\n{output_folder}\n\n"
        
        if stats['processed_files'] > 0:
            message += "✅ 您可以前往输出文件夹查看压缩后的图片。"
        else:
            message += "⚠️ 没有图片被成功处理，请检查输入文件夹和设置。"
        
        self.dialog_manager.show_info_message("处理完成", message)

    def on_processing_error(self, error_message):
        """处理错误"""
        self._reset_ui_state()
        self.dialog_manager.show_error_message("错误", f"处理过程中出现错误：{error_message}")

    def resizeEvent(self, event):
        """窗口大小变化事件"""
        super().resizeEvent(event)
        # 重新设置背景
        bg_config = self.config_manager.get_background_config()
        self.style_manager.set_background(bg_config)

    def get_text_safe(self, key: str, default: str = "") -> str:
        """安全的文本获取方法"""
        return self.config_manager.get_text_safe(key, default) 