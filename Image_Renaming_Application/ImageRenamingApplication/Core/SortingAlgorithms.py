#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
排序算法模块
Sorting Algorithms Module
"""

import os
import re
from typing import List, Tuple, Callable
from enum import Enum

class SortType(Enum):
    """排序类型枚举"""
    BY_NAME = "按文件名排序"
    BY_NATURAL_NAME = "按自然文件名排序"
    BY_CREATE_TIME = "按创建时间排序"
    BY_MODIFY_TIME = "按修改时间排序"
    BY_SIZE = "按文件大小排序"
    BY_EXTENSION = "按文件扩展名排序"

class SortingAlgorithms:
    """排序算法类"""
    
    def __init__(self):
        """初始化排序算法"""
        self.sort_methods = {
            SortType.BY_NAME: self._sortByName,
            SortType.BY_NATURAL_NAME: self._sortByNaturalName,
            SortType.BY_CREATE_TIME: self._sortByCreateTime,
            SortType.BY_MODIFY_TIME: self._sortByModifyTime,
            SortType.BY_SIZE: self._sortBySize,
            SortType.BY_EXTENSION: self._sortByExtension
        }
    
    def getSortTypes(self) -> List[SortType]:
        """获取所有排序类型"""
        return list(SortType)
    
    def getSortTypeDescription(self, sort_type: SortType) -> str:
        """获取排序类型描述"""
        return sort_type.value
    
    def sortFiles(self, folder_path: str, sort_type: SortType, reverse: bool = False) -> List[str]:
        """
        根据指定类型排序文件
        
        Args:
            folder_path (str): 文件夹路径
            sort_type (SortType): 排序类型
            reverse (bool): 是否逆序排序
            
        Returns:
            List[str]: 排序后的文件列表
        """
        try:
            if not os.path.exists(folder_path):
                raise ValueError(f"文件夹不存在: {folder_path}")
            
            # 获取所有文件
            all_files = []
            for item in os.listdir(folder_path):
                item_path = os.path.join(folder_path, item)
                if os.path.isfile(item_path):
                    all_files.append(item)
            
            if not all_files:
                return []
            
            # 根据排序类型调用对应的排序方法
            sort_method = self.sort_methods.get(sort_type)
            if not sort_method:
                raise ValueError(f"不支持的排序类型: {sort_type}")
            
            sorted_files = sort_method(folder_path, all_files)
            
            if reverse:
                sorted_files.reverse()
            
            return sorted_files
            
        except Exception as e:
            raise Exception(f"文件排序失败: {str(e)}")
    
    def _sortByName(self, folder_path: str, files: List[str]) -> List[str]:
        """按文件名排序"""
        return sorted(files)
    
    def _sortByNaturalName(self, folder_path: str, files: List[str]) -> List[str]:
        """按自然文件名排序（处理数字序列）"""
        def natural_key(filename: str) -> List:
            """自然排序键函数"""
            # 将文件名分解为数字和非数字部分
            parts = re.split(r'(\d+)', filename.lower())
            # 将数字部分转换为整数
            for i in range(len(parts)):
                if parts[i].isdigit():
                    parts[i] = int(parts[i])
            return parts
        
        return sorted(files, key=natural_key)
    
    def _sortByCreateTime(self, folder_path: str, files: List[str]) -> List[str]:
        """按创建时间排序"""
        def create_time_key(filename: str) -> float:
            file_path = os.path.join(folder_path, filename)
            return os.path.getctime(file_path)
        
        return sorted(files, key=create_time_key)
    
    def _sortByModifyTime(self, folder_path: str, files: List[str]) -> List[str]:
        """按修改时间排序"""
        def modify_time_key(filename: str) -> float:
            file_path = os.path.join(folder_path, filename)
            return os.path.getmtime(file_path)
        
        return sorted(files, key=modify_time_key)
    
    def _sortBySize(self, folder_path: str, files: List[str]) -> List[str]:
        """按文件大小排序"""
        def size_key(filename: str) -> int:
            file_path = os.path.join(folder_path, filename)
            return os.path.getsize(file_path)
        
        return sorted(files, key=size_key)
    
    def _sortByExtension(self, folder_path: str, files: List[str]) -> List[str]:
        """按文件扩展名排序"""
        def extension_key(filename: str) -> Tuple[str, str]:
            name, ext = os.path.splitext(filename)
            return (ext.lower(), name.lower())
        
        return sorted(files, key=extension_key)
    
    def getSortPreview(self, folder_path: str, sort_type: SortType, preview_count: int = 5) -> List[str]:
        """
        获取排序预览
        
        Args:
            folder_path (str): 文件夹路径
            sort_type (SortType): 排序类型
            preview_count (int): 预览文件数量
            
        Returns:
            List[str]: 预览文件列表
        """
        try:
            sorted_files = self.sortFiles(folder_path, sort_type)
            return sorted_files[:preview_count] if sorted_files else []
        except Exception:
            return [] 