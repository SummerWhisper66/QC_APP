"""
图片压缩工具包
包含图片处理和GUI界面两个主要模块
"""

from .main_window import ImageResizerApp
from .CompressImagesCore import ImageProcessor, ProcessingConfig

__all__ = ['ImageResizerApp', 'ImageProcessor', 'ProcessingConfig']