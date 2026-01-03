# CompressImages 开发快速指南

## 🚀 快速开始

### 环境要求
```bash
Python 3.7+
PyQt5
Pillow (PIL)
```

### 运行程序
```bash
cd ImageConversionTools
python CompressImages.py
```

## 📁 文件职责快速参考

| 文件 | 职责 | 主要类/功能 |
|------|------|-------------|
| `CompressImages.py` | 程序入口 | 启动应用、导入处理 |
| `CompressImagesCore.py` | 核心处理 | `ImageProcessor`, `ProcessingConfig` |
| `CompressImagesUI.py` | 主界面 | `ImageResizerApp`, Worker线程 |
| `CompressImagesUI_enhanced.py` | 增强界面 | 现代化UI样式 |
| `config.json` | 配置/多语言 | 界面文本、默认设置 |
| `logger_config.py` | 日志系统 | 统一日志配置 |

## 🔧 常见开发任务

### 1. 添加新的压缩质量选项
**位置**: `CompressImagesUI.py` → `create_options_section()`
```python
# 在质量下拉框中添加选项
self.quality_combo.addItem("超高品质 (95%)", 95)
```

### 2. 支持新的图片格式
**步骤**:
1. 在 `config.json` → `supported_formats` 中添加格式
2. 在 `CompressImagesCore.py` 中验证格式支持
3. 测试新格式的处理流程

### 3. 添加界面文本
**步骤**:
1. 在 `config.json` → `languages` 中添加中英文文本
2. 在UI代码中使用 `self.get_text("key_path")` 获取文本
3. 调用 `self.update_ui_texts()` 刷新界面

### 4. 修改默认设置
**位置**: `config.json` → `default_settings`
```json
{
  "target_size": {"width": 1920, "height": 1080},
  "quality": 90,
  "format": "JPEG"
}
```

### 5. 自定义界面样式
**文件**: `styles.css` 或 `CompressImagesUI_enhanced.py`
- CSS样式用于增强版界面
- 直接在UI代码中使用 `setStyleSheet()`

## 🐛 调试指南

### 常见问题检查清单
- [ ] 检查文件路径是否正确（注意Windows路径分隔符）
- [ ] 验证图片文件是否损坏或格式不支持
- [ ] 确认输出目录是否有写入权限
- [ ] 检查PyQt5是否正确安装
- [ ] 查看日志文件 `CompressImages.log`

### 日志查看
```python
# 查看日志
from .logger_config import get_logger
logger = get_logger()
logger.info("调试信息")
logger.error("错误信息")
```

### 性能分析
```python
import time
start_time = time.time()
# ... 你的代码 ...
print(f"耗时: {time.time() - start_time:.2f}秒")
```

## 🧪 测试建议

### 功能测试用例
1. **单张图片处理**
   - 测试不同格式：JPG, PNG, BMP
   - 测试不同尺寸：大图、小图、方形、长方形
   - 测试质量设置：50%-100%

2. **批量处理**
   - 文件夹批量处理
   - 子文件夹递归处理
   - 混合格式处理

3. **边界情况**
   - 空文件夹
   - 损坏的图片文件
   - 超大文件
   - 权限不足的输出目录

### 界面测试
- 窗口缩放和最小尺寸
- 多语言切换
- 进度条显示
- 错误提示对话框

## 📋 代码模板

### 添加新的Worker线程
```python
class CustomProcessingWorker(QThread):
    progress_signal = pyqtSignal(int)
    finished_signal = pyqtSignal(dict)
    error_signal = pyqtSignal(str)

    def __init__(self, processor, custom_params):
        super().__init__()
        self.processor = processor
        self.custom_params = custom_params

    def run(self):
        try:
            # 处理逻辑
            result = self.process_custom()
            self.finished_signal.emit(result)
        except Exception as e:
            self.error_signal.emit(str(e))
```

### 添加新的界面组件
```python
def create_custom_section(self):
    """创建自定义界面组件"""
    group = QGroupBox(self.get_text("custom_group.title"))
    layout = QVBoxLayout()
    
    # 添加控件
    self.custom_button = QPushButton(self.get_text("custom_group.button"))
    self.custom_button.clicked.connect(self.on_custom_action)
    
    layout.addWidget(self.custom_button)
    group.setLayout(layout)
    return group
```

## ⚡ 性能优化提示

### 内存优化
```python
# 及时释放PIL图像对象
with Image.open(image_path) as img:
    processed_img = img.resize(new_size)
    processed_img.save(output_path)
# img自动释放，不需要手动del
```

### 多线程处理
```python
# UI更新必须在主线程
self.progress_signal.emit(progress_value)  # ✓ 正确
self.progress_bar.setValue(progress_value)  # ✗ 错误，不在主线程
```

### 文件操作优化
```python
# 批量创建目录
os.makedirs(output_dir, exist_ok=True)  # 避免重复检查

# 使用路径规范化
path = os.path.normpath(user_input_path)
```

## 📝 提交规范

### Git提交消息格式
```
类型(范围): 简短描述

详细描述（可选）

- feat: 新功能
- fix: 修复bug
- docs: 文档更新
- style: 代码格式调整
- refactor: 重构
- test: 测试相关
```

### 发布前检查
- [ ] 代码格式符合规范
- [ ] 新功能已添加文档
- [ ] 已测试主要功能
- [ ] 更新版权信息
- [ ] 更新README.md

---

**联系信息**: MiemieY咩咩羊 | 2025.01.13 