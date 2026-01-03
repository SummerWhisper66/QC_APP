#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
处理管理模块
负责图片处理逻辑和冲突检测
"""

import os
from pathlib import Path
from typing import Optional, Dict, List
from PyQt5.QtCore import QTimer
from PyQt5.QtWidgets import QMessageBox

try:
    from CompressImagesCore import ProcessingConfig, ImageProcessor, UserFriendlyErrorHandler
    from UnifiedWorker import UnifiedProcessingWorker, TaskType, TaskConfig, AdvancedProgressManager
    from logger_config import get_logger
except ImportError:
    # 如果直接导入失败，尝试从当前目录导入
    import sys
    import os
    current_dir = os.path.dirname(os.path.abspath(__file__))
    if current_dir not in sys.path:
        sys.path.insert(0, current_dir)
    from CompressImagesCore import ProcessingConfig, ImageProcessor, UserFriendlyErrorHandler
    from UnifiedWorker import UnifiedProcessingWorker, TaskType, TaskConfig, AdvancedProgressManager
    from logger_config import get_logger

logger = get_logger()


class ProcessingManager:
    """处理管理器"""
    
    def __init__(self, parent_widget, config_manager, file_manager, dialog_manager):
        self.parent = parent_widget
        self.config_manager = config_manager
        self.file_manager = file_manager
        self.dialog_manager = dialog_manager
        
        # 初始化处理相关属性
        self.config = None
        self.processor = None
        self.current_worker = None
        self.progress_manager = None
        
        # 初始化处理模式
        self.multiple_images_mode = False
        self.selected_image_paths = []
        self.subfolders_only_mode = False
        self.input_folder_path = ""
        self.subfolder_info = {}
        
    def initialize_processor(self):
        """初始化处理器"""
        try:
            default_settings = self.config_manager.get_default_settings()
            self.config = ProcessingConfig(
                target_width=default_settings.get("target_size", {}).get("width", 800),
                target_height=default_settings.get("target_size", {}).get("height", 600),
                quality=default_settings.get("quality", 85),
                format=default_settings.get("format", "JPEG"),
                maintain_aspect_ratio=default_settings.get("maintain_aspect_ratio", True)
            )
            
            self.processor = ImageProcessor(self.config)
            logger.info("处理器初始化成功")
            return True
        except Exception as e:
            logger.error(f"初始化处理器失败: {e}")
            return False

    def update_config_from_ui(self):
        """从UI更新配置"""
        try:
            if not self.config:
                self.initialize_processor()
            
            self.config.target_width = self.parent.width_edit.value()
            self.config.target_height = self.parent.height_edit.value()
            
            # 更新获取质量的方式
            if self.parent.custom_quality_radio.isChecked():
                self.config.quality = self.parent.quality_spin.value()
            else:
                quality_text = self.parent.quality_combo.currentText()
                self.config.quality = int(quality_text.replace('%', ''))
                
            self.config.format = self.parent.format_combo.currentText()
            self.config.maintain_aspect_ratio = self.parent.maintain_ratio_check.isChecked()
            self.config.process_subfolders = self.parent.process_subfolders_check.isChecked()
            
            # 重新初始化处理器以应用新配置
            self.processor = ImageProcessor(self.config)
            return True
        except Exception as e:
            logger.error(f"更新配置失败: {e}")
            return False

    def detect_processing_conflicts(self) -> bool:
        """检测处理设置冲突并提供解决方案"""
        try:
            # 首先检查多图片选择模式的设置冲突
            if self.multiple_images_mode:
                # 检查用户是否错误勾选了"处理子文件夹"复选框
                if self.parent.process_subfolders_check.isChecked():
                    reply = self.dialog_manager.show_question_dialog(
                        "⚠️ 设置冲突检测",
                        "您当前处于'选择特定图片'模式，但勾选了'处理子文件夹'选项。\n\n"
                        f"这两种模式相互冲突：\n"
                        f"• 选择特定图片模式：只处理您选定的 {len(self.selected_image_paths)} 张图片\n"
                        f"• 处理子文件夹模式：处理整个文件夹结构中的所有图片\n\n"
                        "请选择以下操作：\n"
                        "• 点击'是'：取消勾选'处理子文件夹'选项，仅处理选定的图片\n"
                        "• 点击'否'：退出特定图片模式，改为处理整个文件夹\n"
                        "• 点击'取消'：返回重新设置",
                        QMessageBox.Yes | QMessageBox.No | QMessageBox.Cancel,
                        QMessageBox.Yes
                    )
                    
                    if reply == QMessageBox.Yes:
                        # 取消勾选"处理子文件夹"选项，保持多图片模式
                        self.parent.process_subfolders_check.setChecked(False)
                        self.dialog_manager.show_info_message(
                            "设置已修复",
                            f"已取消勾选'处理子文件夹'选项。\n\n"
                            f"将继续处理您选定的 {len(self.selected_image_paths)} 张图片。\n\n"
                            "请再次点击'开始处理'按钮。"
                        )
                        return True  # 需要用户重新点击开始处理
                    elif reply == QMessageBox.No:
                        # 退出多图片模式，重置为普通文件夹模式
                        self.reset_processing_modes()
                        self.dialog_manager.show_info_message(
                            "模式已重置",
                            "已退出'选择特定图片'模式。\n\n"
                            "程序将处理整个文件夹结构中的图片。\n\n"
                            "请确认设置后再次点击'开始处理'按钮。"
                        )
                        return True  # 需要停止处理，让用户重新确认
                    else:
                        # 用户选择取消，直接返回
                        logger.info("用户取消了多图片模式冲突解决")
                        return True  # 需要停止处理
            
            # 检查子文件夹模式的设置冲突
            if self.subfolders_only_mode:
                # 检查用户是否取消了"处理子文件夹"复选框
                if not self.parent.process_subfolders_check.isChecked():
                    reply = self.dialog_manager.show_question_dialog(
                        "⚠️ 设置冲突检测",
                        "您当前处于'仅处理所有子文件夹'模式，但'处理子文件夹'选项未勾选。\n\n"
                        "这会导致程序无法正确处理子文件夹中的图片。\n\n"
                        "请选择以下操作：\n"
                        "• 点击'是'：自动勾选'处理子文件夹'选项并继续处理\n"
                        "• 点击'否'：重新选择处理模式\n"
                        "• 点击'取消'：返回设置界面",
                        QMessageBox.Yes | QMessageBox.No | QMessageBox.Cancel,  # Yes | No | Cancel
                        QMessageBox.Yes  # Yes
                    )
                    
                    if reply == QMessageBox.Yes:
                        # 自动勾选"处理子文件夹"选项
                        self.parent.process_subfolders_check.setChecked(True)
                        self.dialog_manager.show_info_message(
                            "设置已修复",
                            "已自动勾选'处理子文件夹'选项。\n\n"
                            f"将继续处理子文件夹中的 {self.subfolder_info.get('total_images', 0)} 张图片。\n\n"
                            "请再次点击'开始处理'按钮。"
                        )
                        return True  # 需要用户重新点击开始处理
                    elif reply == QMessageBox.No:
                        # 重置子文件夹模式，让用户重新选择
                        self.reset_processing_modes()
                        self.dialog_manager.show_info_message(
                            "模式已重置",
                            "已退出'仅处理所有子文件夹'模式。\n\n"
                            "请重新选择输入文件夹和处理模式。"
                        )
                        return True  # 需要停止处理
                    else:
                        # 用户选择取消，直接返回
                        return True  # 需要停止处理
            
            # 检查是否在普通文件夹模式下错误勾选了"处理子文件夹"
            if not self.multiple_images_mode and not self.subfolders_only_mode:
                input_path = self.file_manager.normalize_path(self.parent.input_folder_edit.text())
                if not input_path or not os.path.exists(input_path):
                    return False  # 让后续验证处理这个错误
                
                # 检查用户是否勾选了"处理子文件夹"
                if self.parent.process_subfolders_check.isChecked():
                    # 检查是否存在深度嵌套的子文件夹结构
                    nested_info = self.file_manager.check_nested_subfolders(input_path)
                    
                    if nested_info['has_nested']:
                        # 构建详细的警告信息
                        total_with_nested = self.file_manager.count_images_in_folder(input_path, include_subfolders=True)
                        total_without_nested = self.file_manager.count_images_in_folder(input_path, include_subfolders=False)
                        direct_subfolders = self.file_manager.check_subfolders_for_images(input_path)
                        
                        warning_message = (
                            "⚠️ 检测到深度嵌套的子文件夹结构！\n\n"
                            f"📁 文件夹结构分析：\n"
                            f"• 根目录图片：{total_without_nested} 张\n"
                            f"• 第一层子文件夹图片：{direct_subfolders['total_images']} 张\n"
                            f"• 深度嵌套图片：{nested_info['total_nested_images']} 张\n"
                            f"• 最深嵌套层级：{nested_info['max_depth_found']} 层\n"
                            f"• 总计图片：{total_with_nested} 张\n\n"
                            "🔍 嵌套文件夹详情：\n"
                        )
                        
                        # 添加前几个嵌套文件夹的详细信息
                        for i, folder_info in enumerate(nested_info['nested_folders'][:5]):  # 只显示前5个
                            warning_message += f"  └─ {folder_info['path']} (深度{folder_info['depth']}层: {folder_info['images']}张图片)\n"
                        
                        if len(nested_info['nested_folders']) > 5:
                            warning_message += f"  └─ ...还有{len(nested_info['nested_folders']) - 5}个嵌套文件夹\n"
                        
                        warning_message += (
                            "\n⚠️ 重要提醒：\n"
                            "启用'处理子文件夹'选项将会递归处理所有嵌套层级的图片文件！\n"
                            f"这意味着将处理总共 {total_with_nested} 张图片，包括深度嵌套的文件。\n\n"
                            "🤔 您希望如何处理？\n"
                            "• 点击'是'：继续处理所有嵌套文件夹中的图片\n"
                            "• 点击'否'：仅处理第一层子文件夹中的图片\n"
                            "• 点击'取消'：返回重新选择文件夹或调整设置"
                        )
                        
                        reply = self.dialog_manager.show_question_dialog(
                            "嵌套子文件夹警告",
                            warning_message,
                            QMessageBox.Yes | QMessageBox.No | QMessageBox.Cancel,
                            QMessageBox.Cancel  # 默认选择取消，让用户仔细考虑
                        )
                        
                        if reply == QMessageBox.Yes:
                            # 用户确认继续处理所有嵌套文件夹
                            self.dialog_manager.show_info_message(
                                "确认处理",
                                f"✅ 您已确认处理所有嵌套文件夹。\n\n"
                                f"将处理总共 {total_with_nested} 张图片，包括：\n"
                                f"• 根目录：{total_without_nested} 张\n"
                                f"• 第一层子文件夹：{direct_subfolders['total_images']} 张\n"
                                f"• 深度嵌套文件夹：{nested_info['total_nested_images']} 张\n\n"
                                "处理可能需要较长时间，请耐心等待。"
                            )
                            # 继续处理，不需要返回True
                        elif reply == QMessageBox.No:
                            # 用户选择仅处理第一层子文件夹
                            self.dialog_manager.show_info_message(
                                "处理方式调整",
                                "ℹ️ 由于当前程序限制，暂时无法仅处理第一层子文件夹。\n\n"
                                "建议您：\n"
                                "1. 取消勾选'处理子文件夹'选项，仅处理根目录图片\n"
                                "2. 或者手动选择要处理的特定子文件夹\n"
                                "3. 或者继续处理所有嵌套文件夹\n\n"
                                "请重新调整设置后再次点击'开始处理'。"
                            )
                            return True  # 停止处理，让用户重新设置
                        else:
                            # 用户选择取消
                            return True  # 停止处理
                    
                    # 获取当前文件夹和子文件夹的图片统计
                    current_images = self.file_manager.count_images_in_folder(input_path, include_subfolders=False)
                    subfolder_info = self.file_manager.check_subfolders_for_images(input_path)
                    
                    # 检查是否没有子文件夹但勾选了"处理子文件夹"
                    if current_images > 0 and not subfolder_info['has_images']:
                        # 冲突：文件夹中没有子文件夹，但用户勾选了"处理子文件夹"
                        reply = self.dialog_manager.show_question_dialog(
                            "⚠️ 设置冲突检测",
                            f"检测到无效的设置：\n\n"
                            f"📁 当前文件夹：{current_images} 个图片文件\n"
                            f"📂 子文件夹：0 个子文件夹（无图片）\n\n"
                            f"您勾选了'处理子文件夹'选项，但当前文件夹中没有任何子文件夹。\n"
                            f"这个设置是无效的，不会产生任何额外效果。\n\n"
                            f"请选择以下操作：\n"
                            f"• 点击'是'：自动取消勾选'处理子文件夹'选项并继续\n"
                            f"• 点击'否'：重新选择包含子文件夹的输入文件夹\n"
                            f"• 点击'取消'：返回重新设置",
                            buttons=QMessageBox.Yes | QMessageBox.No | QMessageBox.Cancel,
                            default_button=QMessageBox.Yes
                        )
                        
                        if reply == QMessageBox.Yes:
                            # 自动取消勾选"处理子文件夹"选项
                            self.parent.process_subfolders_check.setChecked(False)
                            self.dialog_manager.show_info_message(
                                "设置已修复",
                                f"已取消勾选'处理子文件夹'选项。\n\n"
                                f"将处理当前文件夹中的 {current_images} 个图片文件。\n\n"
                                "请再次点击'开始处理'按钮。"
                            )
                            return True  # 需要用户重新点击开始处理
                        elif reply == QMessageBox.No:
                            # 用户选择重新选择输入文件夹
                            self.reset_processing_modes()
                            self.parent.input_folder_edit.clear()
                            self.dialog_manager.show_info_message(
                                "请重新选择文件夹",
                                "已清空当前输入文件夹。\n\n"
                                "请选择一个包含子文件夹的文件夹，\n"
                                "这样'处理子文件夹'选项才会有意义。\n\n"
                                "或者选择文件夹后取消勾选'处理子文件夹'选项。"
                            )
                            return True  # 阻止继续处理，让用户重新选择
                        else:
                            # 用户选择取消
                            logger.info("用户取消了无效设置的处理")
                            return True  # 阻止继续处理
                    
                    elif current_images > 0 and subfolder_info['has_images']:
                        # 存在冲突：当前文件夹和子文件夹都有图片，但用户可能只想处理当前文件夹
                        total_images = current_images + subfolder_info['total_images']
                        
                        # 显示冲突警告对话框
                        reply = self.dialog_manager.show_question_dialog(
                            "⚠️ 处理范围确认",
                            f"检测到潜在的处理范围冲突：\n\n"
                            f"📁 当前文件夹：{current_images} 个图片文件\n"
                            f"📂 子文件夹：{subfolder_info['total_images']} 个图片文件（{subfolder_info['folder_count']} 个子文件夹）\n"
                            f"📊 总计：{total_images} 个图片文件\n\n"
                            f"您当前勾选了'处理子文件夹'选项，这意味着将处理所有 {total_images} 个图片文件。\n\n"
                            f"请确认您的处理意图：\n"
                            f"• 点击'是'：处理所有图片（当前文件夹 + 子文件夹）\n"
                            f"• 点击'否'：仅处理当前文件夹中的 {current_images} 个图片\n"
                            f"• 点击'取消'：重新选择处理方式",
                            buttons=QMessageBox.Yes | QMessageBox.No | QMessageBox.Cancel,
                            default_button=QMessageBox.No
                        )
                        
                        if reply == QMessageBox.Yes:
                            # 用户确认处理所有图片，直接继续处理
                            logger.info(f"用户确认处理所有 {total_images} 个图片文件")
                            return False  # 继续处理
                        elif reply == QMessageBox.No:
                            # 用户只想处理当前文件夹
                            self.parent.process_subfolders_check.setChecked(False)
                            self.dialog_manager.show_info_message(
                                "设置已更新",
                                f"已取消勾选'处理子文件夹'选项。\n\n"
                                f"将仅处理当前文件夹中的 {current_images} 个图片文件。\n"
                                f"子文件夹中的 {subfolder_info['total_images']} 个图片将被忽略。\n\n"
                                f"请再次点击'开始处理'按钮。"
                            )
                            return True  # 阻止继续处理，让用户重新开始
                        elif reply == QMessageBox.Cancel:
                            # 用户选择取消，返回重新选择处理方式
                            logger.info("用户取消了处理范围确认")
                            return True  # 阻止继续处理
                        else:
                            # 其他情况（如ESC键或关闭对话框）
                            logger.info("用户关闭了处理范围确认对话框")
                            return True  # 阻止继续处理
            
            return False  # 没有冲突，继续处理
        except Exception as e:
            logger.error(f"检测处理冲突失败: {e}")
            return False

    def validate_processing_inputs(self) -> bool:
        """验证处理输入"""
        try:
            # 根据处理模式获取正确的输入路径
            if self.subfolders_only_mode:
                # 子文件夹模式：使用存储的路径
                input_folder = self.input_folder_path
                if not input_folder:
                    self.dialog_manager.show_warning_message("输入错误", "子文件夹模式下输入路径未设置")
                    return False
            elif self.multiple_images_mode:
                # 多图片模式：不需要验证输入文件夹，而是验证图片路径
                if not self.selected_image_paths:
                    self.dialog_manager.show_warning_message("输入错误", "请选择要处理的图片")
                    return False
                # 验证所有图片路径是否存在
                for img_path in self.selected_image_paths:
                    if not Path(img_path).exists():
                        self.dialog_manager.show_warning_message("输入错误", f"图片文件不存在: {img_path}")
                        return False
                input_folder = None  # 多图片模式不需要验证输入文件夹
            else:
                # 普通文件夹模式：使用UI输入框的值
                input_folder = self.parent.input_folder_edit.text().strip()
                if not input_folder:
                    self.dialog_manager.show_warning_message("输入错误", "请选择输入文件夹")
                    return False
            
            # 验证输出文件夹
            output_folder = self.parent.output_folder_edit.text().strip()
            if not output_folder:
                self.dialog_manager.show_warning_message("输入错误", "请选择输出文件夹")
                return False
            
            # 验证输入文件夹是否存在（仅在需要时）
            if input_folder and not Path(input_folder).exists():
                self.dialog_manager.show_warning_message("输入错误", "输入文件夹不存在")
                return False
            
            # 检查输出文件夹是否可写
            try:
                output_path = Path(output_folder)
                output_path.mkdir(parents=True, exist_ok=True)
            except Exception as e:
                self.dialog_manager.show_warning_message("输入错误", f"无法创建输出文件夹：{str(e)}")
                return False
            
            return True
        except Exception as e:
            logger.error(f"验证处理输入失败: {e}")
            return False

    def check_size_conflicts(self) -> bool:
        """检查尺寸冲突"""
        try:
            # 获取目标尺寸
            target_width = self.parent.width_edit.value()
            target_height = self.parent.height_edit.value()
            
            # 检查输入路径中的图片尺寸
            if self.subfolders_only_mode:
                size_comparison_result = self.file_manager.check_subfolders_images_size(
                    self.input_folder_path, self.subfolder_info, target_width, target_height
                )
            elif self.multiple_images_mode:
                size_comparison_result = self.file_manager.check_multiple_images_size(
                    self.selected_image_paths, target_width, target_height
                )
            else:
                input_path = self.file_manager.normalize_path(self.parent.input_folder_edit.text())
                size_comparison_result = self.file_manager.check_image_sizes(
                    input_path, target_width, target_height, self.config.process_subfolders
                )
            
            if size_comparison_result == "equal":
                # 目标尺寸等于原图尺寸
                self.dialog_manager.show_warning_message(
                    "警告", 
                    f"您输入的目标尺寸（{target_width}x{target_height}）等于原图的尺寸，此应用不会做任何操作。\n\n"
                    "请修改目标尺寸：\n"
                    "• 如果要压缩图片，请设置更小的尺寸\n"
                    "• 如果要放大图片，请使用图片放大高清化应用程序\n\n"
                    "建议的压缩尺寸：1600x1200 或 1920x1080"
                )
                return False
            elif size_comparison_result == "larger":
                # 目标尺寸大于原图尺寸
                self.dialog_manager.show_warning_message(
                    "警告",
                    f"您所填写的目标尺寸（{target_width}x{target_height}）大于原图的尺寸大小。\n\n"
                    "这意味着您想要放大图片，但此应用程序是用于压缩图片的。\n\n"
                    "建议：\n"
                    "• 如果要压缩图片，请设置更小的尺寸（如1600x1200）\n"
                    "• 如果要放大图片，请使用图片放大高清化应用程序"
                )
                return False
            
            return True
        except Exception as e:
            logger.error(f"检查尺寸冲突失败: {e}")
            return False

    def check_overwrite_conflicts(self) -> bool:
        """检查覆盖冲突"""
        try:
            # 检查输入输出路径是否相同（覆盖确认）
            output_folder = self.file_manager.normalize_path(self.parent.output_folder_edit.text())
            should_check_overwrite = False
            overwrite_message = ""
            
            if self.subfolders_only_mode:
                # 子文件夹模式：检查输入输出路径是否相同
                if os.path.normpath(self.input_folder_path) == os.path.normpath(output_folder):
                    should_check_overwrite = True
                    overwrite_message = "输出文件夹与输入文件夹相同，压缩后的图片将覆盖子文件夹中的原图。\n是否继续？"
            elif not self.multiple_images_mode:
                # 普通文件夹模式：检查输入输出路径是否相同
                input_path = self.file_manager.normalize_path(self.parent.input_folder_edit.text())
                if os.path.normpath(input_path) == os.path.normpath(output_folder):
                    should_check_overwrite = True
                    overwrite_message = "输出的目标文件夹与源文件夹相同，运行后是否需要覆盖源文件夹中的内容？"
            
            if should_check_overwrite:
                reply = self.dialog_manager.show_question_dialog(
                    "确认覆盖",
                    overwrite_message
                )
                if reply != QMessageBox.Yes:  # 不是Yes
                    return False
            
            return True
        except Exception as e:
            logger.error(f"检查覆盖冲突失败: {e}")
            return False

    def create_task_config(self) -> Optional[TaskConfig]:
        """创建任务配置"""
        try:
            output_folder = self.parent.output_folder_edit.text().strip()
            
            # 检查处理模式
            if self.selected_image_paths:
                # 多图片模式
                return TaskConfig(
                    task_type=TaskType.MULTIPLE_IMAGES,
                    processor=self.processor,
                    output_folder=output_folder,
                    image_paths=self.selected_image_paths
                )
            elif self.subfolder_info:
                # 子文件夹模式：使用存储的路径
                return TaskConfig(
                    task_type=TaskType.SUBFOLDERS_ONLY,
                    processor=self.processor,
                    input_folder=self.input_folder_path,  # 使用存储的实际路径
                    output_folder=output_folder,
                    subfolder_info=self.subfolder_info
                )
            else:
                # 目录模式：使用UI输入框的值
                input_folder = self.parent.input_folder_edit.text().strip()
                return TaskConfig(
                    task_type=TaskType.DIRECTORY,
                    processor=self.processor,
                    input_folder=input_folder,
                    output_folder=output_folder
                )
                
        except Exception as e:
            logger.error(f"创建任务配置失败: {e}")
            return None

    def estimate_total_files(self, task_config: TaskConfig) -> int:
        """估算总文件数"""
        try:
            if task_config.task_type == TaskType.MULTIPLE_IMAGES:
                return len(task_config.image_paths) if task_config.image_paths else 0
            elif task_config.task_type == TaskType.SUBFOLDERS_ONLY:
                return task_config.subfolder_info.get('total_images', 0) if task_config.subfolder_info else 0
            else:
                # 目录模式 - 快速估算
                try:
                    files = task_config.processor.get_all_image_files(task_config.input_folder)
                    return len(files)
                except:
                    return 100  # 默认估值
        except:
            return 100  # 默认估值

    def reset_processing_modes(self):
        """重置处理模式"""
        self.multiple_images_mode = False
        self.subfolders_only_mode = False
        self.selected_image_paths = []
        self.input_folder_path = ""
        self.subfolder_info = {}
        self.parent.input_folder_edit.clear()

    def setup_multiple_images_mode(self, selected_paths: List[str]):
        """设置多图片处理模式"""
        # 将选择的图片路径存储到一个特殊的属性中
        self.selected_image_paths = selected_paths
        self.multiple_images_mode = True
        
        # 自动取消勾选"处理子文件夹"选项，因为多图片模式不需要处理子文件夹
        self.parent.process_subfolders_check.setChecked(False)
        
        # 在输入框中显示选择的图片信息
        first_image_dir = os.path.dirname(selected_paths[0])
        self.parent.input_folder_edit.setText(f"已选择 {len(selected_paths)} 张图片 (来自: {first_image_dir})")
        
        # 显示确认信息
        self.dialog_manager.show_info_message(
            "选择完成",
            f"已选择 {len(selected_paths)} 张图片进行处理。\n\n"
            "您现在可以设置处理参数并开始处理。\n\n"
            "已自动取消勾选'处理子文件夹'选项。"
        )

    def setup_subfolders_only_mode(self, folder: str, subfolder_info: Dict):
        """设置仅处理子文件夹模式"""
        # 设置子文件夹处理模式
        self.subfolders_only_mode = True
        self.multiple_images_mode = False  # 不使用多图片模式
        self.input_folder_path = folder
        self.subfolder_info = subfolder_info
        
        # 自动勾选"处理子文件夹"选项，因为这个功能本质上就是要处理子文件夹
        self.parent.process_subfolders_check.setChecked(True)
        
        # 在输入框中显示选择的信息
        total_images = subfolder_info['total_images']
        self.parent.input_folder_edit.setText(f"已选择仅处理子文件夹模式 ({total_images} 张图片)")
        
        # 显示确认信息
        self.dialog_manager.show_info_message(
            "设置已更新",
            f"将仅处理子文件夹中的 {total_images} 张图片。\n"
            f"当前文件夹中的图片将被忽略。\n\n"
            f"涉及的子文件夹：{subfolder_info['folder_count']} 个\n\n"
            "压缩后的图片将保存在输出文件夹的对应子文件夹中，\n"
            "保持原有的文件夹结构。\n\n"
            "已自动勾选'处理子文件夹'选项。"
        ) 