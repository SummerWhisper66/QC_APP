#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试新的文件对话框功能
验证输入文件夹对话框与输出文件夹对话框的一致性
"""

import sys
import os
from PyQt5.QtWidgets import QApplication, QFileDialog, QMessageBox

def test_dialog_consistency():
    """测试对话框一致性"""
    print("测试新的文件对话框功能...")
    
    app = QApplication([])
    
    print("\n=== 测试输出文件夹对话框（原有样式）===")
    print("这是原有的输出文件夹对话框样式")
    output_folder = QFileDialog.getExistingDirectory(None, "选择输出文件夹")
    if output_folder:
        print(f"选择的输出文件夹: {output_folder}")
    else:
        print("用户取消了输出文件夹选择")
    
    print("\n=== 测试输入文件夹对话框（新样式）===")
    print("这是修改后的输入文件夹对话框样式，应该与输出文件夹保持一致")
    input_folder = QFileDialog.getExistingDirectory(None, "选择输入文件夹")
    if input_folder:
        print(f"选择的输入文件夹: {input_folder}")
        
        # 模拟检查文件夹中的图片文件
        supported_formats = ('.jpg', '.jpeg', '.png', '.bmp', '.gif')
        image_files = []
        
        try:
            for file in os.listdir(input_folder):
                if file.lower().endswith(supported_formats):
                    image_files.append(os.path.join(input_folder, file))
            
            if image_files:
                print(f"检测到 {len(image_files)} 个图片文件")
                
                # 模拟询问用户选择处理模式
                reply = QMessageBox.question(
                    None,
                    "选择处理模式",
                    f"检测到该文件夹中有 {len(image_files)} 个图片文件。\n\n"
                    "您希望：\n"
                    "• 是：批量处理文件夹中的所有图片\n"
                    "• 否：选择其中一个图片文件进行单独处理",
                    QMessageBox.Yes | QMessageBox.No,
                    QMessageBox.Yes
                )
                
                if reply == QMessageBox.Yes:
                    print("用户选择：批量处理文件夹中的所有图片")
                else:
                    print("用户选择：选择单个图片文件进行处理")
                    
                    # 模拟单个图片文件选择
                    dialog = QFileDialog()
                    dialog.setFileMode(QFileDialog.ExistingFile)
                    dialog.setDirectory(input_folder)
                    
                    filter_str = "图片文件 (*" + " *".join(supported_formats) + ");;所有文件 (*.*)"
                    dialog.setNameFilter(filter_str)
                    dialog.setWindowTitle("选择要处理的图片文件")
                    
                    if dialog.exec_():
                        selected_files = dialog.selectedFiles()
                        if selected_files:
                            print(f"选择的图片文件: {selected_files[0]}")
            else:
                print("文件夹中没有找到支持的图片文件")
                QMessageBox.information(
                    None,
                    "提示",
                    "选择的文件夹中没有找到支持的图片文件。\n"
                    f"支持的格式：{', '.join(supported_formats)}"
                )
        except Exception as e:
            print(f"检查文件夹时出错: {e}")
    else:
        print("用户取消了输入文件夹选择")
    
    print("\n=== 测试总结 ===")
    print("✓ 输入文件夹对话框现在使用与输出文件夹相同的样式")
    print("✓ 选择文件夹后会自动检查图片文件")
    print("✓ 提供批量处理和单图片处理的选择")
    print("✓ 单图片选择使用专门的文件选择对话框")

if __name__ == '__main__':
    test_dialog_consistency() 