import logging
import os
from datetime import datetime

def setup_logger():
    """
    设置并配置日志记录器
    在CompressPictures文件夹中创建日志文件
    """
    # 获取当前文件所在目录（CompressPictures文件夹）
    current_dir = os.path.dirname(os.path.abspath(__file__))
    
    # 创建日志文件路径
    log_file_path = os.path.join(current_dir, "CompressImages.log")
    
    # 创建logger
    logger = logging.getLogger('CompressImages')
    logger.setLevel(logging.DEBUG)
    
    # 防止重复添加handler
    if logger.handlers:
        return logger
    
    # 创建文件处理器
    file_handler = logging.FileHandler(log_file_path, encoding='utf-8')
    file_handler.setLevel(logging.DEBUG)
    
    # 创建控制台处理器
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    
    # 创建格式器 - 包含模块名、函数名和行号
    formatter = logging.Formatter(
        '[%(asctime)s] %(levelname)s - %(module)s.%(funcName)s:%(lineno)d - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # 为处理器设置格式
    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)
    
    # 添加处理器到logger
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    
    # 记录logger初始化信息
    logger.info("="*60)
    logger.info(f"CompressImages 应用程序启动 - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info(f"日志文件位置: {log_file_path}")
    logger.info("="*60)
    
    return logger

def get_logger():
    """
    获取日志记录器实例
    """
    return logging.getLogger('CompressImages')

# 自动初始化日志
logger = setup_logger() 