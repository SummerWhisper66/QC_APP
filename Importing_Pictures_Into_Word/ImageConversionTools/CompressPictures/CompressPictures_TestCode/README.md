# CompressPictures 测试代码

这个文件夹包含了图片压缩工具的所有测试代码，用于验证各种功能和修复。

## 测试文件说明

### 功能测试
- `test_after_removal.py` - 测试删除单图片功能后的程序状态
- `test_multiple_images_selection.py` - 测试多图片选择功能
- `test_subfolder_detection.py` - 测试改进的子文件夹检测功能

### 对话框测试
- `test_file_dialog.py` - 测试文件对话框修复
- `test_new_dialog.py` - 测试新的文件对话框功能
- `test_folder_preview.py` - 测试文件夹预览功能
- `test_folder_error_dialog.py` - 测试文件夹错误对话框的显示

### 错误处理测试
- `test_fix.py` - 测试文件夹过滤修复
- `test_folder_input.py` - 测试用户输入文件夹路径的情况
- `test_redundant_code_cleanup.py` - 测试冗余代码清理效果

### 界面测试
- `test_updated_messages.py` - 测试更新后的提示信息

### 演示和调试脚本
- `demo_subfolder_feature.py` - 演示子文件夹检测功能的完整流程
- `demo_improved_error_handling.py` - 演示改进的错误处理功能
- `debug_folder_issue.py` - 调试文件夹路径问题的专用脚本

## 使用方法

### 运行单个测试
```bash
cd ImageConversionTools/CompressPictures_TestCode
python test_after_removal.py
```

### 运行所有测试
```bash
cd ImageConversionTools/CompressPictures_TestCode
for file in test_*.py; do echo "Running $file"; python "$file"; done
```

### 运行演示脚本
```bash
cd ImageConversionTools/CompressPictures_TestCode
python demo_subfolder_feature.py          # 演示子文件夹检测功能
python demo_improved_error_handling.py    # 演示错误处理改进
python debug_folder_issue.py              # 调试文件夹问题
```

## 注意事项

1. 这些测试文件需要在主项目目录的上下文中运行
2. 某些测试需要GUI环境，会打开窗口进行交互测试
3. 测试文件中的路径可能需要根据实际情况调整
4. 建议在测试前备份重要数据

## 测试覆盖范围

### 功能验证
- ✅ 单图片功能删除验证
- ✅ 多图片选择功能
- ✅ 子文件夹处理功能
- ✅ 文件对话框一致性
- ✅ 错误处理机制
- ✅ 用户界面提示信息
- ✅ 代码清理效果验证

### 演示和调试
- ✅ 子文件夹检测功能完整演示
- ✅ 错误处理改进效果展示
- ✅ 文件夹路径问题调试分析

## 维护说明

这些测试代码主要用于开发和调试阶段，在生产环境中不需要。如果需要添加新的测试，请遵循现有的命名规范：`test_功能名称.py`。 