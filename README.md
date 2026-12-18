# 羊阳DIY盒子（验货 APP 工具箱）

基于 **PyQt5** 的 Windows 桌面工具箱：一个启动器窗口聚合 7 个独立的验货/办公辅助小工具（图片导入 Word/Excel、压缩/裁剪/重命名图片、Word 文档合并、计算器），并可用 PyInstaller 打包为**单个 exe** 分发。

- GUI 框架：PyQt5 5.15.11 ｜ 运行时：Python 3.11.14（3.9+ 可运行）
- 加载方式：启动器在**同一进程、单一 QApplication** 内动态加载各子应用（不是多进程）
- 交付平台：仅 Windows；无 Web 前端、无后端、无数据库

## 子应用一览

| 工具 | 目录 | 入口脚本 | 功能 |
| ---- | ---- | ---- | ---- |
| 图片导入 Word | `Importing_Pictures_Into_Word/` | `ImportingPicturesIntoWord.py` | 将图片批量导入 Word 文档 |
| 图片导入 Excel | `Importing_Pictures_Into_Excel/` | `ImportingPicturesIntoExcel.py` | 图片批量压缩后按行/列布局插入 Excel，可调间距、多线程处理 |
| 压缩图片 | `Image_Compress_Application/` | `CompressImages.py` | 图片批量压缩（带内存监控） |
| 裁剪图片 | `Image_Cropping_Application/` | `ImageCroppingApplication.py` | 按尺寸/区域批量裁剪，支持矩形、圆形、三角形等形状与可视化选区 |
| 图片重命名 | `Image_Renaming_Application/` | `ImageRenamingApplication.py` | 文件夹内图片批量重命名，含预览与排序 |
| Word 文档合并 | `Word_To_Word_Application/` | `WordToWordApplication.py` | 智能识别文档结构场景，把多个 Word 中的表格（含图片）合并到目标文档 |
| 计算器工具 | `Calculator_Tools/` | `calculatorTools.py` | 四则运算、比例计算、分数运算、多项求和 |

## 快速开始

> ⚠️ 本仓库**不包含 Python 环境**：`.conda/` 是维护者本机的虚拟环境，已在 `.gitignore` 中忽略，**不会**随仓库同步到远程。新克隆仓库后需先自建环境（见方式一）；已有本地 `.conda/` 的开发机可直接用方式二。

### 方式一：新克隆仓库，自建环境（首次使用）

前置条件：本机已安装 Python 3.11（3.9+ 亦可）或 Miniconda。在项目根目录执行：

```bash
# 1. 创建虚拟环境。目录名建议用 .conda：
#    启动/打包脚本按 .conda\python.exe → .conda\Scripts\python.exe 查找解释器，
#    且 .gitignore 已忽略 .conda/，不会被提交
python -m venv .conda
#    或使用 conda：conda create -p .conda python=3.11 -y

# 2. 安装统一依赖（根 requirements.txt 是统一来源）
.conda/Scripts/python.exe -m pip install -r requirements.txt

# 3. 启动启动器
.conda/Scripts/python.exe 应用程序入口.py
#    此时也可直接双击 启动应用程序.bat 或运行 .\启动应用程序.ps1
```

若使用其它目录名的虚拟环境（如 `.venv`），启动/打包脚本不会识别它，请直接命令行运行：`.venv/Scripts/python.exe 应用程序入口.py`。

> 说明：`python -m venv .conda` 生成的解释器路径是 `.conda/Scripts/python.exe`；`conda create -p .conda python=3.11` 生成的是 `.conda/python.exe`。两种形式启动/打包脚本都能识别，下文命令以 venv 路径为例（conda 环境去掉 `Scripts/` 即可）。

### 方式二：已有本地 `.conda` 环境

```bash
# 按需更新依赖
.conda/python.exe -m pip install -r requirements.txt

# 启动启动器（等价于双击 启动应用程序.bat）
.conda/python.exe 应用程序入口.py

# 单独运行某个子应用（每个子应用都有独立入口脚本）
.conda/python.exe Image_Cropping_Application/ImageCroppingApplication.py
```

### 打包为 exe

```bash
# 新环境需先安装打包工具（打包脚本会自动检查并安装 PyInstaller）
.conda/Scripts/python.exe -m pip install pyinstaller

# 产出 dist/羊阳DIY盒子.exe（或直接运行 打包应用程序.bat，会先清空 build/ 与 dist/）
.conda/Scripts/python.exe -m PyInstaller build_exe.spec --clean --noconfirm
```

注意事项：

- `build_exe.spec` 是**源码**（不可忽略/删除）；新增子应用需同步修改四处：`APP_SPECS` 注册表（启动器导航项与打开按钮由注册表自动生成）并在 `APP_DETAILS` 补侧栏说明文案、`build_exe.spec` 的 `pathex_list`/`hiddenimports`/`datas`、本 README 与打包说明。
- spec 里子应用源码目录同时作为 hiddenimports 和 datas 打入（datas 那份用于 `_MEIPASS` 下运行时找资源），改包名/目录名会导致打包后运行时静默找不到模块。
- 历史曾在中文路径下打包导致 Qt 插件损坏，复发时见 [打包说明_中文路径问题.md](打包说明_中文路径问题.md)。

## 项目结构

```
.
├── 应用程序入口.py            # 启动器主程序（ApplicationLauncher + APP_SPECS / APP_DETAILS）
├── launcher.qss               # 启动器窗口样式（窗口级加载，打包时随 spec datas 复制）
├── build_exe.spec             # PyInstaller 打包配置
├── pyrightconfig.json         # Pylance/pyright 静态类型检查配置（basic 模式）
├── scripts/check_repo_consistency.py  # 仓库一致性检查（注册表/打包/命名/线程停止/文档资产）
├── requirements.txt           # 统一依赖清单（PyQt5/Pillow/numpy/python-docx/lxml/openpyxl/psutil）
├── 启动应用程序.bat / .ps1     # 启动脚本（查找 .conda 解释器）
├── 打包应用程序.bat / .ps1     # 打包脚本
├── Importing_Pictures_Into_Word/     # ┐
├── Importing_Pictures_Into_Excel/    # │
├── Image_Compress_Application/       # │  7 个子应用：各自含入口脚本、
├── Image_Cropping_Application/       # │  包目录（core/ui/utils）、
├── Image_Renaming_Application/       # │  README.md、requirements.txt
├── Word_To_Word_Application/         # │
├── Calculator_Tools/                 # ┘
├── Test/  测试用图片原图/             # 测试输入图片夹具
├── Background_Image/  icon/          # 启动器背景与图标资源
├── .claude/skills/verify-yangyang-box/  # 启动器验证技能（verify.py + 功能地图；证据输出到 .verify-evidence/）
└── .conda/                           # 本机虚拟环境（不入库，.gitignore 已忽略；新 clone 自行创建）
```

子应用内部约定：包内 `core/`（业务逻辑）、`ui/`（窗口/对话框，弹框单独成文件）、`utils/`（logger 等），持久化配置放包内 `config.json`。各子应用内部一律使用**包限定或相对导入**，不得使用裸顶层模块名（详见「已知坑」）。

## 测试与验证

仓库没有统一的 pytest 套件。

- **启动器验证技能**：`.claude/skills/verify-yangyang-box/`（Qt offscreen + QtTest 驱动真实控件，保存截图与 `result.json` 证据）：
  - `.conda/python.exe .claude/skills/verify-yangyang-box/verify.py doctor`：检查环境/离线插件/字体/证据目录；
  - `.conda/python.exe .claude/skills/verify-yangyang-box/verify.py drive launcher-shell|open-and-switch|exit-box|keyboard-focus`；
  - 证据写入 `.verify-evidence/<feature>-<时间戳>/`（已 gitignore，运行产物不入库）。
- **子应用手写脚本**：各子应用包内的 `*_TestCode/` 目录可独立运行，直接 `python <脚本>.py` 执行；`Test/` 与 `测试用图片原图/` 为输入图片夹具。
- **静态类型检查**：`pyrightconfig.json` 使用 Pylance `basic` 模式，关闭 strict 的未知类型规则；启用它的编辑器会按此配置检查。
- **仓库一致性检查**：`.conda/python.exe scripts/check_repo_consistency.py`（校验 `APP_SPECS`↔`APP_DETAILS`↔`build_exe.spec`、`APP_NAME`/交付名、禁止 `QThread.terminate()`、验证与文档资产）；改动注册表、打包配置或名称后应运行。

## 已知坑

- **禁止裸顶层模块导入（已修复，需保持）**：原压缩应用有 9 个裸顶层模块名（`config_manager`/`style_manager`/`logger_config`/`CompressImagesCore` 等），裁剪应用用 `ui`/`core`/`utils`，重命名应用用 `UI`/`Core`，全部靠 `sys.path` 插入顺序侥幸不冲突，实测会在 `sys.modules` 残留十余个同名裸模块。现已统一为包内相对/包限定导入（`CompressPictures.*`、`ImageCroppingApplication.*`、`ImageRenamingApplication.*`）。新增子应用**禁止**再用裸顶层名，并须同步 `APP_SPECS` 与 `build_exe.spec`。
- **子应用源码与包路径（已修复）**：旧压缩应用的重复副本 `Importing_Pictures_Into_Word/ImageConversionTools/` 已删除；压缩核心源码唯一位置是 `Image_Compress_Application/CompressPictures/`，修改压缩逻辑只改这一处。
- **打包态配置与日志不持久（已知，待优化）**：各子应用的 `config.json` 与日志路径基于 `__file__` 书写，开发态正常；onefile 打包运行时 `__file__` 位于临时目录 `_MEIPASS`，写入的配置和日志在程序退出后丢失。持久化方案见下方「架构分析与优化建议」待办项 1。
- **frozen 双模式路径约定**：入口文件顶部必须在 import PyQt5 之前按 `sys.frozen` 设置 `QT_PLUGIN_PATH`；资源定位分「开发态 `__file__` / 打包态 `sys._MEIPASS`」两条路，写新代码沿用该分支模式。

## 架构分析与优化建议

### 现状架构

- **启动器**（`应用程序入口.py`）：`ApplicationLauncher` 单一窗口（左侧工具导航 + 右侧说明区）；`APP_SPECS` 声明式注册表描述每个子应用的标题、目录、模块与窗口类，`APP_DETAILS` 提供侧栏说明文案；`launch_app(name)` 统一负责加入 `sys.path`、`importlib` 动态导入、实例化窗口、复开切换置前、可选样式表加载；启动器样式由根目录 `launcher.qss` 通过窗口级 `setStyleSheet` 加载，不影响子应用。
- **子应用**：7 个独立目录，各自含入口脚本、包目录、README、requirements，可单独运行也可被启动器加载；资源（图标/背景/样式/默认配置）随包存放，路径基于 `__file__`。
- **打包**：PyInstaller onefile；`build_exe.spec` 用 `collect_all` 收集 PyQt5/Pillow/python-docx/openpyxl，子应用目录同时进入 pathex、hiddenimports、datas。

### 评估结论

整体结构简单可靠，契合「单人维护、7 个轻量桌面工具、单 exe 分发」的定位；**没有必要**改造成插件框架或多进程架构（同进程共享 QApplication 已足够且启动快）。但存在若干可优化点，按投入产出比排序如下。

### 本次已完成的优化

1. **启动器样板去重**：7 个复制粘贴的 `launch_*` 方法合并为 `APP_SPECS` 注册表 + 统一 `launch_app()`，新增子应用从改 7 处逻辑降为在 `APP_SPECS` 登记一项并在 `APP_DETAILS` 补说明文案（导航项与打开按钮自动生成）。
2. **模块命名空间隔离**：压缩/裁剪/重命名三个应用全部改为包内相对导入，裁剪与重命名补全包根 `__init__.py`；同步三处入口脚本、启动器与 `build_exe.spec`；消除 `sys.modules` 裸顶层名污染与跨应用串包风险。
3. **清理重复副本**：删除无任何代码引用的 `Importing_Pictures_Into_Word/ImageConversionTools/`（旧压缩应用整份拷贝，仅 `style_manager.py` 有分叉），压缩核心恢复单一来源。

### 近期更新（v2.0.0）

- **更名与界面重构**：应用更名「羊阳DIY盒子」（窗口标题、面板标题、exe 文件名与脚本/文档同步）；启动器改为「左侧工具导航 + 右侧说明区」（单击选中、主按钮打开/切换、双击直达、只读「窗口已打开」状态、键盘焦点顺序），样式独立到 `launcher.qss`；补 `AA_UseHighDpiPixmaps`。
- **协作式停止/取消**：重命名、裁剪、压缩、图片导入 Excel、Word 文档合并的停止逻辑改为协作式取消（移除 `QThread.terminate()`），停止后不再误报「处理完成」；相关窗口增加关闭前等待线程保护；Word 合并停止后不保存半成品目标文档。
- **Word 合并修复**：多表格连续插入不再错位；加粗非 Heading 标题下的内容清除不再误删后续章节；模糊匹配的插入与清除保持一致；插入图片优先保持源文档原始宽高。
- **其它缺陷修复**：计算器 √ 后接运算符自动补括号、退格同步表达式、比例帮助路径基于 `__file__`、比例除数为 0 报错；图片导入 Excel 空目录提示参数、跳过小图选项生效、默认文件名导入路径；压缩目录模式换格式扩展名、RGBA/P→JPEG 转换、目录处理异常不再被 `finally` 吞掉；重命名英文排序翻译键；Word 导入目录前缀误判（`out` 与 `out2`）；Excel/Word 合并入口 DPI 属性设置顺序；`build_exe.spec` 收集失败不再静默且 `sub_app_modules` 补齐 7 个包。
- **验证与工程配置**：新增启动器离屏验证技能 `.claude/skills/verify-yangyang-box/` 与 `pyrightconfig.json`。

### 建议后续优化（未实施）

1. **打包态可写数据目录**：冻结态（`sys.frozen`）下将各应用的 `config.json` 与日志目录改到 exe 同级目录或 `%APPDATA%`，开发态保持现状，解决 onefile 下配置/日志退出即逝的问题（涉及约 11 个 logger/config 文件）。
2. **抽取子应用公共层**：7 套重复的日志初始化、配置读写、样式与对话框代码可收敛到共享包（如 `common/`）或应用基类，统一日志格式与配置 schema；需评估与「子应用可独立运行」及打包 spec 的兼容性。
3. **统一入口与元信息**：Excel/Word 合并入口的高 DPI 属性顺序已统一到 `QApplication` 创建前，裁剪与启动器的高 DPI 策略仍不完全一致（裁剪设 `AA_EnableHighDpiScaling`，启动器只设 `AA_UseHighDpiPixmaps`），可进一步收敛为统一启动函数。
4. **自动化验证**：启动器已有离屏验证技能（覆盖导航、打开/切换、退出、键盘焦点）与截图证据；7 个子应用的业务流程尚无脚本化冒烟（如离屏实例化、压缩/裁剪/合并核心回归），也未接入 CI。建议补充 pytest 冒烟用例并接入 CI。
5. **依赖与打包收敛**：`requirements.txt` 仅有下限约束，建议增加锁定版本清单；spec 已对 `collect_all` 失败直接报错并补齐 `sub_app_modules`，但 hiddenimports 手写列表仍较长且易漏，可优先依赖自动收集并在打包后做导入校验。
6. **Word 合并场景规则**：场景检测目前恒走场景一，与 `.augment/rules/` 中场景二/四的规则文档不完全一致，需要先确认规则与产品预期后再实现。
7. **裁剪/压缩遗留**：裁剪未处理 EXIF 方向、自定义多边形拖动后蒙版偏移；压缩多图模式同名覆盖与输入=输出目录确认、取消时的排队任务粒度，建议后续单独评估。

## 文档索引

| 文档 | 内容 |
| ---- | ---- |
| [README_启动说明.md](README_启动说明.md) | 启动方式、首次建环境与常见问题（Qt 插件、PyQt5 缺失） |
| [打包说明.md](打包说明.md) | PyInstaller 打包步骤 |
| [打包说明_中文路径问题.md](打包说明_中文路径问题.md) | 中文路径打包故障排查 |
| [依赖包说明.md](依赖包说明.md) | 各依赖被哪些子应用使用 |
| 各子应用目录下的 `README.md` | 单个工具的功能明细与更新日志 |
| [Word_To_Word_Application/.augment/rules/](Word_To_Word_Application/.augment/rules/) | Word 合并的场景匹配/插入策略规则 |
| [.claude/skills/verify-yangyang-box/SKILL.md](.claude/skills/verify-yangyang-box/SKILL.md) | 启动器离屏验证技能（doctor / drive 四个 feature，证据输出到 .verify-evidence/） |
| [CLAUDE.md](CLAUDE.md) ＋ [.ai/rules/](.ai/rules/) | AI 协作规则与项目事实卡（规则唯一来源） |