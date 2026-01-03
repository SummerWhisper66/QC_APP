#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
主窗口界面
Main Window UI
"""

import os
import sys
from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                            QGridLayout, QLabel, QLineEdit, QPushButton, 
                            QComboBox, QProgressBar, QTextEdit, QGroupBox,
                            QSpinBox, QCheckBox, QListWidget, QFileDialog,
                            QSplitter, QFrame)
from PyQt5.QtCore import Qt, QThread, pyqtSignal, QTimer
from PyQt5.QtGui import QPixmap, QPalette, QBrush, QFont, QIcon

# 导入核心模块
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
from Core.FileProcessor import FileProcessor
from Core.SortingAlgorithms import SortingAlgorithms, SortType
from Core.Config import Config
from Core.Logger import Logger
from Core.Language import LanguageManager
from UI.MessageBox import MessageBox
from UI.ProgressDialog import ProgressDialog
from UI.PreviewDialog import PreviewDialog
from UI.HelpDialog import HelpDialog
from UI.Styles import AppStyles

class ProcessingThread(QThread):
    """文件处理线程"""
    
    def __init__(self, file_processor, input_folder, output_folder, 
                 sort_type, prefix, start_number, copy_files, reverse_sort=False):
        super().__init__()
        self.file_processor = file_processor
        self.input_folder = input_folder
        self.output_folder = output_folder
        self.sort_type = sort_type
        self.prefix = prefix
        self.start_number = start_number
        self.copy_files = copy_files
        self.reverse_sort = reverse_sort
    
    def run(self):
        """运行文件处理"""
        self.file_processor.renameFiles(
            self.input_folder, self.output_folder,
            self.sort_type, self.prefix, 
            self.start_number, self.copy_files, self.reverse_sort
        )

class MainWindow(QMainWindow):
    """主窗口类"""
    
    def __init__(self):
        super().__init__()
        self.logger = Logger("MainWindow")
        self.config = Config()
        self.language_manager = LanguageManager()
        self.file_processor = FileProcessor()
        self.sorting_algorithms = SortingAlgorithms()
        self.processing_thread = None
        
        # 从配置文件加载语言设置
        saved_language = self.config.getCurrentLanguage()
        self.language_manager.setLanguage(saved_language)
        
        self.initUI()
        self.connectSignals()
        self.loadSettings()
        
    def initUI(self):
        """初始化用户界面"""
        # 设置窗口属性
        self.setWindowTitle("图片重命名应用程序 v1.0.12")
        self.setMinimumSize(900, 700)
        
        # 设置窗口图标
        icon_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 
                                'icon', '白猫.png')
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))
        
        # 创建中央窗口部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # 设置背景图片
        self.setBackgroundImage()
        
        # 创建主布局
        main_layout = QVBoxLayout(central_widget)
        main_layout.setSpacing(8)  # 减少组件间距
        main_layout.setContentsMargins(20, 20, 20, 5)  # 减少底部边距
        
        # 创建标题
        self.createTitleLabel(main_layout)
        
        # 创建语言选择区域
        self.createLanguageSection(main_layout)
        
        # 创建输入输出区域
        self.createPathSection(main_layout)
        
        # 创建排序设置区域
        self.createSortingSection(main_layout)
        
        # 创建重命名设置区域
        self.createRenamingSection(main_layout)
        
        # 创建进度区域
        self.createProgressSection(main_layout)
        
        # 创建按钮区域
        self.createButtonSection(main_layout)
        
        # 添加小间距，然后紧接着添加版权信息
        main_layout.addSpacing(5)  # 只添加小间距，不使用弹性空间
        
        # 创建版权信息区域
        self.createCopyrightSection(main_layout)
        
        # 创建状态栏
        status_bar = self.statusBar()
        status_bar.setStyleSheet(AppStyles.getStatusBarStyle())
        status_bar.setFixedHeight(25)  # 设置固定高度，减少状态栏占用空间
        status_bar.showMessage("就绪")
        
    def setBackgroundImage(self):
        """设置背景图片"""
        try:
            bg_image_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 
                                        'BackgroundImage', '00104-3800020269.png')
            if os.path.exists(bg_image_path):
                # 使用样式表设置背景图片
                self.setStyleSheet(f"""
                    QMainWindow {{
                        background-image: url({bg_image_path.replace(chr(92), '/')});
                        background-repeat: no-repeat;
                        background-position: center;
                        background-attachment: fixed;
                    }}
                """)
            else:
                self.logger.warning(f"背景图片文件不存在: {bg_image_path}")
        except Exception as e:
            self.logger.warning(f"设置背景图片失败: {str(e)}")
    
    def createTitleLabel(self, layout):
        """创建标题标签"""
        # 创建一个水平布局来居中标题
        title_layout = QHBoxLayout()
        title_layout.addStretch()
        
        self.title_label = QLabel()
        self.title_label.setAlignment(Qt.AlignCenter)
        self.title_label.setFixedSize(320, 50)
        self.title_label.setStyleSheet(AppStyles.getCompactTitleLabelStyle())
        
        title_layout.addWidget(self.title_label)
        title_layout.addStretch()
        
        layout.addLayout(title_layout)
    
    def createLanguageSection(self, layout):
        """创建语言选择区域"""
        # 创建语言选择的水平布局
        language_layout = QHBoxLayout()
        language_layout.setSpacing(10)
        language_layout.setContentsMargins(20, 5, 20, 5)
        
        # 添加左侧弹性空间，实现居中
        language_layout.addStretch()
        
        # 语言标签
        self.language_label = QLabel()
        self.language_label.setStyleSheet(AppStyles.getLabelStyle())
        language_layout.addWidget(self.language_label)
        
        # 语言选择下拉框
        self.language_combo = QComboBox()
        self.language_combo.setFixedWidth(100)
        self.language_combo.setStyleSheet(AppStyles.getComboBoxStyle())
        
        # 添加语言选项
        self.language_combo.addItem("中文", "zh_CN")
        self.language_combo.addItem("English", "en_US")
        
        # 设置当前语言
        current_lang = self.language_manager.getCurrentLanguage()
        if current_lang == "en_US":
            self.language_combo.setCurrentIndex(1)
        else:
            self.language_combo.setCurrentIndex(0)
        
        language_layout.addWidget(self.language_combo)
        
        # 添加右侧弹性空间，实现居中
        language_layout.addStretch()
        
        layout.addLayout(language_layout)
    
    def createPathSection(self, layout):
        """创建路径设置区域"""
        self.path_group = QGroupBox("文件夹设置")
        self.path_group.setStyleSheet(AppStyles.getGroupBoxStyle())
        path_layout = QGridLayout(self.path_group)
        
        # 输入文件夹
        self.input_label = QLabel("输入文件夹:")
        self.input_label.setStyleSheet(AppStyles.getLabelStyle())
        path_layout.addWidget(self.input_label, 0, 0)
        
        self.input_folder_edit = QLineEdit()
        self.input_folder_edit.setPlaceholderText("选择包含图片的文件夹...")
        self.input_folder_edit.setStyleSheet(AppStyles.getLineEditStyle())
        path_layout.addWidget(self.input_folder_edit, 0, 1)
        
        self.input_browse_btn = QPushButton("浏览")
        self.input_browse_btn.setFixedWidth(80)
        self.input_browse_btn.setStyleSheet(AppStyles.getButtonStyle())
        path_layout.addWidget(self.input_browse_btn, 0, 2)
        
        # 输出文件夹
        self.output_label = QLabel("输出文件夹:")
        self.output_label.setStyleSheet(AppStyles.getLabelStyle())
        path_layout.addWidget(self.output_label, 1, 0)
        
        self.output_folder_edit = QLineEdit()
        self.output_folder_edit.setPlaceholderText("选择输出文件夹...")
        self.output_folder_edit.setStyleSheet(AppStyles.getLineEditStyle())
        path_layout.addWidget(self.output_folder_edit, 1, 1)
        
        self.output_browse_btn = QPushButton("浏览")
        self.output_browse_btn.setFixedWidth(80)
        self.output_browse_btn.setStyleSheet(AppStyles.getButtonStyle())
        path_layout.addWidget(self.output_browse_btn, 1, 2)
        
        layout.addWidget(self.path_group)
    
    def createSortingSection(self, layout):
        """创建排序设置区域"""
        self.sort_group = QGroupBox("排序设置")
        self.sort_group.setStyleSheet(AppStyles.getGroupBoxStyle())
        sort_layout = QHBoxLayout(self.sort_group)
        
        # 排序方式
        self.sort_label = QLabel("排序方式:")
        self.sort_label.setStyleSheet(AppStyles.getLabelStyle())
        sort_layout.addWidget(self.sort_label)
        
        self.sort_combo = QComboBox()
        self.sort_combo.setStyleSheet(AppStyles.getComboBoxStyle())
        for sort_type in self.sorting_algorithms.getSortTypes():
            self.sort_combo.addItem(sort_type.value, sort_type)
        sort_layout.addWidget(self.sort_combo)
        
        # 逆序排序
        self.reverse_checkbox = QCheckBox("逆序排序")
        self.reverse_checkbox.setStyleSheet(AppStyles.getCheckBoxStyle())
        sort_layout.addWidget(self.reverse_checkbox)
        
        # 预览按钮
        self.preview_btn = QPushButton("预览排序")
        self.preview_btn.setFixedWidth(100)
        self.preview_btn.setStyleSheet(AppStyles.getButtonStyle())
        sort_layout.addWidget(self.preview_btn)
        
        # Help按钮
        self.help_btn = QPushButton("Help")
        self.help_btn.setFixedWidth(60)
        self.help_btn.setStyleSheet(AppStyles.getButtonStyle())
        sort_layout.addWidget(self.help_btn)
        
        sort_layout.addStretch()
        layout.addWidget(self.sort_group)
    
    def createRenamingSection(self, layout):
        """创建重命名设置区域"""
        self.rename_group = QGroupBox("重命名设置")
        self.rename_group.setStyleSheet(AppStyles.getGroupBoxStyle())
        rename_layout = QHBoxLayout(self.rename_group)  # 改为单行水平布局
        
        # 文件名前缀
        self.prefix_label = QLabel("文件名前缀:")
        self.prefix_label.setStyleSheet(AppStyles.getLabelStyle())
        rename_layout.addWidget(self.prefix_label)
        
        self.prefix_edit = QLineEdit("Image")
        self.prefix_edit.setFixedWidth(100)
        self.prefix_edit.setStyleSheet(AppStyles.getLineEditStyle())
        rename_layout.addWidget(self.prefix_edit)
        
        # 添加间距
        rename_layout.addSpacing(15)
        
        # 起始编号
        self.start_label = QLabel("起始编号:")
        self.start_label.setStyleSheet(AppStyles.getLabelStyle())
        rename_layout.addWidget(self.start_label)
        
        self.start_number_spin = QSpinBox()
        self.start_number_spin.setRange(1, 9999)
        self.start_number_spin.setValue(1)
        self.start_number_spin.setFixedWidth(80)
        self.start_number_spin.setStyleSheet(AppStyles.getSpinBoxStyle())
        rename_layout.addWidget(self.start_number_spin)
        
        # 添加间距
        rename_layout.addSpacing(20)
        
        # 复制选项
        self.copy_checkbox = QCheckBox("复制文件（取消选中则移动文件）")
        self.copy_checkbox.setChecked(True)
        self.copy_checkbox.setStyleSheet(AppStyles.getCheckBoxStyle())
        rename_layout.addWidget(self.copy_checkbox)
        
        # 添加弹性空间，将所有控件推向左侧
        rename_layout.addStretch()
        
        layout.addWidget(self.rename_group)
    
    def createProgressSection(self, layout):
        """创建进度区域"""
        self.progress_group = QGroupBox("处理进度")
        self.progress_group.setStyleSheet(AppStyles.getGroupBoxStyle())
        progress_layout = QVBoxLayout(self.progress_group)
        progress_layout.setSpacing(5)  # 减少内部间距
        progress_layout.setContentsMargins(10, 8, 10, 8)  # 减少内边距
        
        # 进度条布局 - 调整为3/4长度
        progress_bar_layout = QHBoxLayout()
        progress_bar_layout.addStretch(1)  # 左侧1/8空间
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setStyleSheet(AppStyles.getProgressBarStyle())
        progress_bar_layout.addWidget(self.progress_bar, 3)  # 中间3/4空间
        
        progress_bar_layout.addStretch(1)  # 右侧1/8空间
        progress_layout.addLayout(progress_bar_layout)
        
        # 状态标签布局 - 与进度条相同长度
        status_layout = QHBoxLayout()
        status_layout.addStretch(1)  # 左侧1/8空间
        
        self.status_label = QLabel("就绪")
        self.status_label.setAlignment(Qt.AlignCenter)
        self.status_label.setFixedHeight(30)  # 减少状态标签高度
        self.status_label.setStyleSheet(AppStyles.getCompactStatusLabelStyle())
        status_layout.addWidget(self.status_label, 3)  # 中间3/4空间，与进度条相同
        
        status_layout.addStretch(1)  # 右侧1/8空间
        progress_layout.addLayout(status_layout)
        
        layout.addWidget(self.progress_group)
    
    def createButtonSection(self, layout):
        """创建按钮区域"""
        button_layout = QHBoxLayout()
        button_layout.setContentsMargins(0, 5, 0, 5)  # 减少上下边距
        button_layout.addStretch()
        
        # 开始处理按钮
        self.start_btn = QPushButton("开始重命名")
        self.start_btn.setFixedSize(120, 35)  # 减少按钮高度
        self.start_btn.setStyleSheet(AppStyles.getSuccessButtonStyle())
        button_layout.addWidget(self.start_btn)
        
        # 停止处理按钮
        self.stop_btn = QPushButton("停止处理")
        self.stop_btn.setFixedSize(120, 35)  # 减少按钮高度
        self.stop_btn.setEnabled(False)
        self.stop_btn.setStyleSheet(AppStyles.getDangerButtonStyle())
        button_layout.addWidget(self.stop_btn)
        
        button_layout.addStretch()
        layout.addLayout(button_layout)
    
    def createCopyrightSection(self, layout):
        """创建版权信息区域"""
        # 创建版权信息水平布局，让版权信息左对齐
        copyright_layout = QHBoxLayout()
        copyright_layout.setContentsMargins(0, 0, 0, 0)  # 移除布局边距
        copyright_layout.setSpacing(0)  # 移除间距
        
        self.copyright_label = QLabel("Copyright: MiemieY咩咩羊 | 2025.06.24")
        self.copyright_label.setAlignment(Qt.AlignLeft)
        self.copyright_label.setFixedHeight(15)  # 设置固定高度，减少占用空间
        self.copyright_label.setStyleSheet(AppStyles.getCopyrightLabelStyle())
        
        copyright_layout.addWidget(self.copyright_label)
        copyright_layout.addStretch()  # 添加弹性空间，将版权信息推到左侧
        
        layout.addLayout(copyright_layout)
    
    def connectSignals(self):
        """连接信号和槽"""
        # 按钮信号
        self.input_browse_btn.clicked.connect(self.browseInputFolder)
        self.output_browse_btn.clicked.connect(self.browseOutputFolder)
        self.preview_btn.clicked.connect(self.showPreviewDialog)
        self.help_btn.clicked.connect(self.showHelpDialog)
        self.start_btn.clicked.connect(self.startProcessing)
        self.stop_btn.clicked.connect(self.stopProcessing)
        
        # 文本框信号
        self.input_folder_edit.textChanged.connect(self.onInputFolderChanged)
        self.output_folder_edit.textChanged.connect(self.onOutputFolderChanged)
        
        # 文件处理器信号
        self.file_processor.progressUpdated.connect(self.updateProgress)
        self.file_processor.statusUpdated.connect(self.updateStatus)
        self.file_processor.processingCompleted.connect(self.onProcessingCompleted)
        
        # 语言选择器信号
        self.language_combo.currentTextChanged.connect(self.onLanguageChanged)
        
        # 初始化UI文本
        self.updateUITexts()
    
    def onLanguageChanged(self):
        """语言切换处理"""
        current_data = self.language_combo.currentData()
        if current_data and current_data != self.language_manager.getCurrentLanguage():
            self.language_manager.setLanguage(current_data)
            self.config.setCurrentLanguage(current_data)
            self.updateUITexts()
    
    def updateUITexts(self):
        """更新UI界面的所有文本"""
        # 更新窗口标题
        version = "v1.0.16"
        self.setWindowTitle(f"{self.language_manager.getText('window_title')} {version}")
        
        # 更新主标题
        self.title_label.setText(self.language_manager.getText("app_title"))
        
        # 更新语言标签
        self.language_label.setText(self.language_manager.getText("language_label"))
        
        # 更新分组框标题
        self.path_group.setTitle(self.language_manager.getText("folder_settings"))
        self.sort_group.setTitle(self.language_manager.getText("sort_settings"))
        self.rename_group.setTitle(self.language_manager.getText("rename_settings"))
        self.progress_group.setTitle(self.language_manager.getText("process_progress"))
        
        # 更新标签文本
        self.input_label.setText(self.language_manager.getText("input_folder"))
        self.output_label.setText(self.language_manager.getText("output_folder"))
        self.sort_label.setText(self.language_manager.getText("sort_method"))
        self.prefix_label.setText(self.language_manager.getText("file_prefix"))
        self.start_label.setText(self.language_manager.getText("start_number"))
        
        # 更新按钮文本
        self.input_browse_btn.setText(self.language_manager.getText("browse"))
        self.output_browse_btn.setText(self.language_manager.getText("browse"))
        self.preview_btn.setText(self.language_manager.getText("preview_sort"))
        self.help_btn.setText(self.language_manager.getText("help"))
        self.start_btn.setText(self.language_manager.getText("start_rename"))
        self.stop_btn.setText(self.language_manager.getText("stop_process"))
        
        # 更新占位符文本
        self.input_folder_edit.setPlaceholderText(self.language_manager.getText("input_placeholder"))
        self.output_folder_edit.setPlaceholderText(self.language_manager.getText("output_placeholder"))
        
        # 更新复选框文本
        self.reverse_checkbox.setText(self.language_manager.getText("reverse_sort"))
        
        # 更新复制选项文本（根据当前状态）
        input_folder = self.input_folder_edit.text().strip()
        output_folder = self.output_folder_edit.text().strip()
        if input_folder and output_folder and input_folder == output_folder:
            self.copy_checkbox.setText(self.language_manager.getText("inplace_rename"))
        else:
            self.copy_checkbox.setText(self.language_manager.getText("copy_files"))
        
        # 更新排序方式下拉框
        self.updateSortComboBox()
        
        # 更新状态文本
        self.status_label.setText(self.language_manager.getText("ready"))
        self.statusBar().showMessage(self.language_manager.getText("ready"))
        
        # 更新版权信息
        self.copyright_label.setText(self.language_manager.getText("copyright"))
    
    def updateSortComboBox(self):
        """更新排序方式下拉框的文本"""
        current_data = self.sort_combo.currentData()
        self.sort_combo.clear()
        
        # 获取翻译后的排序方式
        sort_translations = self.language_manager.getSortTypeTranslations()
        for sort_type in self.sorting_algorithms.getSortTypes():
            translated_text = sort_translations.get(sort_type.name, sort_type.value)
            self.sort_combo.addItem(translated_text, sort_type)
        
        # 恢复之前的选择
        if current_data:
            for i in range(self.sort_combo.count()):
                if self.sort_combo.itemData(i) == current_data:
                    self.sort_combo.setCurrentIndex(i)
                    break
    
    def browseInputFolder(self):
        """浏览输入文件夹"""
        folder = QFileDialog.getExistingDirectory(
            self, self.language_manager.getText("select_input_folder_title"), 
            self.config.get("paths.last_input_folder", "")
        )
        if folder:
            self.input_folder_edit.setText(folder)
    
    def browseOutputFolder(self):
        """浏览输出文件夹"""
        folder = QFileDialog.getExistingDirectory(
            self, self.language_manager.getText("select_output_folder_title"), 
            self.config.get("paths.last_output_folder", "")
        )
        if folder:
            self.output_folder_edit.setText(folder)
    
    def onInputFolderChanged(self):
        """输入文件夹改变时的处理"""
        self.updateFolderStatus()
    
    def onOutputFolderChanged(self):
        """输出文件夹改变时的处理"""
        self.updateFolderStatus()
    
    def updateFolderStatus(self):
        """更新文件夹状态提示"""
        input_folder = self.input_folder_edit.text().strip()
        output_folder = self.output_folder_edit.text().strip()
        
        if input_folder and output_folder and input_folder == output_folder:
            # 如果输入输出文件夹相同，在复制文件复选框上显示提示
            self.copy_checkbox.setText(self.language_manager.getText("inplace_rename"))
            self.copy_checkbox.setChecked(False)
            self.copy_checkbox.setEnabled(False)
        else:
            # 恢复正常模式
            self.copy_checkbox.setText(self.language_manager.getText("copy_files"))
            self.copy_checkbox.setEnabled(True)
    
    def showPreviewDialog(self):
        """显示预览对话框"""
        try:
            # 验证输入
            input_folder = self.input_folder_edit.text().strip()
            output_folder = self.output_folder_edit.text().strip()
            
            if not input_folder:
                MessageBox.warning(self, self.language_manager.getText("warning"), 
                                 self.language_manager.getText("select_input_folder"))
                return
            
            if not output_folder:
                MessageBox.warning(self, self.language_manager.getText("warning"), 
                                 self.language_manager.getText("select_output_folder"))
                return
            
            if not os.path.exists(input_folder):
                MessageBox.error(self, self.language_manager.getText("error"), 
                               self.language_manager.getText("input_folder_not_exist"))
                return
            
            # 获取处理参数
            sort_type = self.sort_combo.currentData()
            if not sort_type:
                MessageBox.warning(self, self.language_manager.getText("warning"), 
                                 self.language_manager.getText("select_sort_method"))
                return
                
            prefix = self.prefix_edit.text().strip() or "Image"
            start_number = self.start_number_spin.value()
            copy_files = self.copy_checkbox.isChecked()
            reverse_sort = self.reverse_checkbox.isChecked()
            
            # 如果输入文件夹和输出文件夹相同，则强制使用移动模式（原地重命名）
            if input_folder == output_folder:
                copy_files = False
            
            # 检查是否有图片文件
            image_files = self.file_processor.getImageFiles(input_folder)
            if not image_files:
                MessageBox.warning(self, self.language_manager.getText("warning"), 
                                 self.language_manager.getText("no_image_files"))
                return
            
            # 获取预览数据
            preview_list = self.file_processor.getFilePreview(
                input_folder, sort_type, prefix, start_number, 10, reverse_sort
            )
            
            # 显示预览对话框
            confirmed = PreviewDialog.showPreviewDialog(
                self, input_folder, output_folder, sort_type,
                prefix, start_number, copy_files, 
                preview_list, len(image_files)
            )
            
            # 如果用户确认，直接开始处理
            if confirmed:
                self.executeProcessing(input_folder, output_folder, sort_type, 
                                     prefix, start_number, copy_files, reverse_sort)
                
        except Exception as e:
            self.logger.error(f"显示预览对话框失败: {str(e)}")
            MessageBox.error(self, self.language_manager.getText("error_title"), 
                           f"{self.language_manager.getText('preview_failed')} {str(e)}")
    
    def executeProcessing(self, input_folder, output_folder, sort_type, 
                         prefix, start_number, copy_files, reverse_sort=False):
        """执行文件处理"""
        try:
            # 保存路径配置
            self.config.updateLastPaths(input_folder, output_folder)
            
            # 启动处理线程
            self.processing_thread = ProcessingThread(
                self.file_processor, input_folder, output_folder,
                sort_type, prefix, start_number, copy_files, reverse_sort
            )
            self.processing_thread.start()
            
            # 更新UI状态
            self.start_btn.setEnabled(False)
            self.stop_btn.setEnabled(True)
            self.progress_bar.setValue(0)
            self.status_label.setText(self.language_manager.getText("processing"))
            
        except Exception as e:
            self.logger.error(f"启动处理失败: {str(e)}")
            MessageBox.error(self, self.language_manager.getText("error_title"), 
                           f"{self.language_manager.getText('processing_failed')} {str(e)}")
    
    def showHelpDialog(self):
        """显示帮助对话框"""
        try:
            HelpDialog.showHelpDialog(self)
        except Exception as e:
            self.logger.error(f"显示帮助对话框失败: {str(e)}")
            MessageBox.error(self, self.language_manager.getText("error_title"), 
                           f"{self.language_manager.getText('help_failed')} {str(e)}")
    
    def startProcessing(self):
        """开始处理文件 - 先显示预览对话框"""
        self.showPreviewDialog()
    
    def stopProcessing(self):
        """停止处理"""
        if self.processing_thread and self.processing_thread.isRunning():
            self.file_processor.stopProcessing()
            self.processing_thread.quit()
            self.processing_thread.wait()
        
        self.start_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)
        self.status_label.setText(self.language_manager.getText("process_stopped"))
    
    def updateProgress(self, value):
        """更新进度条"""
        self.progress_bar.setValue(value)
    
    def updateStatus(self, message):
        """更新状态"""
        self.status_label.setText(message)
        self.statusBar().showMessage(message)
    
    def onProcessingCompleted(self, success, message):
        """处理完成回调"""
        self.start_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)
        
        if success:
            MessageBox.information(self, self.language_manager.getText("completed_title"), message)
        else:
            MessageBox.error(self, self.language_manager.getText("error_title"), message)
    
    def loadSettings(self):
        """加载设置"""
        try:
            # 加载窗口大小
            ui_config = self.config.getUIConfig()
            width = ui_config.get('window_width', 900)
            height = ui_config.get('window_height', 700)
            self.resize(width, height)
            
            # 重置路径设置 - 每次启动时都从空白开始
            self.input_folder_edit.setText('')
            self.output_folder_edit.setText('')
            
            # 加载处理设置
            processing_config = self.config.getProcessingConfig()
            self.prefix_edit.setText(processing_config.get('default_prefix', 'Image'))
            self.start_number_spin.setValue(processing_config.get('default_start_number', 1))
            self.copy_checkbox.setChecked(processing_config.get('default_copy_files', True))
            
            # 加载排序设置
            sorting_config = self.config.getSortingConfig()
            default_sort = sorting_config.get('default_sort_type', 'BY_NATURAL_NAME')
            for i in range(self.sort_combo.count()):
                if self.sort_combo.itemData(i).name == default_sort:
                    self.sort_combo.setCurrentIndex(i)
                    break
            
            # 加载逆序排序设置
            default_reverse = sorting_config.get('default_reverse', False)
            self.reverse_checkbox.setChecked(default_reverse)
            
        except Exception as e:
            self.logger.error(f"加载设置失败: {str(e)}")
    
    def closeEvent(self, event):
        """窗口关闭事件"""
        try:
            # 保存窗口大小
            self.config.updateWindowSize(self.width(), self.height())
            
            # 停止处理线程
            if self.processing_thread and self.processing_thread.isRunning():
                self.file_processor.stopProcessing()
                self.processing_thread.quit()
                self.processing_thread.wait()
            
            self.logger.info("应用程序关闭")
            event.accept()
            
        except Exception as e:
            self.logger.error(f"关闭应用程序时出错: {str(e)}")
            event.accept()