#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
图片压缩核心处理模块 - 优化版
提供图片压缩、调整大小等核心功能
"""

import os
import gc
import time
import hashlib
from PIL import Image
from math import gcd
from typing import Tuple, List, Optional, Dict, Union
from pathlib import Path
import json
from dataclasses import dataclass
from concurrent.futures import ThreadPoolExecutor, as_completed
from functools import lru_cache
import psutil

# 导入日志模块
from .logger_config import get_logger

# 获取日志记录器
logger = get_logger()

@dataclass
class ProcessingConfig:
    """处理配置类"""
    target_width: int
    target_height: int
    quality: int = 85
    format: str = 'JPEG'
    maintain_aspect_ratio: bool = True
    process_subfolders: bool = False
    max_file_size: int = 100 * 1024 * 1024  # 100MB限制
    max_processing_time: int = 300  # 5分钟超时
    
    def __post_init__(self):
        """后处理验证"""
        # 确保质量在合理范围内
        self.quality = max(1, min(100, self.quality))
        # PNG格式质量处理
        if self.format.upper() == 'PNG' and self.quality == 100:
            self.quality = 0  # PIL中PNG格式的quality=0表示无损压缩

class ImageProcessingError(Exception):
    """自定义图片处理异常"""
    pass

class ResourceManager:
    """资源管理器"""
    
    def __init__(self, max_file_size: int = 100*1024*1024, max_processing_time: int = 300):
        self.max_file_size = max_file_size
        self.max_processing_time = max_processing_time
    
    def check_file_size(self, filepath: Union[str, Path]) -> bool:
        """检查文件大小是否在限制内"""
        try:
            return os.path.getsize(str(filepath)) <= self.max_file_size
        except OSError:
            return False
    
    def check_memory_usage(self) -> bool:
        """检查内存使用率"""
        try:
            memory_percent = psutil.virtual_memory().percent
            return memory_percent < 85  # 内存使用率低于85%
        except:
            return True  # 如果无法检测，假设正常

class PathValidator:
    """路径验证器"""
    
    # 支持的图片格式和对应的魔术字节
    MAGIC_BYTES = {
        b'\xff\xd8\xff': 'jpg',
        b'\x89PNG\r\n\x1a\n': 'png',
        b'BM': 'bmp',
        b'GIF87a': 'gif',
        b'GIF89a': 'gif'
    }
    
    ALLOWED_EXTENSIONS = {'.jpg', '.jpeg', '.png', '.bmp', '.gif'}
    
    @staticmethod
    def is_safe_path(path: Union[str, Path]) -> bool:
        """检查路径是否安全，防止路径注入"""
        path_str = str(path).lower()
        dangerous_patterns = ['../', '..\\', '//', '\\\\', '~/', '$']
        return not any(pattern in path_str for pattern in dangerous_patterns)
    
    @classmethod
    def validate_image_file(cls, path: Union[str, Path]) -> bool:
        """验证图片文件的有效性"""
        path_obj = Path(path)
        
        # 检查扩展名
        if path_obj.suffix.lower() not in cls.ALLOWED_EXTENSIONS:
            return False
        
        # 检查文件头
        try:
            with open(path_obj, 'rb') as f:
                header = f.read(10)
                return any(header.startswith(magic) for magic in cls.MAGIC_BYTES.keys())
        except (OSError, IOError):
            return False

class UserFriendlyErrorHandler:
    """用户友好的错误处理器"""
    
    ERROR_MESSAGES = {
        'FileNotFoundError': "找不到指定的文件，请检查文件路径是否正确。",
        'PermissionError': "没有访问文件的权限，请检查文件权限设置。",
        'MemoryError': "图片太大导致内存不足，请尝试处理较小的图片或关闭其他程序。",
        'OSError': "文件系统错误，请检查磁盘空间和文件权限。",
        'ValueError': "图片格式或参数错误，请检查输入文件。"
    }
    
    @classmethod
    def get_user_message(cls, exception: Exception) -> str:
        """获取用户友好的错误信息"""
        error_type = type(exception).__name__
        if error_type in cls.ERROR_MESSAGES:
            return cls.ERROR_MESSAGES[error_type]
        else:
            return f"处理过程中出现错误：{str(exception)}"

class ImageProcessor:
    """优化的图片处理器"""
    
    def __init__(self, config: ProcessingConfig):
        self.config = config
        self.resource_manager = ResourceManager(config.max_file_size, config.max_processing_time)
        logger.info("初始化图片处理器")
        logger.info(f"配置参数 - 目标尺寸: {config.target_width}x{config.target_height}")
        logger.info(f"配置参数 - 质量: {config.quality}%, 格式: {config.format}")
        logger.info(f"配置参数 - 保持宽高比: {config.maintain_aspect_ratio}")
        logger.info(f"配置参数 - 处理子文件夹: {config.process_subfolders}")
        
        # 从配置文件加载支持的格式
        self._load_supported_formats()
        
        # 初始化处理统计
        self.processing_stats = {
            'total_files': 0,
            'processed_files': 0,
            'failed_files': 0,
            'start_time': None,
            'end_time': None,
            'processed_folders': 0
        }
        
        # 初始化缓存
        self._file_hash_cache = {}

    def _load_supported_formats(self):
        """从配置文件加载支持的格式"""
        config_path = Path(__file__).parent / 'config.json'
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                config_data = json.load(f)
                self.supported_formats = tuple(config_data['default_settings']['supported_formats'])
            logger.info(f"从配置文件加载支持的格式: {self.supported_formats}")
        except Exception as e:
            logger.warning(f"无法从配置文件加载支持的格式，使用默认值: {str(e)}")
            self.supported_formats = ('.jpg', '.jpeg', '.png', '.bmp', '.gif')

    def validate_image(self, image_path: Union[str, Path]) -> bool:
        """改进的图片验证方法"""
        try:
            path_obj = Path(image_path)
            
            # 基本检查
            if not path_obj.is_file():
                logger.error(f"图片验证失败 {image_path}: 路径不是有效的文件")
                return False
            
            # 安全检查
            if not PathValidator.is_safe_path(path_obj):
                logger.error(f"图片验证失败 {image_path}: 路径不安全")
                return False
                
            # 文件大小检查
            if not self.resource_manager.check_file_size(path_obj):
                logger.error(f"图片验证失败 {image_path}: 文件过大")
                return False
            
            # 格式检查
            if not PathValidator.validate_image_file(path_obj):
                logger.error(f"图片验证失败 {image_path}: 文件格式无效")
                return False
            
            # PIL验证（不破坏图像对象）
            try:
                with Image.open(path_obj) as img:
                    img.load()  # 加载图像数据进行验证
                    return True
            except Exception as e:
                logger.error(f"图片验证失败 {image_path}: PIL验证失败 - {str(e)}")
                return False
                
        except Exception as e:
            logger.error(f"图片验证异常 {image_path}: {str(e)}")
            return False

    def calculate_aspect_ratio(self, width: int, height: int) -> Tuple[int, int]:
        """计算并返回简化后的宽高比"""
        try:
            ratio = gcd(width, height)
            return width // ratio, height // ratio
        except (ValueError, ZeroDivisionError):
            return width, height

    def _calculate_new_size(self, original_size: Tuple[int, int]) -> Tuple[int, int]:
        """计算新的图片尺寸"""
        original_width, original_height = original_size
        
        if self.config.maintain_aspect_ratio:
            ratio = min(self.config.target_width / original_width,
                       self.config.target_height / original_height)
            new_width = int(original_width * ratio)
            new_height = int(original_height * ratio)
        else:
            new_width = self.config.target_width
            new_height = self.config.target_height
            
        return new_width, new_height

    def _process_large_image(self, image: Image.Image, new_size: Tuple[int, int], 
                           output_path: Union[str, Path]) -> bool:
        """处理大图片的优化方法"""
        try:
            # 分步骤调整大小以节省内存
            current_size = image.size
            target_size = new_size
            
            # 如果图片很大，先缩小到中等尺寸
            if current_size[0] * current_size[1] > 50000000:  # 50M像素
                intermediate_ratio = 0.5
                intermediate_size = (
                    int(current_size[0] * intermediate_ratio),
                    int(current_size[1] * intermediate_ratio)
                )
                image = image.resize(intermediate_size, Image.LANCZOS)
                gc.collect()  # 强制垃圾回收
            
            # 最终调整到目标尺寸
            resized_image = image.resize(target_size, Image.LANCZOS)

            # JPEG 不支持 RGBA/P 等模式，保存前统一转为 RGB
            if self.config.format.upper() == 'JPEG' and resized_image.mode not in ('RGB', 'L'):
                resized_image = resized_image.convert('RGB')

            # 保存
            quality = max(1, min(100, self.config.quality))
            resized_image.save(
                str(output_path),
                format=self.config.format,
                quality=quality,
                optimize=True
            )
            
            # 清理内存
            resized_image.close()
            gc.collect()
            
            logger.info(f"成功处理大图片: {output_path}")
            return True
            
        except Exception as e:
            logger.error(f"处理大图片失败: {str(e)}")
            return False

    def resize_image(self, input_path: Union[str, Path], output_path: Union[str, Path], cancel_flag=None) -> bool:
        """优化的图片调整方法"""
        try:
            if cancel_flag and getattr(cancel_flag, 'is_cancelled', False):
                logger.info(f"任务已取消，跳过处理: {input_path}")
                return False
            # 输入验证
            input_path = Path(input_path)
            output_path = Path(output_path)
            
            if not input_path.exists():
                raise ImageProcessingError(f"输入文件不存在: {input_path}")
            
            if input_path.is_dir():
                raise ImageProcessingError(f"输入路径是文件夹而不是文件: {input_path}")
            
            if not self.validate_image(input_path):
                raise ImageProcessingError(f"无效的图片文件: {input_path}")
            
            # 检查内存使用情况
            if not self.resource_manager.check_memory_usage():
                logger.warning("内存使用率过高，强制进行垃圾回收")
                gc.collect()
            
            # 确保输出目录存在
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            # 处理图片
            with Image.open(input_path) as image:
                # 计算新尺寸
                new_size = self._calculate_new_size(image.size)
                
                # 根据图片大小选择处理策略
                pixel_count = image.size[0] * image.size[1]
                if pixel_count > 10000000:  # 10M像素以上使用优化处理
                    return self._process_large_image(image, new_size, output_path)
                else:
                    # 标准处理
                    resizing_method = Image.LANCZOS if self.config.maintain_aspect_ratio else Image.BICUBIC
                    resized_image = image.resize(new_size, resizing_method)

                    if cancel_flag and getattr(cancel_flag, 'is_cancelled', False):
                        logger.info(f"任务已取消，跳过保存: {input_path}")
                        resized_image.close()
                        return False

                    # JPEG 不支持 RGBA/P 等模式，保存前统一转为 RGB
                    if self.config.format.upper() == 'JPEG' and resized_image.mode not in ('RGB', 'L'):
                        resized_image = resized_image.convert('RGB')

                    # 保存图片
                    quality = max(1, min(100, self.config.quality))
                    resized_image.save(
                        str(output_path),
                        format=self.config.format,
                        quality=quality,
                        optimize=True
                    )
                    
                    mode_str = "保持原始比例" if self.config.maintain_aspect_ratio else "强制调整尺寸"
                    logger.info(f"成功处理图片: {input_path} -> {output_path}, 质量: {quality}%, 模式: {mode_str}")
                    return True

        except Exception as e:
            error_msg = UserFriendlyErrorHandler.get_user_message(e)
            logger.error(f"处理图片失败 {input_path}: {error_msg}")
            return False

    def get_all_image_files(self, folder: Union[str, Path]) -> List[Path]:
        """获取文件夹中所有图片文件的路径（优化版）"""
        image_files = []
        folder_path = Path(folder)
        
        try:
            logger.info(f"开始扫描文件夹: {folder_path}")
            
            if self.config.process_subfolders:
                # 递归扫描所有子文件夹
                pattern = "**/*"
                files = folder_path.rglob(pattern)
            else:
                # 仅扫描当前文件夹
                files = folder_path.iterdir()
            
            for file_path in files:
                if (file_path.is_file() and 
                    file_path.suffix.lower() in self.supported_formats and
                    PathValidator.is_safe_path(file_path)):
                    image_files.append(file_path)
                    
            logger.info(f"扫描完成，找到 {len(image_files)} 个图片文件")
            
        except Exception as e:
            error_msg = f"遍历文件夹时出错: {str(e)}"
            logger.error(error_msg)
            raise ImageProcessingError(error_msg)
            
        return image_files

    def process_directory(self, input_folder: Union[str, Path], output_folder: Union[str, Path], 
                         progress_callback=None, max_workers: int = 4, cancel_flag=None) -> Dict:
        """优化的目录处理方法"""
        input_folder = Path(input_folder)
        output_folder = Path(output_folder)
        
        logger.info(f"开始处理目录: {input_folder}")
        logger.info(f"输出目录: {output_folder}")
        logger.info(f"最大工作线程数: {max_workers}")
        
        self.processing_stats['start_time'] = time.time()
        
        try:
            # 获取所有图片文件
            files = self.get_all_image_files(input_folder)
            self.processing_stats['total_files'] = len(files)
            
            if not files:
                logger.warning("没有找到支持的图片文件")
                raise ImageProcessingError("没有找到支持的图片文件")

            logger.info(f"准备处理 {len(files)} 个图片文件")

            # 使用线程池处理图片（优化版，支持取消）
            completed_count = 0
            with ThreadPoolExecutor(max_workers=max_workers) as executor:
                # 提交所有任务
                future_to_file = {}
                for input_path in files:
                    # 检查是否被取消
                    if cancel_flag and getattr(cancel_flag, 'is_cancelled', False):
                        logger.info("检测到取消标志，停止提交新任务")
                        break
                        
                    # 计算相对路径以保持目录结构
                    try:
                        rel_path = input_path.relative_to(input_folder)
                    except ValueError:
                        # 如果无法计算相对路径，使用文件名
                        rel_path = Path(input_path.name)

                    # 输出格式与源格式不同时，同步替换输出扩展名，避免扩展名与内容格式不符
                    _format_ext_map = {'JPEG': '.jpg', 'PNG': '.png', 'BMP': '.bmp'}
                    _target_ext = _format_ext_map.get(self.config.format.upper())
                    if _target_ext:
                        rel_path = rel_path.with_suffix(_target_ext)

                    output_path = output_folder / rel_path
                    future = executor.submit(self.resize_image, input_path, output_path, cancel_flag=cancel_flag)
                    future_to_file[future] = str(input_path)

                # 处理完成的任务
                for future in as_completed(future_to_file):
                    # 检查是否被取消
                    if cancel_flag and getattr(cancel_flag, 'is_cancelled', False):
                        logger.info("检测到取消标志，停止处理剩余任务")
                        # 取消所有未完成的任务
                        cancelled_count = 0
                        for pending_future in future_to_file:
                            if not pending_future.done():
                                if pending_future.cancel():
                                    cancelled_count += 1
                        logger.info(f"成功取消了 {cancelled_count} 个未完成的任务")
                        break
                    
                    file_path = future_to_file[future]
                    try:
                        if future.result():
                            self.processing_stats['processed_files'] += 1
                        else:
                            self.processing_stats['failed_files'] += 1
                    except Exception as e:
                        logger.error(f"处理任务失败 {file_path}: {str(e)}")
                        self.processing_stats['failed_files'] += 1
                    
                    completed_count += 1
                    if progress_callback:
                        progress = int((completed_count / len(files)) * 100)
                        progress_callback(progress)

        except Exception as e:
            error_msg = f"处理目录失败: {str(e)}"
            logger.error(error_msg)
            raise ImageProcessingError(error_msg)

        finally:
            self.processing_stats['end_time'] = time.time()
            processing_time = self.processing_stats['end_time'] - self.processing_stats['start_time']
            logger.info(f"目录处理完成 - 成功: {self.processing_stats['processed_files']}, "
                       f"失败: {self.processing_stats['failed_files']}, "
                       f"总计: {self.processing_stats['total_files']}, "
                       f"用时: {processing_time:.2f}秒")

        return self.processing_stats

    @classmethod
    def load_config(cls, config_path: Union[str, Path]) -> Optional[ProcessingConfig]:
        """从文件加载配置"""
        try:
            config_path = Path(config_path)
            with open(config_path, 'r', encoding='utf-8') as f:
                config_dict = json.load(f)
                logger.info(f"从文件加载配置: {config_path}")
                return ProcessingConfig(**config_dict)
        except Exception as e:
            logger.error(f"加载配置失败: {str(e)}")
            return None

    @classmethod
    def save_config(cls, config: ProcessingConfig, config_path: Union[str, Path]) -> bool:
        """保存配置到文件"""
        try:
            config_path = Path(config_path)
            config_dict = {
                'target_width': config.target_width,
                'target_height': config.target_height,
                'quality': config.quality,
                'format': config.format,
                'maintain_aspect_ratio': config.maintain_aspect_ratio,
                'process_subfolders': config.process_subfolders
            }
            
            with open(config_path, 'w', encoding='utf-8') as f:
                json.dump(config_dict, f, indent=2, ensure_ascii=False)
                
            logger.info(f"配置已保存到: {config_path}")
            return True
        except Exception as e:
            logger.error(f"保存配置失败: {str(e)}")
            return False 