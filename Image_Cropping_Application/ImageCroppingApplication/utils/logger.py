# -*- coding: utf-8 -*-
"""
日志系统模块
Logger Module

Author: MiemieY
Date: 2025.01.14

Description:
    提供完整的日志记录功能，支持文件日志和控制台日志
"""

import logging
import os
import sys
from datetime import datetime
from logging.handlers import RotatingFileHandler


def setup_logger(name='ImageCroppingApp', level=logging.INFO):
    """
    设置日志系统
    
    Args:
        name (str): 日志器名称
        level (int): 日志级别
    
    Returns:
        logging.Logger: 配置好的日志器实例
    """
    try:
        # 创建日志器
        logger = logging.getLogger(name)
        logger.setLevel(level)
        
        # 如果已经配置过处理器，则直接返回
        if logger.handlers:
            return logger
        
        # 确保日志目录存在
        current_dir = os.path.dirname(os.path.abspath(__file__))
        log_dir = os.path.join(os.path.dirname(current_dir), 'logs')
        os.makedirs(log_dir, exist_ok=True)
        
        # 生成日志文件名（包含日期）
        today = datetime.now().strftime('%Y%m%d')
        log_file = os.path.join(log_dir, f'app_{today}.log')
        
        # 创建文件处理器（支持日志轮转）
        file_handler = RotatingFileHandler(
            log_file, 
            maxBytes=10*1024*1024,  # 10MB
            backupCount=5,
            encoding='utf-8'
        )
        file_handler.setLevel(level)
        
        # 创建控制台处理器
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(level)
        
        # 创建格式化器
        detailed_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(filename)s:%(lineno)d - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        simple_formatter = logging.Formatter(
            '%(asctime)s - %(levelname)s - %(message)s',
            datefmt='%H:%M:%S'
        )
        
        # 设置格式化器
        file_handler.setFormatter(detailed_formatter)
        console_handler.setFormatter(simple_formatter)
        
        # 添加处理器到日志器
        logger.addHandler(file_handler)
        logger.addHandler(console_handler)
        
        # 记录日志系统初始化信息
        logger.info("="*50)
        logger.info("日志系统初始化成功")
        logger.info(f"日志文件位置: {log_file}")
        logger.info("="*50)
        
        return logger
        
    except Exception as e:
        # 如果日志系统初始化失败，使用基本配置
        logging.basicConfig(
            level=level,
            format='%(asctime)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        logger = logging.getLogger(name)
        logger.error(f"日志系统初始化失败，使用基本配置: {e}")
        return logger


def get_logger(name='ImageCroppingApp'):
    """
    获取日志器实例
    
    Args:
        name (str): 日志器名称
    
    Returns:
        logging.Logger: 日志器实例
    """
    return logging.getLogger(name)


class LoggerMixin:
    """
    日志混入类，为其他类提供日志功能
    """
    
    @property
    def logger(self):
        """获取日志器实例"""
        if not hasattr(self, '_logger'):
            class_name = self.__class__.__name__
            self._logger = get_logger(f'ImageCroppingApp.{class_name}')
        return self._logger
    
    def log_info(self, message):
        """记录信息日志"""
        self.logger.info(message)
    
    def log_warning(self, message):
        """记录警告日志"""
        self.logger.warning(message)
    
    def log_error(self, message, exc_info=False):
        """记录错误日志"""
        self.logger.error(message, exc_info=exc_info)
    
    def log_debug(self, message):
        """记录调试日志"""
        self.logger.debug(message) 