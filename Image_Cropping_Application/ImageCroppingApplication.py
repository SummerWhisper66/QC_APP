#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
图片批量裁剪应用程序 - 主入口文件
Image Cropping Application - Main Entry Point

Author: MiemieY
Date: 2025.01.14
Version: 1.2.0

Description:
    这是一个基于PyQt5的图片批量裁剪应用程序，
    支持批量处理指定文件夹下的所有图片文件，
    提供多种裁剪模式和自定义设置功能。

Features:
    - 支持多种图片格式 (JPG, PNG, BMP, GIF等)
    - 批量裁剪处理
    - 自定义裁剪区域
    - 预设裁剪形状（圆形、矩形、三角形、菱形）
    - 实时进度显示
    - 完整日志系统
    - 美观的UI界面
"""

import sys
import os

# 添加项目根目录到Python路径，以 ImageCroppingApplication 包形式导入，避免顶层模块名冲突
current_dir = os.path.dirname(os.path.abspath(__file__))
project_dir = os.path.join(current_dir, 'ImageCroppingApplication')
if current_dir not in sys.path:
    sys.path.insert(0, current_dir)

try:
    # 动态导入：路径已通过sys.path.insert添加，类型检查器无法静态解析
    from ImageCroppingApplication.ui.main_window import MainWindow  # type: ignore
    from ImageCroppingApplication.utils.logger import setup_logger  # type: ignore
    from PyQt5.QtWidgets import QApplication
    from PyQt5.QtCore import Qt
    from PyQt5.QtGui import QIcon
except ImportError as e:
    print(f"导入模块时出错: {e}")
    print("请确保已安装所有必需的依赖包")
    sys.exit(1)


def main():
    """
    应用程序主函数
    Main function of the application
    """
    try:
        # 启用高DPI支持
        QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
        QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)
        
        # 创建应用程序实例
        app = QApplication(sys.argv)
        
        # 设置应用程序基本信息
        app.setApplicationName("图片批量裁剪应用程序")
        app.setApplicationVersion("1.2.0")
        app.setOrganizationName("MiemieY")
        app.setOrganizationDomain("miemiey.com")
        
        # 初始化日志系统
        logger = setup_logger()
        logger.info("应用程序启动中...")
        
        # 设置应用程序图标
        icon_path = os.path.join(project_dir, 'icon', '羊.png')
        if os.path.exists(icon_path):
            app.setWindowIcon(QIcon(icon_path))
        
        # 创建并显示主窗口
        main_window = MainWindow()
        main_window.show()
        
        logger.info("应用程序界面已显示")
        
        # 运行应用程序事件循环
        exit_code = app.exec_()
        
        logger.info(f"应用程序退出，退出代码: {exit_code}")
        return exit_code
        
    except Exception as e:
        print(f"启动应用程序时出错: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main()) 