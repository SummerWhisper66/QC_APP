# WordToWord应用程序包初始化文件
# -*- coding: utf-8 -*-

"""
WordToWord - Word文档批量合并应用程序
====================================

这是一个Python应用程序，用于将指定文件夹内的多个Word文档中的表格（包含表格内的图片）
智能提取并合并到目标Word文档指定位置。

主要功能：
- 批量处理源文件夹内的所有Word文档
- 自动识别三种不同的文档结构场景
- 智能文件名匹配和标题定位
- 表格内容和图片的精确提取和插入
- 用户友好的PyQt5界面

作者: MiemieY
版本: 1.0.0
日期: 2025.07.08
"""

__version__ = "1.0.0"
__author__ = "MiemieY"
__email__ = ""
__description__ = "Word文档批量合并应用程序"

# 导入主要模块
from .core import *
from .ui import *
from .utils import *
