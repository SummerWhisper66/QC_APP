#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
图片压缩应用程序 - 主入口文件
Copyright: MiemieY咩咩羊 | 2025.01.13
"""

import sys
import os
from PyQt5.QtWidgets import QApplication

# 添加路径到Python路径，确保可以找到模块
current_dir = os.path.dirname(os.path.abspath(__file__))
compress_pictures_dir = os.path.join(current_dir, 'CompressPictures')

# 确保主目录和CompressPictures目录都在Python路径中
for path in [current_dir, compress_pictures_dir]:
    if path not in sys.path:
        sys.path.insert(0, path)

try:
    # 使用重构版UI
    from CompressPictures.main_window import ImageResizerApp
    from CompressPictures.logger_config import get_logger
    UI_VERSION = "Modular Refactored"
except ImportError as e:
    print(f"无法导入UI模块: {e}")
    print("请确保CompressPictures模块在正确的位置")
    sys.exit(1)

def main():
    """主函数"""
    try:
        # 获取日志记录器
        logger = get_logger()
        logger.info("="*60)
        logger.info(f"启动图片压缩应用程序 - UI版本: {UI_VERSION}")
        logger.info("="*60)
        
        # 确保 QApplication 在创建任何 QWidget 之前被实例化
        app = QApplication(sys.argv)
        app.setApplicationName("图片压缩处理工具")
        app.setApplicationVersion("2.0")
        app.setOrganizationName("MiemieY咩咩羊")
        
        # 设置应用程序样式
        app.setStyle('Fusion')  # 使用现代的Fusion样式
        
        logger.info("创建QApplication实例成功")
        
        # 创建主窗口实例
        try:
            window = ImageResizerApp()
            logger.info(f"创建主窗口实例成功 - 使用版本: {UI_VERSION}")
        except Exception as e:
            logger.error(f"创建主窗口失败: {e}")
            raise
        
        # 显示窗口
        window.show()
        logger.info("显示主窗口成功")
        
        # 启动应用程序事件循环
        logger.info("启动应用程序事件循环")
        exit_code = app.exec_()
        logger.info(f"应用程序退出，退出码: {exit_code}")
        return exit_code
        
    except Exception as e:
        print(f"程序启动失败: {e}")
        if 'logger' in locals():
            logger.error(f"程序启动失败: {e}")
        return 1

if __name__ == '__main__':
    sys.exit(main())
