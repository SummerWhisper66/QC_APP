import sys
import os
from PyQt5.QtWidgets import (QApplication, QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLineEdit, QLabel,
                             QFileDialog, QProgressBar, QSpinBox, QFormLayout, QDoubleSpinBox, QCheckBox, QComboBox, QMessageBox)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPixmap, QIcon, QPainter
from PIL import Image # <-- Import Image from PIL
# Import from core module using relative import, including status codes
from .core import (Worker, load_config, CONFIG_FILE,
                   CONFIG_LOAD_SUCCESS, CONFIG_LOAD_NOT_FOUND, CONFIG_LOAD_DECODE_ERROR)
# 导入日志模块
from .logger_config import get_logger

# 获取日志记录器
logger = get_logger()


def _is_subpath(path, folder):
    """判断 path 是否位于 folder 内（避免 startswith 把 out2 误判为 out 的子路径）"""
    try:
        return os.path.commonpath([os.path.abspath(path), os.path.abspath(folder)]) == os.path.abspath(folder)
    except ValueError:
        return False

class FolderScanner:
    """统一的文件夹扫描类，一次扫描收集所有需要的信息，避免重复扫描"""
    
    def __init__(self, root_folder, output_folder, compress_path, supported_formats, progress_callback=None):
        self.root_folder = root_folder
        self.output_folder = output_folder
        self.compress_path = compress_path
        self.supported_formats = tuple(supported_formats)
        self.progress_callback = progress_callback  # 新增：进度回调函数
        
        # 扫描结果
        self.images_by_dir = {}
        self.total_images = 0
        self.folders_with_images = {}
        self.has_smaller_images = False
        self.needs_resizing = False
        
    def scan_once(self, target_width=0, target_height=0):
        """一次性扫描，收集所有需要的信息"""
        logger.info(f"开始统一扫描文件夹: {self.root_folder}")
        
        if self.progress_callback:
            self.progress_callback("正在统计文件夹数量...")
        
        # 先统计总目录数用于进度计算
        total_dirs = sum(1 for _, _, _ in os.walk(self.root_folder))
        processed_dirs = 0
        
        try:
            for dirpath, dirnames, filenames in os.walk(self.root_folder):
                processed_dirs += 1
                
                # 更新进度
                if self.progress_callback and total_dirs > 0:
                    progress_percent = int((processed_dirs / total_dirs) * 100)
                    current_dir_name = os.path.basename(dirpath) or "根目录"
                    self.progress_callback(f"正在扫描: {current_dir_name} ({progress_percent}%)")
                
                # 跳过输出文件夹
                abs_output_folder = os.path.abspath(self.output_folder)
                if _is_subpath(dirpath, abs_output_folder):
                    continue
                    
                # 跳过压缩文件夹（如果与输入和输出路径都不同）
                if self.compress_path:
                    abs_compress_path = os.path.abspath(self.compress_path)
                    abs_root_folder = os.path.abspath(self.root_folder)
                    if (_is_subpath(dirpath, abs_compress_path) and 
                        abs_compress_path != abs_output_folder and 
                        abs_compress_path != abs_root_folder):
                        continue

                # 统计当前目录的图片
                image_count = 0
                for filename in filenames:
                    if filename.lower().endswith(self.supported_formats):
                        image_path = os.path.join(dirpath, filename)
                        image_count += 1
                        self.total_images += 1
                        
                        # 检查图片尺寸（如果提供了目标尺寸）
                        if target_width > 0 and target_height > 0:
                            try:
                                with Image.open(image_path) as img:
                                    width, height = img.size
                                    if width < target_width or height < target_height:
                                        self.has_smaller_images = True
                                    if width > target_width and height > target_height:
                                        self.needs_resizing = True
                            except Exception:
                                continue

                # 记录目录信息
                if image_count > 0:
                    try:
                        relative_dir = os.path.relpath(dirpath, self.root_folder)
                        dir_key = relative_dir if relative_dir != '.' else os.path.basename(self.root_folder)
                        
                        if '..' in dir_key:
                            dir_key = os.path.basename(dirpath)

                        # 按目录记录图片数量
                        if dir_key not in self.images_by_dir:
                            self.images_by_dir[dir_key] = 0
                        self.images_by_dir[dir_key] += image_count
                        
                        # 记录文件夹结构信息
                        self.folders_with_images[dir_key] = {
                            'path': dirpath,
                            'image_count': image_count,
                            'is_root': relative_dir == '.'
                        }
                    except ValueError:
                        logger.warning(f"跳过可能不在根文件夹下的目录: {dirpath}")
                        continue

        except Exception as e:
            logger.error(f"统一扫描时出错: {e}")
            
        # 完成进度
        if self.progress_callback:
            self.progress_callback(f"扫描完成！共找到 {self.total_images} 张图片")
            
        logger.info(f"扫描完成，共找到 {self.total_images} 张图片在 {len(self.folders_with_images)} 个目录中")
        
    def get_problematic_dirs_for_table_size(self, rows, cols):
        """检查表格大小是否足够"""
        user_table_cells = rows * cols
        if user_table_cells <= 0:
            return []
            
        problematic_dirs = []
        for dir_key, num_images in self.images_by_dir.items():
            if user_table_cells < num_images:
                problematic_dirs.append({
                    "dir_key": dir_key,
                    "rows_set": rows,
                    "cols_set": cols,
                    "cells_available": user_table_cells,
                    "images_found": num_images
                })
        return problematic_dirs

# Load configuration and get status code
config, config_load_status = load_config()

# Determine the directory containing ui.py
UI_DIR = os.path.dirname(os.path.abspath(__file__))
# Icon folder is in the same directory as ui.py (ImageToWord/icon/)
ICON_PATH = os.path.join(UI_DIR, 'icon', 'cherry.png')
# Background path will be constructed dynamically from config inside the class


# LANG dictionary is now loaded from config

class ImportingPicturesIntoWordApp(QWidget):
    def __init__(self):
        super().__init__()
        logger.info("启动ImageToWord应用程序界面")
        # Use the globally loaded config
        self.config = config
        self.current_language = "zh" # Default language
        logger.info(f"设置默认语言: {self.current_language}")
        # Store the status code for later use
        self.config_load_status = config_load_status

        # !! Removed QMessageBox calls from here !!

        # 设置窗口标题和大小 - Use self.config
        self.setWindowTitle(self.config['LANG'][self.current_language]["title"])
        self.resize(550, 450)
        # Try to load icon using the absolute path
        if os.path.exists(ICON_PATH):
            self.setWindowIcon(QIcon(ICON_PATH))
            logger.info(f"图标加载成功: {ICON_PATH}")
        else:
            logger.warning(f"无法找到窗口图标: {ICON_PATH}")
            # 图标不存在时弹出警告提示
            error_title = self.config.get('LANG', {}).get(self.current_language, {}).get('icon_error_title', '图标缺失')
            error_text = self.config.get('LANG', {}).get(self.current_language, {}).get('icon_error_text', 
                f"窗口图标不存在，请添加图标文件到正确位置。\n应位于: {ICON_PATH}")
            QMessageBox.warning(self, error_title, error_text)

        # Dynamically construct and load background image path from config
        relative_bg_path = self.config.get("background_image_path", "") # Get path from config
        if relative_bg_path:
            # Construct absolute path relative to the UI file's directory
            absolute_bg_path = os.path.join(UI_DIR, relative_bg_path)
            if os.path.exists(absolute_bg_path):
                self.background_pixmap = QPixmap(absolute_bg_path)
                logger.info(f"成功加载背景图片: {absolute_bg_path}")
            else:
                logger.warning(f"错误：无法找到配置文件中指定的背景图片: {absolute_bg_path}")
                self.background_pixmap = None # Set to None if file not found
        else:
            logger.warning("错误：配置文件中未找到 'background_image_path' 或路径为空。")
            self.background_pixmap = None # Set to None if key missing or empty

        # Show warning if background image failed to load
        if self.background_pixmap is None:
            # Ensure LANG keys exist before accessing them
            error_title = self.config.get('LANG', {}).get(self.current_language, {}).get('bg_image_error_title', 'Background Image Error')
            error_text = self.config.get('LANG', {}).get(self.current_language, {}).get('bg_image_error_text', 'Failed to load background image.')
            QMessageBox.warning(self, error_title, error_text)

        # 选择语言 - Use self.config
        self.language_label = QLabel(self.config['LANG'][self.current_language]["language"])
        self.language_selector = QComboBox(self)
        self.language_selector.addItems(["中文", "English"])
        self.language_selector.currentIndexChanged.connect(self.change_language)

        # 文件夹路径输入部分 - Use self.config
        self.folder_input_layout = QHBoxLayout()
        self.folder_input_label = QLabel(self.config['LANG'][self.current_language]["folder_input_label"])
        self.folder_input_line = QLineEdit(self)
        self.folder_input_line.setPlaceholderText(self.config['LANG'][self.current_language]["folder_input_line"])
        self.folder_input_button = QPushButton(self.config['LANG'][self.current_language]["browse"], self)
        self.folder_input_button.clicked.connect(self.select_folder)
        self.folder_input_layout.addWidget(self.folder_input_label)
        self.folder_input_layout.addWidget(self.folder_input_line)
        self.folder_input_layout.addWidget(self.folder_input_button)

        # 输出文件夹路径输入部分 - Use self.config
        self.output_layout = QHBoxLayout()
        self.output_label = QLabel(self.config['LANG'][self.current_language]["output_label"])
        self.output_line = QLineEdit(self)
        self.output_line.setPlaceholderText(self.config['LANG'][self.current_language]["output_line"])
        self.output_button = QPushButton(self.config['LANG'][self.current_language]["browse"], self)
        self.output_button.clicked.connect(self.select_output_folder)
        self.output_layout.addWidget(self.output_label)
        self.output_layout.addWidget(self.output_line)
        self.output_layout.addWidget(self.output_button)

        # 压缩图片保存路径输入部分 - Use self.config
        self.compress_layout = QHBoxLayout()
        self.compress_label = QLabel(self.config['LANG'][self.current_language]["compressed_path"])
        self.compress_line = QLineEdit(self)
        self.compress_line.setPlaceholderText(self.config['LANG'][self.current_language]["compress_line"])
        self.compress_button = QPushButton(self.config['LANG'][self.current_language]["browse"], self)
        self.compress_button.clicked.connect(self.select_compress_folder)
        self.compress_layout.addWidget(self.compress_label)
        self.compress_layout.addWidget(self.compress_line)
        self.compress_layout.addWidget(self.compress_button)
        self.compress_label.setEnabled(False)
        self.compress_line.setEnabled(False)
        self.compress_button.setEnabled(False)

        # 启用/禁用压缩路径选择功能 - Use self.config
        self.enable_compress_checkbox = QCheckBox(self.config['LANG'][self.current_language]["use_compressed_path"], self)
        self.enable_compress_checkbox.stateChanged.connect(self.toggle_compress_path)

        # 表格行列输入 - Use self.config
        self.table_layout = QFormLayout()
        self.rows_input_label = QLabel(self.config['LANG'][self.current_language]["rows_input_label"])
        self.rows_input = QSpinBox(self)
        self.rows_input.setRange(1, 10000) # 增加最大行数
        self.rows_input.setValue(self.config.get("default_rows", 60))  # 从配置加载默认行数
        self.cols_input_label = QLabel(self.config['LANG'][self.current_language]["cols_input_label"])
        self.cols_input = QSpinBox(self)
        self.cols_input.setRange(1, 100) # 增加最大列数
        self.cols_input.setValue(self.config.get("default_cols", 2))  # 从配置加载默认列数
        self.table_layout.addRow(self.rows_input_label, self.rows_input)
        self.table_layout.addRow(self.cols_input_label, self.cols_input)

        # 图片输出尺寸 - Use self.config
        self.size_layout = QFormLayout()
        self.new_width_input_label = QLabel(self.config['LANG'][self.current_language]["image_width"])
        self.new_width_input = QSpinBox(self)
        self.new_width_input.setRange(1, 10000) # 增加最大宽度
        self.new_width_input.setValue(self.config.get("default_width", 2000))  # 从配置加载默认图片宽度
        self.new_height_input_label = QLabel(self.config['LANG'][self.current_language]["image_height"])
        self.new_height_input = QSpinBox(self)
        self.new_height_input.setRange(1, 10000) # 增加最大高度
        self.new_height_input.setValue(self.config.get("default_height", 1500))  # 从配置加载默认图片高度
        self.size_layout.addRow(self.new_width_input_label, self.new_width_input)
        self.size_layout.addRow(self.new_height_input_label, self.new_height_input)

        # 输出的单元格图片大小 - Use self.config
        self.cell_size_layout = QFormLayout()
        self.cell_width_input_label = QLabel(self.config['LANG'][self.current_language]["cell_image_width"])
        self.cell_width_input = QDoubleSpinBox(self)
        self.cell_width_input.setRange(0.1, 100.0) # 设置范围
        self.cell_width_input.setDecimals(2) # 设置小数位数
        self.cell_width_input.setValue(self.config.get("default_cell_width", 7.51))  # 从配置加载默认单元格图片宽度
        self.cell_height_input_label = QLabel(self.config['LANG'][self.current_language]["cell_image_height"])
        self.cell_height_input = QDoubleSpinBox(self)
        self.cell_height_input.setRange(0.1, 100.0) # 设置范围
        self.cell_height_input.setDecimals(2) # 设置小数位数
        self.cell_height_input.setValue(self.config.get("default_cell_height", 5.64))  # 从配置加载默认单元格图片高度
        self.cell_size_layout.addRow(self.cell_width_input_label, self.cell_width_input)
        self.cell_size_layout.addRow(self.cell_height_input_label, self.cell_height_input)

        # 进度条
        self.progress_bar = QProgressBar(self)
        self.progress_bar.setRange(0, 100)
        self.progress_bar.setValue(0)

        # 状态标签 - 新增
        self.status_label = QLabel("就绪", self)
        self.status_label.setObjectName("statusLabel")
        self.status_label.setAlignment(Qt.AlignCenter)
        
        # 按钮布局
        self.button_layout = QHBoxLayout()

        # 开始按钮 - Use self.config
        self.start_button = QPushButton(self.config['LANG'][self.current_language]["start"], self)
        self.start_button.clicked.connect(self.start_processing)
        # 设置鼠标悬浮提示 - Use self.config
        self.start_button.setToolTip(self.config['LANG'][self.current_language]["start_button_SetToolTip"])
        self.start_button.setFixedSize(200, 30)
        
        # 取消按钮 - 新增
        self.cancel_button = QPushButton("取消", self)
        self.cancel_button.clicked.connect(self.cancel_processing)
        self.cancel_button.setFixedSize(100, 30)
        self.cancel_button.setEnabled(False)  # 初始状态禁用
        
        self.button_layout.addWidget(self.start_button)
        self.button_layout.addWidget(self.cancel_button)

        # 设置对象名称以便 CSS 选择器可以定位它们
        self.language_label.setObjectName("languageLabel")
        self.language_selector.setObjectName("languageSelector")
        # (稍后在 init_ui 中为 copyright_label 设置对象名称)

        # 加载样式表
        self.load_stylesheet()

        # UI组件 - Call init_ui here after all widgets are created
        self.init_ui() # Initialize the layout

    def load_stylesheet(self):
        """Loads the stylesheet from style.css."""
        style_path = os.path.join(UI_DIR, "style.css")
        if os.path.exists(style_path):
            try:
                with open(style_path, "r", encoding="utf-8") as f:
                    self.setStyleSheet(f.read())
                    print(f"成功加载样式表: {style_path}")
            except Exception as e:
                print(f"加载样式表时出错: {e}")
                # Optionally show a warning message to the user
                QMessageBox.warning(self, "样式表错误", f"无法加载样式表: {style_path}\n错误: {e}")
        else:
            print(f"警告: 样式表文件未找到: {style_path}")
            # Optionally show a warning message to the user
            # QMessageBox.warning(self, "样式表警告", f"样式表文件未找到: {style_path}")


    def check_config_and_warn(self):
        """Checks the config load status and shows warnings if necessary."""
        if self.config_load_status == CONFIG_LOAD_NOT_FOUND:
            QMessageBox.warning(
                self,
                "配置文件警告 (Configuration File Warning)", # Title includes English for clarity
                f"配置文件 {CONFIG_FILE} 未找到。\n将使用默认设置。\n\n(Configuration file {CONFIG_FILE} not found. Using default settings.)"
            )
        elif self.config_load_status == CONFIG_LOAD_DECODE_ERROR:
            QMessageBox.warning(
                self,
                "配置文件错误 (Configuration File Error)", # Title includes English for clarity
                f"配置文件 {CONFIG_FILE} 存在，但格式无效 (例如，JSON 语法错误)。\n将使用默认设置。\n\n(Configuration file {CONFIG_FILE} exists but has an invalid format (e.g., JSON syntax error). Using default settings.)"
            )

    def init_ui(self):
        # Main layout
        layout = QVBoxLayout()

        # Language selection layout (Centered)
        lang_layout = QHBoxLayout()
        lang_layout.addStretch() # Add stretch before
        lang_layout.addWidget(self.language_label)
        lang_layout.addWidget(self.language_selector)
        lang_layout.addStretch() # Add stretch after

        layout.addLayout(lang_layout) # Add language layout first

        # Add other UI elements
        layout.addLayout(self.folder_input_layout)
        layout.addLayout(self.output_layout)
        layout.addWidget(self.enable_compress_checkbox)
        layout.addLayout(self.compress_layout)
        layout.addLayout(self.table_layout)
        layout.addLayout(self.size_layout)
        layout.addLayout(self.cell_size_layout)
        # layout.addWidget(self.progress_bar) # Remove direct adding

        '''
        通过调节addStretch()括号里的值来调整进度条在这一行的占比。
        '''
        # Add progress bar layout (centered and potentially shorter)
        progress_bar_layout = QHBoxLayout()
        progress_bar_layout.addStretch(1) # Add stretch before with factor 1
        progress_bar_layout.addWidget(self.progress_bar, 4) # Add progress bar with factor 8 (wider still)
        progress_bar_layout.addStretch(1) # Add stretch after with factor 1
        # Optional: Set a maximum width for the progress bar itself if needed
        # self.progress_bar.setMaximumWidth(400) # Example: Max width 400 pixels
        layout.addLayout(progress_bar_layout) # Add the horizontal layout

        # Add status label (centered)
        status_layout = QHBoxLayout()
        status_layout.addStretch(1)
        status_layout.addWidget(self.status_label, 2)
        status_layout.addStretch(1)
        layout.addLayout(status_layout)

        # Add button layout (centered)
        button_layout_centered = QHBoxLayout()
        button_layout_centered.addStretch()
        button_layout_centered.addLayout(self.button_layout)
        button_layout_centered.addStretch()
        layout.addLayout(button_layout_centered)

        # Add copyright label at the bottom
        copyright_label = QLabel("Copyright: MiemieY | 2025.01.13", self)
        copyright_label.setObjectName("copyrightLabel") # Set object name for CSS
        # copyright_label.setStyleSheet("color: white; font-size: 10pt;") # Remove inline style, use CSS file
        copyright_label.setAlignment(Qt.AlignLeft | Qt.AlignBottom)
        layout.addWidget(copyright_label) # Add directly, alignment handled by layout

        self.setLayout(layout)
        self.center()

    def change_language(self):
        old_language = self.current_language
        self.current_language = "en" if self.language_selector.currentIndex() == 1 else "zh"
        logger.info(f"用户切换语言: {old_language} -> {self.current_language}")
        self.update_ui_texts()

    def update_ui_texts(self):
        # Use self.config consistently
        lang_dict = self.config['LANG'][self.current_language]

        self.setWindowTitle(lang_dict["title"])
        self.language_label.setText(lang_dict["language"])
        self.folder_input_label.setText(lang_dict["folder_input_label"])
        self.folder_input_line.setPlaceholderText(lang_dict["folder_input_line"])
        self.output_label.setText(lang_dict["output_label"])
        self.output_line.setPlaceholderText(lang_dict["output_line"])

        self.rows_input_label.setText(lang_dict["rows_input_label"])
        self.cols_input_label.setText(lang_dict["cols_input_label"])

        self.new_width_input_label.setText(lang_dict["image_width"])
        self.new_height_input_label.setText(lang_dict["image_height"])

        self.cell_width_input_label.setText(lang_dict["cell_image_width"])
        self.cell_height_input_label.setText(lang_dict["cell_image_height"])

        self.compress_label.setText(lang_dict["compressed_path"])
        self.enable_compress_checkbox.setText(lang_dict["use_compressed_path"])
        self.compress_line.setPlaceholderText(lang_dict["compress_line"])

        self.start_button.setText(lang_dict["start"])
        self.start_button.setToolTip(lang_dict["start_button_SetToolTip"])
        
        # 更新取消按钮文字
        self.cancel_button.setText(lang_dict.get("cancel", "取消"))

        self.folder_input_button.setText(lang_dict["browse"])
        self.output_button.setText(lang_dict["browse"])
        self.compress_button.setText(lang_dict["browse"])

    def center(self):
        # Deprecated way to center, use QDesktopWidget if needed, or rely on window manager
        # frame_geometry = self.frameGeometry()
        # screen = QApplication.desktop().screenNumber(QApplication.desktop().cursor().pos())
        # center_point = QApplication.desktop().screenGeometry(screen).center()
        # frame_geometry.moveCenter(center_point)
        # self.move(frame_geometry.topLeft())
        pass # Centering is often handled by the window manager

    def select_folder(self):
        # Use self.config
        folder = QFileDialog.getExistingDirectory(self, self.config['LANG'][self.current_language]["folder_input_label"], "./")
        if folder:
            logger.info(f"用户选择输入文件夹: {folder}")
            self.folder_input_line.setText(folder)

    def select_output_folder(self):
        # Use self.config
        folder = QFileDialog.getExistingDirectory(self, self.config['LANG'][self.current_language]["output_label"], "./")
        if folder:
            logger.info(f"用户选择输出文件夹: {folder}")
            self.output_line.setText(folder)

    def select_compress_folder(self):
        # Use self.config
        folder = QFileDialog.getExistingDirectory(self, self.config['LANG'][self.current_language]["compressed_path"], "./")
        if folder:
            logger.info(f"用户选择压缩图片保存文件夹: {folder}")
            self.compress_line.setText(folder)

    def toggle_compress_path(self, state):
        is_checked = (state == Qt.Checked)
        # 根据复选框状态启用/禁用压缩路径选择
        self.compress_label.setEnabled(is_checked)
        self.compress_line.setEnabled(is_checked)
        self.compress_button.setEnabled(is_checked)

    def start_processing(self):
        logger.info("用户点击开始处理按钮")
        root_folder = self.folder_input_line.text()
        output_folder = self.output_line.text()

        use_compress_path = self.enable_compress_checkbox.isChecked()
        compress_path = self.compress_line.text() if use_compress_path else None

        rows = self.rows_input.value()
        cols = self.cols_input.value()
        new_width = self.new_width_input.value()
        new_height = self.new_height_input.value()
        image_width = self.cell_width_input.value()
        image_height = self.cell_height_input.value()

        # 添加详细的参数调试信息
        logger.info(f"【调试】控件实际值 - 宽度输入框: {self.new_width_input.value()}")
        logger.info(f"【调试】控件实际值 - 高度输入框: {self.new_height_input.value()}")
        logger.info(f"【调试】获取到的new_width变量: {new_width}")
        logger.info(f"【调试】获取到的new_height变量: {new_height}")
        logger.info(f"【调试】控件范围 - 宽度: {self.new_width_input.minimum()}-{self.new_width_input.maximum()}")
        logger.info(f"【调试】控件范围 - 高度: {self.new_height_input.minimum()}-{self.new_height_input.maximum()}")

        logger.info(f"处理参数 - 输入文件夹: {root_folder}")
        logger.info(f"处理参数 - 输出文件夹: {output_folder}")
        logger.info(f"处理参数 - 表格尺寸: {rows}行 x {cols}列")
        logger.info(f"处理参数 - 图片目标尺寸: {new_width}x{new_height}")
        logger.info(f"处理参数 - 单元格图片尺寸: {image_width}cm x {image_height}cm")
        if use_compress_path:
            logger.info(f"处理参数 - 使用压缩路径: {compress_path}")

        # Use self.config for language strings
        lang_dict = self.config['LANG'][self.current_language]

        # Check if paths are valid directories
        if not os.path.isdir(root_folder):
             logger.error(f"无效的输入文件夹路径: {root_folder}")
             QMessageBox.critical(self, lang_dict["error"], f"{lang_dict['invalid_path']}: {root_folder}")
             return
        if not os.path.isdir(output_folder):
             logger.error(f"无效的输出文件夹路径: {output_folder}")
             QMessageBox.critical(self, lang_dict["error"], f"{lang_dict['invalid_path']}: {output_folder}")
             return
        # Only validate compress_path if the checkbox is checked
        if use_compress_path and not os.path.isdir(compress_path):
             logger.error(f"无效的压缩文件夹路径: {compress_path}")
             QMessageBox.critical(self, lang_dict["error"], f"{lang_dict['invalid_path']}: {compress_path}")
             return

        # --- Pre-check: Check for same input and output paths ---
        abs_root_folder = os.path.abspath(root_folder)
        abs_output_folder = os.path.abspath(output_folder)
        if abs_root_folder == abs_output_folder:
            logger.warning(f"输入路径和输出路径相同: {abs_root_folder}")
            same_path_title = lang_dict.get("same_path_warning_title", "路径冲突错误")
            same_path_text = lang_dict.get("same_path_warning_text", 
                                          "图片文件路径和目标Word输出路径不能相同。\n\n请选择不同的文件夹以避免处理冲突。")
            QMessageBox.critical(self, same_path_title, same_path_text)
            return  # 阻止继续执行

        # --- Pre-check: Check for same input and compress paths ---
        if use_compress_path and compress_path:
            abs_compress_path = os.path.abspath(compress_path)
            if abs_root_folder == abs_compress_path:
                logger.warning(f"输入路径和压缩路径相同: {abs_root_folder}")
                msg_box_compress = QMessageBox(self)
                msg_box_compress.setIcon(QMessageBox.Question)
                compress_same_title = lang_dict.get("compress_same_path_warning_title", "压缩路径冲突")
                msg_box_compress.setWindowTitle(compress_same_title)
                compress_same_text = lang_dict.get("compress_same_path_warning_text", 
                                                  "图片文件路径和压缩图片保存路径相同。\n\n是否要用压缩后的图片覆盖原图片？")
                compress_same_info = lang_dict.get("compress_same_path_info", 
                                                  "选择\"是\"将用压缩版本替换原始图片。\n选择\"否\"将返回主界面。")
                msg_box_compress.setText(compress_same_text)
                msg_box_compress.setInformativeText(compress_same_info)
                
                yes_button_compress = msg_box_compress.addButton(lang_dict.get("yes", "是"), QMessageBox.YesRole)
                no_button_compress = msg_box_compress.addButton(lang_dict.get("no", "否"), QMessageBox.NoRole)
                msg_box_compress.setDefaultButton(no_button_compress)  # 默认选择"否"，更安全
                
                msg_box_compress.exec_()
                
                if msg_box_compress.clickedButton() == no_button_compress:
                    logger.info("用户选择不覆盖原图片，取消处理")
                    return  # 用户选择不继续，返回
                else:
                    logger.info("用户确认覆盖原图片，继续处理")

        logger.info("所有路径验证通过，开始处理")

        # === 使用统一扫描器，一次性收集所有信息 ===
        # 创建进度回调函数
        def scanner_progress_callback(status):
            self.status_label.setText(status)
            logger.info(f"扫描进度: {status}")
        
        scanner = FolderScanner(
            root_folder, output_folder, compress_path, 
            self.config.get("supported_image_formats", [".png", ".jpg", ".jpeg"]),
            progress_callback=scanner_progress_callback  # 传递进度回调
        )
        scanner.scan_once(new_width, new_height)
        
        # 检查是否找到图片
        if scanner.total_images == 0:
            QMessageBox.information(self, lang_dict["error"], "在指定文件夹中未找到支持的图片文件。")
            return

        # --- 检查嵌套文件夹 ---
        if len(scanner.folders_with_images) > 1:  # 有嵌套文件夹
            nested_folders_list = []
            root_folder_name = os.path.basename(root_folder)
            
            for dir_key, info in scanner.folders_with_images.items():
                if info['is_root']:
                    nested_folders_list.append(f"• {root_folder_name} (根目录): {info['image_count']} 张图片")
                else:
                    nested_folders_list.append(f"• {dir_key}: {info['image_count']} 张图片")
            
            msg_box_nested = QMessageBox(self)
            msg_box_nested.setIcon(QMessageBox.Information)
            nested_title = lang_dict.get("nested_folders_warning_title", "检测到嵌套文件夹")
            msg_box_nested.setWindowTitle(nested_title)
            nested_text = lang_dict.get("nested_folders_warning_text", 
                                      "程序检测到包含图片的嵌套子文件夹。\n\n每个文件夹将生成单独的Word文档：")
            nested_info = lang_dict.get("nested_folders_info", 
                                      "是否要继续处理？每个文件夹将独立处理。")
            
            folders_detail = "\n".join(nested_folders_list)
            msg_box_nested.setText(nested_text)
            msg_box_nested.setInformativeText(nested_info)
            msg_box_nested.setDetailedText(folders_detail)
            
            continue_button = msg_box_nested.addButton(lang_dict.get("nested_folders_continue", "继续处理"), QMessageBox.AcceptRole)
            cancel_button = msg_box_nested.addButton(lang_dict.get("nested_folders_cancel", "取消"), QMessageBox.RejectRole)
            msg_box_nested.setDefaultButton(continue_button)
            
            msg_box_nested.exec_()
            
            if msg_box_nested.clickedButton() == cancel_button:
                logger.info("用户选择取消处理嵌套文件夹")
                return
            else:
                logger.info(f"用户确认处理 {len(scanner.folders_with_images)} 个文件夹")
        else:
            logger.info("未检测到嵌套文件夹或只有根目录包含图片")

        # --- 检查小图片 ---
        if scanner.has_smaller_images:
            msg_box_smaller = QMessageBox(self)
            msg_box_smaller.setIcon(QMessageBox.Question)
            smaller_title = lang_dict.get("smaller_image_warning_title", "图片尺寸提醒")
            msg_box_smaller.setWindowTitle(smaller_title)
            smaller_text = lang_dict.get("smaller_image_warning_text", 
                                        "您输入的目标图片宽度或目标图片高度大于原图的尺寸，图片不会被放大，请问是否要将图片全部插入到Word中？")
            msg_box_smaller.setText(smaller_text)
            
            yes_button_smaller = msg_box_smaller.addButton(lang_dict.get("yes", "是"), QMessageBox.YesRole)
            no_button_smaller = msg_box_smaller.addButton(lang_dict.get("no", "否"), QMessageBox.NoRole)
            msg_box_smaller.setDefaultButton(yes_button_smaller)
            
            msg_box_smaller.exec_()
            
            if msg_box_smaller.clickedButton() == no_button_smaller:
                logger.info("用户选择不继续处理小图片。")
                logger.info("用户取消处理 - 目标尺寸大于原图")
                return  # 用户选择不继续，返回

        # --- 检查是否需要缩放图片保存位置 ---
        save_resized_to_subdir = True # Default: save to subdir
        if not use_compress_path and scanner.needs_resizing:
            msg_box_resize = QMessageBox(self)
            msg_box_resize.setIcon(QMessageBox.Question)
            resize_title = lang_dict.get("resize_save_location_title", "缩放图片保存位置")
            msg_box_resize.setWindowTitle(resize_title)
            resize_text = lang_dict.get("resize_save_location_question",
                                        "检测到部分图片需要缩放以匹配目标尺寸。\n\n"
                                        "是否要在输出目录下创建 'resized_images' 文件夹来保存这些缩放后的图片？")
            resize_info = lang_dict.get("resize_save_location_info",
                                        "(选择 '否' 将直接覆盖原始图片文件，请谨慎操作！)")
            msg_box_resize.setText(resize_text)
            msg_box_resize.setInformativeText(resize_info)

            yes_button_resize = msg_box_resize.addButton(lang_dict.get("yes_create_subdir", "是，创建子文件夹"), QMessageBox.YesRole)
            no_button_resize = msg_box_resize.addButton(lang_dict.get("no_overwrite", "否，覆盖原图"), QMessageBox.NoRole)
            msg_box_resize.setDefaultButton(yes_button_resize)

            msg_box_resize.exec_()

            if msg_box_resize.clickedButton() == no_button_resize:
                # User chose to overwrite, show confirmation warning
                msg_box_confirm = QMessageBox(self)
                msg_box_confirm.setIcon(QMessageBox.Warning)
                confirm_title = lang_dict.get("overwrite_confirm_title", "覆盖原图确认")
                msg_box_confirm.setWindowTitle(confirm_title)
                confirm_text = lang_dict.get("overwrite_confirm_text",
                                             "警告：此操作将直接覆盖原始图片文件，且无法撤销。")
                confirm_info = lang_dict.get("overwrite_confirm_info", "确定要继续吗？")
                msg_box_confirm.setText(confirm_text)
                msg_box_confirm.setInformativeText(confirm_info)
                ok_button_confirm = msg_box_confirm.addButton(lang_dict.get("confirm_overwrite", "确定覆盖"), QMessageBox.AcceptRole)
                cancel_button_confirm = msg_box_confirm.addButton(lang_dict.get("cancel", "取消"), QMessageBox.RejectRole)
                msg_box_confirm.setDefaultButton(cancel_button_confirm)

                msg_box_confirm.exec_()

                if msg_box_confirm.clickedButton() == ok_button_confirm:
                    save_resized_to_subdir = False # Set flag to overwrite
                    logger.info("用户确认覆盖原始图片。")
                else:
                    logger.info("用户取消覆盖操作。处理中止。")
                    return # Abort processing
            else:
                 # User chose Yes (create subdir) or closed the dialog (treat as Yes)
                 save_resized_to_subdir = True
                 logger.info("用户选择将缩放图片保存到 'resized_images' 子文件夹。")

        # --- 检查表格大小 ---
        problematic_dirs = scanner.get_problematic_dirs_for_table_size(rows, cols)
        auto_adjust_dirs = set()
        skip_dirs_list = []

        if problematic_dirs:
            msg_box = QMessageBox(self)
            msg_box.setIcon(QMessageBox.Warning)
            title = lang_dict.get("table_size_warning_title", "表格大小警告")
            msg_box.setWindowTitle(title)

            detailed_text = lang_dict.get("table_size_warning_detail_prefix", "以下目录根据您设置的 {rows} 行 x {cols} 列，单元格数量不足：").format(rows=rows, cols=cols) + "\n\n"
            for info in problematic_dirs:
                dir_name = info['dir_key'] if info['dir_key'] != os.path.basename(root_folder) else "(根目录)"
                detailed_text += f"- {dir_name}: 需要 {info['images_found']} 个单元格, 当前设置提供 {info['cells_available']} 个\n"

            msg_box.setText(lang_dict.get("table_size_warning_main", "检测到部分目录的图片数量超过了您设置的表格大小。"))
            msg_box.setInformativeText(lang_dict.get("table_size_warning_question", "是否要为这些目录自动调整表格大小以包含所有图片？\n(选择 '否' 将跳过这些目录的处理)"))
            msg_box.setDetailedText(detailed_text)

            yes_button = msg_box.addButton(lang_dict.get("yes", "是"), QMessageBox.YesRole)
            no_button = msg_box.addButton(lang_dict.get("no", "否"), QMessageBox.NoRole)
            msg_box.setDefaultButton(yes_button)

            msg_box.exec_()

            if msg_box.clickedButton() == yes_button:
                auto_adjust_dirs = {info['dir_key'] for info in problematic_dirs}
                logger.info("用户选择自动调整大小。")
            else:
                skip_dirs_list = [info['dir_key'] for info in problematic_dirs]
                logger.info("用户选择跳过大小不足的目录。")

        # --- 启动Worker处理 ---
        self.progress_bar.setValue(0) # Reset progress bar

        # Pass pre-check results to Worker
        self.worker = Worker(root_folder, output_folder, rows, cols, new_width, new_height, image_width, image_height,
                             compress_path, use_compress_path, # Original args
                             auto_adjust_dirs=auto_adjust_dirs, # Table size adjustment
                             skip_dirs=skip_dirs_list,          # Table size skip
                             save_resized_to_subdir=save_resized_to_subdir) # New: Resize save location flag
        self.worker.progress_changed.connect(self.update_progress)
        self.worker.finished.connect(self.on_task_finished) # Connect finished signal
        self.worker.status_changed.connect(self.update_status)  # 新增：状态更新信号
        self.worker.cancelled.connect(self.on_task_cancelled)  # 新增：取消信号
        self.worker.error_occurred.connect(self.on_error_occurred)  # 新增：错误处理信号
        
        # 启用取消按钮，禁用开始按钮
        self.cancel_button.setEnabled(True)
        self.start_button.setEnabled(False)
        
        self.worker.start()

    def scan_directories_for_size(self, root_folder, rows, cols, output_folder, compress_path):
        """Scans directories to check if table size is sufficient."""
        problematic_dirs = []
        user_table_cells = rows * cols
        if user_table_cells <= 0: return [] # Avoid division by zero or nonsensical checks

        # Use similar logic as Worker.run to find images, but only count
        images_by_dir = {}
        try:
            for dirpath, dirnames, filenames in os.walk(root_folder):
                # Skip output and compress folders
                abs_output_folder = os.path.abspath(output_folder)
                if _is_subpath(dirpath, abs_output_folder):
                    # Prevent recursion into output folder
                    dirnames[:] = [] # Don't walk deeper into this path
                    continue
                if compress_path:
                    abs_compress_path = os.path.abspath(compress_path)
                    abs_root_folder = os.path.abspath(root_folder)
                    # 修复：只有当压缩路径不等于输入路径且不等于输出路径时，才跳过压缩路径扫描
                    if (_is_subpath(dirpath, abs_compress_path) and 
                        abs_compress_path != abs_output_folder and 
                        abs_compress_path != abs_root_folder):
                         # Prevent recursion into compress folder (if different from output and root)
                         dirnames[:] = [] # Don't walk deeper into this path
                         continue

                image_count_in_dir = 0
                for filename in filenames:
                    # Use the supported_formats from the loaded config
                    supported_formats = tuple(self.config.get("supported_image_formats", [".png", ".jpg", ".jpeg"]))
                    if filename.lower().endswith(supported_formats):
                        image_count_in_dir += 1

                if image_count_in_dir > 0:
                    try:
                        relative_dir = os.path.relpath(dirpath, root_folder)
                        dir_key = relative_dir if relative_dir != '.' else os.path.basename(root_folder)
                        if '..' in dir_key: # Basic handling for unusual paths
                            dir_key = os.path.basename(dirpath)

                        if dir_key not in images_by_dir:
                             images_by_dir[dir_key] = 0
                        images_by_dir[dir_key] += image_count_in_dir # Add count for this level

                    except ValueError:
                        print(f"预扫描警告：跳过可能不在根文件夹下的目录: {dirpath}")
                        continue

        except Exception as e:
             print(f"预扫描目录时出错: {e}")
             # Optionally inform the user via QMessageBox
             QMessageBox.critical(self, "扫描错误", f"扫描输入文件夹时出错: {e}")
             return [] # Return empty list on error


        # Now check sizes
        for dir_key, num_images in images_by_dir.items():
            if user_table_cells < num_images:
                problematic_dirs.append({
                    "dir_key": dir_key,
                    "rows_set": rows,
                    "cols_set": cols,
                    "cells_available": user_table_cells,
                    "images_found": num_images
                })

        return problematic_dirs

    def scan_for_resizing_need(self, root_folder, target_width, target_height, output_folder, compress_path):
        """Scans directories to check if any image needs resizing."""
        if target_width <= 0 or target_height <= 0: return False # No target size

        try:
            for dirpath, dirnames, filenames in os.walk(root_folder):
                # Skip output and compress folders
                abs_output_folder = os.path.abspath(output_folder)
                if _is_subpath(dirpath, abs_output_folder):
                    dirnames[:] = []
                    continue
                if compress_path:
                    abs_compress_path = os.path.abspath(compress_path)
                    abs_root_folder = os.path.abspath(root_folder)
                    # 修复：只有当压缩路径不等于输入路径且不等于输出路径时，才跳过压缩路径扫描
                    if (_is_subpath(dirpath, abs_compress_path) and 
                        abs_compress_path != abs_output_folder and 
                        abs_compress_path != abs_root_folder):
                         dirnames[:] = []
                         continue

                for filename in filenames:
                    supported_formats = tuple(self.config.get("supported_image_formats", [".png", ".jpg", ".jpeg"]))
                    if filename.lower().endswith(supported_formats):
                        image_path = os.path.join(dirpath, filename)
                        try:
                            with Image.open(image_path) as img:
                                width, height = img.size
                                if width > target_width and height > target_height:
                                    return True # Found one image that needs resizing
                        except Exception as img_err:
                            print(f"警告：预扫描时无法打开图片 {image_path}: {img_err}")
                            continue # Skip this image
            return False # No image found that needs resizing
        except Exception as e:
             print(f"预扫描缩放需求时出错: {e}")
             QMessageBox.critical(self, "扫描错误", f"扫描输入文件夹以检查缩放需求时出错: {e}")
             return False # Assume no resizing needed on error

    def scan_for_smaller_images(self, root_folder, target_width, target_height, output_folder, compress_path):
        """Scans for images that are smaller than target dimensions."""
        supported_formats = tuple(self.config.get("supported_image_formats", [".png", ".jpg", ".jpeg"]))
        
        for dirpath, dirnames, filenames in os.walk(root_folder):
            # Skip output and compress folders
            abs_output_folder = os.path.abspath(output_folder)
            if _is_subpath(dirpath, abs_output_folder):
                continue
            if compress_path:
                abs_compress_path = os.path.abspath(compress_path)
                abs_root_folder = os.path.abspath(root_folder)
                # 修复：只有当压缩路径不等于输入路径且不等于输出路径时，才跳过压缩路径扫描
                if (_is_subpath(dirpath, abs_compress_path) and 
                    abs_compress_path != abs_output_folder and 
                    abs_compress_path != abs_root_folder):
                    continue

            for filename in filenames:
                if filename.lower().endswith(supported_formats):
                    image_path = os.path.join(dirpath, filename)
                    try:
                        with Image.open(image_path) as image:
                            width, height = image.size
                            if width < target_width or height < target_height:
                                return True  # Found at least one smaller image
                    except Exception:
                        continue  # Skip images that can't be opened
        return False

    def scan_nested_folders(self, root_folder, output_folder, compress_path):
        """扫描嵌套文件夹并返回文件夹结构信息"""
        supported_formats = tuple(self.config.get("supported_image_formats", [".png", ".jpg", ".jpeg"]))
        folders_with_images = {}
        
        try:
            for dirpath, dirnames, filenames in os.walk(root_folder):
                # Skip output and compress folders
                abs_output_folder = os.path.abspath(output_folder)
                if _is_subpath(dirpath, abs_output_folder):
                    continue
                if compress_path:
                    abs_compress_path = os.path.abspath(compress_path)
                    abs_root_folder = os.path.abspath(root_folder)
                    if _is_subpath(dirpath, abs_compress_path) and \
                       abs_compress_path != abs_output_folder and \
                       abs_compress_path != abs_root_folder:
                        continue

                # Count images in this directory
                image_count = 0
                for filename in filenames:
                    if filename.lower().endswith(supported_formats):
                        image_count += 1

                if image_count > 0:
                    try:
                        relative_dir = os.path.relpath(dirpath, root_folder)
                        dir_key = relative_dir if relative_dir != '.' else os.path.basename(root_folder)
                        
                        # Handle unusual paths
                        if '..' in dir_key:
                            dir_key = os.path.basename(dirpath)

                        folders_with_images[dir_key] = {
                            'path': dirpath,
                            'image_count': image_count,
                            'is_root': relative_dir == '.'
                        }
                    except ValueError:
                        continue

        except Exception as e:
            logger.error(f"扫描嵌套文件夹时出错: {e}")
            return {}

        return folders_with_images

    def update_progress(self, progress):
        self.progress_bar.setValue(progress)
        
    def update_status(self, status):
        """更新状态标签显示"""
        self.status_label.setText(status)
        logger.info(f"状态更新: {status}")

    def on_task_finished(self):
        logger.info("图片处理任务完成")
        self.start_button.setEnabled(True)
        self.cancel_button.setEnabled(False)  # 禁用取消按钮
        self.status_label.setText("任务完成")
        logger.info('任务完成！')
        
        # 首先显示错误汇总（如果有）
        self.show_final_error_summary(self.worker)
        
        lang_dict = self.config['LANG'][self.current_language]
        title = lang_dict.get("task_finished_title", "任务完成") # Add key to config
        message = lang_dict.get("task_finished_message", "所有文件处理完毕。") # Add key to config

        if hasattr(self.worker, 'skip_dirs') and self.worker.skip_dirs:
            # Show skipped directories info
            skipped_info = lang_dict.get("skipped_dirs_info", "根据您的选择，以下目录已被跳过：")
            skipped_list = "\n".join([f"• {dir_name}" for dir_name in self.worker.skip_dirs])
            detailed_text = f"{skipped_info}\n\n{skipped_list}"
            
            # Create message box with detailed text
            msg_box = QMessageBox(self)
            msg_box.setIcon(QMessageBox.Information)
            msg_box.setWindowTitle(title)
            msg_box.setText(message)
            msg_box.setDetailedText(detailed_text)
            msg_box.exec_()
        else:
            # Show simple completion message
            final_message = message
            QMessageBox.information(self, title, final_message)

    def on_task_cancelled(self):
        """处理任务取消事件"""
        logger.info("图片处理任务已取消")
        self.start_button.setEnabled(True)
        self.cancel_button.setEnabled(False)
        self.progress_bar.setValue(0)
        self.status_label.setText("任务已取消")
        QMessageBox.information(self, "任务取消", "图片处理已被用户取消。")
        
    def on_error_occurred(self, error_type, error_message, file_path):
        """处理Worker发出的错误信号"""
        logger.warning(f"处理过程中发生错误: {error_type} - {error_message} - 文件: {file_path}")
        
        # 可以选择是否立即显示错误，或者累积到最后显示
        # 这里我们记录错误但不中断处理，让Worker继续处理其他文件
        
        # 如果是严重错误，可以考虑停止处理
        if error_type == 'MEMORY_ERROR':
            ErrorHandler.show_detailed_error(self, error_type, error_message, file_path, 
                                           "建议重启应用程序或减少处理的图片数量")
            self.cancel_processing()  # 内存错误时自动取消
            
    def show_final_error_summary(self, worker):
        """在任务完成后显示错误汇总"""
        if hasattr(worker, 'error_count') and worker.error_count > 0:
            error_summary = f"处理完成，但有 {worker.error_count} 个错误。\n\n"
            
            if hasattr(worker, 'failed_files') and worker.failed_files:
                error_summary += "失败的文件：\n"
                for i, failed in enumerate(worker.failed_files[:5], 1):  # 只显示前5个
                    error_summary += f"{i}. {os.path.basename(failed['file'])}: {failed['error'][:50]}...\n"
                
                if len(worker.failed_files) > 5:
                    error_summary += f"... 以及其他 {len(worker.failed_files) - 5} 个文件\n"
            
            msg_box = QMessageBox(self)
            msg_box.setIcon(QMessageBox.Warning)
            msg_box.setWindowTitle("处理完成 - 有错误")
            msg_box.setText("任务已完成，但部分文件处理失败。")
            msg_box.setDetailedText(error_summary)
            msg_box.exec_()

    def cancel_processing(self):
        """处理取消按钮点击"""
        logger.info("用户点击取消按钮")
        if hasattr(self, 'worker') and self.worker.isRunning():
            # 如果有正在运行的worker，请求取消
            self.worker.cancel()
            self.status_label.setText("正在取消...")
            self.cancel_button.setEnabled(False)  # 防止重复点击
        else:
            # 没有运行中的任务，直接重置UI状态
            self.start_button.setEnabled(True)
            self.cancel_button.setEnabled(False)
            self.progress_bar.setValue(0)
            self.status_label.setText("就绪")

    def closeEvent(self, event):
        """关闭窗口前等待后台线程安全结束，避免销毁运行中的 QThread"""
        if hasattr(self, 'worker') and self.worker is not None and self.worker.isRunning():
            self.worker.cancel()
            if not self.worker.wait(5000):
                QMessageBox.information(self, "正在停止", "后台任务正在停止，请稍候再关闭窗口。")
                event.ignore()
                return
        event.accept()

    def paintEvent(self, event):
        # Call the parent class's paintEvent first to draw widgets
        super().paintEvent(event)

        # Now, draw the background image on top if it exists
        if self.background_pixmap and not self.background_pixmap.isNull():
            painter = QPainter(self)
            window_size = self.size()
            # Scale the pixmap to cover the window, maintaining aspect ratio
            scaled_pixmap = self.background_pixmap.scaled(window_size, Qt.KeepAspectRatioByExpanding,
                                                          Qt.SmoothTransformation)
            # Center the scaled pixmap
            rect = scaled_pixmap.rect()
            rect.moveCenter(self.rect().center())
            painter.drawPixmap(rect.topLeft(), scaled_pixmap)
            # No need to call painter.end() when using QPainter(self) context manager style
        # No 'else' needed, as super().paintEvent() was already called

class ErrorHandler:
    """统一的错误处理类，提供详细的错误信息和解决建议"""
    
    ERROR_TYPES = {
        'FILE_ACCESS_ERROR': {
            'title': '文件访问错误',
            'icon': 'warning',
            'suggestions': [
                '检查文件是否被其他程序占用',
                '确认您有足够的文件访问权限',
                '检查磁盘空间是否充足'
            ]
        },
        'IMAGE_PROCESSING_ERROR': {
            'title': '图片处理错误',
            'icon': 'critical',
            'suggestions': [
                '检查图片文件是否损坏',
                '确认图片格式是否支持',
                '尝试使用其他图片编辑软件打开该文件'
            ]
        },
        'MEMORY_ERROR': {
            'title': '内存不足错误',
            'icon': 'warning',
            'suggestions': [
                '尝试分批处理较少的图片',
                '关闭其他不必要的程序释放内存',
                '考虑重启应用程序'
            ]
        },
        'DISK_SPACE_ERROR': {
            'title': '磁盘空间不足',
            'icon': 'warning',
            'suggestions': [
                '清理目标文件夹中的临时文件',
                '选择其他有足够空间的输出目录',
                '删除不必要的文件释放空间'
            ]
        },
        'NETWORK_ERROR': {
            'title': '网络连接错误',
            'icon': 'warning',
            'suggestions': [
                '检查网络连接是否正常',
                '确认防火墙设置不会阻止访问',
                '稍后重试'
            ]
        }
    }
    
    @staticmethod
    def show_detailed_error(parent, error_type, error_message, file_path=None, additional_info=None):
        """显示详细的错误信息对话框"""
        error_config = ErrorHandler.ERROR_TYPES.get(error_type, {
            'title': '未知错误',
            'icon': 'critical',
            'suggestions': ['请联系技术支持']
        })
        
        msg_box = QMessageBox(parent)
        
        # 设置图标
        if error_config['icon'] == 'warning':
            msg_box.setIcon(QMessageBox.Warning)
        elif error_config['icon'] == 'critical':
            msg_box.setIcon(QMessageBox.Critical)
        else:
            msg_box.setIcon(QMessageBox.Information)
        
        msg_box.setWindowTitle(error_config['title'])
        msg_box.setText(f"处理过程中发生错误：\n{error_message}")
        
        # 构建详细信息
        detailed_text = ""
        if file_path:
            detailed_text += f"问题文件：{file_path}\n\n"
        
        detailed_text += "建议的解决方案：\n"
        for i, suggestion in enumerate(error_config['suggestions'], 1):
            detailed_text += f"{i}. {suggestion}\n"
        
        if additional_info:
            detailed_text += f"\n附加信息：\n{additional_info}"
        
        msg_box.setDetailedText(detailed_text)
        msg_box.setStandardButtons(QMessageBox.Ok)
        
        logger.error(f"错误类型: {error_type}, 消息: {error_message}, 文件: {file_path}")
        
        return msg_box.exec_()
    
    @staticmethod
    def categorize_error(exception, file_path=None):
        """根据异常类型自动分类错误"""
        error_str = str(exception).lower()
        
        if isinstance(exception, (PermissionError, OSError)):
            return 'FILE_ACCESS_ERROR'
        elif isinstance(exception, MemoryError):
            return 'MEMORY_ERROR'
        elif 'no space left' in error_str or 'disk full' in error_str:
            return 'DISK_SPACE_ERROR'
        elif 'network' in error_str or 'connection' in error_str:
            return 'NETWORK_ERROR'
        elif 'image' in error_str or 'pil' in error_str or 'jpeg' in error_str or 'png' in error_str:
            return 'IMAGE_PROCESSING_ERROR'
        else:
            return 'UNKNOWN_ERROR'

# This part is removed as it will be in the main script
# if __name__ == '__main__':
#     app = QApplication(sys.argv)
#     window = ImportingPicturesIntoWordApp()
#     window.show()
#     sys.exit(app.exec_())
