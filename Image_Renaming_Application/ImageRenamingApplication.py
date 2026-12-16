#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
图片重命名应用程序主入口文件
Image Renaming Application Main Entry Point
"""

import sys
import os
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import QDir
from PyQt5.QtGui import QIcon

# 添加项目根目录到系统路径，以 ImageRenamingApplication 包形式导入，避免顶层模块名冲突
_root_dir = os.path.dirname(os.path.abspath(__file__))
if _root_dir not in sys.path:
    sys.path.insert(0, _root_dir)

from ImageRenamingApplication.UI.MainWindow import MainWindow
from ImageRenamingApplication.Core.Logger import Logger

def main():
    """主函数"""
    try:
        # 创建QApplication实例
        app = QApplication(sys.argv)
        
        # 设置应用程序属性
        app.setApplicationName("图片重命名应用程序")
        app.setApplicationVersion("1.0.0")
        app.setOrganizationName("ImageRenamingApp")
        
        # 设置应用程序图标
        icon_path = os.path.join(os.path.dirname(__file__), 
                                'ImageRenamingApplication', 'icon', '白猫.png')
        if os.path.exists(icon_path):
            app.setWindowIcon(QIcon(icon_path))
        
        # 初始化日志系统
        logger = Logger()
        logger.info("应用程序启动")
        
        # 创建主窗口
        main_window = MainWindow()
        main_window.show()
        
        # 启动事件循环
        sys.exit(app.exec_())
        
    except Exception as e:
        print(f"应用程序启动失败: {str(e)}")
        sys.exit(1)

if __name__ == '__main__':
    main() 