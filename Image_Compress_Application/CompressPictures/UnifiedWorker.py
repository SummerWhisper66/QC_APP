#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
统一的后台处理工作器
替代原来的多个重复Worker类，提供线程安全的后台处理
"""

import time
from typing import List, Dict, Any, Union, Optional
from pathlib import Path
from enum import Enum
from dataclasses import dataclass
from PyQt5.QtCore import QThread, pyqtSignal

try:
    from CompressImagesCore import ImageProcessor, ProcessingConfig, ImageProcessingError
    from logger_config import get_logger
except ImportError:
    # 如果直接导入失败，尝试从当前目录导入
    import sys
    import os
    current_dir = os.path.dirname(os.path.abspath(__file__))
    if current_dir not in sys.path:
        sys.path.insert(0, current_dir)
    from CompressImagesCore import ImageProcessor, ProcessingConfig, ImageProcessingError
    from logger_config import get_logger

logger = get_logger()

class TaskType(Enum):
    """任务类型枚举"""
    DIRECTORY = "directory"
    MULTIPLE_IMAGES = "multiple_images"
    SUBFOLDERS_ONLY = "subfolders_only"

@dataclass
class TaskConfig:
    """任务配置类"""
    task_type: TaskType
    processor: ImageProcessor
    input_folder: Optional[Union[str, Path]] = None
    output_folder: Optional[Union[str, Path]] = None
    image_paths: Optional[List[Union[str, Path]]] = None
    subfolder_info: Optional[Dict] = None

class UnifiedProcessingWorker(QThread):
    """统一的处理工作器"""
    
    # 信号定义
    progress_signal = pyqtSignal(int)  # 进度更新信号
    status_signal = pyqtSignal(str)    # 状态更新信号
    file_signal = pyqtSignal(str)      # 当前处理文件信号
    finished_signal = pyqtSignal(dict) # 完成信号
    error_signal = pyqtSignal(str)     # 错误信号
    
    def __init__(self, task_config: TaskConfig):
        super().__init__()
        self.task_config = task_config
        self.is_cancelled = False
        logger.info(f"创建统一处理工作器 - 任务类型: {task_config.task_type.value}")
    
    def cancel(self):
        """取消处理"""
        self.is_cancelled = True
        logger.info("用户取消处理任务")
    
    def run(self):
        """主处理逻辑"""
        try:
            logger.info(f"开始执行任务: {self.task_config.task_type.value}")
            
            if self.task_config.task_type == TaskType.DIRECTORY:
                self._process_directory()
            elif self.task_config.task_type == TaskType.MULTIPLE_IMAGES:
                self._process_multiple_images()
            elif self.task_config.task_type == TaskType.SUBFOLDERS_ONLY:
                self._process_subfolders_only()
            else:
                raise ValueError(f"不支持的任务类型: {self.task_config.task_type}")
                
        except Exception as e:
            error_msg = f"处理任务失败: {str(e)}"
            logger.error(error_msg)
            self.error_signal.emit(error_msg)
    
    def _process_directory(self):
        """处理目录"""
        try:
            input_folder = self.task_config.input_folder
            output_folder = self.task_config.output_folder
            processor = self.task_config.processor
            
            if not input_folder or not output_folder:
                raise ValueError("目录处理需要输入和输出文件夹")
            
            self.status_signal.emit("正在扫描文件...")
            
            # 使用进度回调
            def progress_callback(progress: int):
                if not self.is_cancelled:
                    self.progress_signal.emit(progress)
            
            # 执行处理，传递取消标志
            stats = processor.process_directory(
                input_folder, 
                output_folder, 
                progress_callback=progress_callback,
                cancel_flag=self
            )
            
            if not self.is_cancelled:
                self.finished_signal.emit(stats)
                
        except Exception as e:
            if not self.is_cancelled:
                self.error_signal.emit(str(e))
    
    def _process_multiple_images(self):
        """处理多个图片文件"""
        try:
            image_paths = self.task_config.image_paths
            output_folder = self.task_config.output_folder
            processor = self.task_config.processor
            
            if not image_paths or not output_folder:
                raise ValueError("多图片处理需要图片路径列表和输出文件夹")
            
            output_path = Path(output_folder)
            start_time = time.time()
            
            total_files = len(image_paths)
            processed_files = 0
            failed_files = 0
            
            self.status_signal.emit(f"开始处理 {total_files} 个图片...")
            
            for i, image_path in enumerate(image_paths):
                if self.is_cancelled:
                    logger.info(f"用户取消处理，停止处理剩余 {len(image_paths) - i} 个图片")
                    break
                    
                try:
                    # 获取文件名和扩展名
                    path_obj = Path(image_path)
                    filename = path_obj.stem
                    
                    # 根据处理器配置确定输出格式
                    format_map = {
                        'JPEG': '.jpg',
                        'PNG': '.png',
                        'BMP': '.bmp'
                    }
                    output_ext = format_map.get(processor.config.format.upper(), path_obj.suffix)
                    
                    # 构建输出文件路径
                    output_file = output_path / f"{filename}{output_ext}"
                    
                    # 更新当前处理文件
                    self.file_signal.emit(path_obj.name)
                    self.status_signal.emit(f"正在处理: {path_obj.name}")
                    
                    # 处理图片
                    success = processor.resize_image(image_path, output_file)
                    
                    if success:
                        processed_files += 1
                    else:
                        failed_files += 1
                        
                except Exception as e:
                    logger.error(f"处理图片 {image_path} 时出错: {e}")
                    failed_files += 1
                
                # 更新进度
                if not self.is_cancelled:
                    progress = int(((i + 1) / total_files) * 100)
                    self.progress_signal.emit(progress)
            
            # 构建统计信息
            end_time = time.time()
            stats = {
                'total_files': total_files,
                'processed_files': processed_files,
                'failed_files': failed_files,
                'start_time': start_time,
                'end_time': end_time,
                'processed_folders': 0
            }
            
            if not self.is_cancelled:
                self.finished_signal.emit(stats)
                
        except Exception as e:
            if not self.is_cancelled:
                self.error_signal.emit(str(e))
    
    def _process_subfolders_only(self):
        """仅处理子文件夹"""
        try:
            input_folder = self.task_config.input_folder
            output_folder = self.task_config.output_folder
            subfolder_info = self.task_config.subfolder_info
            processor = self.task_config.processor
            
            if not all([input_folder, output_folder, subfolder_info]):
                raise ValueError("子文件夹处理需要完整的配置信息")
            
            input_path = Path(input_folder)
            output_path = Path(output_folder)
            
            start_time = time.time()
            total_files = 0
            processed_files = 0
            failed_files = 0
            processed_folders = 0
            
            supported_formats = processor.supported_formats
            
            self.status_signal.emit("开始处理子文件夹...")
            
            # 遍历所有子文件夹
            for subfolder_name in subfolder_info.get('folder_counts', {}):
                if self.is_cancelled:
                    logger.info("用户取消处理，停止处理剩余子文件夹")
                    break
                    
                subfolder_path = input_path / subfolder_name
                if not subfolder_path.is_dir():
                    continue
                
                # 创建对应的输出子文件夹
                output_subfolder = output_path / subfolder_name
                try:
                    output_subfolder.mkdir(parents=True, exist_ok=True)
                except Exception as e:
                    logger.error(f"无法创建输出子文件夹 {output_subfolder}: {e}")
                    continue
                
                processed_folders += 1
                self.status_signal.emit(f"正在处理文件夹: {subfolder_name}")
                
                # 处理子文件夹中的图片
                try:
                    for file_path in subfolder_path.iterdir():
                        if self.is_cancelled:
                            logger.info(f"用户取消处理，停止处理文件夹 {subfolder_name}")
                            break
                            
                        if (file_path.is_file() and 
                            file_path.suffix.lower() in supported_formats):
                            
                            total_files += 1
                            
                            # 获取文件名和扩展名
                            filename = file_path.stem
                            
                            # 根据处理器配置确定输出格式
                            format_map = {
                                'JPEG': '.jpg',
                                'PNG': '.png',
                                'BMP': '.bmp'
                            }
                            output_ext = format_map.get(processor.config.format.upper(), file_path.suffix)
                            
                            # 构建输出文件路径
                            output_file = output_subfolder / f"{filename}{output_ext}"
                            
                            # 更新当前处理文件
                            self.file_signal.emit(file_path.name)
                            
                            # 处理图片
                            success = processor.resize_image(file_path, output_file)
                            
                            if success:
                                processed_files += 1
                            else:
                                failed_files += 1
                            
                            # 更新进度
                            total_expected = subfolder_info.get('total_images', 1)
                            if total_expected > 0 and not self.is_cancelled:
                                progress = int((processed_files + failed_files) / total_expected * 100)
                                self.progress_signal.emit(min(progress, 100))
                                
                except Exception as e:
                    logger.error(f"处理子文件夹 {subfolder_path} 时出错: {e}")
                    continue
            
            # 构建统计信息
            end_time = time.time()
            stats = {
                'total_files': total_files,
                'processed_files': processed_files,
                'failed_files': failed_files,
                'start_time': start_time,
                'end_time': end_time,
                'processed_folders': processed_folders
            }
            
            if not self.is_cancelled:
                self.finished_signal.emit(stats)
                
        except Exception as e:
            if not self.is_cancelled:
                self.error_signal.emit(str(e))

class AdvancedProgressManager:
    """高级进度管理器"""
    
    def __init__(self, total_tasks: int):
        self.total_tasks = total_tasks
        self.completed_tasks = 0
        self.start_time = time.time()
        self.current_file = ""
        self.processing_speed = 0.0
    
    def update_progress(self, completed: int, current_file: str = "") -> Dict[str, Any]:
        """更新进度并返回详细信息"""
        self.completed_tasks = completed
        self.current_file = current_file
        
        progress_percent = (completed / self.total_tasks) * 100 if self.total_tasks > 0 else 0
        elapsed_time = time.time() - self.start_time
        
        if completed > 0 and elapsed_time > 0:
            self.processing_speed = completed / elapsed_time
            estimated_total = elapsed_time * self.total_tasks / completed
            remaining_time = max(0, estimated_total - elapsed_time)
        else:
            remaining_time = 0
            
        return {
            'progress': min(progress_percent, 100),
            'current_file': current_file,
            'remaining_time': remaining_time,
            'speed': self.processing_speed,
            'elapsed_time': elapsed_time,
            'completed': completed,
            'total': self.total_tasks
        }