# WordToWord文件操作工具类
# -*- coding: utf-8 -*-

"""
文件操作相关的工具函数
"""

import os
import shutil
from pathlib import Path
from .constants import SUPPORTED_EXTENSIONS, MAX_FILE_SIZE_MB
from .logger import logger


class FileUtils:
    """文件操作工具类"""
    
    @staticmethod
    def is_word_document(file_path):
        """
        检查文件是否为支持的Word文档格式
        
        Args:
            file_path (str): 文件路径
            
        Returns:
            bool: 是否为Word文档
        """
        if not os.path.isfile(file_path):
            return False
        
        file_extension = os.path.splitext(file_path)[1].lower()
        return file_extension in SUPPORTED_EXTENSIONS
    
    @staticmethod
    def get_word_documents_in_folder(folder_path):
        """
        获取文件夹内所有Word文档
        
        Args:
            folder_path (str): 文件夹路径
            
        Returns:
            list: Word文档文件路径列表
        """
        if not os.path.isdir(folder_path):
            logger.warning(f"指定路径不是有效文件夹: {folder_path}")
            return []
        
        word_files = []
        try:
            for file_name in os.listdir(folder_path):
                file_path = os.path.join(folder_path, file_name)
                if FileUtils.is_word_document(file_path):
                    word_files.append(file_path)
            
            logger.info(f"在文件夹 {folder_path} 中找到 {len(word_files)} 个Word文档")
            return sorted(word_files)  # 按文件名排序
            
        except Exception as e:
            logger.error(f"扫描文件夹时发生错误: {str(e)}")
            return []
    
    @staticmethod
    def check_file_size(file_path):
        """
        检查文件大小是否在允许范围内
        
        Args:
            file_path (str): 文件路径
            
        Returns:
            bool: 文件大小是否合适
        """
        try:
            file_size_mb = os.path.getsize(file_path) / (1024 * 1024)
            if file_size_mb > MAX_FILE_SIZE_MB:
                logger.warning(f"文件过大: {file_path} ({file_size_mb:.2f}MB)")
                return False
            return True
        except Exception as e:
            logger.error(f"检查文件大小时发生错误: {str(e)}")
            return False
    
    @staticmethod
    def ensure_directory_exists(directory_path):
        """
        确保目录存在，如果不存在则创建
        
        Args:
            directory_path (str): 目录路径
        """
        try:
            Path(directory_path).mkdir(parents=True, exist_ok=True)
        except Exception as e:
            logger.error(f"创建目录失败: {directory_path} - {str(e)}")
    
    @staticmethod
    def get_file_name_without_extension(file_path):
        """
        获取不带扩展名的文件名
        
        Args:
            file_path (str): 文件路径
            
        Returns:
            str: 不带扩展名的文件名
        """
        return os.path.splitext(os.path.basename(file_path))[0]
    
    @staticmethod
    def backup_file(file_path, backup_suffix="_backup"):
        """
        备份文件
        
        Args:
            file_path (str): 原文件路径
            backup_suffix (str): 备份文件后缀
            
        Returns:
            str: 备份文件路径，失败返回None
        """
        try:
            file_dir = os.path.dirname(file_path)
            file_name = FileUtils.get_file_name_without_extension(file_path)
            file_ext = os.path.splitext(file_path)[1]
            
            backup_path = os.path.join(file_dir, f"{file_name}{backup_suffix}{file_ext}")
            shutil.copy2(file_path, backup_path)
            
            logger.info(f"文件备份成功: {backup_path}")
            return backup_path
            
        except Exception as e:
            logger.error(f"文件备份失败: {file_path} - {str(e)}")
            return None
    
    @staticmethod
    def validate_file_access(file_path, mode='r'):
        """
        验证文件访问权限
        
        Args:
            file_path (str): 文件路径
            mode (str): 访问模式 ('r', 'w', 'rw')
            
        Returns:
            bool: 是否有访问权限
        """
        try:
            if not os.path.exists(file_path):
                return False
            
            if 'r' in mode and not os.access(file_path, os.R_OK):
                logger.warning(f"文件无读取权限: {file_path}")
                return False
            
            if 'w' in mode and not os.access(file_path, os.W_OK):
                logger.warning(f"文件无写入权限: {file_path}")
                return False
            
            return True
            
        except Exception as e:
            logger.error(f"检查文件权限时发生错误: {str(e)}")
            return False
