#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试文件对话框修复
"""

import sys
import os
from PyQt5.QtWidgets import QApplication, QFileDialog

def test_file_dialog():
    """测试文件对话框设置"""
    print("测试文件对话框设置...")
    
    app = QApplication([])
    
    # 创建对话框
    dialog = QFileDialog()
    dialog.setFileMode(QFileDialog.AnyFile)  # 允许选择任何文件或文件夹
    dialog.setOption(QFileDialog.ShowDirsOnly, False)  # 显示文件和文件夹
    dialog.setOption(QFileDialog.DontUseNativeDialog, True)
    
    # 添加文件过滤器
    supported_formats = ('.jpg', '.jpeg', '.png', '.bmp', '.gif')
    filter_str = "图片文件 (*" + " *".join(supported_formats) + ");;所有文件 (*.*)"
    dialog.setNameFilter(filter_str)
    
    # 设置对话框标题
    dialog.setWindowTitle("选择输入文件夹或图片文件")
    
    print("✓ 文件对话框配置完成")
    print("✓ 文件模式: QFileDialog.AnyFile")
    print("✓ 显示文件和文件夹: True")
    print("✓ 文件过滤器已设置")
    
    # 显示对话框进行测试
    print("\n正在显示文件对话框...")
    print("请测试以下功能:")
    print("1. Choose按钮应该是可点击的（不是灰色）")
    print("2. 可以选择文件夹")
    print("3. 可以选择图片文件")
    print("4. 文件过滤器工作正常")
    
    if dialog.exec_():
        selected_paths = dialog.selectedFiles()
        if selected_paths:
            selected_path = selected_paths[0]
            print(f"\n✓ 选择的路径: {selected_path}")
            
            if os.path.isfile(selected_path):
                print("✓ 选择的是文件")
                if any(selected_path.lower().endswith(fmt) for fmt in supported_formats):
                    print("✓ 是支持的图片格式")
                else:
                    print("✗ 不是支持的图片格式")
            elif os.path.isdir(selected_path):
                print("✓ 选择的是文件夹")
            else:
                print("✗ 路径类型未知")
    else:
        print("用户取消了选择")

if __name__ == '__main__':
    test_file_dialog() 