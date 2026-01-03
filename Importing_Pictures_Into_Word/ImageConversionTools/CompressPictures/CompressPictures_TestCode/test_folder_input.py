#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试用户输入文件夹路径的情况
"""

import sys
import os

# 添加路径
sys.path.append(os.path.join(os.path.dirname(__file__), "CompressPictures"))

from CompressPictures.CompressImagesCore import ImageProcessor, ProcessingConfig

def test_folder_as_input():
    """测试将文件夹路径作为输入的情况"""
    print("=== 测试文件夹路径作为输入 ===")
    
    # 创建配置
    config = ProcessingConfig(
        target_width=800,
        target_height=600,
        quality=85,
        format='JPEG',
        maintain_aspect_ratio=True,
        process_subfolders=False  # 不处理子文件夹
    )
    
    # 创建处理器
    processor = ImageProcessor(config)
    
    # 模拟用户输入了文件夹路径
    folder_path = "../Test/测试用图片/其它"
    
    print(f"测试路径: {folder_path}")
    print(f"绝对路径: {os.path.abspath(folder_path)}")
    print(f"是文件夹: {os.path.isdir(folder_path)}")
    print(f"是文件: {os.path.isfile(folder_path)}")
    
    # 测试 validate_image 方法
    print(f"\n=== 测试 validate_image 方法 ===")
    try:
        result = processor.validate_image(folder_path)
        print(f"validate_image 结果: {result}")
    except Exception as e:
        print(f"validate_image 出错: {e}")
    
    # 测试 resize_image 方法
    print(f"\n=== 测试 resize_image 方法 ===")
    try:
        output_path = "../Test/output_test.jpg"
        result = processor.resize_image(folder_path, output_path)
        print(f"resize_image 结果: {result}")
    except Exception as e:
        print(f"resize_image 出错: {e}")
    
    # 测试单图片处理工作线程
    print(f"\n=== 测试单图片处理工作线程 ===")
    try:
        from PyQt5.QtWidgets import QApplication
        app = QApplication([])
        
        from CompressPictures.CompressImagesUI import SingleImageProcessingWorker
        
        worker = SingleImageProcessingWorker(processor, folder_path, "../Test/output")
        print("SingleImageProcessingWorker 创建成功")
        
        # 不实际运行，只是测试创建
        app.quit()
        
    except Exception as e:
        print(f"SingleImageProcessingWorker 出错: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    test_folder_as_input() 