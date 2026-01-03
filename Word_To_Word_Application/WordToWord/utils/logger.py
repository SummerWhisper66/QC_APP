# WordToWord日志系统
# -*- coding: utf-8 -*-

"""
日志系统模块，提供完整的日志记录功能
"""

import logging
import os
from datetime import datetime
from .constants import LOG_FILE_NAME, LogLevel


class Logger:
    """日志管理器类"""
    
    _instance = None
    _logger = None
    
    def __new__(cls):
        """单例模式"""
        if cls._instance is None:
            cls._instance = super(Logger, cls).__new__(cls)
        return cls._instance
    
    def __init__(self):
        """初始化日志系统"""
        if self._logger is None:
            self._setup_logger()
    
    def _setup_logger(self):
        """设置日志配置"""
        # 创建日志目录
        log_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'logs')
        if not os.path.exists(log_dir):
            os.makedirs(log_dir)
        
        # 创建日志文件路径
        log_file = os.path.join(log_dir, LOG_FILE_NAME)
        
        # 配置日志格式
        log_format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        date_format = '%Y-%m-%d %H:%M:%S'
        
        # 创建logger
        self._logger = logging.getLogger('WordToWord')
        self._logger.setLevel(logging.DEBUG)
        
        # 清除已有的处理器
        self._logger.handlers.clear()
        
        # 创建文件处理器
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setLevel(logging.DEBUG)
        file_formatter = logging.Formatter(log_format, date_format)
        file_handler.setFormatter(file_formatter)
        
        # 创建控制台处理器
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_formatter = logging.Formatter(log_format, date_format)
        console_handler.setFormatter(console_formatter)
        
        # 添加处理器
        self._logger.addHandler(file_handler)
        self._logger.addHandler(console_handler)
    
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
    
    def log_operation_start(self, operation_name, details=""):
        """记录操作开始"""
        message = f"开始执行操作: {operation_name}"
        if details:
            message += f" - {details}"
        self.info(message)
    
    def log_operation_end(self, operation_name, success=True, details=""):
        """记录操作结束"""
        status = "成功" if success else "失败"
        message = f"操作{status}: {operation_name}"
        if details:
            message += f" - {details}"
        
        if success:
            self.info(message)
        else:
            self.error(message)
    
    def log_file_processing(self, file_path, status, details=""):
        """记录文件处理状态"""
        message = f"文件处理 [{status}]: {file_path}"
        if details:
            message += f" - {details}"
        self.info(message)
    
    def log_batch_summary(self, total_files, success_count, failed_count, skipped_count):
        """记录批处理汇总信息"""
        message = (f"批处理完成 - 总文件数: {total_files}, "
                  f"成功: {success_count}, 失败: {failed_count}, 跳过: {skipped_count}")
        self.info(message)


# 创建全局日志实例
logger = Logger()
