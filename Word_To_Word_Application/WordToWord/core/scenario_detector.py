# WordToWord场景检测器
# -*- coding: utf-8 -*-

"""
场景检测器模块，用于自动识别文档结构场景
"""

from typing import List, Dict
from ..utils.constants import ScenarioType
from ..utils.logger import logger
from ..SceneOne.scene_one_detector import SceneOneDetector


class ScenarioDetector:
    """文档结构场景检测器"""
    
    def __init__(self):
        """初始化场景检测器"""
        self.scene_one_detector = SceneOneDetector()
        self.scenario_patterns = {
            ScenarioType.SCENARIO_ONE: self._detect_scenario_one
        }
    
    def detect_scenario(self, file_names: List[str], target_doc_headers: List[str]) -> int:
        """
        检测文档结构场景类型
        
        Args:
            file_names (List[str]): 源文件名列表
            target_doc_headers (List[str]): 目标文档标题列表
            
        Returns:
            int: 场景类型 (ScenarioType)
        """
        logger.info(f"开始检测场景类型，源文件数量: {len(file_names)}")
        
        # 按优先级检测场景
        for scenario_type in [ScenarioType.SCENARIO_ONE]:
            if self.scenario_patterns[scenario_type](file_names, target_doc_headers):
                logger.info(f"检测到场景类型: {scenario_type}")
                return scenario_type
        
        logger.warning("未能识别场景类型，返回未知场景")
        return ScenarioType.UNKNOWN
    
    def _detect_scenario_one(self, file_names: List[str], target_headers: List[str]) -> bool:
        """
        检测场景一：简单一级标题匹配
        使用独立的场景一检测器
        """
        return self.scene_one_detector.detect(file_names, target_headers)
    

    
    def get_file_matching_info(self, file_names: List[str], scenario_type: int) -> Dict[str, Dict]:
        """
        根据场景类型获取文件匹配信息
        
        Args:
            file_names (List[str]): 源文件名列表
            scenario_type (int): 场景类型
            
        Returns:
            Dict[str, Dict]: 文件匹配信息
        """
        matching_info = {}
        
        for file_name in file_names:
            base_name = self._get_base_name(file_name)
            info = {
                'file_path': file_name,
                'base_name': base_name,
                'scenario_type': scenario_type,
                'target_location': None,
                'is_main_file': True,
                'prefix': None,
                'suffix': None
            }
            
            if scenario_type == ScenarioType.SCENARIO_ONE:
                # 使用场景一检测器获取匹配信息
                scene_one_info = self.scene_one_detector.get_file_matching_info([file_name])
                file_info = scene_one_info.get(file_name, {})
                info.update(file_info)
            
            matching_info[file_name] = info
        
        return matching_info
    
    def _get_base_name(self, file_name: str) -> str:
        """
        获取文件的基础名称（去除路径和扩展名）
        
        Args:
            file_name (str): 文件名或路径
            
        Returns:
            str: 基础文件名
        """
        import os
        return os.path.splitext(os.path.basename(file_name))[0]
