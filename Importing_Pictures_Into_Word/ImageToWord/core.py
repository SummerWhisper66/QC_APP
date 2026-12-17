import os
import re # Added for natural sorting
import json
from docx import Document
from docx.shared import Cm
from PIL import Image
from PyQt5.QtCore import QThread, pyqtSignal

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

# Construct the absolute path to config.json relative to this file (core.py)
"""
1.os.path.abspath(__file__) 获取 core.py 文件自身的绝对路径。
2.os.path.dirname(...) 获取 core.py 所在的目录路径
(f:/Python_Files/QC_Check/ImageProcessingTools/Image_to_Word/ImageToWord)。
3.os.path.join(CORE_DIR, "config.json") 将目录路径和文件名 config.json 拼接起来，
得到配置文件的绝对路径
(f:/Python_Files/QC_Check/ImageProcessingTools/Image_to_Word/ImageToWord/config.json)。
"""
# Define status codes for config loading
CONFIG_LOAD_SUCCESS = 0
CONFIG_LOAD_NOT_FOUND = 1
CONFIG_LOAD_DECODE_ERROR = 2

CORE_DIR = os.path.dirname(os.path.abspath(__file__))
CONFIG_FILE = os.path.join(CORE_DIR, "config.json")

# 将重复的语言配置提取为常量
LANG_DEFAULTS = {
    "en": {
        "title": "Picture to Word Program",
        "folder_input_label": "Image file path:",
        "folder_input_line": "Please select the input folder...",
        "output_label": "Generated target Word path:",
        "output_line": "Please select the output folder...",
        "image_width": "Target Image Width:",
        "image_height": "Target Image Height:",
        "compressed_path": "Compressed Images Save Path:",
        "use_compressed_path": "Use Compressed Save Path",
        "compress_line": "Please select the path to save the compressed image...",
        "cell_image_width": "Inserted Cell Image Width (cm):",
        "cell_image_height": "Inserted Cell Image Height (cm):",
        "start": "Start Generating",
        "complete": "Task Completed",
        "error": "Error",
        "invalid_path": "Invalid folder path!",
        "language": "Language",
        "browse": "Browse",
        "rows_input_label": "Number of table rows:",
        "cols_input_label": "Number of table columns:",
        "start_button_SetToolTip": "Note that the program will only compress image files with the same ratio, if the pixel ratio of the filled image is different from the original image ratio, the program will compress it according to the original image ratio.",
        "table_size_warning_title": "Table Size Warning",
        "table_size_warning_detail_prefix": "For the following directories, the number of cells is insufficient based on your setting of {rows} rows x {cols} columns:",
        "table_size_warning_main": "Detected that the number of images in some directories exceeds the table size you set.",
        "table_size_warning_question": "Do you want to automatically adjust the table size for these directories to include all images?\n(Selecting 'No' will skip processing these directories)",
        "yes": "Yes",
        "no": "No",
        "task_finished_title": "Task Completed",
        "task_finished_message": "All files processed.",
        "skipped_dirs_info": "Based on your selection, the following directories were skipped:",
        "resize_save_location_title": "Resized Image Save Location",
        "resize_save_location_question": "Some images need to be resized to match the target dimensions.\n\nDo you want to create a 'resized_images' subfolder in the output directory to save these resized images?",
        "resize_save_location_info": "(Selecting 'No' will overwrite the original image files. Proceed with caution!)",
        "yes_create_subdir": "Yes, create subfolder",
        "no_overwrite": "No, overwrite originals",
        "overwrite_confirm_title": "Confirm Overwrite Originals",
        "overwrite_confirm_text": "Warning: This action will permanently overwrite the original image files and cannot be undone.",
        "overwrite_confirm_info": "Are you sure you want to continue?",
        "confirm_overwrite": "Confirm Overwrite",
        "cancel": "Cancel",
        "bg_image_error_title": "Background Image Error",
        "bg_image_error_text": "Failed to load background image specified in config.json.\nPlease check if 'background_image_path' exists, is correct, and the file is accessible.",
        "smaller_image_warning_title": "Image Size Notice",
        "smaller_image_warning_text": "Your input target image width or height is larger than the original image size. Images will not be enlarged. Do you want to insert all images into the Word document?",
        "same_path_warning_title": "Path Conflict Error",
        "same_path_warning_text": "The image file path and the target Word output path cannot be the same.\n\nPlease select different folders to avoid processing conflicts.",
        "compress_same_path_warning_title": "Compress Path Conflict",
        "compress_same_path_warning_text": "The image file path and the compressed images save path are the same.\n\nDo you want to overwrite the original images with the compressed versions?",
        "compress_same_path_info": "Selecting 'Yes' will replace the original images with compressed versions.\nSelecting 'No' will return to the main interface.",
        "nested_folders_warning_title": "Nested Folders Detected",
        "nested_folders_warning_text": "The program detected nested subfolders containing images.\n\nEach folder will generate a separate Word document:",
        "nested_folders_info": "Do you want to continue processing? Each folder will be processed independently.",
        "nested_folders_continue": "Continue Processing",
        "nested_folders_cancel": "Cancel",
        "no_nested_folders_info": "No nested folders detected. All images are in the root directory."
    },
    "zh": {
        "title": "图片转Word程序",
        "folder_input_label": "图片文件路径：",
        "folder_input_line": "请选择输入文件夹...",
        "output_label": "生成的目标Word路径:",
        "output_line": "请选择输出文件夹...",
        "image_width": "目标图片宽度：",
        "image_height": "目标图片高度：",
        "compressed_path": "压缩图片保存路径：",
        "use_compressed_path": "使用压缩保存路径",
        "compress_line": "请选择压缩图片保存路径...",
        "cell_image_width": "插入单元格图片宽度(cm):",
        "cell_image_height": "插入单元格图片高度(cm):",
        "start": "开始生成",
        "complete": "任务完成",
        "error": "错误",
        "invalid_path": "文件夹路径无效！",
        "language": "语言",
        "browse": "浏览",
        "rows_input_label": "表格行数:",
        "cols_input_label": "表格列数:",
        "start_button_SetToolTip": "注意该程序只会同比例压缩图片文件，填入的图片像素比例若与原图片比例不同，程序会按照原图片比例来压缩。",
        "table_size_warning_title": "表格大小警告",
        "table_size_warning_detail_prefix": "以下目录根据您设置的 {rows} 行 x {cols} 列，单元格数量不足：",
        "table_size_warning_main": "检测到部分目录的图片数量超过了您设置的表格大小。",
        "table_size_warning_question": "是否要为这些目录自动调整表格大小以包含所有图片？\n(选择 '否' 将跳过这些目录的处理)",
        "yes": "是",
        "no": "否",
        "task_finished_title": "任务完成",
        "task_finished_message": "所有文件处理完毕。",
        "skipped_dirs_info": "根据您的选择，以下目录已被跳过：",
        "resize_save_location_title": "缩放图片保存位置",
        "resize_save_location_question": "检测到部分图片需要缩放以匹配目标尺寸。\n\n是否要在输出目录下创建 'resized_images' 文件夹来保存这些缩放后的图片？",
        "resize_save_location_info": "(选择 '否' 将直接覆盖原始图片文件，请谨慎操作！)",
        "yes_create_subdir": "是，创建子文件夹",
        "no_overwrite": "否，覆盖原图",
        "overwrite_confirm_title": "覆盖原图确认",
        "overwrite_confirm_text": "警告：此操作将直接覆盖原始图片文件，且无法撤销。",
        "overwrite_confirm_info": "确定要继续吗？",
        "confirm_overwrite": "确定覆盖",
        "cancel": "取消",
        "bg_image_error_title": "背景图片错误",
        "bg_image_error_text": "无法加载 config.json 中指定的背景图片。\n请检查 'background_image_path' 是否存在、路径是否正确且文件可访问。",
        "smaller_image_warning_title": "图片大小提示",
        "smaller_image_warning_text": "您的输入目标图片宽度或高度大于原始图片大小。图片不会被放大。是否要将所有图片插入到Word文档中？",
        "same_path_warning_title": "路径冲突错误",
        "same_path_warning_text": "图片文件路径和目标Word输出路径不能相同。\n\n请选择不同的文件夹以避免处理冲突。",
        "compress_same_path_warning_title": "压缩路径冲突",
        "compress_same_path_warning_text": "图片文件路径和压缩图片保存路径相同。\n\n是否要用压缩后的图片覆盖原图片？",
        "compress_same_path_info": "选择\"是\"将用压缩版本替换原始图片。\n选择\"否\"将返回主界面。",
        "nested_folders_warning_title": "检测到嵌套文件夹",
        "nested_folders_warning_text": "程序检测到包含图片的嵌套子文件夹。\n\n每个文件夹将生成单独的Word文档：",
        "nested_folders_info": "是否要继续处理？每个文件夹将独立处理。",
        "nested_folders_continue": "继续处理",
        "nested_folders_cancel": "取消",
        "no_nested_folders_info": "没有检测到嵌套文件夹。所有图片都在根目录下。"
    }
}

def load_config():
    """
    Loads configuration from the JSON file.
    Returns a tuple: (config_dict, status_code)
    status_code:
        0: Success
        1: File Not Found
        2: JSON Decode Error
    """
    logger.info(f"开始加载配置文件: {CONFIG_FILE}")
    try:
        with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
            config = json.load(f)
        logger.info("配置文件加载成功")
        
        # Provide default values if keys are missing
        defaults = {
            "default_rows": 60,
            "default_cols": 2,
            "default_width": 2000,
            "default_height": 1500,
            "default_cell_width": 7.51,
            "default_cell_height": 5.64,
            "supported_image_formats": [".png", ".jpg", ".jpeg"],
            "background_image_path": "BackgroundImage/00031-1149160498.png"
        }
        
        # Ensure LANG exists before setting defaults within it or other defaults
        if "LANG" not in config:
            config["LANG"] = {}

        # Set other defaults first
        for key, value in defaults.items():
            config.setdefault(key, value)

        # Apply LANG defaults using the constant
        for lang_code, lang_texts in LANG_DEFAULTS.items():
            if lang_code not in config["LANG"]:
                config["LANG"][lang_code] = {} # Ensure language dict exists
            for key, value in lang_texts.items():
                config["LANG"][lang_code].setdefault(key, value)

        return config, CONFIG_LOAD_SUCCESS

    except FileNotFoundError:
        error_msg = f"错误：配置文件 {CONFIG_FILE} 未找到。将使用默认值。"
        logger.warning(error_msg)
        # Return default values including LANG if config file not found
        default_config = {
            "default_rows": 60,
            "default_cols": 2,
            "default_width": 2000,
            "default_height": 1500,
            "default_cell_width": 7.51,
            "default_cell_height": 5.64,
            "supported_image_formats": [".png", ".jpg", ".jpeg"],
            "background_image_path": "BackgroundImage/00031-1149160498.png",
            "LANG": LANG_DEFAULTS
        }
        return default_config, CONFIG_LOAD_NOT_FOUND
        
    except json.JSONDecodeError as e:
        error_msg = f"错误：配置文件 {CONFIG_FILE} 格式错误。将使用默认值。错误详情: {str(e)}"
        logger.error(error_msg)
        # Return default values including LANG if JSON is invalid
        default_config = {
            "default_rows": 60,
            "default_cols": 2,
            "default_width": 2000,
            "default_height": 1500,
            "default_cell_width": 7.51,
            "default_cell_height": 5.64,
            "supported_image_formats": [".png", ".jpg", ".jpeg"],
            "background_image_path": "BackgroundImage/00031-1149160498.png",
            "LANG": LANG_DEFAULTS
        }
        return default_config, CONFIG_LOAD_DECODE_ERROR

# Load config and status at module level (or adjust as needed)
# Note: If ui.py needs the status, it might be better to call load_config() directly there.
# For now, keep the original behavior for core.py standalone use, but ui.py will call it again.
config, _ = load_config() # Keep config loaded here for core module use
supported_formats = tuple(config.get("supported_image_formats", [".png", ".jpg", ".jpeg"]))

# --- Natural Sorting Function ---
def natural_sort_key(s):
    """
    Key function for natural sorting (e.g., 'image1.jpg', 'image2.jpg', 'image10.jpg').
    Extracts numeric parts for proper sorting.
    """
    # Use os.path.basename to sort based on filename only
    filename = os.path.basename(s)
    return [int(text) if text.isdigit() else text.lower()
            for text in re.split(r'(\d+)', filename)]

class Worker(QThread):
    progress_changed = pyqtSignal(int)
    finished = pyqtSignal()
    status_changed = pyqtSignal(str)  # 新增：状态变化信号
    cancelled = pyqtSignal()  # 新增：取消信号
    error_occurred = pyqtSignal(str, str, str)  # 新增：错误信号(error_type, message, file_path)

    def __init__(self, root_folder, output_folder, rows, cols, new_width, new_height, image_width, image_height,
                 compress_path, use_compress_path, auto_adjust_dirs=None, skip_dirs=None, save_resized_to_subdir=True): # Fixed parameter naming
        super().__init__()
        logger.info("初始化图片处理任务")
        logger.info(f"参数设置 - 输入文件夹: {root_folder}")
        logger.info(f"参数设置 - 输出文件夹: {output_folder}")
        logger.info(f"参数设置 - 表格尺寸: {rows}行 x {cols}列")
        logger.info(f"参数设置 - 图片目标尺寸: {new_width}x{new_height}")
        logger.info(f"参数设置 - 单元格图片尺寸: {image_width}cm x {image_height}cm")
        if compress_path:
            logger.info(f"参数设置 - 压缩图片保存路径: {compress_path}")
        self.root_folder = root_folder
        self.output_folder = output_folder
        self.rows = rows # User-defined rows
        self.cols = cols
        self.new_width = new_width
        self.new_height = new_height
        self.image_width = image_width
        self.image_height = image_height
        self.compress_path = compress_path
        # Fixed: use_compress_path parameter now has correct naming and meaning
        self.use_compress_path = use_compress_path # Boolean indicating whether to use compress path
        # Store pre-check results
        self.auto_adjust_dirs = auto_adjust_dirs if auto_adjust_dirs is not None else set()
        self.skip_dirs = skip_dirs if skip_dirs is not None else []
        self.save_resized_to_subdir = save_resized_to_subdir # Store the flag
        
        # 新增：取消功能
        self._is_cancelled = False
        self._cancel_lock = False  # 防止重复取消
        
        # 新增：错误统计
        self.error_count = 0
        self.failed_files = []
        
        # 新增：内存优化配置
        self.batch_size = 20  # 每批处理的图片数量
        self.memory_threshold = 80  # 内存使用超过80%时触发优化
        
    def cancel(self):
        """请求取消当前处理任务"""
        if not self._cancel_lock:
            self._cancel_lock = True
            self._is_cancelled = True
            logger.info("用户请求取消图片处理任务")
            self.status_changed.emit("正在取消处理...")
            
    def is_cancelled(self):
        """检查是否已被取消"""
        return self._is_cancelled
        
    def handle_error(self, exception, file_path=None, operation="处理"):
        """统一的错误处理方法"""
        self.error_count += 1
        
        # 分类错误
        error_type = self.categorize_error(exception)
        error_message = f"{operation}失败: {str(exception)}"
        
        # 记录失败的文件
        if file_path:
            self.failed_files.append({
                'file': file_path,
                'error': str(exception),
                'operation': operation
            })
        
        logger.error(f"错误处理: {error_type} - {error_message} - 文件: {file_path}")
        
        # 发送错误信号
        self.error_occurred.emit(error_type, error_message, file_path or "")
        
    def categorize_error(self, exception):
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

    def get_memory_usage(self):
        """获取当前内存使用百分比"""
        try:
            import psutil
            memory = psutil.virtual_memory()
            return memory.percent
        except ImportError:
            # 如果没有psutil，返回默认值
            return 50
            
    def force_garbage_collection(self):
        """强制垃圾回收，释放内存"""
        import gc
        gc.collect()
        logger.info("执行垃圾回收，释放内存")
        
    def check_memory_and_optimize(self):
        """检查内存使用并在必要时优化"""
        memory_usage = self.get_memory_usage()
        if memory_usage > self.memory_threshold:
            logger.warning(f"内存使用率较高 ({memory_usage:.1f}%)，执行内存优化...")
            self.force_garbage_collection()
            self.status_changed.emit(f"内存优化中... (使用率: {memory_usage:.1f}%)")
            return True
        return False

    def run(self):
        logger.info("开始执行图片处理任务")
        self.status_changed.emit("正在扫描图片文件...")
        logger.info(f"正在扫描输入文件夹: {self.root_folder}")
        total_images = 0
        image_paths = []
        
        # 检查取消状态
        if self.is_cancelled():
            logger.info("任务在扫描前被取消")
            self.cancelled.emit()
            return
            
        # 预先收集所有支持格式的图片路径并计算总数
        for dirpath, dirnames, filenames in os.walk(self.root_folder):
            # 检查取消状态
            if self.is_cancelled():
                logger.info("任务在扫描过程中被取消")
                self.cancelled.emit()
                return
                
            # Skip the output folder to prevent processing generated files if it's inside root_folder
            abs_output_folder = os.path.abspath(self.output_folder)
            if _is_subpath(dirpath, abs_output_folder):
                continue
            # Skip the compress path folder if it's inside root_folder and different from both output_folder and root_folder
            if self.compress_path:
                abs_compress_path = os.path.abspath(self.compress_path)
                abs_root_folder = os.path.abspath(self.root_folder)
                # Only skip if compress path is different from both root folder and output folder
                if _is_subpath(dirpath, abs_compress_path) and \
                   abs_compress_path != abs_output_folder and \
                   abs_compress_path != abs_root_folder:
                    continue

            for filename in filenames:
                if filename.lower().endswith(supported_formats):
                    image_paths.append(os.path.join(dirpath, filename))
                    total_images += 1

        # --- Sort image paths using natural sort key ---
        image_paths.sort(key=natural_sort_key)

        if total_images == 0:
            logger.warning("未找到支持的图片文件")
            logger.info("未找到支持的图片文件。")
            self.finished.emit()
            return

        # 检查取消状态
        if self.is_cancelled():
            logger.info("任务在开始处理前被取消")
            self.cancelled.emit()
            return

        logger.info(f"找到 {total_images} 个支持的图片文件")
        self.status_changed.emit(f"开始处理 {total_images} 张图片...")
        current_image = 0
        # 按目录分组图片 (Using relative path from root_folder as key)
        images_by_dir = {}
        for img_path in image_paths:
            try:
                relative_dir = os.path.relpath(os.path.dirname(img_path), self.root_folder)
                # Use '.' for images directly in the root folder, map to basename
                dir_key = relative_dir if relative_dir != '.' else os.path.basename(self.root_folder)
                # Handle cases where relative_dir might contain '..' (should not happen with os.walk from root)
                if '..' in dir_key:
                    # Fallback: use immediate parent directory name if path seems unusual
                    dir_key = os.path.basename(os.path.dirname(img_path))

                if dir_key not in images_by_dir:
                    images_by_dir[dir_key] = []
                images_by_dir[dir_key].append(img_path)
            except ValueError:
                 # Handle cases where img_path might not be under root_folder (e.g., symlinks)
                 logger.warning(f"跳过不在根文件夹下的图片: {img_path}")
                 total_images -= 1 # Adjust total count
                 continue


        # 为每个目录生成Word文档
        # Sort the directory keys naturally as well to process directories in a predictable order
        sorted_dir_keys = sorted(images_by_dir.keys(), key=natural_sort_key)
        logger.info(f"将处理 {len(sorted_dir_keys)} 个目录")
        # for dir_key, image_list in images_by_dir.items(): # Original iteration
        for dir_key in sorted_dir_keys: # Iterate through naturally sorted directory keys
            # 检查取消状态
            if self.is_cancelled():
                logger.info(f"任务在处理目录 {dir_key} 前被取消")
                self.cancelled.emit()
                return
                
            image_list = images_by_dir[dir_key] # Get the corresponding image list
            # The image_list itself is already naturally sorted because it's derived from the sorted image_paths
            if not image_list: continue # Skip empty lists

            logger.info(f"开始处理目录: {dir_key} (包含 {len(image_list)} 张图片)")
            self.status_changed.emit(f"正在处理目录: {dir_key} ({len(image_list)} 张图片)")

            # --- Check if this directory should be skipped based on pre-check ---
            if dir_key in self.skip_dirs:
                logger.info(f"根据用户选择，跳过目录: {dir_key}")
                logger.info(f"根据用户选择，跳过目录 '{dir_key}'。")
                # Update progress for skipped images
                current_image += len(image_list)
                progress = int((current_image / total_images) * 100) if total_images > 0 else 0
                self.progress_changed.emit(progress)
                continue # Skip to the next directory

            try:
                # Determine the path for compressed images if needed
                compress_folder_for_dir = None
                if self.compress_path: # Check if a compress path is provided AND checkbox was checked (implied by compress_path not being None)
                    # Create a corresponding subfolder structure in the compress path
                    if dir_key == os.path.basename(self.root_folder): # Images from root
                         compress_folder_for_dir = os.path.abspath(self.compress_path)
                    else:
                         # Ensure dir_key is treated as relative path component
                         compress_folder_for_dir = os.path.join(os.path.abspath(self.compress_path), dir_key)
                    os.makedirs(compress_folder_for_dir, exist_ok=True)


                document = Document()
                num_images_in_dir = len(image_list)

                # --- Determine rows to use based on pre-check results ---
                rows_to_use = self.rows # Default to user input
                if dir_key in self.auto_adjust_dirs:
                    # Calculate required rows if auto-adjusting for this directory
                    required_rows = (num_images_in_dir + self.cols - 1) // self.cols
                    rows_to_use = max(1, required_rows) # Ensure at least 1 row
                    logger.info(f"为目录 '{dir_key}' 自动调整表格大小为 {rows_to_use} 行 x {self.cols} 列。")
                # else: use self.rows as set above

                # --- Create the table ---
                if rows_to_use <= 0 or self.cols <= 0:
                     logger.error(f"为目录 '{dir_key}' 计算出的表格尺寸无效 ({rows_to_use}x{self.cols})。跳过此目录。")
                     current_image += num_images_in_dir # Update progress
                     progress = int((current_image / total_images) * 100) if total_images > 0 else 0
                     self.progress_changed.emit(progress)
                     continue

                table = document.add_table(rows=rows_to_use, cols=self.cols)
                # Optional: Set table style or properties if needed
                # table.style = 'Table Grid'

                # --- Old size check logic removed ---

                row = 0
                col = 0
                processed_in_batch = 0  # 当前批次已处理的图片数量
                
                for image_path in image_list:
                    # 检查取消状态
                    if self.is_cancelled():
                        logger.info(f"任务在处理图片 {os.path.basename(image_path)} 时被取消")
                        self.cancelled.emit()
                        return
                        
                    # 每处理一定数量的图片后检查内存
                    if processed_in_batch > 0 and processed_in_batch % self.batch_size == 0:
                        if self.check_memory_and_optimize():
                            # 如果内存使用率过高，暂停一下
                            import time
                            time.sleep(0.5)  # 短暂暂停让系统回收内存
                        
                    self.status_changed.emit(f"正在处理: {os.path.basename(image_path)} ({current_image + 1}/{total_images})")
                    
                    try:
                        # 修改图片尺寸
                        image = Image.open(image_path)
                        img_format = image.format # Store original format
                        width, height = image.size

                        # Calculate new dimensions while maintaining aspect ratio
                        new_img_width = width
                        new_img_height = height
                        if width > 0 and height > 0 and self.new_width > 0 and self.new_height > 0: # Avoid division by zero
                            # 实现真正的"只缩不放"策略：只有当图片的宽度和高度都大于目标尺寸时才进行缩放
                            should_resize = width > self.new_width and height > self.new_height
                            
                            if should_resize:
                                aspect_ratio = width / height
                                target_aspect_ratio = self.new_width / self.new_height

                                # Resize based on the limiting dimension (width or height)
                                if aspect_ratio > target_aspect_ratio:
                                    # Width is the limiting factor
                                    new_img_width = self.new_width
                                    new_img_height = int(self.new_width / aspect_ratio)
                                else:
                                    # Height is the limiting factor
                                    new_img_height = self.new_height
                                    new_img_width = int(self.new_height * aspect_ratio)
                            # else: Image dimensions do not exceed both target dimensions, keep original size

                            # Ensure dimensions are at least 1x1
                            new_img_width = max(1, new_img_width)
                            new_img_height = max(1, new_img_height)

                            # Only resize if dimensions changed
                            if new_img_width != width or new_img_height != height:
                                image = image.resize((new_img_width, new_img_height), Image.Resampling.LANCZOS) # Use LANCZOS for better quality
                        else:
                             logger.warning(f"警告：图片尺寸无效或目标尺寸无效，跳过调整大小 {image_path}")


                        # Determine save path for the (potentially resized) image
                        image_file = os.path.basename(image_path)
                        save_resized_image = False # Flag to indicate if we need to save

                        if compress_folder_for_dir:
                            # Always save to compress path if provided
                            new_image_path = os.path.join(compress_folder_for_dir, image_file)
                            save_resized_image = True
                        elif new_img_width != width or new_img_height != height:
                             # Resized and no compress path: decide where to save based on the flag
                             if self.save_resized_to_subdir:
                                 # Save to 'resized_images' subdirectory
                                 resized_save_dir = os.path.join(self.output_folder, "resized_images", dir_key)
                                 os.makedirs(resized_save_dir, exist_ok=True)
                                 new_image_path = os.path.join(resized_save_dir, image_file)
                             else:
                                 # Overwrite original image
                                 new_image_path = image_path # Save back to the original path
                             save_resized_image = True
                        else:
                             # No resize needed and no compress path, use original path for adding to Word
                             new_image_path = image_path

                        """
                        在PIL (Pillow) 中,subsampling 参数并不直接使用字符串 "4:4:4"。
                        而是使用数字来表示。  以下是对应关系：
                        4:4:4 -> 0
                        4:2:2 -> 1
                        4:2:0 -> 2
                        因此，要设置色度抽样为 "4:4:4",
                        你应该将代码中的 save_kwargs['subsampling'] = 2  (4:2:0)
                        修改为  save_kwargs['subsampling'] = 0。
                        """
                        # Save the potentially resized image if needed
                        if save_resized_image:
                            try:
                                # Preserve original format if possible, handle potential issues
                                save_kwargs = {}
                                if img_format and img_format.upper() == 'JPEG':
                                    # Further lower quality, enable standard subsampling, and optimize for smaller file size
                                    save_kwargs['quality'] = 70 # Lowered quality further from 85
                                    save_kwargs['subsampling'] = 0 # Use 4:4:4 subsampling (more common, better compression)
                                    save_kwargs['optimize'] = True # Enable optimization pass
                                # For other formats like PNG, optimize=True and set max compression level
                                elif img_format and img_format.upper() == 'PNG':
                                     save_kwargs['optimize'] = True
                                     save_kwargs['compress_level'] = 9 # Max lossless compression (slower)

                                image.save(new_image_path, **save_kwargs)
                            except Exception as save_err:
                                 self.handle_error(save_err, new_image_path, "保存图片")
                                 try:
                                     # Fallback to PNG
                                     png_path = os.path.splitext(new_image_path)[0] + ".png"
                                     image.save(png_path)
                                     new_image_path = png_path # Update path if saved as PNG
                                 except Exception as png_save_err:
                                     self.handle_error(png_save_err, png_path, "保存PNG图片")
                                     image.close()
                                     current_image += 1 # Count as processed (failed)
                                     processed_in_batch += 1
                                     progress = int((current_image / total_images) * 100) if total_images > 0 else 0
                                     self.progress_changed.emit(progress)
                                     continue # Skip this image if saving fails completely

                        # 及时关闭图片以释放内存
                        image.close()
                        del image  # 显式删除引用

                        # Ensure the cell exists before adding content
                        # Use len(table.rows) and len(table.columns) for boundary check
                        if row < len(table.rows) and col < len(table.columns):
                             cell = table.cell(row, col)
                             # Clear existing content in cell (important if table is reused/pre-filled)
                             for paragraph in cell.paragraphs:
                                 # Check if paragraph has content before trying to remove
                                 if paragraph._element.getparent() is not None:
                                     p = paragraph._element
                                     p.getparent().remove(p)
                                 else:
                                     # Handle case where paragraph might already be detached (less common)
                                     pass # Or log a warning

                             # Add image
                             paragraph = cell.add_paragraph()
                             paragraph.alignment = 1 # Center alignment (optional)
                             run = paragraph.add_run()
                             try:
                                 # Use the path determined above (could be original or saved resized/compressed)
                                 run.add_picture(new_image_path, width=Cm(self.image_width), height=Cm(self.image_height))
                             except FileNotFoundError:
                                 logger.error(f"错误：添加到Word时未找到图片文件 {new_image_path}")
                                 run.add_text(f"[图片文件未找到: {os.path.basename(new_image_path)}]")
                             except Exception as pic_err:
                                 logger.error(f"无法将图片添加到 Word 文档 {new_image_path}: {pic_err}")
                                 run.add_text(f"[无法加载图片: {os.path.basename(new_image_path)}]")

                             col += 1
                             if col == self.cols:
                                 col = 0
                                 row += 1
                        else:
                             # Use len(table.rows) and len(table.columns) in the warning message
                             logger.warning(f"警告：尝试访问超出表格边界的单元格 ({row}, {col})。表格大小: ({len(table.rows)}, {len(table.columns)})")
                             # Handle error: maybe break, log, or try to resize table (complex)


                        current_image += 1
                        processed_in_batch += 1
                        progress = int((current_image / total_images) * 100) if total_images > 0 else 0
                        self.progress_changed.emit(progress)

                    except FileNotFoundError as fnf_err:
                        self.handle_error(fnf_err, image_path, "查找图片文件")
                        current_image += 1 # Still count towards progress
                        processed_in_batch += 1
                        progress = int((current_image / total_images) * 100) if total_images > 0 else 0
                        self.progress_changed.emit(progress)
                        continue # Skip this image
                    except Exception as e:
                        self.handle_error(e, image_path, "处理图片")
                        current_image += 1 # Still count towards progress
                        processed_in_batch += 1
                        progress = int((current_image / total_images) * 100) if total_images > 0 else 0
                        self.progress_changed.emit(progress)
                        continue # Skip this image

                # Sanitize dir_key for use in filename
                safe_dirname = "".join(c if c.isalnum() or c in (' ', '_', '-') else '_' for c in dir_key)
                # Ensure filename is not empty if dir_key was just '.' or invalid chars
                docx_filename = f'{safe_dirname}.docx' if safe_dirname and safe_dirname != '_' else 'document.docx'
                docx_path = os.path.join(self.output_folder, docx_filename)

                # Save the document
                try:
                    document.save(docx_path)
                    logger.info(f"文档保存成功: {docx_path}")
                    logger.info("文档已保存: {docx_path}")
                except Exception as doc_save_err:
                    logger.error(f"无法保存Word文档 {docx_path}: {doc_save_err}")
                    logger.info(f"无法保存 Word 文档 {docx_path}: {doc_save_err}")

            except Exception as e:
                logger.error(f"为目录 {dir_key} 创建Word文档时发生错误: {e}")
                logger.info(f"为目录 {dir_key} 创建Word文档时发生错误: {e}")
                continue # Continue with the next directory

        # Emit finished signal after processing all directories
        logger.info("所有目录处理完成，发送完成信号")
        self.finished.emit()
