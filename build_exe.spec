# -*- mode: python ; coding: utf-8 -*-
# PyInstaller配置文件 - 应用程序入口打包配置
# PyInstaller Configuration File - Application Launcher Build Config

import os
from PyInstaller.utils.hooks import collect_all, collect_submodules

block_cipher = None

# 获取项目根目录（spec文件所在目录）
# 在PyInstaller中，SPECPATH是内置变量
try:
    project_root = os.path.dirname(os.path.abspath(SPECPATH))
except NameError:
    # 如果SPECPATH不存在，使用当前工作目录
    project_root = os.getcwd()

# 手动收集PyQt5的所有文件，避免中文路径问题
# 使用collect_all函数收集PyQt5的所有子模块、数据文件和二进制文件
try:
    pyqt5_datas, pyqt5_binaries, pyqt5_hiddenimports = collect_all('PyQt5')
    print(f"成功收集PyQt5: {len(pyqt5_datas)}个数据文件, {len(pyqt5_binaries)}个二进制文件, {len(pyqt5_hiddenimports)}个隐藏导入")
except Exception as e:
    print(f"Warning: collect_all('PyQt5') failed: {e}")
    pyqt5_datas = []
    pyqt5_binaries = []
    pyqt5_hiddenimports = []

# 收集Pillow (PIL)的所有文件
try:
    pillow_datas, pillow_binaries, pillow_hiddenimports = collect_all('PIL')
    print(f"成功收集Pillow: {len(pillow_datas)}个数据文件, {len(pillow_binaries)}个二进制文件, {len(pillow_hiddenimports)}个隐藏导入")
except Exception as e:
    print(f"Warning: collect_all('PIL') failed: {e}")
    pillow_datas = []
    pillow_binaries = []
    pillow_hiddenimports = []

# 收集python-docx的所有文件
try:
    docx_datas, docx_binaries, docx_hiddenimports = collect_all('docx')
    print(f"成功收集python-docx: {len(docx_datas)}个数据文件, {len(docx_binaries)}个二进制文件, {len(docx_hiddenimports)}个隐藏导入")
except Exception as e:
    print(f"Warning: collect_all('docx') failed: {e}")
    docx_datas = []
    docx_binaries = []
    docx_hiddenimports = []

# 收集openpyxl的所有文件
try:
    openpyxl_datas, openpyxl_binaries, openpyxl_hiddenimports = collect_all('openpyxl')
    print(f"成功收集openpyxl: {len(openpyxl_datas)}个数据文件, {len(openpyxl_binaries)}个二进制文件, {len(openpyxl_hiddenimports)}个隐藏导入")
except Exception as e:
    print(f"Warning: collect_all('openpyxl') failed: {e}")
    openpyxl_datas = []
    openpyxl_binaries = []
    openpyxl_hiddenimports = []

# 收集所有子应用程序的模块
# 定义各个子应用程序的包名
sub_app_modules = [
    'ImageToWord',  # Importing_Pictures_Into_Word
    'ImportingPicturesIntoExcel',
    'CompressPictures',  # Image_Compress_Application
    'WordToWord',
    'CalculatorTools',
]

# 收集所有子模块
all_submodules = []
for module in sub_app_modules:
    try:
        submodules = collect_submodules(module)
        all_submodules.extend(submodules)
        print(f"成功收集 {module} 的子模块: {len(submodules)} 个")
    except Exception as e:
        print(f"Warning: 收集 {module} 子模块失败: {e}，将使用手动添加的模块列表")

# 注意：各个子应用程序的Python文件会通过pathex和hiddenimports被包含
# 不需要将它们作为数据文件包含（数据文件不会被Python解释器执行）

# 添加各个子应用程序目录到pathex，确保动态导入能找到模块
pathex_list = [
    os.path.join(project_root, 'Importing_Pictures_Into_Word'),
    os.path.join(project_root, 'Importing_Pictures_Into_Excel'),
    os.path.join(project_root, 'Image_Compress_Application'),
    os.path.join(project_root, 'Image_Cropping_Application'),
    os.path.join(project_root, 'Image_Renaming_Application'),
    os.path.join(project_root, 'Word_To_Word_Application'),
    os.path.join(project_root, 'Calculator_Tools'),
]

# 数据分析块
a = Analysis(
    ['应用程序入口.py'],
    pathex=pathex_list,
    binaries=pyqt5_binaries + pillow_binaries + docx_binaries + openpyxl_binaries,  # 使用收集到的所有二进制文件
    datas=[
        # PyQt5数据文件（包括Qt插件等）- 使用展开操作符添加
        *pyqt5_datas,
        # Pillow数据文件 - 使用展开操作符添加
        *pillow_datas,
        # python-docx数据文件 - 使用展开操作符添加
        *docx_datas,
        # openpyxl数据文件 - 使用展开操作符添加
        *openpyxl_datas,
        # 背景图片
        ('Background_Image', 'Background_Image'),
        # 启动器样式表（由 应用程序入口.py 从 _MEIPASS 加载）
        ('launcher.qss', '.'),
        # 主程序图标文件
        ('icon', 'icon'),
        # 图标文件
        ('Importing_Pictures_Into_Word/ImageToWord/icon', 'Importing_Pictures_Into_Word/ImageToWord/icon'),
        # 各应用程序的资源文件（图标、背景图等）
        ('Image_Compress_Application/CompressPictures/BackgroundImage', 'Image_Compress_Application/CompressPictures/BackgroundImage'),
        ('Image_Cropping_Application/ImageCroppingApplication/icon', 'Image_Cropping_Application/ImageCroppingApplication/icon'),
        ('Image_Cropping_Application/ImageCroppingApplication/BackgroundImage', 'Image_Cropping_Application/ImageCroppingApplication/BackgroundImage'),
        ('Image_Renaming_Application/ImageRenamingApplication/icon', 'Image_Renaming_Application/ImageRenamingApplication/icon'),
        ('Image_Renaming_Application/ImageRenamingApplication/BackgroundImage', 'Image_Renaming_Application/ImageRenamingApplication/BackgroundImage'),
        ('Importing_Pictures_Into_Excel/ImportingPicturesIntoExcel/icon', 'Importing_Pictures_Into_Excel/ImportingPicturesIntoExcel/icon'),
        ('Importing_Pictures_Into_Excel/ImportingPicturesIntoExcel/BackgroundImage', 'Importing_Pictures_Into_Excel/ImportingPicturesIntoExcel/BackgroundImage'),
        ('Word_To_Word_Application/WordToWord/icon', 'Word_To_Word_Application/WordToWord/icon'),
        ('Word_To_Word_Application/WordToWord/BackgroundImage', 'Word_To_Word_Application/WordToWord/BackgroundImage'),
        ('Calculator_Tools/CalculatorTools/icon', 'Calculator_Tools/CalculatorTools/icon'),
        ('Calculator_Tools/CalculatorTools/BackgroundImage', 'Calculator_Tools/CalculatorTools/BackgroundImage'),
        # 配置文件
        ('Image_Compress_Application/CompressPictures/config.json', 'Image_Compress_Application/CompressPictures'),
        ('Image_Renaming_Application/ImageRenamingApplication/config.json', 'Image_Renaming_Application/ImageRenamingApplication'),
        ('Importing_Pictures_Into_Word/ImageToWord/config.json', 'Importing_Pictures_Into_Word/ImageToWord'),
        # 样式文件
        ('Calculator_Tools/CalculatorTools/style.qss', 'Calculator_Tools/CalculatorTools'),
        ('Importing_Pictures_Into_Word/ImageToWord/style.css', 'Importing_Pictures_Into_Word/ImageToWord'),
        ('Image_Compress_Application/CompressPictures/styles.css', 'Image_Compress_Application/CompressPictures'),
        ('Image_Cropping_Application/ImageCroppingApplication/ui/styles.py', 'Image_Cropping_Application/ImageCroppingApplication/ui'),
        # 包含各个子应用程序的Python文件目录（确保动态导入能找到模块）
        ('Importing_Pictures_Into_Word/ImageToWord', 'Importing_Pictures_Into_Word/ImageToWord'),
        ('Importing_Pictures_Into_Excel/ImportingPicturesIntoExcel', 'Importing_Pictures_Into_Excel/ImportingPicturesIntoExcel'),
        ('Image_Compress_Application/CompressPictures', 'Image_Compress_Application/CompressPictures'),
        ('Image_Cropping_Application/ImageCroppingApplication', 'Image_Cropping_Application/ImageCroppingApplication'),
        ('Image_Renaming_Application/ImageRenamingApplication', 'Image_Renaming_Application/ImageRenamingApplication'),
        ('Word_To_Word_Application/WordToWord', 'Word_To_Word_Application/WordToWord'),
        ('Calculator_Tools/CalculatorTools', 'Calculator_Tools/CalculatorTools'),
    ],
    hiddenimports=[
        # PyQt5相关（使用collect_all收集的所有隐藏导入）- 使用展开操作符添加
        *pyqt5_hiddenimports,
        # Pillow (PIL) 相关（使用collect_all收集的所有隐藏导入）- 使用展开操作符添加
        *pillow_hiddenimports,
        # python-docx相关（使用collect_all收集的所有隐藏导入）- 使用展开操作符添加
        *docx_hiddenimports,
        # openpyxl相关（使用collect_all收集的所有隐藏导入）- 使用展开操作符添加
        *openpyxl_hiddenimports,
        # 标准库模块（确保被包含）
        'json',
        'logging',
        'logging.handlers',
        'logging.config',
        'configparser',
        'collections',
        'collections.abc',
        'datetime',
        'pathlib',
        'io',
        'traceback',
        'PIL',
        'PIL.Image',
        'PIL.ExifTags',
        # python-docx模块
        'docx',
        'docx.shared',
        'docx.enum',
        'docx.enum.text',
        'docx.oxml',
        'docx.oxml.ns',
        # openpyxl模块
        'openpyxl',
        'openpyxl.workbook',
        'openpyxl.worksheet',
        'openpyxl.cell',
        'openpyxl.styles',
        'openpyxl.drawing',
        # 使用collect_submodules收集的所有子模块
        *all_submodules,
        # 各应用程序模块（显式列出关键模块，确保被包含）
        'ImageToWord',
        'ImageToWord.ui',
        'ImageToWord.core',
        'ImageToWord.logger_config',
        'ImportingPicturesIntoExcel',
        'ImportingPicturesIntoExcel.ui',
        'ImportingPicturesIntoExcel.ui.main_window',
        'ImportingPicturesIntoExcel.core',
        'ImportingPicturesIntoExcel.utils',
        'CompressPictures',
        'CompressPictures.main_window',
        'CompressPictures.CompressImagesCore',
        'CompressPictures.config_manager',
        'CompressPictures.file_manager',
        'CompressPictures.processing_manager',
        'CompressPictures.dialog_manager',
        'CompressPictures.style_manager',
        'CompressPictures.ui_components',
        'CompressPictures.UnifiedWorker',
        'CompressPictures.logger_config',
        'ImageCroppingApplication',  # Image_Cropping_Application
        'ImageCroppingApplication.ui',
        'ImageCroppingApplication.ui.main_window',
        'ImageCroppingApplication.ui.canvas_dialog',
        'ImageCroppingApplication.ui.message_boxes',
        'ImageCroppingApplication.ui.styles',
        'ImageCroppingApplication.core',
        'ImageCroppingApplication.core.image_processor',
        'ImageCroppingApplication.core.crop_shapes',
        'ImageCroppingApplication.utils',
        'ImageCroppingApplication.utils.logger',
        'ImageCroppingApplication.utils.helpers',
        'ImageRenamingApplication',  # Image_Renaming_Application
        'ImageRenamingApplication.UI',
        'ImageRenamingApplication.UI.MainWindow',
        'ImageRenamingApplication.UI.MessageBox',
        'ImageRenamingApplication.UI.ProgressDialog',
        'ImageRenamingApplication.UI.PreviewDialog',
        'ImageRenamingApplication.UI.HelpDialog',
        'ImageRenamingApplication.UI.Styles',
        'ImageRenamingApplication.Core',
        'ImageRenamingApplication.Core.Logger',
        'ImageRenamingApplication.Core.Config',
        'ImageRenamingApplication.Core.FileProcessor',
        'ImageRenamingApplication.Core.Language',
        'ImageRenamingApplication.Core.SortingAlgorithms',
        'WordToWord',
        'WordToWord.ui',
        'WordToWord.ui.main_window',
        'WordToWord.core',
        'WordToWord.utils',
        'CalculatorTools',
        'CalculatorTools.ui',
        'CalculatorTools.ui.main_window',
        'CalculatorTools.core',
        'CalculatorTools.utils',
    ],
    hookspath=[],
    hooksconfig={
        # 禁用PyQt5的hook，因为我们已经在spec文件中使用collect_all手动收集了所有文件
        # 这样可以避免hook处理中文路径时的问题
        'PyQt5': {
            'excludedimports': [],
        },
        'PyQt5.QtCore': {
            'excludedimports': [],
        },
        'PyQt5.QtGui': {
            'excludedimports': [],
        },
        'PyQt5.QtWidgets': {
            'excludedimports': [],
        },
    },
    runtime_hooks=[],
    excludes=[
        'matplotlib',
        'scipy',
        'pandas',
        'jupyter',
        'notebook',
        'IPython',
    ],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

# PyInstaller收集文件
pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

# 可执行文件配置
exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='应用程序启动器',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,  # 不显示控制台窗口（GUI应用）
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    # 注意：PyInstaller的icon参数需要ICO文件，PNG文件可能无法使用
    # 如果需要图标，请将icon/00002.png转换为ICO格式，或创建icon.ico文件
    icon=None,  # 暂时不设置图标（需要ICO格式文件）
)
