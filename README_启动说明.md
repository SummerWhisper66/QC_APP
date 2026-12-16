# 应用程序启动说明

## 问题修复说明

如果您遇到以下错误：
1. `ModuleNotFoundError: No module named 'PyQt5'`
2. `qt.qpa.plugin: Could not find the Qt platform plugin "windows"`

这些错误已经通过代码修复解决。修复内容包括：
- 在代码开头自动检测并设置Qt插件路径
- 确保PyQt5模块可以正确导入

## 首次使用（新克隆仓库）

`.conda/` 是维护者本机的 Python 环境，已在 `.gitignore` 中忽略，不会随仓库同步到远程仓库。新克隆仓库后需先在项目根目录自建环境（本机需已安装 Python 3.11 或 Miniconda）：

```bash
# 虚拟环境目录名用 .conda，可匹配下方启动/打包脚本的查找路径（该目录已被 .gitignore 忽略）
python -m venv .conda
# 或使用 conda：conda create -p .conda python=3.11 -y

# 安装统一依赖
.conda\Scripts\python.exe -m pip install -r requirements.txt
```

若使用其它目录名的虚拟环境（如 `.venv`），脚本不会自动识别，请直接运行 `.venv\Scripts\python.exe 应用程序入口.py`。

## 启动方式

### 方式一：使用启动脚本（推荐，需已有 .conda 环境）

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

- Python 3.7+（推荐 3.11，维护者环境为 3.11.14）
- 依赖见根目录 `requirements.txt`；维护者本机 `.conda` 环境已安装，新环境需执行 `.conda\Scripts\python.exe -m pip install -r requirements.txt`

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
- 新克隆的仓库默认没有 `.conda/`（它在 `.gitignore` 中被忽略，不入库），请按上方「首次使用」创建环境
- 确保`.conda\python.exe`或`.conda\Scripts\python.exe`文件存在
- 检查路径是否正确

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

