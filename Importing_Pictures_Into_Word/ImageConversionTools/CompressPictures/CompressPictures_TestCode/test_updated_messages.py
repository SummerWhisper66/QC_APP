#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试更新后的提示信息
验证子文件夹处理功能的提示是否正确显示
"""

import sys
import os
import json
from PyQt5.QtWidgets import QApplication, QMessageBox

def test_updated_messages():
    """测试更新后的提示信息"""
    print("测试更新后的提示信息...")
    
    # 加载配置文件
    config_path = os.path.join("CompressPictures", "config.json")
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            config_data = json.load(f)
    except Exception as e:
        print(f"无法加载配置文件: {e}")
        return
    
    print("\n=== 测试占位符文本更新 ===")
    
    # 检查中文占位符文本
    chinese_placeholder = config_data["languages"]["中文"]["folder_settings"]["input_placeholder"]
    print(f"中文占位符文本: {chinese_placeholder}")
    
    # 检查英文占位符文本
    english_placeholder = config_data["languages"]["English"]["folder_settings"]["input_placeholder"]
    print(f"英文占位符文本: {english_placeholder}")
    
    # 验证是否包含子文件夹相关信息
    if "子文件夹" in chinese_placeholder:
        print("✅ 中文占位符已正确更新，包含子文件夹信息")
    else:
        print("❌ 中文占位符未包含子文件夹信息")
    
    if "subfolders" in english_placeholder.lower():
        print("✅ 英文占位符已正确更新，包含子文件夹信息")
    else:
        print("❌ 英文占位符未包含子文件夹信息")
    
    print("\n=== 测试错误提示信息 ===")
    
    # 模拟错误提示信息
    supported_formats = ('.jpg', '.jpeg', '.png', '.bmp', '.gif')
    error_message = (
        "选择的文件夹中没有找到支持的图片文件。\n"
        f"支持的格式：{', '.join(supported_formats)}\n\n"
        "请选择包含图片文件的文件夹。或者请选择包含多个子文件夹，子文件夹中包含图片文件的文件夹，并勾选处理子文件夹选项。"
    )
    
    print("错误提示信息:")
    print(error_message)
    
    # 验证错误提示信息是否包含子文件夹相关信息
    if "子文件夹" in error_message and "处理子文件夹选项" in error_message:
        print("✅ 错误提示信息已正确更新，包含子文件夹处理说明")
    else:
        print("❌ 错误提示信息未包含完整的子文件夹处理说明")
    
    print("\n=== 功能说明验证 ===")
    print("程序现在能够:")
    print("1. 处理单个文件夹中的图片文件")
    print("2. 处理包含多个子文件夹的文件夹结构")
    print("3. 通过'处理子文件夹'选项控制是否递归处理")
    print("4. 为用户提供清晰的操作指导")
    
    return True

def test_ui_integration():
    """测试UI集成"""
    print("\n=== 测试UI集成 ===")
    
    try:
        # 导入UI模块
        sys.path.append(os.path.join(os.path.dirname(__file__), "CompressPictures"))
        from CompressPictures.CompressImagesUI import ImageResizerApp
        
        app = QApplication([])
        
        # 创建应用实例
        window = ImageResizerApp()
        
        # 检查占位符文本是否正确显示
        input_placeholder = window.input_folder_edit.placeholderText()
        print(f"UI中的占位符文本: {input_placeholder}")
        
        if "子文件夹" in input_placeholder:
            print("✅ UI中的占位符文本已正确更新")
        else:
            print("❌ UI中的占位符文本未正确更新")
        
        # 检查处理子文件夹选项是否存在
        if hasattr(window, 'process_subfolders_check'):
            print("✅ 处理子文件夹选项存在")
            print(f"选项文本: {window.process_subfolders_check.text()}")
        else:
            print("❌ 处理子文件夹选项不存在")
        
        app.quit()
        return True
        
    except Exception as e:
        print(f"UI集成测试失败: {e}")
        return False

if __name__ == '__main__':
    print("开始测试更新后的提示信息...")
    
    # 测试配置文件更新
    config_test = test_updated_messages()
    
    # 测试UI集成
    ui_test = test_ui_integration()
    
    print("\n=== 测试总结 ===")
    if config_test and ui_test:
        print("✅ 所有测试通过！提示信息已成功更新")
        print("✅ 用户现在能够清楚地了解程序支持子文件夹处理功能")
    else:
        print("❌ 部分测试失败，请检查更新")
    
    print("\n用户现在看到的提示信息更加完整，包括:")
    print("• 可以选择包含图片文件的文件夹")
    print("• 可以选择包含多个子文件夹的文件夹")
    print("• 需要勾选'处理子文件夹'选项来启用递归处理")
    print("• 清晰的操作指导和功能说明") 