"""
日志系统模块
提供完整的日志记录功能，支持文件和控制台输出
"""

import logging
import os
from datetime import datetime
from logging.handlers import RotatingFileHandler
from ..config.constants import LOG_FILENAME, LOG_MAX_SIZE, LOG_BACKUP_COUNT


class Logger:
    """
    日志管理器类
    提供统一的日志记录接口
    """
    
    _instance = None
    _logger = None
    
    def __new__(cls):
        """单例模式"""
        if cls._instance is None:
            cls._instance = super(Logger, cls).__new__(cls)
            cls._instance._initialize_logger()
        return cls._instance
    
    def _initialize_logger(self):
        """初始化日志系统"""
        # 创建日志目录
        log_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'logs')
        os.makedirs(log_dir, exist_ok=True)
        
        # 创建日志文件路径
        log_file = os.path.join(log_dir, LOG_FILENAME)
        
        # 创建logger
        self._logger = logging.getLogger('ImportingPicturesIntoExcel')
        self._logger.setLevel(logging.DEBUG)
        
        # 如果已经有处理器，不重复添加
        if self._logger.handlers:
            return
        
        # 创建格式化器
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # 创建文件处理器（带轮转）
        file_handler = RotatingFileHandler(
            log_file,
            maxBytes=LOG_MAX_SIZE,
            backupCount=LOG_BACKUP_COUNT,
            encoding='utf-8'
        )
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(formatter)
        
        # 创建控制台处理器
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(formatter)
        
        # 添加处理器到logger
        self._logger.addHandler(file_handler)
        self._logger.addHandler(console_handler)
        
        # 记录启动信息
        self._logger.info("=" * 50)
        self._logger.info("应用程序启动")
        self._logger.info(f"启动时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        self._logger.info("=" * 50)
    
    def debug(self, message):
        """记录调试信息"""
        self._logger.debug(message)
    
    def info(self, message):
        """记录一般信息"""
        self._logger.info(message)
    
    def warning(self, message):
        """记录警告信息"""
        self._logger.warning(message)
    
    def error(self, message):
        """记录错误信息"""
        self._logger.error(message)
    
    def critical(self, message):
        """记录严重错误信息"""
        self._logger.critical(message)
    
    def exception(self, message):
        """记录异常信息（包含堆栈跟踪）"""
        self._logger.exception(message)
    
    def log_operation_start(self, operation_name):
        """记录操作开始"""
        self.info(f"开始执行操作: {operation_name}")
    
    def log_operation_end(self, operation_name, success=True):
        """记录操作结束"""
        status = "成功" if success else "失败"
        self.info(f"操作{status}: {operation_name}")
    
    def log_progress(self, current, total, operation="处理"):
        """记录进度信息"""
        percentage = (current / total) * 100 if total > 0 else 0
        self.info(f"{operation}进度: {current}/{total} ({percentage:.1f}%)")


# 创建全局logger实例
logger = Logger()


def get_logger():
    """获取日志记录器实例"""
    return logger 