# WordToWord常量定义文件
# -*- coding: utf-8 -*-

"""
应用程序常量定义
"""

# 应用程序信息
APP_NAME = "WordToWord文档合并器"
APP_VERSION = "1.0.0"
APP_AUTHOR = "MiemieY"
COPYRIGHT_INFO = "Copyright: MiemieY | 2025.07.08"

# 文件相关常量
SUPPORTED_EXTENSIONS = ['.docx']
LOG_FILE_NAME = "wordtoword.log"
CONFIG_FILE_NAME = "config.json"

# UI相关常量
WINDOW_MIN_WIDTH = 800
WINDOW_MIN_HEIGHT = 600
PROGRESS_BAR_HEIGHT = 25
STATUS_BAR_HEIGHT = 30

# 文档处理相关常量
MAX_FILE_SIZE_MB = 100  # 最大文件大小限制（MB）
BATCH_PROCESS_DELAY = 100  # 批处理间隔（毫秒）

# 场景类型常量
class ScenarioType:
    """文档结构场景类型"""
    SCENARIO_ONE = 1    # 场景一：简单一级标题匹配
    UNKNOWN = 0         # 未知场景

# 处理状态常量
class ProcessStatus:
    """处理状态"""
    NOT_STARTED = "未开始"
    IN_PROGRESS = "处理中"
    COMPLETED = "已完成"
    FAILED = "失败"
    SKIPPED = "跳过"

# 日志级别常量
class LogLevel:
    """日志级别"""
    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"
