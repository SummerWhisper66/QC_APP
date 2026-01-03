#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试文件夹过滤修复
"""

import sys
import os

# 添加路径
sys.path.append(os.path.join(os.path.dirname(__file__), "CompressPictures"))

from CompressPictures.CompressImagesCore import ImageProcessor, ProcessingConfig

def test_folder_filtering():
    """测试文件夹过滤功能"""
    print("=== 测试文件夹过滤功能 ===")
    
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
    
    try:
        # 获取所有图片文件
        image_files = processor.get_all_image_files(test_folder)
        
        print(f"找到 {len(image_files)} 个图片文件:")
        
        # 检查是否有文件夹被错误包含
        folder_count = 0
        file_count = 0
        
        for file_path in image_files:
            if os.path.isdir(file_path):
                print(f"❌ 错误：文件夹被包含: {file_path}")
                folder_count += 1
            elif os.path.isfile(file_path):
                print(f"✅ 正确：图片文件: {os.path.basename(file_path)}")
                file_count += 1
            else:
                print(f"⚠️  未知项目: {file_path}")
        
        print(f"\n统计结果:")
        print(f"- 图片文件: {file_count}")
        print(f"- 错误包含的文件夹: {folder_count}")
        
        if folder_count == 0:
            print("✅ 修复成功！没有文件夹被错误包含。")
        else:
            print("❌ 修复失败！仍有文件夹被错误包含。")
            
    except Exception as e:
        print(f"测试过程中出现错误: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    test_folder_filtering() 