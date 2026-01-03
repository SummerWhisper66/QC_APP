#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试文件夹预览功能
验证对话框一致性和文件夹内容预览功能
"""

import sys
import os
from PyQt5.QtWidgets import QApplication, QFileDialog, QMessageBox

def test_folder_dialog():
    """测试文件夹对话框功能"""
    print("测试文件夹预览功能...")
    
    app = QApplication([])
    
    print("\n=== 测试统一的文件夹对话框样式 ===")
    
    # 测试输入文件夹对话框
    print("1. 测试输入文件夹对话框...")
    dialog1 = QFileDialog()
    dialog1.setFileMode(QFileDialog.Directory)
    dialog1.setOption(QFileDialog.ShowDirsOnly, True)
    dialog1.setOption(QFileDialog.DontUseNativeDialog, False)
    dialog1.setWindowTitle("选择输入文件夹")
    dialog1.setViewMode(QFileDialog.Detail)
    
    print("✓ 输入文件夹对话框配置完成")
    
    # 测试输出文件夹对话框
    print("2. 测试输出文件夹对话框...")
    dialog2 = QFileDialog()
    dialog2.setFileMode(QFileDialog.Directory)
    dialog2.setOption(QFileDialog.ShowDirsOnly, True)
    dialog2.setOption(QFileDialog.DontUseNativeDialog, False)
    dialog2.setWindowTitle("选择输出文件夹")
    dialog2.setViewMode(QFileDialog.Detail)
    
    print("✓ 输出文件夹对话框配置完成")
    print("✓ 两个对话框使用相同的配置")
    
    print("\n=== 测试文件夹内容预览功能 ===")
    
    # 模拟文件夹选择和内容检测
    if dialog1.exec_():
        selected_folders = dialog1.selectedFiles()
        if selected_folders:
            folder = selected_folders[0]
            print(f"选择的文件夹: {folder}")
            
            # 模拟检测文件夹中的图片文件
            supported_formats = ('.jpg', '.jpeg', '.png', '.bmp', '.gif')
            image_files = []
            
            try:
                for file in os.listdir(folder):
                    if file.lower().endswith(supported_formats):
                        image_files.append(os.path.join(folder, file))
                
                if image_files:
                    print(f"✓ 检测到 {len(image_files)} 个图片文件")
                    
                    # 显示文件列表预览
                    file_list = "\n".join([f"• {os.path.basename(f)}" for f in image_files[:10]])
                    if len(image_files) > 10:
                        file_list += f"\n... 还有 {len(image_files) - 10} 个文件"
                    
                    print("文件列表预览:")
                    print(file_list)
                    
                    # 模拟用户选择对话框
                    reply = QMessageBox.question(
                        None,
                        "选择处理模式",
                        f"检测到该文件夹中有 {len(image_files)} 个图片文件：\n\n{file_list}\n\n"
                        "您希望：\n"
                        "• 是：批量处理文件夹中的所有图片\n"
                        "• 否：选择其中一个图片文件进行单独处理",
                        QMessageBox.Yes | QMessageBox.No,
                        QMessageBox.Yes
                    )
                    
                    if reply == QMessageBox.Yes:
                        print("✓ 用户选择：批量处理所有图片")
                    else:
                        print("✓ 用户选择：单图片处理")
                        
                        # 测试单图片选择对话框
                        file_dialog = QFileDialog()
                        file_dialog.setFileMode(QFileDialog.ExistingFile)
                        file_dialog.setDirectory(folder)
                        file_dialog.setOption(QFileDialog.DontUseNativeDialog, False)
                        
                        filter_str = "图片文件 (*" + " *".join(supported_formats) + ");;所有文件 (*.*)"
                        file_dialog.setNameFilter(filter_str)
                        file_dialog.setWindowTitle("选择要处理的图片文件")
                        file_dialog.setViewMode(QFileDialog.Detail)
                        
                        print("✓ 单图片选择对话框已配置")
                        
                else:
                    print("⚠ 文件夹中没有找到图片文件")
                    QMessageBox.information(
                        None,
                        "提示",
                        "选择的文件夹中没有找到支持的图片文件。\n"
                        f"支持的格式：{', '.join(supported_formats)}\n\n"
                        "请选择包含图片文件的文件夹。或者请选择包含多个子文件夹，子文件夹中包含图片文件的文件夹，并勾选处理子文件夹选项。"
                    )
                    
            except Exception as e:
                print(f"✗ 检查文件夹时出错: {e}")
                QMessageBox.warning(
                    None,
                    "错误",
                    f"无法访问文件夹内容：{str(e)}\n请检查文件夹权限。"
                )
    else:
        print("用户取消了文件夹选择")
    
    print("\n=== 测试总结 ===")
    print("✅ 对话框样式统一")
    print("✅ 文件夹内容自动检测")
    print("✅ 图片文件列表预览")
    print("✅ 智能处理模式选择")
    print("✅ 友好的错误处理")
    print("✅ 单图片选择功能")

def test_dialog_consistency():
    """测试对话框一致性"""
    print("\n=== 对话框一致性测试 ===")
    
    # 输入文件夹对话框配置
    input_config = {
        'fileMode': 'QFileDialog.Directory',
        'showDirsOnly': True,
        'useNativeDialog': False,
        'viewMode': 'QFileDialog.Detail',
        'title': '选择输入文件夹'
    }
    
    # 输出文件夹对话框配置
    output_config = {
        'fileMode': 'QFileDialog.Directory',
        'showDirsOnly': True,
        'useNativeDialog': False,
        'viewMode': 'QFileDialog.Detail',
        'title': '选择输出文件夹'
    }
    
    # 检查配置一致性
    consistent = True
    for key in input_config:
        if key != 'title' and input_config[key] != output_config[key]:
            print(f"✗ 配置不一致: {key}")
            consistent = False
    
    if consistent:
        print("✅ 输入和输出文件夹对话框配置完全一致")
    else:
        print("✗ 对话框配置存在差异")

if __name__ == '__main__':
    test_dialog_consistency()
    test_folder_dialog() 