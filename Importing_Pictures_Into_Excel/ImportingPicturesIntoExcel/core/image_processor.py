"""
图片处理核心模块
提供图片压缩、尺寸检查、格式转换等功能
"""

import os
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from PIL import Image
from ..utils.logger import get_logger
from ..config.constants import SUPPORTED_IMAGE_FORMATS


class ImageProcessor:
    """
    图片处理器类
    负责图片的压缩、尺寸检查等操作
    """
    
    def __init__(self):
        self.logger = get_logger()
        self._stop_processing = False
        self._processing_lock = threading.Lock()
    
    def get_supported_extensions(self):
        """获取支持的图片扩展名列表"""
        extensions = []
        for format_info in SUPPORTED_IMAGE_FORMATS:
            if format_info[0] != "所有支持格式":
                # 从格式字符串中提取扩展名
                ext = format_info[1].replace("*", "").replace(";", "")
                extensions.append(ext.lower())
        return extensions
    
    def is_image_file(self, filename):
        """检查文件是否为支持的图片格式"""
        if not filename:
            return False
        
        _, ext = os.path.splitext(filename)
        supported_extensions = self.get_supported_extensions()
        return ext.lower() in supported_extensions
    
    def scan_folder_structure(self, folder_path):
        """
        扫描文件夹结构，返回包含图片的子文件夹信息
        
        Args:
            folder_path: 文件夹路径
            
        Returns:
            dict: 文件夹结构信息
        """
        structure_info = {
            "root_image_count": 0,
            "subfolders": {},
            "total_images": 0,
            "structure_description": ""
        }
        
        try:
            self.logger.log_operation_start("扫描文件夹结构")
            
            # 检查根目录是否有图片
            root_images = []
            for item in os.listdir(folder_path):
                item_path = os.path.join(folder_path, item)
                if os.path.isfile(item_path) and self.is_image_file(item):
                    root_images.append(item)
            
            structure_info["root_image_count"] = len(root_images)
            structure_info["total_images"] += len(root_images)
            
            # 扫描子文件夹
            for item in os.listdir(folder_path):
                item_path = os.path.join(folder_path, item)
                if os.path.isdir(item_path):
                    subfolder_info = self._scan_subfolder(item_path, item)
                    if subfolder_info["image_count"] > 0:
                        structure_info["subfolders"][item] = subfolder_info
                        structure_info["total_images"] += subfolder_info["image_count"]
            
            # 生成结构描述
            structure_info["structure_description"] = self._generate_structure_description(structure_info)
            
            self.logger.log_operation_end("扫描文件夹结构", True)
            self.logger.info(f"扫描完成，共发现 {structure_info['total_images']} 张图片")
            
        except Exception as e:
            self.logger.exception(f"扫描文件夹结构时发生错误: {str(e)}")
            raise
        
        return structure_info
    
    def _scan_subfolder(self, folder_path, folder_name):
        """扫描单个子文件夹，并返回详细的层级结构"""
        info = {
            "path": folder_path,
            "name": folder_name,
            "image_count": 0,  # 总数 (当前 + 子文件夹)
            "images_in_this_folder_count": 0, # 仅当前文件夹
            "subfolders": {} # 子文件夹的详细信息
        }
        
        images_here = []
        try:
            for item in os.listdir(folder_path):
                item_path = os.path.join(folder_path, item)
                
                if os.path.isfile(item_path) and self.is_image_file(item):
                    images_here.append(item)
                elif os.path.isdir(item_path):
                    sub_info = self._scan_subfolder(item_path, item)
                    if sub_info["image_count"] > 0:
                        info["subfolders"][item] = sub_info
            
            info["images_in_this_folder_count"] = len(images_here)
            # 总数 = 当前文件夹图片数 + 所有子文件夹图片数总和
            total_subfolder_images = sum(sub["image_count"] for sub in info["subfolders"].values())
            info["image_count"] = info["images_in_this_folder_count"] + total_subfolder_images

        except Exception as e:
            self.logger.warning(f"扫描子文件夹 {folder_name} 时发生错误: {str(e)}")
        
        return info
    
    def _generate_structure_description(self, structure_info):
        """生成文件夹结构的详细描述"""
        lines = []
        
        if structure_info["root_image_count"] > 0:
            lines.append(f"• 根目录: {structure_info['root_image_count']} 张图片")
        
        # 递归构建子文件夹的描述
        for folder_info in structure_info["subfolders"].values():
            self._build_description_tree(folder_info, 0, lines)
        
        if not lines:
            return "• 未发现包含图片的文件夹"
        
        return "\n".join(lines)

    def _build_description_tree(self, folder_info, level, lines):
        """递归构建树状的文件夹描述"""
        # Determine prefix based on level
        if level == 0:
            prefix = "•"
        else:
            prefix = "  " * level + "└─"

        # Line for the current folder itself
        if folder_info['images_in_this_folder_count'] > 0:
            lines.append(f"{prefix} 文件夹 '{folder_info['name']}': {folder_info['images_in_this_folder_count']} 张图片")
        elif folder_info['subfolders']: # Only show folder name if it has subfolders but no images itself
            lines.append(f"{prefix} 文件夹 '{folder_info['name']}'")

        # Recurse for children
        for sub_info in folder_info["subfolders"].values():
            self._build_description_tree(sub_info, level + 1, lines)
    
    def check_image_sizes(self, input_folder, target_width, target_height):
        """
        在开始处理前，预检查所有图片的尺寸与目标尺寸的关系。
        返回一个包含详细分类的字典。

        Args:
            input_folder (str): 要扫描的图片输入文件夹。
            target_width (int): 目标宽度。
            target_height (int): 目标高度。

        Returns:
            dict: 检查结果报告，例如:
                  {
                      "status": "mixed",  # "all_larger", "all_equal", "all_smaller_or_equal", "empty"
                      "smaller_or_equal": [...],
                      "larger": [...]
                  }
        """
        self.logger.info(f"开始预检查图片尺寸，目标: {target_width}x{target_height}")
        all_files = []
        for root, _, files in os.walk(input_folder):
            for file in files:
                if self.is_image_file(file):
                    all_files.append(os.path.join(root, file))

        if not all_files:
            self.logger.warning("预检查未在文件夹中找到任何图片。")
            return {"status": "empty", "smaller_or_equal": [], "larger": []}

        smaller_or_equal_files = []
        larger_files = []

        for image_path in all_files:
            try:
                with Image.open(image_path) as img:
                    width, height = img.size
                    if width < target_width or height < target_height:
                        smaller_or_equal_files.append(image_path)
                    elif width == target_width and height == target_height:
                        smaller_or_equal_files.append(image_path)
                    else:
                        larger_files.append(image_path)
            except Exception as e:
                self.logger.warning(f"读取图片尺寸失败: {image_path}, 错误: {e}")
                # 将读取失败的图片也视为偏小处理，以供用户决策
                smaller_or_equal_files.append(image_path)
        
        status = "unknown"
        if larger_files and smaller_or_equal_files:
            status = "mixed"
            self.logger.info("预检查完成：发现混合尺寸的图片。")
        elif larger_files:
            status = "all_larger"
            self.logger.info("预检查完成：所有图片尺寸均大于目标尺寸。")
        elif smaller_or_equal_files:
            # 进一步判断是全部相等还是混合了更小的
            is_all_equal = True
            for image_path in smaller_or_equal_files:
                try:
                    with Image.open(image_path) as img:
                        if img.size != (target_width, target_height):
                            is_all_equal = False
                            break
                except: # 忽略读取失败的图片
                    is_all_equal = False
                    break
            
            if is_all_equal:
                status = "all_equal"
                self.logger.info("预检查完成：所有图片尺寸均等于目标尺寸。")
            else:
                status = "all_smaller_or_equal"
                self.logger.info("预检查完成：所有图片尺寸均小于或等于目标尺寸。")

        return {
            "status": status,
            "smaller_or_equal": smaller_or_equal_files,
            "larger": larger_files
        }
    
    def process_images(self, input_folder, output_folder, target_width, target_height, 
                      quality, force_resize, thread_count, progress_callback=None, files_to_skip=None):
        """
        批量处理图片
        
        Args:
            input_folder: 输入文件夹
            output_folder: 输出文件夹
            target_width: 目标宽度
            target_height: 目标高度
            quality: 图片质量 (1-100)
            force_resize: 是否强制调整尺寸
            thread_count: 线程数
            progress_callback: 进度回调函数
            files_to_skip: 要跳过处理的文件列表
        """
        try:
            self.logger.log_operation_start("开始批量处理图片")
            self._stop_processing = False
            
            # 初始化要跳过的文件集合以便快速查找
            skip_set = set(files_to_skip) if files_to_skip else set()

            # *** BUG修复：添加详细的处理日志 ***
            self.logger.info(f"处理参数 - 输入文件夹: {input_folder}")
            self.logger.info(f"处理参数 - 输出文件夹: {output_folder}")
            self.logger.info(f"处理参数 - 目标尺寸: {target_width}x{target_height}")
            
            # 收集所有需要处理的图片
            image_tasks = []
            for root, dirs, files in os.walk(input_folder):
                for file in files:
                    if self.is_image_file(file):
                        input_path = os.path.join(root, file)
                        
                        # 如果文件在跳过列表中，则不处理
                        if input_path in skip_set:
                            self.logger.info(f"跳过处理文件: {input_path}")
                            continue

                        # 计算相对输出路径
                        relative_path = os.path.relpath(root, input_folder)
                        if relative_path == ".":
                            output_dir = output_folder
                        else:
                            output_dir = os.path.join(output_folder, relative_path)
                        
                        output_path = os.path.join(output_dir, file)
                        
                        image_tasks.append({
                            "input_path": input_path,
                            "output_path": output_path,
                            "output_dir": output_dir
                        })
                        
                        # 记录文件夹映射关系
                        self.logger.debug(f"图片映射: {input_path} -> {output_path}")
            
            total_images = len(image_tasks)
            self.logger.info(f"共需要处理 {total_images} 张图片")
            
            # 按输出目录分组统计
            dir_counts = {}
            for task in image_tasks:
                output_dir = task["output_dir"]
                if output_dir not in dir_counts:
                    dir_counts[output_dir] = 0
                dir_counts[output_dir] += 1
            
            for output_dir, count in dir_counts.items():
                self.logger.info(f"输出目录 {output_dir}: {count} 张图片")
            
            if total_images == 0:
                return
            
            # 多线程处理图片
            processed_count = 0
            with ThreadPoolExecutor(max_workers=thread_count) as executor:
                # 提交所有任务
                future_to_task = {
                    executor.submit(
                        self._process_single_image,
                        task["input_path"],
                        task["output_path"],
                        task["output_dir"],
                        target_width,
                        target_height,
                        quality,
                        force_resize
                    ): task for task in image_tasks
                }
                
                # 处理完成的任务
                for future in as_completed(future_to_task):
                    if self._stop_processing:
                        for pending_future in future_to_task:
                            pending_future.cancel()
                        break
                        
                    task = future_to_task[future]
                    
                    try:
                        result = future.result()
                        if result:
                            processed_count += 1
                            
                        # 更新进度 (同时传递当前计数、总数和百分比)
                        if progress_callback:
                            progress_percentage = int((processed_count / total_images) * 100)
                            progress_callback(processed_count, total_images, progress_percentage)
                            
                        self.logger.log_progress(processed_count, total_images, "图片处理")
                        
                    except Exception as e:
                        self.logger.error(f"处理图片 {task['input_path']} 时发生错误: {str(e)}")
            
            self.logger.log_operation_end("批量处理图片", not self._stop_processing)
            self.logger.info(f"图片处理完成，成功处理 {processed_count}/{total_images} 张图片")
            
        except Exception as e:
            self.logger.exception(f"批量处理图片时发生错误: {str(e)}")
            raise
    
    def _process_single_image(self, input_path, output_path, output_dir,
                             target_width, target_height, quality, force_resize):
        """处理单张图片"""
        if self._stop_processing:
            return False
        try:
            # 确保输出目录存在
            os.makedirs(output_dir, exist_ok=True)
            
            with Image.open(input_path) as img:
                # 转换为RGB模式（用于JPEG保存）
                if img.mode in ("RGBA", "P"):
                    img = img.convert("RGB")
                
                # 计算新尺寸
                if force_resize:
                    # 强制调整到目标尺寸
                    new_size = (target_width, target_height)
                else:
                    # 按比例缩放
                    img.thumbnail((target_width, target_height), Image.LANCZOS)
                    new_size = img.size
                
                # 如果需要调整尺寸
                if new_size != img.size:
                    img = img.resize(new_size, Image.LANCZOS)

                if self._stop_processing:
                    return False

                # 保存图片
                save_kwargs = {}
                if output_path.lower().endswith(('.jpg', '.jpeg')):
                    save_kwargs = {
                        'quality': quality,
                        'optimize': True
                    }
                
                img.save(output_path, **save_kwargs)
                
            return True
            
        except Exception as e:
            self.logger.error(f"处理单张图片失败 {input_path}: {str(e)}")
            return False
    
    def stop_processing(self):
        """停止处理"""
        with self._processing_lock:
            self._stop_processing = True
            self.logger.info("收到停止处理请求")
    
    def is_processing_stopped(self):
        """检查是否已停止处理"""
        with self._processing_lock:
            return self._stop_processing 