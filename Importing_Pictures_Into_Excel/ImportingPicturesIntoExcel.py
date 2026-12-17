#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
图片导入Excel应用程序 - 程序入口文件
ImportingPicturesIntoExcel.py

这是一个简洁的程序入口文件，负责启动主应用程序。
按照 Cursor Rules 要求，确保程序入口文件简洁明了。

作者: MiemieY
版本: 1.2.6
日期: 2025.07.05
"""

import sys
import os
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import Qt

# 添加ImportingPicturesIntoExcel包到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# 导入主窗口
from ImportingPicturesIntoExcel.ui.main_window import MainWindow
from ImportingPicturesIntoExcel.utils.logger import get_logger


def main():
    """主函数 - 应用程序入口点"""
    try:
        # 启用高DPI支持（必须在创建 QApplication 之前设置，否则 Qt 会忽略）
        QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
        QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)

        # 创建QApplication实例
        app = QApplication(sys.argv)

        # 设置应用程序属性
        app.setApplicationName("图片导入Excel应用程序")
        app.setApplicationVersion("1.2.6")
        app.setOrganizationName("MiemieY")
        
        # 获取日志记录器
        logger = get_logger()
        logger.info("应用程序启动中...")
        
        # 创建并显示主窗口
        main_window = MainWindow()
        main_window.show()
        
        logger.info("主窗口已显示，应用程序启动完成")
        
        # 运行应用程序事件循环
        exit_code = app.exec_()
        
        logger.info(f"应用程序退出，退出代码: {exit_code}")
        return exit_code
        
    except Exception as e:
        # 处理启动时的异常
        print(f"应用程序启动失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    # 程序入口点
    sys.exit(main()) 