import logging
import os
from datetime import datetime

class CalculatorLogger:
    """计算器日志管理类"""
    
    def __init__(self, name="CalculatorApp"):
        self.logger = logging.getLogger(name)
        if not self.logger.handlers:  # 避免重复添加handler
            self._setup_logger()
    
    def _setup_logger(self):
        """设置日志配置"""
        # 设置日志级别
        self.logger.setLevel(logging.INFO)
        
        # 创建日志文件夹
        log_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'logs')
        if not os.path.exists(log_dir):
            os.makedirs(log_dir)
        
        # 生成日志文件名（按日期）
        log_filename = f"calculator_{datetime.now().strftime('%Y%m%d')}.log"
        log_filepath = os.path.join(log_dir, log_filename)
        
        # 创建文件处理器
        file_handler = logging.FileHandler(log_filepath, encoding='utf-8')
        file_handler.setLevel(logging.INFO)
        
        # 创建控制台处理器（可选，用于调试）
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.WARNING)
        
        # 设置日志格式
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        file_handler.setFormatter(formatter)
        console_handler.setFormatter(formatter)
        
        # 添加处理器到日志器
        self.logger.addHandler(file_handler)
        self.logger.addHandler(console_handler)
    
    def info(self, message):
        """记录信息级别日志"""
        self.logger.info(message)
    
    def warning(self, message):
        """记录警告级别日志"""
        self.logger.warning(message)
    
    def error(self, message):
        """记录错误级别日志"""
        self.logger.error(message)
    
    def debug(self, message):
        """记录调试级别日志"""
        self.logger.debug(message)

# 创建全局日志实例
app_logger = CalculatorLogger()

def get_logger():
    """获取日志实例"""
    return app_logger 