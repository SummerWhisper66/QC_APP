# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

# 项目规则入口

规则源：`.ai/rules/`（唯一事实来源）。禁止在本文件或他处复制规则正文。

## 常驻（每次会话必读）
@.ai/rules/00-core.md
@.ai/rules/01-project.md
@.ai/rules/90-ai-workflow.md

## 按需（命中场景时 Read，禁止预加载全部）
架构 10 ｜ 前后端边界 11 ｜ 跨端 12 ｜ 路径复现 13 ｜ 环境 14 ｜ 配置开关 15 ｜ 无障碍 16
接口 20 ｜ 前端 21 ｜ 后端 22 ｜ 数据库 23 ｜ 性能 24 ｜ 缓存 25 ｜ 异步任务 26
文件存储 27 ｜ 第三方集成 28 ｜ 交互状态 29
代码总纲 30 ｜ 安全 31 ｜ 测试 32 ｜ 日志 33 ｜ 时间编码 34
命名 35 ｜ 注释 36 ｜ 错误处理 37 ｜ 结构复杂度 38 ｜ 类型建模 39
语言：TS 50 ｜ Python 51 ｜ 其他 52
Git 40 ｜ 依赖 41 ｜ CI发布 42 ｜ 文档 43 ｜ 运维恢复 44 ｜ 评审清单 45 ｜ 技术债 46 ｜ 数据治理 47
术语表 02 ｜ 上下文与交接 91 ｜ 规则维护 92

写代码时必读组合：30 + 35 + 37 + 38 + 对应语言文件（其余按需）。
交付前必读：45（评审清单）。

优先级：90 > 00 > 专项规则 > 语言社区惯例。规则与需求冲突时：先提问，不擅自决定。

> ⚠️ 注意：`01-project.md` 已按本项目改写为真实事实卡；其余专项规则（10/11/12/20/22 等 Web/后端类）仍是未定制的通用模板，与下方真实情况冲突时以 `01-project.md`、本文件和实际代码为准。00-core / 90-ai-workflow / 91-ai-context 中的工作方式要求（中文交流、最小 diff、改动前确认）是有效的。

---

## 项目是什么

「羊阳DIY盒子」（原目录名「综合项目_验货APP」，旧名「应用程序启动器」）：一个 PyQt5 桌面工具箱，把 7 个独立的办公辅助小工具（图片导入 Word/Excel、压缩/裁剪/重命名图片、Word 文档合并、计算器工具）聚合在一个启动器窗口下，并可整体打包为单个 exe 分发。

## 常用命令

维护者本机环境是仓库根目录下的虚拟环境 `.conda/`（Python 3.11.14，已被 `.gitignore` 忽略、**不入库**）；统一用其中的 Python，不要混用其它环境。新克隆仓库需先自建同名环境（`.conda/`）后才能直接使用下方命令：

```bash
# 新 clone 首次使用（目录名用 .conda，以匹配启动/打包脚本的查找路径）
python -m venv .conda
.conda/Scripts/python.exe -m pip install -r requirements.txt
# 或：conda create -p .conda python=3.11 -y
```

日常命令（本机已有 `.conda/` 时）：

```bash
# 启动启动器（等价于双击 启动应用程序.bat）
.conda/python.exe 应用程序入口.py

# 安装/更新依赖（根 requirements.txt 是统一来源；各子应用另有自己的 requirements.txt）
.conda/python.exe -m pip install -r requirements.txt

# 打包单文件 exe → dist/羊阳DIY盒子.exe（等价于 打包应用程序.bat，bat 会先清空 build/ 和 dist/）
.conda/python.exe -m PyInstaller build_exe.spec --clean --noconfirm

# 单独运行某个子应用（每个子应用都有独立入口脚本）
.conda/python.exe Image_Cropping_Application/ImageCroppingApplication.py
.conda/python.exe Word_To_Word_Application/WordToWordApplication.py
```

测试：仓库没有统一的 pytest 套件。各子应用包内的 `*_TestCode/` 目录是一批可独立运行的手写测试/验证脚本（`python <脚本>.py` 直接跑）；`Test/` 和 `测试用图片原图/` 是输入图片夹具。

## 架构要点

- **同进程加载，不是多进程**：[应用程序入口.py](应用程序入口.py) 的 `ApplicationLauncher` 只有一个 QApplication。子应用由 `APP_SPECS` 注册表声明（标题/目录/模块/窗口类），统一走 `launch_app(name)`：将子应用目录 `sys.path.insert(0, ...)` 后 `importlib` 动态导入主窗口类，实例存入 `self.app_windows` dict（已打开则激活置前而非重建）。
- **新增子应用要同步改四处**：① 在 `APP_SPECS` 登记（启动器导航项与打开按钮自动生成）并在 `APP_DETAILS` 补侧栏说明文案；② [build_exe.spec](build_exe.spec) 的 `pathex_list`、`hiddenimports`、`datas`；③ 打包说明；④ README 子应用清单。spec 里子应用源码目录**同时**作为 hiddenimports 和 datas 被打进 exe（datas 那份是给 `_MEIPASS` 下运行时找文件用的），改包名/目录名会导致打包后运行时静默找不到模块。
- **frozen 双模式路径**：入口文件顶部必须在 import PyQt5 之前根据 `sys.frozen` 设置 `QT_PLUGIN_PATH`（打包态指向 `sys._MEIPASS`）；所有资源（config.json、样式、图标）定位同样分「开发态 `__file__` / 打包态 `sys._MEIPASS`」两条路。写新代码沿用这个分支模式。
- **子应用必须包限定/相对导入**：压缩 `CompressPictures.*`、裁剪 `ImageCroppingApplication.*`、重命名 `ImageRenamingApplication.*` 已统一为包内相对导入，`sys.modules` 不再残留裸顶层模块名（`ui`/`core`/`utils`/`config_manager` 等）；禁止新增裸顶层同名包，否则会与已加载模块串包。
- **压缩源码单一来源**：`Image_Compress_Application/CompressPictures/` 是压缩逻辑唯一源码；旧的重复副本 `Importing_Pictures_Into_Word/ImageConversionTools/` 已删除，改压缩逻辑只改这一处。
- **子应用内部约定**：包内 `core/`（业务逻辑）、`ui/`（窗口/对话框，弹框单独成文件）、`utils/`（logger 等），持久化配置放包内 `config.json`，样式用 .qss/.css 或 Python 内嵌样式串。目录大小写不统一（`ui` vs `UI`、`main_window.py` vs `MainWindow.py`），改动时随应用就地保持一致，别顺手改名。
- **Word 合并应用**（Word_To_Word_Application）有额外的场景规则文档 [.augment/rules/](Word_To_Word_Application/.augment/rules/)（场景一~八的匹配/插入策略）和其项目级约定：改完文件要更新其 README.md 的项目结构；不许动既有测试文档和核心配置。

## 规则与执行手段

| 规则（正文见 `.ai/rules/` 对应编号） | 执行手段（可运行检查） |
|---|---|
| 01 新增子应用同步改四处 | `.conda/python.exe scripts/check_repo_consistency.py` 校验 `APP_SPECS` ↔ `APP_DETAILS` ↔ `build_exe.spec`（`sub_app_modules`/`pathex_list`/`datas`/`hiddenimports`/`launcher.qss`）与目录存在 |
| 项目命名/交付物统一（CLAUDE.md、README） | 同上：`应用程序入口.py` 的 `APP_NAME` 为唯一来源，校验 spec 的 `name`、打包脚本、README/打包说明/项目事实卡一致 |
| 异步停止不得强杀（90 工作方式） | 同上：全仓 `.py` 禁止 `.terminate(` 调用（须协作式停止） |
| 验证资产与忽略规则（32/45） | 同上：校验 `launcher.qss`、`pyrightconfig.json`、`.claude/skills/verify-yangyang-box/`、`.gitignore` 例外与 README 说明 |
| 启动器改动后验证（32） | `.conda/python.exe .claude/skills/verify-yangyang-box/verify.py doctor` 与 `drive launcher-shell|open-and-switch|exit-box|keyboard-focus` |
| 类型/参数错误（50/39） | `pyrightconfig.json`（Pylance `basic` 模式，关闭 strict 未知类型规则） |

## 其它约定

- 交流用中文；仓库 git 提交历史实际为「中文 + YYMMDD 日期前缀」（如 `260105修复了...`），与模板规则"提交信息用英文"不符——沿用仓库现状或与用户确认。
- 项目曾位于中文路径导致 PyInstaller Qt 插件损坏报错，现路径为英文。若在别的机器上中文路径下打包复发此问题，看 [打包说明_中文路径问题.md](打包说明_中文路径问题.md)。
- `.conda/`（本机虚拟环境，已忽略不入库）、`build/`、`dist/` 是环境/构建产物目录，不要检索、修改或提交其中的文件。
