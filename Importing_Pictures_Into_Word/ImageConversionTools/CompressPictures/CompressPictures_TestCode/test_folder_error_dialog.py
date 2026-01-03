#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试文件夹错误对话框的显示
"""

import sys
import os
from PyQt5.QtWidgets import QApplication

# 添加路径
sys.path.append(os.path.join(os.path.dirname(__file__), "CompressPictures"))

from CompressPictures.CompressImagesUI import ImageResizerApp

def test_folder_error_scenarios():
    """测试各种文件夹错误场景"""
    print("=== 测试文件夹错误对话框 ===")
    
    # 创建应用程序
    app = QApplication(sys.argv)
    
    # 创建主窗口
    window = ImageResizerApp()
    window.show()
    
    # 测试场景1：单图片模式下选择文件夹
    print("\n1. 测试场景：单图片模式下选择文件夹")
    folder_path = "../Test/测试用图片/其它"
    
    # 设置为单图片模式
    window.single_image_mode = True
    
    # 模拟用户在输入框中输入文件夹路径
    window.input_folder_edit.setText(folder_path)
    
    # 触发验证
    window.validate_input_path(folder_path)
    
    print(f"✅ 测试路径: {folder_path}")
    print("✅ 应该显示友好的错误对话框")
    
    # 测试场景2：尺寸检查时遇到文件夹
    print("\n2. 测试场景：尺寸检查时遇到文件夹")
    result = window.check_single_image_size(folder_path, 800, 600)
    print(f"✅ 检查结果: {result}")
    print("✅ 应该显示友好的错误对话框")
    
    # 测试场景3：处理错误时的友好提示
    print("\n3. 测试场景：处理错误时的友好提示")
    error_message = f"输入路径是文件夹而不是文件: {folder_path}"
    window.on_processing_error(error_message)
    print(f"✅ 错误信息: {error_message}")
    print("✅ 应该显示友好的错误对话框")
    
    print("\n=== 测试完成 ===")
    print("注意：请在GUI中查看是否显示了友好的错误对话框")
    print("新的错误对话框应该包含：")
    print("- 标题：'输入路径无效'")
    print("- 详细的问题说明")
    print("- 明确的解决方案")
    print("- 自动清空输入框")
    
    # 保持窗口打开以便查看
    return app, window

if __name__ == '__main__':
    app, window = test_folder_error_scenarios()
    # 不自动退出，让用户查看效果
    print("\n按 Ctrl+C 退出程序")
    try:
        app.exec_()
    except KeyboardInterrupt:
        print("\n程序已退出") 