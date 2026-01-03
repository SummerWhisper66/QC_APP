"""
图片压缩工具包
包含图片处理和GUI界面两个主要模块
"""

try:
    from main_window import ImageResizerApp
    from CompressImagesCore import ImageProcessor, ProcessingConfig
except ImportError:
    # 如果直接导入失败，尝试从当前包导入
    import sys
    import os
    current_dir = os.path.dirname(os.path.abspath(__file__))
    if current_dir not in sys.path:
        sys.path.insert(0, current_dir)
    from main_window import ImageResizerApp
    from CompressImagesCore import ImageProcessor, ProcessingConfig

__all__ = ['ImageResizerApp', 'ImageProcessor', 'ProcessingConfig']