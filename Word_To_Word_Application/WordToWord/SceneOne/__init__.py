# WordToWord场景一模块
# -*- coding: utf-8 -*-

"""
场景一模块：简单一级标题匹配
文件名直接对应目标文档中的一级标题
例如: Factory Large Goods.docx -> Factory Large Goods标题
"""

from .scene_one_detector import SceneOneDetector
from .scene_one_processor import SceneOneProcessor
from .scene_one_merger import SceneOneMerger

__all__ = [
    'SceneOneDetector',
    'SceneOneProcessor', 
    'SceneOneMerger'
]
