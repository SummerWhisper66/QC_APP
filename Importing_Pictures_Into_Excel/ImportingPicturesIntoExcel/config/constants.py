"""
ImportingPicturesIntoExcel 应用程序常量配置
包含所有默认值、限制值和配置信息
"""

import os

# 应用程序基本信息
APP_NAME = "图片导入Excel应用程序"
major_version = 1
minor_version = 2
patch_version = 6  # 宽高比实时更新修复
APP_VERSION = f"{major_version}.{minor_version}.{patch_version}"
AUTHOR = "MiemieY"
BUILD_DATE = "2025.01.04"
COPYRIGHT_INFO = f"© 2024-2025 {AUTHOR}. All rights reserved."

# 资源文件路径 - 使用基于__file__的绝对路径，确保从不同入口启动时都能正确加载
# constants.py位于ImportingPicturesIntoExcel/config/目录下
# 向上两级目录到ImportingPicturesIntoExcel/目录
IMPORTING_PICTURES_INTO_EXCEL_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BACKGROUND_IMAGE_PATH = os.path.join(IMPORTING_PICTURES_INTO_EXCEL_DIR, 'BackgroundImage', '00008-137304993.png')
ICON_PATH = os.path.join(IMPORTING_PICTURES_INTO_EXCEL_DIR, 'icon', 'miemiey.png')

# 默认图片尺寸设置
DEFAULT_TARGET_WIDTH = 2000
DEFAULT_TARGET_HEIGHT = 1500
MAX_TARGET_WIDTH = 10000
MAX_TARGET_HEIGHT = 10000

# 默认Excel中图片尺寸（厘米）
DEFAULT_CELL_IMAGE_WIDTH = 9.13
DEFAULT_CELL_IMAGE_HEIGHT = 6.79
MAX_CELL_IMAGE_WIDTH = 10.0
MAX_CELL_IMAGE_HEIGHT = 10.0

# 默认插入方式设置
DEFAULT_IMAGES_PER_ROW = 5
DEFAULT_IMAGES_PER_COLUMN = 5
MAX_IMAGES_PER_ROW = 10
MAX_IMAGES_PER_COLUMN = 10

# 支持的图片格式
SUPPORTED_IMAGE_FORMATS = [
    ("JPG格式", "*.jpg"),
    ("JPEG格式", "*.jpeg"),
    ("PNG格式", "*.png"),
    ("BMP格式", "*.bmp"),
    ("TIFF格式", "*.tiff"),
    ("所有支持格式", "*.jpg;*.jpeg;*.png;*.bmp;*.tiff")
]

# 图片质量选项（百分比）
IMAGE_QUALITY_OPTIONS = [100, 90, 85, 80, 75, 70, 65, 60, 50, 30]
DEFAULT_IMAGE_QUALITY = 85

# 线程数选项
THREAD_COUNT_OPTIONS = [1, 2, 4, 6, 8, 12, 16]
DEFAULT_THREAD_COUNT = 4

# Excel输出文件配置
OUTPUT_EXCEL_FILENAME = "插入图片的Excel文档.xlsx"
DEFAULT_EXCEL_NAME = "导入图片的Excel文档"        # 默认Excel文件名（不含扩展名）
DEFAULT_COLUMN_WIDTH_COEFFICIENT = 5.3           # 默认列宽转换系数
MAX_COLUMN_WIDTH_COEFFICIENT = 20.0              # 最大列宽转换系数
MIN_COLUMN_WIDTH_COEFFICIENT = 1.0               # 最小列宽转换系数

# *** 新增：图片间距控制配置 ***
# 图片与图片之间的间距设置（厘米）
DEFAULT_IMAGE_SPACING_HORIZONTAL = 0.5  # 水平间距
DEFAULT_IMAGE_SPACING_VERTICAL = 0.35    # 垂直间距
MAX_IMAGE_SPACING = 5.0                 # 最大间距限制

# 日志文件配置
LOG_FILENAME = "application.log"
LOG_MAX_SIZE = 10 * 1024 * 1024  # 10MB
LOG_BACKUP_COUNT = 5

# UI窗口设置
WINDOW_WIDTH = 1150
WINDOW_HEIGHT = 850
WINDOW_MIN_WIDTH = 1150
WINDOW_MIN_HEIGHT = 850 

# 版本信息
VERSION = "1.2.1"
VERSION_DATE = "2024-12-19" 