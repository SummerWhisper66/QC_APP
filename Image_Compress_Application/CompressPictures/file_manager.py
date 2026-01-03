#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
文件管理模块
负责文件和文件夹相关的操作
"""

import os
import sys
from pathlib import Path
from typing import List, Dict, Tuple, Optional
from PIL import Image

try:
    from logger_config import get_logger
except ImportError:
    # 如果直接导入失败，尝试从当前目录导入
    current_dir = os.path.dirname(os.path.abspath(__file__))
    if current_dir not in sys.path:
        sys.path.insert(0, current_dir)
    from logger_config import get_logger

logger = get_logger()


class FileManager:
    """文件管理器"""
    
    def __init__(self, processor):
        self.processor = processor
        
    def normalize_path(self, path: str) -> str:
        """标准化路径，处理反斜杠和正斜杠"""
        # 移除首尾的引号（如果有）
        path = path.strip('"\'')
        # 统一使用正斜杠
        path = path.replace('\\', '/')
        # 移除末尾的斜杠
        path = path.rstrip('/')
        return path

    def validate_input_path(self, path: str) -> Tuple[bool, str]:
        """验证输入路径"""
        path = self.normalize_path(path)
        if not path:
            return False, "路径为空"
            
        if os.path.isfile(path):
            # 如果是文件，使用其所在目录
            return True, os.path.dirname(path)
        elif os.path.isdir(path):
            # 正常的文件夹选择
            return True, path
        elif not os.path.exists(path):
            return False, "路径不存在"
        else:
            return True, path

    def validate_output_path(self, path: str) -> Tuple[bool, str]:
        """验证输出路径"""
        path = self.normalize_path(path)
        if not path:
            return False, "路径为空"
            
        if os.path.isfile(path):
            # 如果是文件，使用其所在目录
            path = os.path.dirname(path)
        
        if not os.path.exists(path):
            # 如果目录不存在，尝试创建
            try:
                os.makedirs(path, exist_ok=True)
                return True, path
            except Exception as e:
                return False, f"无法创建目录: {str(e)}"
        else:
            return True, path

    def check_subfolders_for_images(self, folder: str) -> Dict:
        """检查子文件夹中的图片文件"""
        subfolder_info = {
            'has_images': False,
            'folder_count': 0,
            'total_images': 0,
            'folder_counts': {}
        }
        
        try:
            supported_formats = self.processor.supported_formats
            
            for item in os.listdir(folder):
                item_path = os.path.join(folder, item)
                if os.path.isdir(item_path):
                    # 检查这个子文件夹中的图片文件
                    image_count = 0
                    try:
                        for file in os.listdir(item_path):
                            file_path = os.path.join(item_path, file)
                            if os.path.isfile(file_path) and file.lower().endswith(supported_formats):
                                image_count += 1
                        
                        if image_count > 0:
                            subfolder_info['has_images'] = True
                            subfolder_info['folder_count'] += 1
                            subfolder_info['total_images'] += image_count
                            subfolder_info['folder_counts'][item] = image_count
                    except Exception as e:
                        logger.warning(f"无法访问子文件夹 {item_path}: {e}")
                        continue
        except Exception as e:
            logger.error(f"检查子文件夹时出错: {e}")
        
        return subfolder_info

    def count_images_in_folder(self, folder_path: str, include_subfolders: bool = False) -> int:
        """统计文件夹中的图片数量"""
        try:
            supported_formats = self.processor.supported_formats
            count = 0
            
            if include_subfolders:
                for root, dirs, files in os.walk(folder_path):
                    for file in files:
                        if file.lower().endswith(supported_formats):
                            count += 1
            else:
                for file in os.listdir(folder_path):
                    file_path = os.path.join(folder_path, file)
                    if os.path.isfile(file_path) and file.lower().endswith(supported_formats):
                        count += 1
            
            return count
        except Exception as e:
            logger.error(f"统计图片数量时出错: {e}")
            return 0

    def check_image_sizes(self, input_folder: str, target_width: int, target_height: int, 
                         process_subfolders: bool = False) -> str:
        """检查输入文件夹中图片的尺寸与目标尺寸的关系"""
        try:
            supported_formats = self.processor.supported_formats
            
            larger_count = 0
            equal_count = 0
            smaller_count = 0
            total_count = 0
            
            # 遍历输入文件夹中的图片
            for root, dirs, files in os.walk(input_folder):
                for file in files:
                    if file.lower().endswith(supported_formats):
                        image_path = os.path.join(root, file)
                        if not os.path.isfile(image_path):
                            continue
                        try:
                            if os.path.isdir(image_path):
                                logger.debug(f"跳过文件夹路径: {image_path}")
                                continue
                                
                            with Image.open(image_path) as img:
                                img_width, img_height = img.size
                                total_count += 1
                                
                                # 比较尺寸
                                if img_width == target_width and img_height == target_height:
                                    equal_count += 1
                                elif img_width < target_width or img_height < target_height:
                                    larger_count += 1  # 目标尺寸大于原图
                                else:
                                    smaller_count += 1  # 目标尺寸小于原图
                        except Exception as e:
                            logger.warning(f"无法读取图片 {image_path}: {e}")
                            continue
                
                # 如果不处理子文件夹，只检查根目录
                if not process_subfolders:
                    break
            
            if total_count == 0:
                return "no_images"
            
            # 根据统计结果判断主要情况
            if equal_count == total_count:
                return "equal"
            elif larger_count > total_count // 2:  # 超过一半的图片需要放大
                return "larger"
            else:
                return "smaller"
                
        except Exception as e:
            logger.error(f"检查图片尺寸时出现错误: {e}")
            return "error"

    def check_multiple_images_size(self, image_paths: List[str], target_width: int, target_height: int) -> str:
        """检查多个图片的尺寸与目标尺寸的关系"""
        try:
            larger_count = 0
            equal_count = 0
            smaller_count = 0
            total_count = 0
            
            for image_path in image_paths:
                try:
                    # 检查文件是否存在
                    if not os.path.isfile(image_path):
                        continue
                        
                    with Image.open(image_path) as img:
                        img_width, img_height = img.size
                        total_count += 1
                        
                        # 比较尺寸
                        if img_width == target_width and img_height == target_height:
                            equal_count += 1
                        elif img_width < target_width or img_height < target_height:
                            larger_count += 1  # 目标尺寸大于原图
                        else:
                            smaller_count += 1  # 目标尺寸小于原图
                except Exception as e:
                    logger.warning(f"无法读取图片 {image_path}: {e}")
                    continue
            
            if total_count == 0:
                return "no_images"
            
            # 根据统计结果判断主要情况
            if equal_count == total_count:
                return "equal"
            elif larger_count > total_count // 2:  # 超过一半的图片需要放大
                return "larger"
            else:
                return "smaller"
                
        except Exception as e:
            logger.error(f"检查图片尺寸时出现错误: {e}")
            return "error"

    def check_subfolders_images_size(self, input_folder: str, subfolder_info: Dict, 
                                   target_width: int, target_height: int) -> str:
        """检查子文件夹中图片的尺寸与目标尺寸的关系"""
        try:
            supported_formats = self.processor.supported_formats
            
            larger_count = 0
            equal_count = 0
            smaller_count = 0
            total_count = 0
            
            # 遍历子文件夹中的图片
            for subfolder_name in subfolder_info['folder_counts']:
                subfolder_path = os.path.join(input_folder, subfolder_name)
                if not os.path.isdir(subfolder_path):
                    continue
                
                try:
                    for file in os.listdir(subfolder_path):
                        file_path = os.path.join(subfolder_path, file)
                        if os.path.isfile(file_path) and file.lower().endswith(supported_formats):
                            try:
                                with Image.open(file_path) as img:
                                    img_width, img_height = img.size
                                    total_count += 1
                                    
                                    # 比较尺寸
                                    if img_width == target_width and img_height == target_height:
                                        equal_count += 1
                                    elif img_width < target_width or img_height < target_height:
                                        larger_count += 1  # 目标尺寸大于原图
                                    else:
                                        smaller_count += 1  # 目标尺寸小于原图
                            except Exception as e:
                                logger.warning(f"无法读取图片 {file_path}: {e}")
                                continue
                except Exception as e:
                    logger.warning(f"无法访问子文件夹 {subfolder_path}: {e}")
                    continue
            
            if total_count == 0:
                return "no_images"
            
            # 根据统计结果判断主要情况
            if equal_count == total_count:
                return "equal"
            elif larger_count > total_count // 2:  # 超过一半的图片需要放大
                return "larger"
            else:
                return "smaller"
                
        except Exception as e:
            logger.error(f"检查子文件夹图片尺寸时出现错误: {e}")
            return "error"

    def get_images_in_folder(self, folder_path: str, include_subfolders: bool = False) -> List[str]:
        """获取文件夹中的所有图片文件路径"""
        try:
            supported_formats = self.processor.supported_formats
            images = []
            
            if include_subfolders:
                for root, dirs, files in os.walk(folder_path):
                    for file in files:
                        if file.lower().endswith(supported_formats):
                            images.append(os.path.join(root, file))
            else:
                for file in os.listdir(folder_path):
                    file_path = os.path.join(folder_path, file)
                    if os.path.isfile(file_path) and file.lower().endswith(supported_formats):
                        images.append(file_path)
            
            return images
        except Exception as e:
            logger.error(f"获取图片文件列表失败: {e}")
            return []

    def validate_subfolders_option(self, input_path: str) -> Tuple[bool, str]:
        """验证"处理子文件夹"选项的合理性"""
        try:
            # 检查文件夹中是否有子文件夹
            has_subfolders = False
            subfolder_names = []
            
            for item in os.listdir(input_path):
                item_path = os.path.join(input_path, item)
                if os.path.isdir(item_path):
                    has_subfolders = True
                    subfolder_names.append(item)
            
            if not has_subfolders:
                return False, "所选择的文件夹中没有子文件夹"
            
            # 检查子文件夹中是否有图片文件
            subfolder_info = self.check_subfolders_for_images(input_path)
            
            if not subfolder_info['has_images']:
                return False, f"子文件夹中没有找到支持的图片文件"
            
            return True, "子文件夹验证通过"
            
        except Exception as e:
            logger.error(f"验证子文件夹选项时出现错误: {e}")
            return False, f"验证过程中出现错误: {str(e)}"

    def check_nested_subfolders(self, folder: str, max_depth: int = 3) -> Dict:
        """检查是否存在深度嵌套的子文件夹结构
        
        Args:
            folder: 要检查的根文件夹路径
            max_depth: 最大检查深度，默认为3层
            
        Returns:
            包含嵌套信息的字典
        """
        nested_info = {
            'has_nested': False,
            'max_depth_found': 0,
            'nested_folders': [],
            'total_nested_images': 0,  # 只计算深度>1的图片
            'depth_summary': {}  # 每个深度层级的文件夹和图片数量
        }
        
        try:
            supported_formats = self.processor.supported_formats
            
            def scan_folder_recursive(current_path: str, current_depth: int, parent_path: str = ""):
                """递归扫描文件夹"""
                if current_depth > max_depth:
                    return
                
                try:
                    items = os.listdir(current_path)
                    folders_at_this_level = []
                    images_at_this_level = 0
                    
                    for item in items:
                        item_path = os.path.join(current_path, item)
                        
                        if os.path.isdir(item_path):
                            folders_at_this_level.append(item)
                            # 递归检查下一层
                            scan_folder_recursive(item_path, current_depth + 1, os.path.join(parent_path, item) if parent_path else item)
                        elif os.path.isfile(item_path) and item.lower().endswith(supported_formats):
                            images_at_this_level += 1
                    
                    # 统计每个深度的信息
                    if current_depth not in nested_info['depth_summary']:
                        nested_info['depth_summary'][current_depth] = {'folders': 0, 'images': 0}
                    
                    nested_info['depth_summary'][current_depth]['folders'] += len(folders_at_this_level)
                    nested_info['depth_summary'][current_depth]['images'] += images_at_this_level
                    
                    # 如果当前深度 > 1（即第二层及以下），记录为嵌套
                    if current_depth > 1:
                        if images_at_this_level > 0:
                            nested_info['has_nested'] = True
                            nested_info['max_depth_found'] = max(nested_info['max_depth_found'], current_depth)
                            nested_info['total_nested_images'] += images_at_this_level
                            nested_info['nested_folders'].append({
                                'path': parent_path,
                                'depth': current_depth,
                                'images': images_at_this_level,
                                'subfolders': len(folders_at_this_level)
                            })
                        
                        # 如果有子文件夹，表示嵌套结构存在
                        if len(folders_at_this_level) > 0:
                            nested_info['has_nested'] = True
                            nested_info['max_depth_found'] = max(nested_info['max_depth_found'], current_depth + 1)
                    
                except Exception as e:
                    logger.warning(f"无法扫描文件夹 {current_path}: {e}")
            
            # 开始递归扫描（从深度0开始，根目录为深度0）
            scan_folder_recursive(folder, 0)
            
        except Exception as e:
            logger.error(f"检查嵌套子文件夹时出错: {e}")
        
        return nested_info 