# -*- coding: utf-8 -*-
"""
图像处理核心模块
Image Processor Module

Author: MiemieY
Date: 2025.01.14

Description:
    实现图像批量处理、裁剪等核心功能
"""

import os
from typing import List, Optional, Tuple, Union
from concurrent.futures import ThreadPoolExecutor, as_completed
from PyQt5.QtCore import QThread, pyqtSignal, QObject
from PIL import Image, ImageDraw
import numpy as np

from ..utils.logger import LoggerMixin
from ..utils.helpers import (
    get_image_files, ensure_directory_exists,
    generate_unique_filename, sanitize_filename
)
from .crop_shapes import CropRegion, CropShapeType


class ImageProcessor(LoggerMixin):
    """
    图像处理器
    提供图像裁剪、缩放等核心功能
    """
    
    def __init__(self):
        """初始化图像处理器"""
        self.log_info("图像处理器初始化")
    
    def crop_image_by_size(self, image_path: str, output_path: str, 
                          target_width: int, target_height: int) -> bool:
        """
        按指定尺寸裁剪图片（居中裁剪）
        
        Args:
            image_path (str): 输入图片路径
            output_path (str): 输出图片路径
            target_width (int): 目标宽度
            target_height (int): 目标高度
        
        Returns:
            bool: 处理成功返回True，否则返回False
        """
        try:
            # 打开图片
            with Image.open(image_path) as img:
                # 获取原图尺寸
                original_width, original_height = img.size
                
                # 计算裁剪区域（居中裁剪）
                target_ratio = target_width / target_height
                original_ratio = original_width / original_height
                
                if original_ratio > target_ratio:
                    # 原图更宽，按高度计算
                    new_width = int(original_height * target_ratio)
                    new_height = original_height
                    x = (original_width - new_width) // 2
                    y = 0
                else:
                    # 原图更高，按宽度计算
                    new_width = original_width
                    new_height = int(original_width / target_ratio)
                    x = 0
                    y = (original_height - new_height) // 2
                
                # 裁剪图片
                crop_box = (x, y, x + new_width, y + new_height)
                cropped_img = img.crop(crop_box)
                
                # 缩放到目标尺寸
                resized_img = cropped_img.resize(
                    (target_width, target_height), 
                    Image.Resampling.LANCZOS
                )
                
                # 保存图片
                resized_img.save(output_path, quality=95, optimize=True)
                
                self.log_info(f"成功处理图片: {image_path} -> {output_path}")
                return True
                
        except Exception as e:
            self.log_error(f"处理图片失败 {image_path}: {e}")
            return False
    
    def crop_image_by_region(self, image_path: str, output_path: str, 
                           crop_region: CropRegion) -> bool:
        """
        按指定区域裁剪图片
        
        Args:
            image_path (str): 输入图片路径
            output_path (str): 输出图片路径
            crop_region (CropRegion): 裁剪区域
        
        Returns:
            bool: 处理成功返回True，否则返回False
        """
        try:
            with Image.open(image_path) as img:
                original_width, original_height = img.size
                
                # 确保裁剪区域在图片范围内
                x = max(0, min(crop_region.x, original_width - 1))
                y = max(0, min(crop_region.y, original_height - 1))
                right = max(x + 1, min(crop_region.right, original_width))
                bottom = max(y + 1, min(crop_region.bottom, original_height))
                
                if crop_region.shape_type == CropShapeType.RECTANGLE:
                    # 矩形裁剪
                    crop_box = (x, y, right, bottom)
                    cropped_img = img.crop(crop_box)
                    
                else:
                    # 其他形状需要创建蒙版
                    cropped_img = self._crop_with_mask(img, crop_region)
                
                if cropped_img:
                    # 智能处理输出格式和透明度
                    final_img, final_output_path = self._smart_format_handling(cropped_img, output_path)
                    if final_img:
                        final_img.save(final_output_path, quality=95, optimize=True)
                        self.log_info(f"成功按区域裁剪图片: {image_path} -> {final_output_path}")
                        return True
                    else:
                        self.log_error(f"图片格式处理失败: {image_path}")
                        return False
                else:
                    self.log_error(f"裁剪图片失败: {image_path}")
                    return False
                    
        except Exception as e:
            self.log_error(f"按区域裁剪图片失败 {image_path}: {e}")
            return False
    
    def _crop_with_mask(self, img: Image.Image, crop_region: CropRegion) -> Optional[Image.Image]:
        """
        使用蒙版裁剪图片
        
        Args:
            img (Image.Image): 原始图片
            crop_region (CropRegion): 裁剪区域
        
        Returns:
            Optional[Image.Image]: 裁剪后的图片，失败返回None
        """
        try:
            # 获取裁剪区域的边界矩形
            x, y, width, height = crop_region.get_bounding_rect()
            
            # 创建蒙版
            mask = Image.new('L', (width, height), 0)
            mask_draw = ImageDraw.Draw(mask)
            
            if crop_region.shape_type == CropShapeType.CIRCLE:
                # 圆形蒙版
                mask_draw.ellipse([0, 0, width, height], fill=255)
                
            elif crop_region.shape_type == CropShapeType.TRIANGLE:
                # 三角形蒙版
                points = [
                    (width // 2, 0),  # 顶点
                    (0, height),      # 左下角
                    (width, height)   # 右下角
                ]
                mask_draw.polygon(points, fill=255)
                
            elif crop_region.shape_type == CropShapeType.DIAMOND:
                # 菱形蒙版
                points = [
                    (width // 2, 0),          # 上
                    (width, height // 2),     # 右
                    (width // 2, height),     # 下
                    (0, height // 2)          # 左
                ]
                mask_draw.polygon(points, fill=255)
                
            elif crop_region.shape_type == CropShapeType.CUSTOM:
                # 自定义形状蒙版
                custom_points = crop_region.get_custom_points()
                if len(custom_points) >= 3:
                    # 转换坐标到相对于裁剪区域的坐标
                    relative_points = [
                        (px - x, py - y) for px, py in custom_points
                    ]
                    mask_draw.polygon(relative_points, fill=255)
                else:
                    # 如果点不足，回退到矩形
                    mask_draw.rectangle([0, 0, width, height], fill=255)
            
            # 裁剪原图
            crop_box = (x, y, x + width, y + height)
            cropped_img = img.crop(crop_box)
            
            # 应用蒙版
            if cropped_img.mode != 'RGBA':
                cropped_img = cropped_img.convert('RGBA')
            
            # 创建透明背景
            result = Image.new('RGBA', (width, height), (0, 0, 0, 0))
            result.paste(cropped_img, mask=mask)
            
            return result
            
        except Exception as e:
            self.log_error(f"创建蒙版裁剪失败: {e}")
            return None
    
    def _handle_image_format(self, img: Image.Image, output_path: str) -> Optional[Image.Image]:
        """
        处理图片格式转换，智能处理透明背景问题
        
        Args:
            img (Image.Image): 输入图片
            output_path (str): 输出路径
            
        Returns:
            Optional[Image.Image]: 处理后的图片，失败返回None
        """
        try:
            # 获取输出文件的扩展名
            _, ext = os.path.splitext(output_path.lower())
            
            # 如果图片是RGBA模式（有透明度）
            if img.mode == 'RGBA':
                # 检查是否真的有透明像素
                has_transparency = self._has_transparency(img)
                
                if has_transparency:
                    # 对于有透明度的图片，智能处理格式
                    if ext in ['.jpg', '.jpeg']:
                        # JPEG不支持透明度，尝试智能背景填充
                        return self._smart_background_fill(img, output_path)
                    else:
                        # 其他格式保持透明度
                        return img
                else:
                    # 没有透明度，转为RGB模式
                    return img.convert('RGB')
            
            # 其他情况直接返回原图片
            return img
            
        except Exception as e:
            self.log_error(f"处理图片格式失败: {e}")
            return None
    
    def _has_transparency(self, img: Image.Image) -> bool:
        """
        检查图片是否包含透明像素
        
        Args:
            img (Image.Image): 要检查的图片
            
        Returns:
            bool: 如果包含透明像素返回True
        """
        try:
            if img.mode != 'RGBA':
                return False
            
            # 获取alpha通道
            alpha = img.split()[-1]
            # 检查是否有透明或半透明像素（alpha < 255）
            extrema = alpha.getextrema()
            return extrema[0] < 255  # 最小值小于255说明有透明度
            
        except Exception:
            return False
    
    def _smart_background_fill(self, img: Image.Image, output_path: str) -> Optional[Image.Image]:
        """
        智能背景填充：优先选择透明背景方案
        
        Args:
            img (Image.Image): RGBA模式的图片
            output_path (str): 输出路径
            
        Returns:
            Optional[Image.Image]: 处理后的图片
        """
        try:
            # 方案1：自动改为PNG格式以保持透明度（推荐）
            base_path, _ = os.path.splitext(output_path)
            png_path = base_path + '.png'
            
            # 更新输出路径为PNG格式
            # 注意：这里我们返回原图，让调用者处理路径更改
            self.log_info(f"检测到透明背景，建议保存为PNG格式以保持透明度")
            
            # 暂时还是按原来的逻辑处理，但改进背景色选择
            background_color = self._detect_background_color(img)
            background = Image.new('RGB', img.size, background_color)
            background.paste(img, mask=img.split()[-1])
            
            self.log_info(f"使用智能背景色 {background_color} 替换透明区域")
            return background
            
        except Exception as e:
            self.log_error(f"智能背景填充失败: {e}")
            # 回退到白色背景
            background = Image.new('RGB', img.size, (255, 255, 255))
            background.paste(img, mask=img.split()[-1])
            return background
    
    def _detect_background_color(self, img: Image.Image) -> Tuple[int, int, int]:
        """
        检测图片的主要背景颜色
        
        Args:
            img (Image.Image): RGBA模式的图片
            
        Returns:
            Tuple[int, int, int]: RGB颜色值
        """
        try:
            # 获取RGB通道
            rgb_img = img.convert('RGB')
            alpha = img.split()[-1]
            
            # 采样边缘像素来猜测背景色
            width, height = img.size
            edge_pixels = []
            
            # 采样图片四边的像素
            sample_size = min(50, width // 10, height // 10)
            
            # 上边缘
            for x in range(0, width, max(1, width // sample_size)):
                if alpha.getpixel((x, 0)) > 200:  # 非透明区域
                    edge_pixels.append(rgb_img.getpixel((x, 0)))
            
            # 下边缘
            for x in range(0, width, max(1, width // sample_size)):
                if alpha.getpixel((x, height-1)) > 200:
                    edge_pixels.append(rgb_img.getpixel((x, height-1)))
            
            # 左边缘
            for y in range(0, height, max(1, height // sample_size)):
                if alpha.getpixel((0, y)) > 200:
                    edge_pixels.append(rgb_img.getpixel((0, y)))
            
            # 右边缘
            for y in range(0, height, max(1, height // sample_size)):
                if alpha.getpixel((width-1, y)) > 200:
                    edge_pixels.append(rgb_img.getpixel((width-1, y)))
            
            if edge_pixels:
                # 计算平均颜色
                avg_r = sum(p[0] for p in edge_pixels) // len(edge_pixels)
                avg_g = sum(p[1] for p in edge_pixels) // len(edge_pixels)
                avg_b = sum(p[2] for p in edge_pixels) // len(edge_pixels)
                return (avg_r, avg_g, avg_b)
            
        except Exception:
            pass
        
        # 默认返回浅灰色（比白色更自然）
        return (240, 240, 240)
    
    def _smart_format_handling(self, img: Image.Image, output_path: str) -> Tuple[Optional[Image.Image], str]:
        """
        智能处理图片格式，优先保持透明度
        
        Args:
            img (Image.Image): 输入图片
            output_path (str): 原始输出路径
            
        Returns:
            Tuple[Optional[Image.Image], str]: (处理后的图片, 最终输出路径)
        """
        try:
            # 如果图片有透明度
            if img.mode == 'RGBA' and self._has_transparency(img):
                # 获取原始文件的扩展名
                base_path, ext = os.path.splitext(output_path)
                
                # 如果原始格式是JPEG，自动转换为PNG以保持透明度
                if ext.lower() in ['.jpg', '.jpeg']:
                    png_output_path = base_path + '.png'
                    self.log_info(f"检测到透明背景，自动转换为PNG格式以避免白边: {ext} -> .png")
                    return img, png_output_path
                else:
                    # 其他格式直接保持透明度
                    return img, output_path
            else:
                # 没有透明度，使用原有逻辑处理
                processed_img = self._handle_image_format(img, output_path)
                return processed_img, output_path
                
        except Exception as e:
            self.log_error(f"智能格式处理失败: {e}")
            # 回退到原有处理方式
            processed_img = self._handle_image_format(img, output_path)
            return processed_img, output_path


class ImageProcessorThread(QThread, LoggerMixin):
    """
    图像处理线程
    用于批量处理图片的后台线程
    """
    
    # 信号定义
    progress_updated = pyqtSignal(int)              # 进度更新信号 (百分比)
    file_processed = pyqtSignal(str, bool)          # 文件处理完成信号 (文件路径, 是否成功)
    processing_completed = pyqtSignal(int, int)     # 处理完成信号 (总数, 成功数)
    processing_stopped = pyqtSignal()               # 用户停止处理信号
    error_occurred = pyqtSignal(str)                # 错误信号
    status_updated = pyqtSignal(str)                # 状态更新信号
    
    def __init__(self, input_folder: str, output_folder: str,
                 target_width: int = None, target_height: int = None,
                 crop_region: CropRegion = None, max_workers: int = 4,
                 allow_overwrite: bool = False):
        """
        初始化处理线程
        
        Args:
            input_folder (str): 输入文件夹路径
            output_folder (str): 输出文件夹路径
            target_width (int): 目标宽度（按尺寸裁剪时使用）
            target_height (int): 目标高度（按尺寸裁剪时使用）
            crop_region (CropRegion): 裁剪区域（按区域裁剪时使用）
            max_workers (int): 最大工作线程数
            allow_overwrite (bool): 是否允许覆盖原文件
        """
        super().__init__()
        
        self.input_folder = input_folder
        self.output_folder = output_folder
        self.target_width = target_width
        self.target_height = target_height
        self.crop_region = crop_region
        self.max_workers = max_workers
        self.allow_overwrite = allow_overwrite
        
        self.processor = ImageProcessor()
        self._is_running = False
        
        self.log_info(f"图像处理线程初始化: {input_folder} -> {output_folder}")
        if self.allow_overwrite:
            self.log_info("覆盖模式：将直接覆盖原始图片")
    
    def run(self):
        """运行批量处理任务"""
        try:
            self._is_running = True
            self.status_updated.emit("正在扫描图片文件...")
            
            # 获取所有图片文件
            image_files = get_image_files(self.input_folder)
            
            if not image_files:
                self.error_occurred.emit("未找到可处理的图片文件")
                return
            
            total_files = len(image_files)
            self.log_info(f"找到 {total_files} 个图片文件")
            
            # 确保输出目录存在
            if not ensure_directory_exists(self.output_folder):
                self.error_occurred.emit("无法创建输出目录")
                return
            
            # 批量处理
            successful_count = 0
            
            if self.max_workers > 1:
                # 多线程处理
                successful_count = self._process_with_threads(image_files)
            else:
                # 单线程处理
                successful_count = self._process_sequentially(image_files)
            
            # 用户停止后不发“处理完成”信号，改发停止信号
            if not self._is_running:
                self.processing_stopped.emit()
                self.log_info("批量处理已停止")
                return

            # 发送完成信号
            self.processing_completed.emit(total_files, successful_count)
            self.log_info(f"批量处理完成: {successful_count}/{total_files}")
            
        except Exception as e:
            self.log_error(f"批量处理失败: {e}", exc_info=True)
            self.error_occurred.emit(f"处理过程中发生错误: {e}")
        finally:
            self._is_running = False
    
    def _process_with_threads(self, image_files: List[str]) -> int:
        """多线程处理图片"""
        successful_count = 0
        total_files = len(image_files)
        
        self.status_updated.emit("正在批量处理图片...")
        
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            # 提交所有任务
            future_to_file = {}
            for file_path in image_files:
                if not self._is_running:
                    break
                
                future = executor.submit(self._process_single_image, file_path)
                future_to_file[future] = file_path
            
            # 收集结果
            completed = 0
            for future in as_completed(future_to_file):
                if not self._is_running:
                    for pending_future in future_to_file:
                        pending_future.cancel()
                    break
                
                file_path = future_to_file[future]
                try:
                    success = future.result()
                    if success:
                        successful_count += 1
                    
                    self.file_processed.emit(file_path, success)
                    
                except Exception as e:
                    self.log_error(f"处理文件 {file_path} 时出错: {e}")
                    self.file_processed.emit(file_path, False)
                
                completed += 1
                progress = int((completed / total_files) * 100)
                self.progress_updated.emit(progress)
        
        return successful_count
    
    def _process_sequentially(self, image_files: List[str]) -> int:
        """顺序处理图片"""
        successful_count = 0
        total_files = len(image_files)
        
        self.status_updated.emit("正在逐个处理图片...")
        
        for i, file_path in enumerate(image_files):
            if not self._is_running:
                break
            
            success = self._process_single_image(file_path)
            if success:
                successful_count += 1
            
            self.file_processed.emit(file_path, success)
            
            # 更新进度
            progress = int(((i + 1) / total_files) * 100)
            self.progress_updated.emit(progress)
        
        return successful_count
    
    def _process_single_image(self, image_path: str) -> bool:
        """处理单个图片文件"""
        if not self._is_running:
            return False
        try:
            # 生成输出文件路径
            file_name = os.path.basename(image_path)
            name, ext = os.path.splitext(file_name)
            clean_name = sanitize_filename(name)
            
            # 检查是否应该覆盖原文件
            normalized_input = os.path.normpath(os.path.abspath(self.input_folder))
            normalized_output = os.path.normpath(os.path.abspath(self.output_folder))
            folders_same = (normalized_input == normalized_output)
            
            if self.allow_overwrite and folders_same:
                # 覆盖模式：直接使用原文件名
                output_filename = file_name
                output_path = os.path.join(self.output_folder, output_filename)
                self.log_info(f"覆盖模式：将覆盖原文件 {file_name}")
            else:
                # 生成唯一文件名，避免冲突
                output_filename = generate_unique_filename(
                    self.output_folder, clean_name, ext
                )
                output_path = os.path.join(self.output_folder, output_filename)
            
            # 根据处理模式选择处理方法
            if self.crop_region is not None:
                # 按区域裁剪
                return self.processor.crop_image_by_region(
                    image_path, output_path, self.crop_region
                )
            else:
                # 按尺寸裁剪
                return self.processor.crop_image_by_size(
                    image_path, output_path, 
                    self.target_width or 1920, 
                    self.target_height or 1080
                )
                
        except Exception as e:
            self.log_error(f"处理单个图片失败 {image_path}: {e}")
            return False
    
    def stop(self):
        """停止处理"""
        self._is_running = False
        self.log_info("停止批量处理")
    
    def is_running(self) -> bool:
        """检查是否正在运行"""
        return self._is_running 