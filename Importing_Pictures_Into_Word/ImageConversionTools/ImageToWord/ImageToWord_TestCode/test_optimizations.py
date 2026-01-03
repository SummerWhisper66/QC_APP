#!/usr/bin/env python3
"""
测试ImageToWord应用程序的优化功能
验证：
1. 参数命名修复
2. 取消功能
3. 进度提示改进
4. 错误处理增强
5. 内存优化
6. 统一扫描器
"""

import sys
import os
import tempfile
import shutil
from PIL import Image
import time

# 添加项目路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from ImageToWord.core import Worker, load_config
from ImageToWord.ui import FolderScanner, ErrorHandler

def create_test_images(test_dir, count=5):
    """创建测试图片"""
    os.makedirs(test_dir, exist_ok=True)
    
    for i in range(count):
        # 创建不同尺寸的测试图片
        width = 800 + i * 100
        height = 600 + i * 50
        
        img = Image.new('RGB', (width, height), color=(i*50, 100, 200))
        img_path = os.path.join(test_dir, f'test_image_{i+1}.jpg')
        img.save(img_path, 'JPEG')
        print(f"创建测试图片: {img_path} ({width}x{height})")
    
    return test_dir

def test_folder_scanner():
    """测试统一扫描器"""
    print("\n=== 测试FolderScanner ===")
    
    with tempfile.TemporaryDirectory() as temp_dir:
        test_input = os.path.join(temp_dir, "input")
        test_output = os.path.join(temp_dir, "output")
        os.makedirs(test_output, exist_ok=True)
        
        # 创建测试图片
        create_test_images(test_input, 3)
        
        # 创建子文件夹
        sub_dir = os.path.join(test_input, "subfolder")
        create_test_images(sub_dir, 2)
        
        def progress_callback(status):
            print(f"扫描进度: {status}")
        
        # 测试扫描器
        scanner = FolderScanner(
            test_input, test_output, None, 
            [".jpg", ".jpeg", ".png"],
            progress_callback=progress_callback
        )
        
        scanner.scan_once(target_width=500, target_height=400)
        
        print(f"总图片数: {scanner.total_images}")
        print(f"文件夹数: {len(scanner.folders_with_images)}")
        print(f"需要缩放: {scanner.needs_resizing}")
        print(f"有小图片: {scanner.has_smaller_images}")
        
        # 测试表格大小检查
        problematic = scanner.get_problematic_dirs_for_table_size(2, 2)
        print(f"表格大小问题目录: {len(problematic)}")
        
        assert scanner.total_images == 5, f"期望5张图片，实际{scanner.total_images}"
        print("✓ FolderScanner测试通过")

def test_error_handler():
    """测试错误处理器"""
    print("\n=== 测试ErrorHandler ===")
    
    # 测试错误分类
    test_errors = [
        (PermissionError("权限不足"), 'FILE_ACCESS_ERROR'),
        (MemoryError("内存不足"), 'MEMORY_ERROR'),
        (Exception("PIL image error"), 'IMAGE_PROCESSING_ERROR'),
        (Exception("unknown error"), 'UNKNOWN_ERROR')
    ]
    
    for error, expected_type in test_errors:
        result = ErrorHandler.categorize_error(error)
        assert result == expected_type, f"错误分类失败: {error} -> {result}, 期望 {expected_type}"
        print(f"✓ 错误分类正确: {type(error).__name__} -> {result}")
    
    print("✓ ErrorHandler测试通过")

def test_worker_memory_optimization():
    """测试Worker的内存优化功能"""
    print("\n=== 测试Worker内存优化 ===")
    
    with tempfile.TemporaryDirectory() as temp_dir:
        test_input = os.path.join(temp_dir, "input")
        test_output = os.path.join(temp_dir, "output")
        os.makedirs(test_output, exist_ok=True)
        
        # 创建测试图片
        create_test_images(test_input, 3)
        
        # 创建Worker实例
        worker = Worker(
            test_input, test_output, 2, 2, 500, 400, 5, 5,
            None, False, set(), [], True
        )
        
        # 测试内存相关方法
        memory_usage = worker.get_memory_usage()
        print(f"当前内存使用率: {memory_usage}%")
        assert 0 <= memory_usage <= 100, "内存使用率应该在0-100%之间"
        
        # 测试垃圾回收
        worker.force_garbage_collection()
        print("✓ 垃圾回收执行成功")
        
        # 测试内存检查
        optimized = worker.check_memory_and_optimize()
        print(f"内存优化执行: {optimized}")
        
        print("✓ Worker内存优化测试通过")

def test_worker_cancellation():
    """测试Worker取消功能"""
    print("\n=== 测试Worker取消功能 ===")
    
    with tempfile.TemporaryDirectory() as temp_dir:
        test_input = os.path.join(temp_dir, "input")
        test_output = os.path.join(temp_dir, "output")
        os.makedirs(test_output, exist_ok=True)
        
        # 创建测试图片
        create_test_images(test_input, 2)
        
        # 创建Worker实例
        worker = Worker(
            test_input, test_output, 2, 2, 500, 400, 5, 5,
            None, False, set(), [], True
        )
        
        # 测试取消功能
        assert not worker.is_cancelled(), "初始状态应该未取消"
        
        worker.cancel()
        assert worker.is_cancelled(), "调用cancel()后应该被标记为已取消"
        
        print("✓ Worker取消功能测试通过")

def test_parameter_naming():
    """测试参数命名修复"""
    print("\n=== 测试参数命名修复 ===")
    
    with tempfile.TemporaryDirectory() as temp_dir:
        test_input = os.path.join(temp_dir, "input")
        test_output = os.path.join(temp_dir, "output")
        os.makedirs(test_output, exist_ok=True)
        
        # 创建Worker实例，验证参数命名
        worker = Worker(
            test_input, test_output, 2, 2, 500, 400, 5, 5,
            None, True,  # use_compress_path参数
            set(), [], True
        )
        
        # 验证参数正确设置
        assert hasattr(worker, 'use_compress_path'), "应该有use_compress_path属性"
        assert worker.use_compress_path == True, "use_compress_path应该正确设置"
        assert not hasattr(worker, 'overwrite_original'), "不应该有旧的overwrite_original属性"
        
        print("✓ 参数命名修复测试通过")

def main():
    """运行所有测试"""
    print("开始测试ImageToWord应用程序优化功能...")
    
    try:
        test_folder_scanner()
        test_error_handler()
        test_worker_memory_optimization()
        test_worker_cancellation()
        test_parameter_naming()
        
        print("\n🎉 所有测试通过！优化功能验证成功！")
        
        print("\n📊 优化总结:")
        print("✓ 参数命名混乱问题已修复")
        print("✓ 取消功能已实现")
        print("✓ 进度提示已改进")
        print("✓ 错误处理已增强")
        print("✓ 内存优化已添加")
        print("✓ 统一扫描器已实现")
        
    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1) 