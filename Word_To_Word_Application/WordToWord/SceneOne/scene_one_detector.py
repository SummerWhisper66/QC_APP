# WordToWord场景一检测器
# -*- coding: utf-8 -*-

"""
场景一检测器模块
负责检测是否为场景一：简单一级标题匹配
文件名直接对应目标文档中的一级标题
"""

import os
from typing import List, Dict, Any
from ..utils.logger import logger


class SceneOneDetector:
    """场景一检测器"""
    
    def __init__(self):
        """初始化场景一检测器"""
        pass
    
    def detect(self, file_names: List[str], target_headers: List[str]) -> bool:
        """
        检测是否为场景一：简单一级标题匹配
        文件名直接对应一级标题
        例如: Factory Large Goods.docx -> Factory Large Goods标题

        Args:
            file_names (List[str]): 源文件名列表
            target_headers (List[str]): 目标文档标题列表

        Returns:
            bool: 是否匹配场景一
        """
        if not file_names:
            return False

        # 提取文件名（不含扩展名）
        base_names = [self._get_base_name(name) for name in file_names]

        # 现在只有场景一，所以所有文件名都应该被处理为场景一
        # 文件名可能包含下划线，但都应该作为完整的标题名称处理
        total_files = len(base_names)

        logger.info(f"场景一检测: 检测到 {total_files} 个文件，全部按场景一处理")

        # 只要有文件就返回True，因为现在只支持场景一
        return total_files > 0
    
    def get_file_matching_info(self, file_names: List[str]) -> Dict[str, Dict[str, Any]]:
        """
        获取场景一的文件匹配信息
        
        Args:
            file_names (List[str]): 源文件名列表
            
        Returns:
            Dict[str, Dict[str, Any]]: 文件匹配信息
        """
        matching_info = {}
        
        for file_name in file_names:
            base_name = self._get_base_name(file_name)
            info = {
                'file_path': file_name,
                'base_name': base_name,
                'scenario_type': 1,  # ScenarioType.SCENARIO_ONE
                'target_location': base_name,
                'target_title': base_name,
                'is_main_file': True,
                'prefix': None,
                'suffix': None
            }
            
            matching_info[file_name] = info
        
        return matching_info
    
    def _get_base_name(self, file_name: str) -> str:
        """
        获取文件的基础名称（去除路径和扩展名）
        对于场景一，使用完整的文件名作为标题匹配

        Args:
            file_name (str): 文件名或路径

        Returns:
            str: 基础文件名（完整文件名，不提取产品编号）
        """
        base_name = os.path.splitext(os.path.basename(file_name))[0]

        # 场景一修复：使用完整文件名作为标题匹配
        # 例如：C01BI60S22Outer Box Inspection -> C01BI60S22Outer Box Inspection
        # 这样可以精确匹配目标文档中的具体标题
        logger.debug(f"场景一使用完整文件名作为标题: '{base_name}'")
        return base_name
