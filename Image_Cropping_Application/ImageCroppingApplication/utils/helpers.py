# -*- coding: utf-8 -*-
"""
通用工具函数模块
Helper Functions Module

Author: MiemieY
Date: 2025.01.14

Description:
    提供应用程序中使用的通用工具函数
"""

import os
import math
from typing import List, Tuple, Optional
from pathlib import Path


# 支持的图片格式常量
SUPPORTED_IMAGE_FORMATS = {
    '.jpg', '.jpeg', '.png', '.bmp', '.gif', 
    '.tiff', '.tif', '.webp', '.ico'
}


def validate_image_path(file_path: str) -> bool:
    """
    验证图片文件路径是否有效
    
    Args:
        file_path (str): 图片文件路径
    
    Returns:
        bool: 如果路径有效且是支持的图片格式返回True，否则返回False
    """
    try:
        if not file_path or not isinstance(file_path, str):
            return False
        
        path = Path(file_path)
        
        # 检查文件是否存在
        if not path.exists() or not path.is_file():
            return False
        
        # 检查文件扩展名
        suffix = path.suffix.lower()
        return suffix in SUPPORTED_IMAGE_FORMATS
        
    except Exception:
        return False


def get_image_files(directory: str) -> List[str]:
    """
    获取指定目录下的所有图片文件
    
    Args:
        directory (str): 目录路径
    
    Returns:
        List[str]: 图片文件路径列表
    """
    image_files = []
    
    try:
        if not directory or not os.path.exists(directory):
            return image_files
        
        directory_path = Path(directory)
        
        if not directory_path.is_dir():
            return image_files
        
        # 遍历目录查找图片文件
        for file_path in directory_path.iterdir():
            if file_path.is_file() and file_path.suffix.lower() in SUPPORTED_IMAGE_FORMATS:
                image_files.append(str(file_path))
        
        # 按文件名排序
        image_files.sort()
        
    except Exception as e:
        print(f"获取图片文件时出错: {e}")
    
    return image_files


def calculate_aspect_ratio(width: int, height: int) -> Tuple[int, int]:
    """
    计算并简化宽高比
    
    Args:
        width (int): 宽度
        height (int): 高度
    
    Returns:
        Tuple[int, int]: 简化后的宽高比 (宽, 高)
    """
    try:
        if width <= 0 or height <= 0:
            return (1, 1)
        
        # 计算最大公约数
        gcd = math.gcd(width, height)
        
        # 简化比例
        simplified_width = width // gcd
        simplified_height = height // gcd
        
        return (simplified_width, simplified_height)
        
    except Exception:
        return (1, 1)


def format_file_size(size_bytes: int) -> str:
    """
    格式化文件大小显示
    
    Args:
        size_bytes (int): 文件大小（字节）
    
    Returns:
        str: 格式化后的文件大小字符串
    """
    try:
        if size_bytes == 0:
            return "0 B"
        
        size_names = ["B", "KB", "MB", "GB", "TB"]
        i = int(math.floor(math.log(size_bytes, 1024)))
        p = math.pow(1024, i)
        s = round(size_bytes / p, 2)
        
        return f"{s} {size_names[i]}"
        
    except Exception:
        return "未知大小"


def ensure_directory_exists(directory: str) -> bool:
    """
    确保目录存在，如果不存在则创建
    
    Args:
        directory (str): 目录路径
    
    Returns:
        bool: 创建成功或目录已存在返回True，否则返回False
    """
    try:
        if not directory:
            return False
        
        directory_path = Path(directory)
        directory_path.mkdir(parents=True, exist_ok=True)
        
        return directory_path.exists() and directory_path.is_dir()
        
    except Exception:
        return False


def generate_unique_filename(directory: str, base_name: str, extension: str) -> str:
    """
    生成唯一的文件名，避免重复
    
    Args:
        directory (str): 目录路径
        base_name (str): 基础文件名
        extension (str): 文件扩展名
    
    Returns:
        str: 唯一的文件名
    """
    try:
        counter = 1
        original_name = f"{base_name}{extension}"
        file_path = Path(directory) / original_name
        
        # 如果文件不存在，直接返回原始文件名
        if not file_path.exists():
            return original_name
        
        # 文件存在，生成带序号的文件名
        while True:
            new_name = f"{base_name}_{counter}{extension}"
            file_path = Path(directory) / new_name
            
            if not file_path.exists():
                return new_name
            
            counter += 1
            
            # 防止无限循环
            if counter > 10000:
                break
        
        # 如果超过最大尝试次数，使用时间戳
        from datetime import datetime
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        return f"{base_name}_{timestamp}{extension}"
        
    except Exception:
        return f"{base_name}{extension}"


def sanitize_filename(filename: str) -> str:
    """
    清理文件名，移除非法字符
    
    Args:
        filename (str): 原始文件名
    
    Returns:
        str: 清理后的文件名
    """
    try:
        # 非法字符列表
        illegal_chars = '<>:"/\\|?*'
        
        # 移除非法字符
        clean_name = ''.join(c for c in filename if c not in illegal_chars)
        
        # 移除前后空格
        clean_name = clean_name.strip()
        
        # 如果文件名为空，使用默认名称
        if not clean_name:
            clean_name = "untitled"
        
        return clean_name
        
    except Exception:
        return "untitled" 