#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
文件处理器
File Processor
"""

import os
import shutil
from typing import List, Tuple, Callable, Optional
from PyQt5.QtCore import QObject, pyqtSignal

from .SortingAlgorithms import SortingAlgorithms, SortType
from .Logger import Logger

class FileProcessor(QObject):
    """文件处理器类"""
    
    # 信号定义
    progressUpdated = pyqtSignal(int)  # 进度更新信号
    statusUpdated = pyqtSignal(str)    # 状态更新信号
    processingCompleted = pyqtSignal(bool, str)  # 处理完成信号
    
    def __init__(self):
        """初始化文件处理器"""
        super().__init__()
        self.logger = Logger("FileProcessor")
        self.sorting_algorithms = SortingAlgorithms()
        self.is_processing = False
        
        # 支持的图片文件扩展名
        self.IMAGE_EXTENSIONS = {
            '.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff', '.tif',
            '.webp', '.ico', '.svg', '.raw', '.cr2', '.nef', '.arw'
        }
    
    def isImageFile(self, filename: str) -> bool:
        """
        检查文件是否为图片文件
        
        Args:
            filename (str): 文件名
            
        Returns:
            bool: 是否为图片文件
        """
        _, ext = os.path.splitext(filename.lower())
        return ext in self.IMAGE_EXTENSIONS
    
    def getImageFiles(self, folder_path: str) -> List[str]:
        """
        获取文件夹中的所有图片文件
        
        Args:
            folder_path (str): 文件夹路径
            
        Returns:
            List[str]: 图片文件列表
        """
        try:
            if not os.path.exists(folder_path):
                raise ValueError(f"文件夹不存在: {folder_path}")
            
            image_files = []
            for item in os.listdir(folder_path):
                item_path = os.path.join(folder_path, item)
                if os.path.isfile(item_path) and self.isImageFile(item):
                    image_files.append(item)
            
            self.logger.info(f"在文件夹 {folder_path} 中找到 {len(image_files)} 个图片文件")
            return image_files
            
        except Exception as e:
            self.logger.error(f"获取图片文件失败: {str(e)}")
            raise
    
    def renameFiles(self, input_folder: str, output_folder: str, 
                   sort_type: SortType, prefix: str = "Image", 
                   start_number: int = 1, copy_files: bool = True, reverse_sort: bool = False) -> bool:
        """
        重命名文件
        
        Args:
            input_folder (str): 输入文件夹路径
            output_folder (str): 输出文件夹路径
            sort_type (SortType): 排序类型
            prefix (str): 文件名前缀
            start_number (int): 起始编号
            copy_files (bool): 是否复制文件（True=复制，False=移动）
            
        Returns:
            bool: 操作是否成功
        """
        try:
            self.is_processing = True
            self.statusUpdated.emit("开始处理文件...")
            
            # 验证输入参数
            if not os.path.exists(input_folder):
                raise ValueError(f"输入文件夹不存在: {input_folder}")
            
            if not os.path.exists(output_folder):
                os.makedirs(output_folder)
                self.logger.info(f"创建输出文件夹: {output_folder}")
            
            # 获取图片文件
            image_files = self.getImageFiles(input_folder)
            if not image_files:
                raise ValueError("输入文件夹中没有找到图片文件")
            
            # 排序文件
            self.statusUpdated.emit("正在排序文件...")
            sorted_files = self.sorting_algorithms.sortFiles(input_folder, sort_type, reverse_sort)
            
            # 过滤只保留图片文件
            sorted_image_files = [f for f in sorted_files if self.isImageFile(f)]
            
            total_files = len(sorted_image_files)
            success_count = 0
            error_count = 0
            
            self.logger.info(f"开始处理 {total_files} 个文件，排序方式: {sort_type.value}")
            
            # 处理每个文件
            for index, filename in enumerate(sorted_image_files):
                if not self.is_processing:
                    self.logger.info("用户停止了文件处理，终止剩余任务")
                    break
                try:
                    # 更新进度
                    progress = int((index / total_files) * 100)
                    self.progressUpdated.emit(progress)
                    self.statusUpdated.emit(f"正在处理: {filename}")
                    
                    # 构建文件路径
                    old_path = os.path.join(input_folder, filename)
                    file_extension = os.path.splitext(filename)[1]
                    new_filename = f"{prefix}_{start_number + index}{file_extension}"
                    new_path = os.path.join(output_folder, new_filename)
                    
                    # 如果是原地重命名且目标文件名与源文件名相同，跳过处理
                    if input_folder == output_folder and old_path == new_path:
                        self.logger.info(f"文件 {filename} 名称无需更改，跳过处理")
                        success_count += 1
                        continue
                    
                    # 检查目标文件是否已存在
                    counter = 1
                    base_new_path = new_path
                    while os.path.exists(new_path) and new_path != old_path:
                        name_part = f"{prefix}_{start_number + index}_{counter}"
                        new_path = os.path.join(output_folder, f"{name_part}{file_extension}")
                        counter += 1
                    
                    # 复制或移动文件
                    if copy_files:
                        shutil.copy2(old_path, new_path)
                        operation = "复制"
                    else:
                        shutil.move(old_path, new_path)
                        operation = "移动"
                    
                    success_count += 1
                    self.logger.info(f"{operation}文件: {filename} -> {os.path.basename(new_path)}")
                    
                except Exception as file_error:
                    error_count += 1
                    error_msg = f"处理文件 {filename} 失败: {str(file_error)}"
                    self.logger.error(error_msg)
                    continue
            
            # 如果用户停止处理，不再发送完成进度与“处理完成”信号
            if not self.is_processing:
                stop_msg = "处理已停止"
                self.statusUpdated.emit(stop_msg)
                self.logger.info(stop_msg)
                return False

            # 更新最终进度
            self.progressUpdated.emit(100)
            
            # 生成结果消息
            result_msg = f"处理完成！成功: {success_count}, 失败: {error_count}"
            self.statusUpdated.emit(result_msg)
            self.logger.info(result_msg)
            
            # 发送完成信号
            is_success = error_count == 0
            self.processingCompleted.emit(is_success, result_msg)
            
            return is_success
            
        except Exception as e:
            error_msg = f"文件处理失败: {str(e)}"
            self.logger.error(error_msg)
            self.statusUpdated.emit(error_msg)
            self.processingCompleted.emit(False, error_msg)
            return False
            
        finally:
            self.is_processing = False
    
    def getFilePreview(self, input_folder: str, sort_type: SortType, 
                      prefix: str = "Image", start_number: int = 1, 
                      preview_count: int = 5, reverse_sort: bool = False) -> List[Tuple[str, str]]:
        """
        获取重命名预览
        
        Args:
            input_folder (str): 输入文件夹路径
            sort_type (SortType): 排序类型
            prefix (str): 文件名前缀
            start_number (int): 起始编号
            preview_count (int): 预览数量
            
        Returns:
            List[Tuple[str, str]]: 预览列表，每项为(原文件名, 新文件名)
        """
        try:
            if not os.path.exists(input_folder):
                return []
            
            # 获取并排序图片文件
            image_files = self.getImageFiles(input_folder)
            if not image_files:
                return []
            
            sorted_files = self.sorting_algorithms.sortFiles(input_folder, sort_type, reverse_sort)
            sorted_image_files = [f for f in sorted_files if self.isImageFile(f)]
            
            # 生成预览
            preview_list = []
            for index, filename in enumerate(sorted_image_files[:preview_count]):
                file_extension = os.path.splitext(filename)[1]
                new_filename = f"{prefix}_{start_number + index}{file_extension}"
                preview_list.append((filename, new_filename))
            
            return preview_list
            
        except Exception as e:
            self.logger.error(f"获取预览失败: {str(e)}")
            return []
    
    def stopProcessing(self):
        """停止处理（预留接口）"""
        self.is_processing = False
        self.statusUpdated.emit("处理已停止")
        self.logger.info("用户停止了文件处理") 