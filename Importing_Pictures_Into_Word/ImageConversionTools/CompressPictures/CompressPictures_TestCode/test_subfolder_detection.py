#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试改进的子文件夹检测功能
"""

import sys
import os
from PyQt5.QtWidgets import QApplication

# 添加路径
sys.path.append(os.path.join(os.path.dirname(__file__), "CompressPictures"))

from CompressPictures.CompressImagesUI import ImageResizerApp

def test_subfolder_detection():
    """测试子文件夹检测功能"""
    print("=== 测试改进的子文件夹检测功能 ===")
    
    # 创建应用程序
    app = QApplication(sys.argv)
    
    # 创建主窗口
    window = ImageResizerApp()
    window.show()
    
    # 测试路径
    test_folder = "../Test/测试用图片"
    
    print(f"\n测试文件夹: {test_folder}")
    print("=" * 50)
    
    # 检查子文件夹信息
    subfolder_info = window.check_subfolders_for_images(test_folder)
    
    print("子文件夹检测结果:")
    print(f"- 是否有图片: {subfolder_info['has_images']}")
    print(f"- 子文件夹数量: {subfolder_info['folder_count']}")
    print(f"- 总图片数量: {subfolder_info['total_images']}")
    print(f"- 各文件夹详情: {subfolder_info['folder_counts']}")
    
    # 检查当前文件夹中的图片
    supported_formats = window.processor.supported_formats
    current_images = []
    
    try:
        for file in os.listdir(test_folder):
            file_path = os.path.join(test_folder, file)
            if os.path.isfile(file_path) and file.lower().endswith(supported_formats):
                current_images.append(file)
    except Exception as e:
        print(f"检查当前文件夹时出错: {e}")
    
    print(f"\n当前文件夹图片:")
    print(f"- 图片数量: {len(current_images)}")
    print(f"- 图片列表: {current_images}")
    
    total_images = len(current_images) + subfolder_info['total_images']
    print(f"\n总计图片数量: {total_images}")
    
    print("\n=== 测试新的对话框逻辑 ===")
    
    # 模拟用户选择文件夹
    window.input_folder_edit.setText(test_folder)
    
    # 触发检查逻辑
    print("触发文件夹检查逻辑...")
    window.check_folder_and_offer_single_image_option(test_folder)
    
    print("\n预期行为:")
    if current_images and subfolder_info['has_images']:
        print("✅ 应该显示'选择处理范围'对话框")
        print("✅ 显示当前文件夹和子文件夹的图片统计")
        print("✅ 询问用户是否处理所有图片或仅当前文件夹")
        print("✅ 根据用户选择自动勾选/取消勾选'处理子文件夹'选项")
    elif current_images and not subfolder_info['has_images']:
        print("✅ 应该显示'选择处理模式'对话框")
        print("✅ 询问批量处理或单个处理")
    elif not current_images and subfolder_info['has_images']:
        print("✅ 应该显示'检测到子文件夹中的图片'对话框")
        print("✅ 询问是否处理子文件夹")
    else:
        print("✅ 应该显示'没有找到图片'提示")
    
    print("\n=== 测试完成 ===")
    print("请在GUI中验证对话框是否按预期显示")
    
    # 保持窗口打开以便查看
    return app, window

if __name__ == '__main__':
    app, window = test_subfolder_detection()
    # 不自动退出，让用户查看效果
    print("\n按 Ctrl+C 退出程序")
    try:
        app.exec_()
    except KeyboardInterrupt:
        print("\n程序已退出") 