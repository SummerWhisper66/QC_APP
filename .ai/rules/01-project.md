# 01 项目事实卡

- 项目名 / 一句话目标：综合项目_验货APP（应用程序启动器）——用于聚合 7 个验货/办公辅助工具的 PyQt5 桌面程序，并打包为单个 exe 分发
- 仓库形态：平铺多子应用单仓库：根目录启动器 `应用程序入口.py` + 7 个独立子应用目录（各自含入口脚本、包目录、README.md、requirements.txt）
- 前端 / 后端：无 Web 前端、无独立后端（GUI 与逻辑同进程）；GUI 框架 PyQt5 5.15.11 ｜ 运行时版本：Python 3.11.14（仓库内嵌 `.conda/` 环境）
- 依赖版本：Pillow 12.1.0、numpy 2.4.0、python-docx 1.2.0、lxml 6.0.2、openpyxl 3.1.5、psutil 7.2.1、PyInstaller 6.17.0（统一来源 `requirements.txt`）
- 数据库 / 缓存 / 存储：无数据库、无缓存、无服务端存储；配置持久化为各子应用包内 `config.json`，日志为本地 `.log` 文件
- 包管理器：仓库内嵌 conda 目录 `.conda/`，统一用 `.conda/python.exe -m pip`；禁止使用系统 Python 或混用其它环境
- 交付平台：仅 Windows 桌面；启动/打包脚本为 `.bat`/`.ps1`，交付物为单文件 `dist/应用程序启动器.exe`

## 常用命令（唯一入口）
- 安装依赖：`.conda/python.exe -m pip install -r requirements.txt`
- 开发启动：`.conda/python.exe 应用程序入口.py`（或双击 `启动应用程序.bat`）
- 构建：`.conda/python.exe -m PyInstaller build_exe.spec --clean --noconfirm`（或 `打包应用程序.bat`，会先清空 build/ 与 dist/）
- 单独运行子应用：`.conda/python.exe <子应用目录>/<入口脚本>.py`
- 检查 / 测试：无 lint / typecheck / pytest 套件；`*_TestCode/` 下的手写脚本用 `.conda/python.exe <脚本>.py` 单独运行

## 子应用清单（目录 → 包 → 入口）
- 图片导入Word：`Importing_Pictures_Into_Word/` → `ImageToWord/` → `ImportingPicturesIntoWord.py`
- 图片导入Excel：`Importing_Pictures_Into_Excel/` → `ImportingPicturesIntoExcel/` → `ImportingPicturesIntoExcel.py`
- 压缩图片：`Image_Compress_Application/` → `CompressPictures/` → `CompressImages.py`
- 裁剪图片：`Image_Cropping_Application/` → `ImageCroppingApplication/` → `ImageCroppingApplication.py`
- 图片重命名：`Image_Renaming_Application/` → `ImageRenamingApplication/` → `ImageRenamingApplication.py`
- Word文档合并：`Word_To_Word_Application/` → `WordToWord/` → `WordToWordApplication.py`
- 计算器工具：`Calculator_Tools/` → `CalculatorTools/` → `calculatorTools.py`

## 架构与项目特例
- 同进程加载：启动器在单一 QApplication 内，各 `launch_*()` 将子应用目录 `sys.path.insert(0, ...)` 后动态 import 主窗口类；不是多进程
- 新增子应用必须同步改三处：启动器按钮 + `launch_*`、`build_exe.spec`（pathex_list / hiddenimports / datas）、打包说明
- 路径双模式：资源定位与 `QT_PLUGIN_PATH` 必须区分开发态（`__file__`）与打包态（`sys.frozen` / `sys._MEIPASS`）
- 顶层模块名冲突：裁剪应用以顶层名 `ui`/`core`/`utils` 导入，重命名应用用大写 `UI`/`Core`；禁止新增裸顶层同名包
- 重复代码：`Image_Compress_Application/CompressPictures/` 与 `Importing_Pictures_Into_Word/ImageConversionTools/CompressPictures/` 为已分叉副本；改压缩核心前须确认改哪份
- Word 合并应用专项约定见 `Word_To_Word_Application/.augment/rules/`（场景匹配策略、修改后同步 README、不得改动测试文档与核心配置）
- `.conda/`、`build/`、`dist/` 为环境/构建产物目录，禁止检索、修改、提交

## 边界
- 本项目不做：Web 服务/HTTP API、前后端分离、数据库、多进程、跨平台适配、统一自动化测试与 CI、依赖自动升级
- 提交信息：仓库历史实际为「中文 + YYMMDD 前缀」；与 00-core「提交信息用英文」冲突时先问用户