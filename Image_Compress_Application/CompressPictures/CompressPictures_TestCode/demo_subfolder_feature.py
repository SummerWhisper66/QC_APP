#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
子文件夹检测功能演示脚本
展示新增的智能子文件夹图片检测功能
"""

import sys
import os
import tempfile
import shutil
from PIL import Image

def create_demo_structure():
    """创建演示用的文件夹结构"""
    print("🎯 创建演示文件夹结构...")
    
    # 创建临时目录
    demo_dir = tempfile.mkdtemp(prefix="demo_subfolder_")
    print(f"📁 演示目录: {demo_dir}")
    
    # 创建不同类型的子文件夹
    folders_config = {
        "风景照片": 4,      # 4张图片
        "人物照片": 6,      # 6张图片  
        "动物照片": 3,      # 3张图片
        "空文件夹": 0,      # 0张图片
        "文档文件夹": 0     # 0张图片，但会放一些非图片文件
    }
    
    total_images = 0
    
    for folder_name, image_count in folders_config.items():
        folder_path = os.path.join(demo_dir, folder_name)
        os.makedirs(folder_path, exist_ok=True)
        
        if image_count > 0:
            # 创建图片文件
            for i in range(image_count):
                # 创建不同颜色的测试图片
                colors = [(255, 0, 0), (0, 255, 0), (0, 0, 255), (255, 255, 0), (255, 0, 255), (0, 255, 255)]
                color = colors[i % len(colors)]
                img = Image.new('RGB', (200, 150), color=color)
                img_path = os.path.join(folder_path, f"{folder_name}_{i+1:02d}.jpg")
                img.save(img_path, "JPEG", quality=95)
                total_images += 1
            print(f"  📸 {folder_name}: {image_count} 张图片")
        elif folder_name == "文档文件夹":
            # 创建一些非图片文件
            with open(os.path.join(folder_path, "说明.txt"), 'w', encoding='utf-8') as f:
                f.write("这是一个文档文件夹，不包含图片文件。")
            with open(os.path.join(folder_path, "数据.csv"), 'w', encoding='utf-8') as f:
                f.write("名称,数量\n项目1,100\n项目2,200")
            print(f"  📄 {folder_name}: 包含文档文件")
        else:
            print(f"  📂 {folder_name}: 空文件夹")
    
    print(f"\n✅ 演示结构创建完成！")
    print(f"📊 总计: {total_images} 张图片分布在 {len([f for f, c in folders_config.items() if c > 0])} 个子文件夹中")
    
    return demo_dir, folders_config

def demo_detection_feature():
    """演示子文件夹检测功能"""
    print("=" * 60)
    print("🚀 子文件夹图片检测功能演示")
    print("=" * 60)
    
    # 创建演示结构
    demo_dir, folders_config = create_demo_structure()
    
    try:
        # 导入UI模块
        sys.path.append(os.path.join(os.path.dirname(__file__), "CompressPictures"))
        from CompressPictures.CompressImagesUI import ImageResizerApp
        from PyQt5.QtWidgets import QApplication
        
        app = QApplication([])
        window = ImageResizerApp()
        
        print(f"\n🔍 开始检测子文件夹...")
        print(f"📁 检测目录: {demo_dir}")
        
        # 执行检测
        result = window.check_subfolders_for_images(demo_dir)
        
        print(f"\n📋 检测结果:")
        print(f"  🎯 发现图片: {'是' if result['has_images'] else '否'}")
        print(f"  📁 包含图片的文件夹数: {result['folder_count']}")
        print(f"  📸 图片总数: {result['total_images']}")
        
        print(f"\n📊 详细统计:")
        for folder, count in result['folder_counts'].items():
            print(f"  📂 {folder}: {count} 张图片")
        
        # 验证结果准确性
        expected_folders = len([f for f, c in folders_config.items() if c > 0])
        expected_images = sum(c for c in folders_config.values() if c > 0)
        
        print(f"\n✅ 验证结果:")
        if result['folder_count'] == expected_folders:
            print(f"  ✅ 文件夹数量正确: {expected_folders}")
        else:
            print(f"  ❌ 文件夹数量错误: 期望 {expected_folders}, 实际 {result['folder_count']}")
        
        if result['total_images'] == expected_images:
            print(f"  ✅ 图片数量正确: {expected_images}")
        else:
            print(f"  ❌ 图片数量错误: 期望 {expected_images}, 实际 {result['total_images']}")
        
        # 模拟用户界面提示
        print(f"\n💬 模拟用户界面提示:")
        print("─" * 50)
        
        if result['has_images']:
            subfolder_summary = "\n".join([
                f"• {subfolder}: {count} 个图片文件" 
                for subfolder, count in result['folder_counts'].items()
            ])
            
            mock_message = f"""检测到子文件夹中的图片

选择的文件夹中没有找到支持的图片文件，但程序检查发现该文件夹内的多个子文件夹中均包含多张图片：

{subfolder_summary}

总计：{result['total_images']} 个图片文件在 {result['folder_count']} 个子文件夹中

请问您是否需要处理子文件夹中的图片文件？"""
            
            print(mock_message)
        else:
            print("选择的文件夹中没有找到支持的图片文件，子文件夹中也没有找到图片文件。")
        
        print("─" * 50)
        
        app.quit()
        
        print(f"\n🎉 演示完成！")
        print(f"💡 新功能特点:")
        print(f"  • 自动检测子文件夹中的图片文件")
        print(f"  • 提供详细的统计信息")
        print(f"  • 智能的用户提示")
        print(f"  • 一键自动配置选项")
        
    except Exception as e:
        print(f"❌ 演示过程中出现错误: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        # 清理演示目录
        try:
            shutil.rmtree(demo_dir)
            print(f"\n🧹 清理演示目录: {demo_dir}")
        except Exception as e:
            print(f"⚠️ 清理演示目录时出错: {e}")

def show_feature_comparison():
    """显示功能对比"""
    print("\n" + "=" * 60)
    print("📈 功能对比 - 新旧版本")
    print("=" * 60)
    
    print("🔄 旧版本功能:")
    print("  • 只能检测当前文件夹中的图片文件")
    print("  • 需要手动勾选'处理子文件夹'选项")
    print("  • 无法预览子文件夹内容")
    print("  • 用户需要自己探索文件夹结构")
    
    print("\n🆕 新版本功能:")
    print("  • ✅ 自动检测子文件夹中的图片文件")
    print("  • ✅ 智能提示用户是否处理子文件夹")
    print("  • ✅ 显示详细的子文件夹统计信息")
    print("  • ✅ 自动配置相关选项")
    print("  • ✅ 提供清晰的操作指导")
    
    print("\n🎯 用户体验提升:")
    print("  • 减少用户操作步骤")
    print("  • 提供更多有用信息")
    print("  • 智能化的处理建议")
    print("  • 更直观的界面反馈")

if __name__ == '__main__':
    print("🎬 开始子文件夹检测功能演示...")
    
    # 显示功能对比
    show_feature_comparison()
    
    # 演示检测功能
    demo_detection_feature()
    
    print("\n🎊 演示结束！感谢您的关注！") 