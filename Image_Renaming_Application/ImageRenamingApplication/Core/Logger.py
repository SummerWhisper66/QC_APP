#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
日志管理系统
Logger Management System
"""

import logging
import os
from datetime import datetime
from logging.handlers import RotatingFileHandler

class Logger:
    """日志管理器类"""
    
    def __init__(self, log_name="ImageRenamingApp"):
        """
        初始化日志管理器
        
        Args:
            log_name (str): 日志名称
        """
        self.log_name = log_name
        self.logger = logging.getLogger(log_name)
        self.logger.setLevel(logging.DEBUG)
        
        # 避免重复添加处理器
        if not self.logger.handlers:
            self._setupLogger()
    
    def _setupLogger(self):
        """设置日志器"""
        # 创建日志目录
        log_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'Logs')
        if not os.path.exists(log_dir):
            os.makedirs(log_dir)
        
        # 创建日志文件路径
        log_file = os.path.join(log_dir, f'{self.log_name}_{datetime.now().strftime("%Y%m%d")}.log')
        
        # 创建文件处理器（支持日志轮转）
        file_handler = RotatingFileHandler(
            log_file, 
            maxBytes=10*1024*1024,  # 10MB
            backupCount=5,
            encoding='utf-8'
        )
        file_handler.setLevel(logging.DEBUG)
        
        # 创建控制台处理器
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        
        # 创建格式器
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # 应用格式器
        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)
        
        # 添加处理器
        self.logger.addHandler(file_handler)
        self.logger.addHandler(console_handler)
    
    def debug(self, message):
        """记录调试信息"""
        self.logger.debug(message)
    
    def info(self, message):
        """记录信息"""
        self.logger.info(message)
    
    def warning(self, message):
        """记录警告"""
        self.logger.warning(message)
    
    def error(self, message):
        """记录错误"""
        self.logger.error(message)
    
    def critical(self, message):
        """记录严重错误"""
        self.logger.critical(message)
    
    def exception(self, message):
        """记录异常（包含堆栈跟踪）"""
        self.logger.exception(message) 