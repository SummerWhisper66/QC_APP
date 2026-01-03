#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
调试文件夹路径问题
"""

import sys
import os

# 添加路径
sys.path.append(os.path.join(os.path.dirname(__file__), "CompressPictures"))

from CompressPictures.CompressImagesCore import ImageProcessor, ProcessingConfig

def debug_folder_processing():
    """调试文件夹处理过程"""
    print("=== 调试文件夹处理过程 ===")
    
    # 创建配置
    config = ProcessingConfig(
        target_width=800,
        target_height=600,
        quality=85,
        format='JPEG',
        maintain_aspect_ratio=True,
        process_subfolders=True
    )
    
    # 创建处理器
    processor = ImageProcessor(config)
    
    # 测试路径
    test_folder = "../Test/测试用图片"
    
    print(f"测试文件夹: {test_folder}")
    print(f"绝对路径: {os.path.abspath(test_folder)}")
    
    # 检查文件夹内容
    print(f"\n=== 文件夹内容 ===")
    for item in os.listdir(test_folder):
        item_path = os.path.join(test_folder, item)
        if os.path.isdir(item_path):
            print(f"📁 文件夹: {item}")
        elif os.path.isfile(item_path):
            print(f"📄 文件: {item}")
        else:
            print(f"❓ 未知: {item}")
    
    # 测试 get_all_image_files 方法
    print(f"\n=== 测试 get_all_image_files ===")
    try:
        image_files = processor.get_all_image_files(test_folder)
        print(f"找到 {len(image_files)} 个图片文件")
        
        # 检查是否有问题路径
        problem_paths = []
        for file_path in image_files:
            if "其它" in file_path and os.path.isdir(file_path):
                problem_paths.append(file_path)
                print(f"❌ 发现问题路径（文件夹）: {file_path}")
            elif "其它" in file_path:
                print(f"✅ 正常路径: {file_path}")
        
        if not problem_paths:
            print("✅ get_all_image_files 方法没有问题")
        else:
            print(f"❌ 发现 {len(problem_paths)} 个问题路径")
            
    except Exception as e:
        print(f"get_all_image_files 出错: {e}")
        import traceback
        traceback.print_exc()
    
    # 测试不处理子文件夹的情况
    print(f"\n=== 测试不处理子文件夹 ===")
    config.process_subfolders = False
    processor_no_sub = ImageProcessor(config)
    
    try:
        files = []
        for f in os.listdir(test_folder):
            full_path = os.path.join(test_folder, f)
            print(f"检查: {f} -> {full_path}")
            print(f"  是文件: {os.path.isfile(full_path)}")
            print(f"  是文件夹: {os.path.isdir(full_path)}")
            print(f"  扩展名匹配: {f.lower().endswith(processor_no_sub.supported_formats)}")
            
            # 确保是文件且是支持的格式
            if os.path.isfile(full_path) and f.lower().endswith(processor_no_sub.supported_formats):
                files.append(full_path)
                print(f"  ✅ 添加到处理列表")
            else:
                print(f"  ❌ 跳过")
        
        print(f"\n不处理子文件夹时找到 {len(files)} 个文件")
        for file_path in files:
            print(f"  - {file_path}")
            
    except Exception as e:
        print(f"测试不处理子文件夹时出错: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    debug_folder_processing() 