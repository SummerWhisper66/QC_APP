#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
语言管理模块
Language Management Module
"""

class LanguageManager:
    """语言管理器"""
    
    def __init__(self):
        self.current_language = "zh_CN"  # 默认中文
        self.translations = {
            "zh_CN": {
                # 窗口标题
                "window_title": "图片重命名应用程序",
                "app_title": "图片批量重命名工具",
                
                # 菜单和按钮
                "language_label": "语言:",
                "chinese": "中文",
                "english": "English",
                "browse": "浏览",
                "start_rename": "开始重命名",
                "stop_process": "停止处理",
                "preview_sort": "预览排序",
                "help": "Help",
                
                # 分组框标题
                "folder_settings": "文件夹设置",
                "sort_settings": "排序设置",
                "rename_settings": "重命名设置",
                "process_progress": "处理进度",
                
                # 输入标签
                "input_folder": "输入文件夹:",
                "output_folder": "输出文件夹:",
                "sort_method": "排序方式:",
                "file_prefix": "文件名前缀:",
                "start_number": "起始编号:",
                
                # 占位符文本
                "input_placeholder": "选择包含图片的文件夹...",
                "output_placeholder": "选择输出文件夹...",
                
                # 复选框
                "copy_files": "复制文件（取消选中则移动文件）",
                "reverse_sort": "逆序排序",
                "inplace_rename": "原地重命名模式（将直接修改原文件名）",
                
                # 排序方式
                "sort_by_name": "按文件名排序",
                "sort_by_natural_name": "按自然文件名排序",
                "sort_by_creation_time": "按创建时间排序",
                "sort_by_modification_time": "按修改时间排序",
                "sort_by_size": "按文件大小排序",
                "sort_by_extension": "按文件扩展名排序",
                
                # 状态信息
                "ready": "就绪",
                "processing": "正在处理...",
                "process_stopped": "处理已停止",
                "completed": "完成",
                "error": "错误",
                "warning": "警告",
                "information": "信息",
                
                # 消息文本
                "select_input_folder": "请先选择输入文件夹！",
                "select_output_folder": "请先选择输出文件夹！",
                "input_folder_not_exist": "输入文件夹不存在！",
                "select_sort_method": "请选择排序方式！",
                "no_image_files": "输入文件夹中没有找到图片文件！",
                "preview_failed": "显示预览失败:",
                "processing_failed": "启动处理失败:",
                "help_failed": "显示帮助失败:",
                "completed_title": "完成",
                "error_title": "错误",
                
                # 文件夹选择对话框
                "select_input_folder_title": "选择输入文件夹",
                "select_output_folder_title": "选择输出文件夹",
                
                # 预览对话框
                "preview_title": "重命名预览",
                "preview_result_title": "重命名预览结果",
                "file_rename_table": "文件重命名对照表：",
                "confirm_and_start": "确认并开始重命名",
                "cancel": "取消",
                "operation_type": "操作类型：",
                "folder": "文件夹：",
                "source_folder": "源文件夹：",
                "target_folder": "目标文件夹：",
                "sort_method_label": "排序方式：",
                "file_prefix_label": "文件名前缀：",
                "start_number_label": "起始编号：",
                "inplace_rename_operation": "原地重命名",
                "copy_files_operation": "复制文件",
                "move_files_operation": "移动文件",
                "inplace_warning": "注意：原文件名将被直接替换！",
                "preview_stats": "预览显示前 {0} 个文件，共计 {1} 个文件将被处理",
                "no_image_files_found": "没有找到可处理的图片文件",
                "more_files_hint": "... 以及其他 {0} 个文件",
                "no_image_files_in_folder": "该文件夹中没有图片文件",
                
                # 消息框按钮
                "ok": "确定",
                "cancel_button": "取消",
                
                # 版权信息
                "copyright": "Copyright: MiemieY咩咩羊 | 2025.06.24"
            },
            
            "en_US": {
                # 窗口标题
                "window_title": "Image Renaming Application",
                "app_title": "Batch Image Renaming Tool",
                
                # 菜单和按钮
                "language_label": "Language:",
                "chinese": "中文",
                "english": "English",
                "browse": "Browse",
                "start_rename": "Start Rename",
                "stop_process": "Stop Process",
                "preview_sort": "Preview Sort",
                "help": "Help",
                
                # 分组框标题
                "folder_settings": "Folder Settings",
                "sort_settings": "Sort Settings",
                "rename_settings": "Rename Settings",
                "process_progress": "Process Progress",
                
                # 输入标签
                "input_folder": "Input Folder:",
                "output_folder": "Output Folder:",
                "sort_method": "Sort Method:",
                "file_prefix": "File Prefix:",
                "start_number": "Start Number:",
                
                # 占位符文本
                "input_placeholder": "Select folder containing images...",
                "output_placeholder": "Select output folder...",
                
                # 复选框
                "copy_files": "Copy Files (Uncheck to move files)",
                "reverse_sort": "Reverse Sort",
                "inplace_rename": "In-place Rename Mode (Will modify original filenames)",
                
                # 排序方式
                "sort_by_name": "Sort by Filename",
                "sort_by_natural_name": "Sort by Natural Filename",
                "sort_by_creation_time": "Sort by Creation Time",
                "sort_by_modification_time": "Sort by Modification Time",
                "sort_by_size": "Sort by File Size",
                "sort_by_extension": "Sort by File Extension",
                
                # 状态信息
                "ready": "Ready",
                "processing": "Processing...",
                "process_stopped": "Process Stopped",
                "completed": "Completed",
                "error": "Error",
                "warning": "Warning",
                "information": "Information",
                
                # 消息文本
                "select_input_folder": "Please select input folder first!",
                "select_output_folder": "Please select output folder first!",
                "input_folder_not_exist": "Input folder does not exist!",
                "select_sort_method": "Please select sort method!",
                "no_image_files": "No image files found in input folder!",
                "preview_failed": "Preview failed:",
                "processing_failed": "Processing failed:",
                "help_failed": "Help failed:",
                "completed_title": "Completed",
                "error_title": "Error",
                
                # 文件夹选择对话框
                "select_input_folder_title": "Select Input Folder",
                "select_output_folder_title": "Select Output Folder",
                
                # 预览对话框
                "preview_title": "Rename Preview",
                "preview_result_title": "Rename Preview Result",
                "file_rename_table": "File Rename Mapping Table:",
                "confirm_and_start": "Confirm and Start Rename",
                "cancel": "Cancel",
                "operation_type": "Operation Type:",
                "folder": "Folder:",
                "source_folder": "Source Folder:",
                "target_folder": "Target Folder:",
                "sort_method_label": "Sort Method:",
                "file_prefix_label": "File Prefix:",
                "start_number_label": "Start Number:",
                "inplace_rename_operation": "In-place Rename",
                "copy_files_operation": "Copy Files",
                "move_files_operation": "Move Files",
                "inplace_warning": "Note: Original filenames will be directly replaced!",
                "preview_stats": "Preview showing first {0} files, a total of {1} files will be processed",
                "no_image_files_found": "No image files found for processing",
                "more_files_hint": "... and {0} more files",
                "no_image_files_in_folder": "No image files found in this folder",
                
                # 消息框按钮
                "ok": "OK",
                "cancel_button": "Cancel",
                
                # 版权信息
                "copyright": "Copyright: MiemieY咩咩羊 | 2025.06.24"
            }
        }
    
    def setLanguage(self, language_code):
        """设置当前语言"""
        if language_code in self.translations:
            self.current_language = language_code
            return True
        return False
    
    def getCurrentLanguage(self):
        """获取当前语言"""
        return self.current_language
    
    def getText(self, key):
        """获取翻译文本"""
        return self.translations.get(self.current_language, {}).get(key, key)
    
    def getAvailableLanguages(self):
        """获取可用语言列表"""
        return [
            ("zh_CN", self.getText("chinese")),
            ("en_US", self.getText("english"))
        ]
    
    def getSortTypeTranslations(self):
        """获取排序类型的翻译"""
        return {
            "BY_NAME": self.getText("sort_by_name"),
            "BY_NATURAL_NAME": self.getText("sort_by_natural_name"), 
            "BY_CREATION_TIME": self.getText("sort_by_creation_time"),
            "BY_MODIFICATION_TIME": self.getText("sort_by_modification_time"),
            "BY_SIZE": self.getText("sort_by_size"),
            "BY_EXTENSION": self.getText("sort_by_extension")
        } 