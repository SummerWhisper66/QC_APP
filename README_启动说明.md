# 应用程序启动说明

## 问题修复说明

如果您遇到以下错误：
1. `ModuleNotFoundError: No module named 'PyQt5'`
2. `qt.qpa.plugin: Could not find the Qt platform plugin "windows"`

这些错误已经通过代码修复解决。修复内容包括：
- 在代码开头自动检测并设置Qt插件路径
- 确保PyQt5模块可以正确导入

## 启动方式

### 方式一：使用启动脚本（推荐）

**Windows批处理文件：**
```bash
双击运行: 启动应用程序.bat
```

**PowerShell脚本：**
```powershell
.\启动应用程序.ps1
```

### 方式二：直接使用Python运行

**在项目根目录下执行：**

```powershell
.conda\python.exe 应用程序入口.py
```

或者：

```bash
.conda\python.exe 应用程序入口.py
```

### 方式三：激活conda环境后运行

如果您的conda版本支持`conda activate`命令：

```bash
conda activate .conda
python 应用程序入口.py
```

## 环境要求

- Python 3.7+（当前环境：Python 3.11.14）
- 所有依赖包已安装在`.conda`环境中

## 已安装的依赖包

- PyQt5 5.15.11
- Pillow 12.1.0
- numpy 2.4.0
- python-docx 1.2.0
- lxml 6.0.2
- openpyxl 3.1.5
- psutil 7.2.1

## 常见问题

### Q1: 提示找不到Python解释器

**解决方案：**
- 确保`.conda\python.exe`文件存在
- 检查路径是否正确
- 如果不存在，需要重新创建conda环境

### Q2: 提示找不到PyQt5模块

**解决方案：**
- 确保已安装所有依赖包：`pip install -r requirements.txt`
- 检查是否使用了正确的Python解释器（`.conda\python.exe`）

### Q3: Qt平台插件错误

**解决方案：**
- 代码已经自动处理此问题
- 如果仍然出现，检查PyQt5安装是否完整
- 重新安装PyQt5：`pip install --force-reinstall PyQt5`

### Q4: conda activate命令不工作

**原因：** 您的conda版本较旧，不支持`activate`命令。

**解决方案：**
- 直接使用`.conda\python.exe`运行程序（推荐）
- 或使用提供的启动脚本（`启动应用程序.bat`或`启动应用程序.ps1`）

## 技术细节

### Qt插件路径自动设置

代码在导入PyQt5之前会自动检测并设置Qt插件路径：

```python
# 设置Qt插件路径（必须在导入PyQt5之前设置）
if hasattr(sys, 'frozen'):
    # 如果是打包后的exe文件
    os.environ['QT_PLUGIN_PATH'] = os.path.join(sys._MEIPASS, 'PyQt5', 'Qt5', 'plugins')
else:
    # 开发环境，自动检测PyQt5插件路径
    try:
        import PyQt5
        pyqt5_path = os.path.dirname(PyQt5.__file__)
        plugin_path = os.path.join(pyqt5_path, 'Qt5', 'plugins')
        if os.path.exists(plugin_path):
            os.environ['QT_PLUGIN_PATH'] = plugin_path
    except ImportError:
        pass
```

这确保了Qt平台插件可以正确加载。

---

**作者：** MiemieY  
**日期：** 2025.01.13

