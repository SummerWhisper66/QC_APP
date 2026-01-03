# -*- mode: python ; coding: utf-8 -*-
# PyInstaller配置文件 - 应用程序入口打包配置
# PyInstaller Configuration File - Application Launcher Build Config

import os
from PyInstaller.utils.hooks import collect_all

block_cipher = None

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

# 数据分析块
a = Analysis(
    ['应用程序入口.py'],
    pathex=[],
    binaries=pyqt5_binaries,  # 使用收集到的PyQt5二进制文件
    datas=[
        # PyQt5数据文件（包括Qt插件等）- 使用展开操作符添加
        *pyqt5_datas,
        # 背景图片
        ('Background_Image', 'Background_Image'),
        # 图标文件
        ('Importing_Pictures_Into_Word/icon', 'Importing_Pictures_Into_Word/icon'),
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
    ],
    hiddenimports=[
        # PyQt5相关（使用collect_all收集的所有隐藏导入）- 使用展开操作符添加
        *pyqt5_hiddenimports,
        # 各应用程序模块
        'ImageToWord.ui',
        'ImageToWord.core',
        'ImageToWord.logger_config',
        'ImportingPicturesIntoExcel.ui.main_window',
        'ImportingPicturesIntoExcel.core',
        'ImportingPicturesIntoExcel.utils',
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
        'ui.main_window',  # Image_Cropping_Application
        'ui.canvas_dialog',
        'ui.message_boxes',
        'ui.styles',
        'core.image_processor',
        'core.crop_shapes',
        'utils.logger',
        'utils.helpers',
        'UI.MainWindow',  # Image_Renaming_Application
        'Core.Logger',
        'Core.Config',
        'Core.FileProcessor',
        'Core.Language',
        'Core.SortingAlgorithms',
        'WordToWord.ui.main_window',
        'WordToWord.core',
        'WordToWord.utils',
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
    icon=None,  # 可以指定图标文件路径，例如: 'icon.ico'
)
