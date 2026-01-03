#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试多图片选择功能
"""

import sys
import os
from PyQt5.QtWidgets import QApplication

# 添加路径
sys.path.append(os.path.join(os.path.dirname(__file__), "CompressPictures"))

from CompressPictures.CompressImagesUI import ImageResizerApp

def test_multiple_images_selection():
    """测试多图片选择功能"""
    print("=== 测试多图片选择功能 ===")
    
    # 创建应用程序
    app = QApplication(sys.argv)
    
    # 创建主窗口
    window = ImageResizerApp()
    window.show()
    
    # 测试路径
    test_folder = "../Test/测试用图片"
    
    print(f"\n测试文件夹: {test_folder}")
    print("=" * 50)
    
    print("新增功能说明:")
    print("1. 📋 选择特定图片 - 从当前文件夹中选择多张图片")
    print("2. 🌳 树形选择界面 - 从子文件夹中选择图片")
    print("3. 🔄 混合选择模式 - 从当前文件夹和子文件夹中选择")
    print("4. ✅ 全选/清空功能 - 快速选择操作")
    print("5. 📊 多图片处理 - 批量处理选择的图片")
    
    print("\n对话框选项更新:")
    print("原来的选项:")
    print("  • 是：批量处理")
    print("  • 否：单张图片")
    
    print("\n新的选项:")
    print("  • 批量处理：处理所有图片")
    print("  • 选择特定图片：从图片中选择特定的几张")
    print("  • 单张图片：选择一张图片")
    
    print("\n使用场景:")
    print("1. 用户想要从47张图片中只处理其中的10张")
    print("2. 用户想要从不同子文件夹中选择特定图片")
    print("3. 用户想要排除某些不需要处理的图片")
    
    print("\n测试步骤:")
    print("1. 点击'浏览'按钮选择测试文件夹")
    print("2. 在弹出的对话框中选择'选择特定图片'")
    print("3. 在图片选择界面中选择要处理的图片")
    print("4. 设置处理参数并开始处理")
    
    print("\n预期效果:")
    print("✅ 显示包含'选择特定图片'选项的对话框")
    print("✅ 打开图片选择界面，显示所有可选图片")
    print("✅ 支持多选、全选、清空操作")
    print("✅ 显示选择的图片数量和路径信息")
    print("✅ 正确处理选择的图片文件")
    
    print("\n=== 开始测试 ===")
    print("请在GUI中验证新功能是否正常工作")
    
    # 保持窗口打开以便测试
    return app, window

if __name__ == '__main__':
    app, window = test_multiple_images_selection()
    # 不自动退出，让用户测试
    print("\n按 Ctrl+C 退出程序")
    try:
        app.exec_()
    except KeyboardInterrupt:
        print("\n程序已退出") 