"""
Excel处理核心模块
负责将处理后的图片插入到Excel文档中
"""

import os
import math
from openpyxl import Workbook
from openpyxl.drawing.image import Image as XLImage
from openpyxl.utils import get_column_letter
from ..utils.logger import get_logger
from ..config.constants import OUTPUT_EXCEL_FILENAME, DEFAULT_IMAGE_SPACING_HORIZONTAL, DEFAULT_IMAGE_SPACING_VERTICAL


class ExcelProcessor:
    """
    Excel处理器类
    负责创建Excel文档并插入图片
    """
    
    def __init__(self):
        self.logger = get_logger()
    
    def create_excel_with_images(self, image_folders, output_path, images_per_row=5, 
                                images_per_column=5, layout_mode="row",
                                cell_width_cm=9.13, cell_height_cm=6.79,
                                horizontal_spacing_cm=DEFAULT_IMAGE_SPACING_HORIZONTAL,
                                vertical_spacing_cm=DEFAULT_IMAGE_SPACING_VERTICAL,
                                excel_name=None, column_width_coefficient=8.5,
                                progress_callback=None, stop_check=None):
        """
        创建包含图片的Excel文档
        
        Args:
            image_folders: 图片文件夹字典 {folder_name: folder_path}
            output_path: 输出Excel文件路径
            images_per_row: 每行图片数量（行模式）
            images_per_column: 每列图片数量（列模式）
            layout_mode: 布局模式 ("row" 或 "column")
            cell_width_cm: 单元格图片宽度（厘米）
            cell_height_cm: 单元格图片高度（厘米）
            horizontal_spacing_cm: 图片水平间距（厘米）
            vertical_spacing_cm: 图片垂直间距（厘米）
            excel_name: Excel文件名称（不含扩展名），为None时使用默认名称
            column_width_coefficient: 列宽转换系数，控制图片间距精度
            progress_callback: 进度回调函数
        """
        try:
            self.logger.log_operation_start("创建Excel文档")
            self.logger.info(f"图片间距设置 - 水平: {horizontal_spacing_cm}cm, 垂直: {vertical_spacing_cm}cm")
            
            # 处理Excel文件名称
            if excel_name is None or excel_name.strip() == "":
                from ..config.constants import DEFAULT_EXCEL_NAME
                excel_name = DEFAULT_EXCEL_NAME
            excel_filename = f"{excel_name.strip()}.xlsx"
            self.logger.info(f"Excel文件名称: {excel_filename}")
            self.logger.info(f"列宽转换系数: {column_width_coefficient}")
            
            # 创建工作簿
            wb = Workbook()
            
            # 删除默认工作表
            default_sheet = wb.active
            wb.remove(default_sheet)
            
            # --- 进度计算改造：基于图片总数 ---
            # 1. 首先计算所有文件夹中的图片总数
            total_images_to_insert = sum(len(self._get_image_files(p)) for p in image_folders.values())
            self.logger.info(f"Excel创建阶段，总共需要插入 {total_images_to_insert} 张图片。")
            processed_images_count = 0

            # ---
            
            for folder_name, folder_path in image_folders.items():
                if stop_check and stop_check():
                    self.logger.info("用户取消处理，中止Excel创建")
                    return None
                self.logger.info(f"处理文件夹: {folder_name}")
                
                # 创建工作表
                ws = wb.create_sheet(title=self._sanitize_sheet_name(folder_name))
                
                # 获取文件夹中的图片
                image_files = self._get_image_files(folder_path)
                
                if image_files:
                    # 定义一个内部回调，用于在插入图片时更新总进度
                    def _image_insert_callback(count_in_sheet):
                        nonlocal processed_images_count
                        processed_images_count += 1
                        if progress_callback:
                            progress_percentage = int((processed_images_count / total_images_to_insert) * 100)
                            progress_callback(processed_images_count, total_images_to_insert, progress_percentage)

                    if layout_mode == "row":
                        self._insert_images_by_row(ws, image_files, images_per_row, 
                                                 cell_width_cm, cell_height_cm,
                                                 horizontal_spacing_cm, vertical_spacing_cm,
                                                 column_width_coefficient,
                                                 _image_insert_callback,
                                                 stop_check=stop_check) # 传递内部回调
                    else:
                        self._insert_images_by_column(ws, image_files, images_per_column,
                                                    cell_width_cm, cell_height_cm,
                                                    horizontal_spacing_cm, vertical_spacing_cm,
                                                    column_width_coefficient,
                                                    _image_insert_callback,
                                                    stop_check=stop_check) # 传递内部回调

                self.logger.log_progress(processed_images_count, total_images_to_insert, "工作表创建")

            if stop_check and stop_check():
                self.logger.info("用户取消处理，未保存Excel文件")
                return None

            # 保存Excel文件
            excel_output_path = os.path.join(output_path, excel_filename)
            wb.save(excel_output_path)
            
            self.logger.log_operation_end("创建Excel文档", True)
            self.logger.info(f"Excel文档已保存到: {excel_output_path}")
            
            return excel_output_path
            
        except Exception as e:
            self.logger.exception(f"创建Excel文档时发生错误: {str(e)}")
            raise
    
    def _sanitize_sheet_name(self, name):
        """
        清理工作表名称，确保符合Excel规范
        Excel工作表名称不能包含: \\ / ? * [ ]
        长度不能超过31个字符
        """
        # 替换非法字符
        invalid_chars = ['\\', '/', '?', '*', '[', ']']
        sanitized = name
        for char in invalid_chars:
            sanitized = sanitized.replace(char, '_')
        
        # 限制长度
        if len(sanitized) > 31:
            sanitized = sanitized[:31]
        
        # 确保不为空
        if not sanitized:
            sanitized = "Sheet"
        
        return sanitized
    
    def _get_image_files(self, folder_path):
        """获取文件夹中的所有图片文件"""
        image_files = []
        
        try:
            # 支持的图片扩展名
            image_extensions = {'.jpg', '.jpeg', '.png', '.bmp', '.tiff'}
            
            # *** BUG修复：仅遍历当前目录，不递归遍历子文件夹 ***
            # 原代码使用 os.walk() 会递归遍历所有子文件夹，导致图片重复计算
            if os.path.exists(folder_path):
                for file in sorted(os.listdir(folder_path)):
                    file_path = os.path.join(folder_path, file)
                    # 只处理文件，跳过子目录
                    if os.path.isfile(file_path):
                        _, ext = os.path.splitext(file)
                        if ext.lower() in image_extensions:
                            image_files.append(file_path)
                            
                self.logger.info(f"文件夹 {folder_path} 中找到 {len(image_files)} 张图片")
        
        except Exception as e:
            self.logger.warning(f"读取文件夹 {folder_path} 时发生错误: {str(e)}")
        
        return image_files
    
    def _insert_images_by_row(self, worksheet, image_files, images_per_row, 
                             cell_width_cm, cell_height_cm,
                             horizontal_spacing_cm, vertical_spacing_cm,
                             column_width_coefficient=8.5,
                             image_insert_callback=None,
                             stop_check=None):
        """按行插入图片 - 精确像素定位版本，确保间距可见"""
        try:
            self.logger.info(f"开始按行插入 {len(image_files)} 张图片，每行 {images_per_row} 张")
            self.logger.info(f"图片尺寸: {cell_width_cm}×{cell_height_cm}cm，间距: {horizontal_spacing_cm}×{vertical_spacing_cm}cm")
            
            # *** 全新方法：统一像素基准，精确单位转换 ***
            
            # 1. 基础转换常量（标准96DPI）
            PIXELS_PER_CM = 37.795276
            POINTS_PER_CM = 28.346457  # 1cm = 28.346457 points (1 point = 1/72 inch)
            
            # 2. 计算图片像素尺寸
            image_width_pixels = cell_width_cm * PIXELS_PER_CM
            image_height_pixels = cell_height_cm * PIXELS_PER_CM
            
            # 3. 计算间距像素尺寸
            horizontal_spacing_pixels = horizontal_spacing_cm * PIXELS_PER_CM
            vertical_spacing_pixels = vertical_spacing_cm * PIXELS_PER_CM
            
            # 4. 计算单元格总尺寸（厘米）
            cell_total_width_cm = cell_width_cm + horizontal_spacing_cm
            cell_total_height_cm = cell_height_cm + vertical_spacing_cm
            
            # 5. 精确的Excel单位转换
            # Excel列宽：使用用户设定的转换系数确保间距有效
            excel_column_width = cell_total_width_cm * column_width_coefficient
            # Excel行高：使用标准点数转换
            excel_row_height = cell_total_height_cm * POINTS_PER_CM  # 1cm = 28.346457 points
            
            self.logger.info(f"单元格尺寸详细信息:")
            self.logger.info(f"  - 图片像素: {image_width_pixels:.1f}×{image_height_pixels:.1f}px")
            self.logger.info(f"  - 间距像素: {horizontal_spacing_pixels:.1f}×{vertical_spacing_pixels:.1f}px")
            self.logger.info(f"  - 单元格总尺寸: {cell_total_width_cm:.2f}×{cell_total_height_cm:.2f}cm")
            self.logger.info(f"  - Excel单位: 列宽{excel_column_width:.2f}, 行高{excel_row_height:.2f}点")
            
            # 6. 预先设置所有列宽和行高
            max_cols = images_per_row
            max_rows = (len(image_files) + images_per_row - 1) // images_per_row
            
            # 设置列宽 - 确保每列都能容纳图片+间距
            for col_idx in range(1, max_cols + 1):
                column_letter = get_column_letter(col_idx)
                worksheet.column_dimensions[column_letter].width = excel_column_width
                self.logger.debug(f"设置列 {column_letter} 宽度: {excel_column_width:.2f} Excel单位")
            
            # 设置行高 - 确保每行都能容纳图片+间距
            for row_idx in range(1, max_rows + 1):
                worksheet.row_dimensions[row_idx].height = excel_row_height
                self.logger.debug(f"设置行 {row_idx} 高度: {excel_row_height:.2f} 点")
            
            # 7. 插入图片到单元格
            current_row = 1
            current_col = 1
            image_count = 0
            
            for image_path in image_files:
                if stop_check and stop_check():
                    self.logger.info("用户取消处理，中止图片插入")
                    return
                try:
                    # 创建图片对象
                    xl_img = XLImage(image_path)
                    
                    # 设置图片像素尺寸（严格按照用户设定）
                    xl_img.width = image_width_pixels
                    xl_img.height = image_height_pixels
                    
                    # *** 关键：图片位置精确定位 ***
                    cell_position = f"{get_column_letter(current_col)}{current_row}"
                    
                    # 图片锚定到单元格左上角
                    xl_img.anchor = cell_position
                    
                    # 插入图片
                    worksheet.add_image(xl_img, cell_position)
                    
                    self.logger.debug(f"插入图片 {image_count + 1}: {cell_position}")
                    self.logger.debug(f"  位置: 第{current_row}行第{current_col}列")
                    self.logger.debug(f"  图片尺寸: {image_width_pixels:.1f}×{image_height_pixels:.1f}px")
                    
                    # 更新位置
                    current_col += 1
                    image_count += 1
                    
                    # 调用回调更新总进度
                    if image_insert_callback:
                        image_insert_callback(image_count)
                    
                    # 换行逻辑
                    if current_col > images_per_row:
                        current_col = 1
                        current_row += 1
                
                except Exception as e:
                    self.logger.warning(f"插入图片 {image_path} 时发生错误: {str(e)}")
                    continue
        
            self.logger.info(f"按行插入完成")
            self.logger.info(f"  - 总图片数: {image_count}")
            self.logger.info(f"  - 布局: {current_row}行 × {min(images_per_row, image_count)}列")
            self.logger.info(f"  - 使用的转换系数: 列宽系数={column_width_coefficient}, 行高系数={POINTS_PER_CM:.2f}")
            
        except Exception as e:
            self.logger.error(f"按行插入图片时发生错误: {str(e)}")
            raise
    
    def _insert_images_by_column(self, worksheet, image_files, images_per_column,
                                cell_width_cm, cell_height_cm,
                                horizontal_spacing_cm, vertical_spacing_cm,
                                column_width_coefficient=8.5,
                                image_insert_callback=None,
                                stop_check=None):
        """按列插入图片 - 精确像素定位版本，确保间距可见"""
        try:
            self.logger.info(f"开始按列插入 {len(image_files)} 张图片，每列 {images_per_column} 张")
            self.logger.info(f"图片尺寸: {cell_width_cm}×{cell_height_cm}cm，间距: {horizontal_spacing_cm}×{vertical_spacing_cm}cm")
            
            # *** 全新方法：统一像素基准，精确单位转换 ***
            
            # 1. 基础转换常量（标准96DPI）
            PIXELS_PER_CM = 37.795276
            POINTS_PER_CM = 28.346457  # 1cm = 28.346457 points (1 point = 1/72 inch)
            
            # 2. 计算图片像素尺寸
            image_width_pixels = cell_width_cm * PIXELS_PER_CM
            image_height_pixels = cell_height_cm * PIXELS_PER_CM
            
            # 3. 计算间距像素尺寸
            horizontal_spacing_pixels = horizontal_spacing_cm * PIXELS_PER_CM
            vertical_spacing_pixels = vertical_spacing_cm * PIXELS_PER_CM
            
            # 4. 计算单元格总尺寸（厘米）
            cell_total_width_cm = cell_width_cm + horizontal_spacing_cm
            cell_total_height_cm = cell_height_cm + vertical_spacing_cm
            
            # 5. 精确的Excel单位转换
            # Excel列宽：使用用户设定的转换系数确保间距有效
            excel_column_width = cell_total_width_cm * column_width_coefficient
            # Excel行高：使用标准点数转换
            excel_row_height = cell_total_height_cm * POINTS_PER_CM  # 1cm = 28.346457 points
            
            self.logger.info(f"单元格尺寸详细信息:")
            self.logger.info(f"  - 图片像素: {image_width_pixels:.1f}×{image_height_pixels:.1f}px")
            self.logger.info(f"  - 间距像素: {horizontal_spacing_pixels:.1f}×{vertical_spacing_pixels:.1f}px")
            self.logger.info(f"  - 单元格总尺寸: {cell_total_width_cm:.2f}×{cell_total_height_cm:.2f}cm")
            self.logger.info(f"  - Excel单位: 列宽{excel_column_width:.2f}, 行高{excel_row_height:.2f}点")
            
            # 6. 预先设置所有列宽和行高
            max_cols = (len(image_files) + images_per_column - 1) // images_per_column
            max_rows = images_per_column
            
            # 设置列宽 - 确保每列都能容纳图片+间距
            for col_idx in range(1, max_cols + 1):
                column_letter = get_column_letter(col_idx)
                worksheet.column_dimensions[column_letter].width = excel_column_width
                self.logger.debug(f"设置列 {column_letter} 宽度: {excel_column_width:.2f} Excel单位")
            
            # 设置行高 - 确保每行都能容纳图片+间距
            for row_idx in range(1, max_rows + 1):
                worksheet.row_dimensions[row_idx].height = excel_row_height
                self.logger.debug(f"设置行 {row_idx} 高度: {excel_row_height:.2f} 点")
            
            # 7. 插入图片到单元格
            current_row = 1
            current_col = 1
            image_count = 0
            
            for image_path in image_files:
                if stop_check and stop_check():
                    self.logger.info("用户取消处理，中止图片插入")
                    return
                try:
                    # 创建图片对象
                    xl_img = XLImage(image_path)
                    
                    # 设置图片像素尺寸（严格按照用户设定）
                    xl_img.width = image_width_pixels
                    xl_img.height = image_height_pixels
                    
                    # *** 关键：图片位置精确定位 ***
                    cell_position = f"{get_column_letter(current_col)}{current_row}"
                    
                    # 图片锚定到单元格左上角
                    xl_img.anchor = cell_position
                    
                    # 插入图片
                    worksheet.add_image(xl_img, cell_position)
                    
                    self.logger.debug(f"插入图片 {image_count + 1}: {cell_position}")
                    self.logger.debug(f"  位置: 第{current_row}行第{current_col}列")
                    self.logger.debug(f"  图片尺寸: {image_width_pixels:.1f}×{image_height_pixels:.1f}px")
                    
                    # 更新位置
                    current_row += 1
                    image_count += 1
                    
                    # 调用回调更新总进度
                    if image_insert_callback:
                        image_insert_callback(image_count)
                    
                    # 换列逻辑
                    if current_row > images_per_column:
                        current_row = 1
                        current_col += 1
                
                except Exception as e:
                    self.logger.warning(f"插入图片 {image_path} 时发生错误: {str(e)}")
                    continue
        
            self.logger.info(f"按列插入完成")
            self.logger.info(f"  - 总图片数: {image_count}")
            self.logger.info(f"  - 布局: {current_col}列 × {min(images_per_column, image_count)}行")
            self.logger.info(f"  - 使用的转换系数: 列宽系数={column_width_coefficient}, 行高系数={POINTS_PER_CM:.2f}")
            
        except Exception as e:
            self.logger.error(f"按列插入图片时发生错误: {str(e)}")
            raise
    
    def get_workbook_info(self, folder_structure):
        """
        根据文件夹结构生成工作簿信息
        
        Args:
            folder_structure: 文件夹结构字典
            
        Returns:
            dict: 工作簿信息
        """
        workbook_info = {
            "worksheets": [],
            "total_images": 0
        }
        
        try:
            # 如果根目录有图片，创建一个"根目录"工作表
            if folder_structure.get("has_images_in_root", False):
                workbook_info["worksheets"].append({
                    "name": "根目录图片",
                    "folder_path": "root",
                    "image_count": 0  # 这里需要实际计算
                })
            
            # 为每个子文件夹创建工作表
            for folder_name, folder_info in folder_structure.get("subfolders", {}).items():
                worksheet_name = self._generate_worksheet_name(folder_name, folder_info)
                workbook_info["worksheets"].append({
                    "name": worksheet_name,
                    "folder_path": folder_info["path"],
                    "image_count": folder_info["image_count"]
                })
                workbook_info["total_images"] += folder_info["image_count"]
        
        except Exception as e:
            self.logger.error(f"生成工作簿信息时发生错误: {str(e)}")
        
        return workbook_info
    
    def _generate_worksheet_name(self, folder_name, folder_info):
        """生成工作表名称"""
        # 如果有嵌套文件夹，使用下划线连接
        if folder_info.get("has_subfolders", False):
            # 这里可以根据需要实现更复杂的命名逻辑
            return f"{folder_name}_包含子文件夹"
        else:
            return folder_name
    
    def calculate_aspect_ratio(self, width, height):
        """
        计算并返回最简整数宽高比。
        
        Args:
            width (int): 宽度
            height (int): 高度
            
        Returns:
            str: 格式为 "W:H" 的最简整数比字符串
        """
        if height == 0 or width == 0:
            return "N/A"  # 处理0的情况，避免除以0的错误
        
        try:
            # 计算最大公约数
            common_divisor = math.gcd(width, height)
            
            # 计算最简比
            simple_width = width // common_divisor
            simple_height = height // common_divisor
            
            return f"{simple_width}:{simple_height}"
            
        except Exception as e:
            self.logger.error(f"计算宽高比时发生错误: {e}")
            return f"{width}:{height}"  # 出错时返回原始比例 