# WordToWord文档合并应用程序

## 项目介绍

WordToWord是一个基于Python和PyQt5开发的Word文档批量合并应用程序。该程序能够智能识别不同的文档结构场景，自动将指定文件夹内的多个Word文档中的表格（包含表格内的图片）提取并合并到目标Word文档的指定位置。

### 核心功能

- **批量处理**: 一次性处理源文件夹内的所有Word文档
- **智能场景识别**: 自动识别文档结构场景
- **精确匹配**: 根据文件名智能匹配目标文档的标题位置
- **表格提取**: 准确提取Word文档中的表格内容和嵌入图片
- **用户友好**: 提供预览功能和详细的处理结果报告

### 支持的场景

1. **场景一**: 简单一级标题匹配 - 文件名直接对应目标文档中的一级标题

## 项目结构

```
WordToWord-Application/
├── WordToWordApplication.py          # 应用程序入口文件
├── requirements.txt                  # 依赖包列表
├── README.md                        # 项目说明文档
├── WordToWord/                      # 主程序包
│   ├── __init__.py
│   ├── core/                        # 核心业务逻辑
│   │   ├── __init__.py
│   │   ├── document_processor.py    # 文档处理器
│   │   ├── scenario_detector.py     # 场景检测器
│   │   ├── table_extractor.py       # 表格提取器
│   │   └── content_merger.py        # 内容合并器
│   ├── ui/                          # 用户界面
│   │   ├── __init__.py
│   │   ├── main_window.py           # 主窗口
│   │   ├── dialogs/                 # 对话框组件
│   │   │   ├── __init__.py
│   │   │   ├── preview_dialog.py    # 预览对话框
│   │   │   ├── results_dialog.py    # 结果对话框
│   │   │   └── error_dialog.py      # 错误对话框
│   │   └── widgets/                 # 自定义组件
│   │       └── __init__.py
│   ├── utils/                       # 工具模块
│   │   ├── __init__.py
│   │   ├── logger.py                # 日志系统
│   │   ├── config.py                # 配置管理
│   │   ├── file_utils.py            # 文件操作工具
│   │   └── constants.py             # 常量定义
│   ├── logs/                        # 日志文件目录
│   ├── BackgroundImage/             # 背景图片资源
│   │   └── 00006-1155431150.png
│   └── icon/                        # 程序图标
│       └── 羊.png
├── Test_Pictures/                   # 测试文档
│   └── 场景一/
└── .augment/                        # 项目配置
    └── rules/
        ├── 项目场景分析.md
        └── WordToWord-Rules1.md
```

## 安装教程

### 环境要求

- Python 3.7+
- Windows/macOS/Linux

### 安装步骤

1. **克隆项目**
   ```bash
   git clone <repository-url>
   cd WordToWord-Application
   ```

2. **安装依赖**
   ```bash
   pip install -r requirements.txt
   ```

3. **运行应用程序**
   ```bash
   python WordToWordApplication.py
   ```

### 依赖包说明

- `PyQt5>=5.15.0` - GUI框架
- `python-docx>=0.8.11` - Word文档处理
- `lxml>=4.6.0` - XML处理
- `Pillow>=8.0.0` - 图像处理

## 使用说明

### 基本操作流程

1. **启动应用程序**
   - 运行 `WordToWordApplication.py`

2. **选择文件**
   - 选择包含多个Word文档的源文件夹
   - 选择要合并到的目标Word文档

3. **预览匹配关系**
   - 点击"预览匹配关系"按钮
   - 查看程序自动识别的场景类型和文件匹配关系
   - 确认匹配关系是否正确

4. **开始处理**
   - 点击"开始处理"按钮
   - 观察处理进度和状态信息
   - 查看处理结果报告

### 功能特性

- **智能场景识别**: 程序会自动分析文件名模式，识别最适合的处理场景
- **预览功能**: 在实际处理前可以预览文件匹配关系
- **进度监控**: 实时显示处理进度和当前操作状态
- **错误处理**: 完善的异常处理和错误提示
- **结果报告**: 详细的处理结果统计和错误信息

### 注意事项

- 确保目标Word文档具有相应的标题结构
- 源文档中必须包含表格才会被处理
- 程序会自动备份目标文档（如果配置启用）
- 处理过程中请勿关闭应用程序

## 开发说明

### 技术架构

- **前端**: PyQt5 - 提供现代化的用户界面
- **后端**: Python-docx - 处理Word文档操作
- **架构模式**: MVC模式，分离业务逻辑和界面展示
- **日志系统**: 完整的日志记录和错误追踪
- **配置管理**: JSON配置文件，支持用户自定义设置

### 核心模块

1. **DocumentProcessor**: 协调整个处理流程的主控制器
2. **ScenarioDetector**: 智能识别文档结构场景
3. **TableExtractor**: 从Word文档中提取表格和图片
4. **ContentMerger**: 将提取的内容合并到目标文档

### 扩展开发

项目采用模块化设计，便于功能扩展：

- 新增场景类型：在 `ScenarioDetector` 中添加新的检测逻辑
- 自定义UI组件：在 `ui/widgets` 目录下添加新组件
- 扩展文件格式：修改 `FileUtils` 支持更多文档格式

## 版本历史

- **v1.0.0** (2025.07.08)
  - 初始版本发布
  - 支持三种基本场景的文档合并
  - 完整的用户界面和错误处理

## 作者信息

- **作者**: MiemieY
- **版本**: 1.0.0
- **日期**: 2025.07.08
- **版权**: Copyright: MiemieY | 2025.07.08

## 许可证

本项目采用MIT许可证，详情请参阅LICENSE文件。
