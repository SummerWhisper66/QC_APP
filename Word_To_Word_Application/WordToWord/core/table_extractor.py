# WordToWord表格提取器
# -*- coding: utf-8 -*-

"""
表格提取器模块，用于从Word文档中提取表格内容和图片
"""

import os
import copy
from typing import List, Dict, Any, Optional
from docx import Document
from docx.table import Table
from docx.shared import Inches
from ..utils.logger import logger
from ..utils.file_utils import FileUtils


class TableExtractor:
    """Word文档表格提取器"""
    
    def __init__(self):
        """初始化表格提取器"""
        self.extracted_data = {}
    
    def extract_tables_from_document(self, doc_path: str) -> Dict[str, Any]:
        """
        从Word文档中提取所有表格内容
        
        Args:
            doc_path (str): Word文档路径
            
        Returns:
            Dict[str, Any]: 提取的表格数据
        """
        logger.info(f"开始提取文档表格: {doc_path}")
        
        if not FileUtils.is_word_document(doc_path):
            logger.error(f"不是有效的Word文档: {doc_path}")
            return {}
        
        if not FileUtils.validate_file_access(doc_path, 'r'):
            logger.error(f"无法访问文档: {doc_path}")
            return {}
        
        try:
            # 设置当前文件路径，用于生成唯一的图片文件名
            self.current_file_path = doc_path

            # 打开Word文档
            doc = Document(doc_path)

            # 提取表格数据
            tables_data = {
                'file_path': doc_path,
                'file_name': os.path.basename(doc_path),
                'tables': [],
                'has_tables': False,
                'table_count': 0,
                'extraction_success': False
            }
            
            # 遍历文档中的所有表格
            for i, table in enumerate(doc.tables):
                table_data = self._extract_single_table(table, i)
                if table_data:
                    tables_data['tables'].append(table_data)
            
            # 更新统计信息
            tables_data['table_count'] = len(tables_data['tables'])
            tables_data['has_tables'] = tables_data['table_count'] > 0
            tables_data['extraction_success'] = True

            logger.info(f"成功提取 {tables_data['table_count']} 个表格")
            return tables_data

        except Exception as e:
            logger.error(f"提取表格时发生错误: {str(e)}")
            return {
                'file_path': doc_path,
                'file_name': os.path.basename(doc_path),
                'tables': [],
                'has_tables': False,
                'table_count': 0,
                'extraction_success': False,
                'error': str(e)
            }
        finally:
            # 清理当前文件路径属性
            if hasattr(self, 'current_file_path'):
                delattr(self, 'current_file_path')
    
    def _extract_single_table(self, table: Table, table_index: int) -> Optional[Dict[str, Any]]:
        """
        提取单个表格的内容
        
        Args:
            table (Table): Word表格对象
            table_index (int): 表格索引
            
        Returns:
            Optional[Dict[str, Any]]: 表格数据，失败返回None
        """
        try:
            table_data = {
                'index': table_index,
                'rows': [],
                'row_count': len(table.rows),
                'col_count': len(table.columns) if table.rows else 0,
                'images': [],
                'has_images': False
            }
            
            # 遍历表格行
            for row_index, row in enumerate(table.rows):
                row_data = {
                    'index': row_index,
                    'cells': [],
                    'cell_count': len(row.cells)
                }
                
                # 遍历行中的单元格
                for cell_index, cell in enumerate(row.cells):
                    cell_data = self._extract_cell_content(cell, row_index, cell_index)
                    row_data['cells'].append(cell_data)
                    
                    # 收集单元格中的图片
                    if cell_data['images']:
                        table_data['images'].extend(cell_data['images'])
                
                table_data['rows'].append(row_data)
            
            # 更新图片统计信息
            table_data['has_images'] = len(table_data['images']) > 0

            # 场景一：简单表格复制，不需要重新排列
            # 保持原始表格结构和图片布局

            logger.debug(f"提取表格 {table_index}: {table_data['row_count']}行 x {table_data['col_count']}列, "
                        f"包含 {len(table_data['images'])} 张图片")

            return table_data
            
        except Exception as e:
            logger.error(f"提取表格 {table_index} 时发生错误: {str(e)}")
            return None
    
    def _extract_cell_content(self, cell, row_index: int, cell_index: int) -> Dict[str, Any]:
        """
        提取单元格内容
        
        Args:
            cell: Word单元格对象
            row_index (int): 行索引
            cell_index (int): 列索引
            
        Returns:
            Dict[str, Any]: 单元格数据
        """
        cell_data = {
            'row_index': row_index,
            'cell_index': cell_index,
            'text': '',
            'paragraphs': [],
            'images': [],
            'has_text': False,
            'has_images': False
        }
        
        try:
            # 提取文本内容
            cell_text = cell.text.strip()
            cell_data['text'] = cell_text
            cell_data['has_text'] = bool(cell_text)
            
            # 遍历单元格中的段落
            for para_index, paragraph in enumerate(cell.paragraphs):
                para_data = {
                    'index': para_index,
                    'text': paragraph.text.strip(),
                    'runs': []
                }
                
                # 遍历段落中的运行（runs）
                for run_index, run in enumerate(paragraph.runs):
                    run_data = {
                        'index': run_index,
                        'text': run.text,
                        'bold': run.bold,
                        'italic': run.italic,
                        'underline': run.underline
                    }
                    para_data['runs'].append(run_data)
                
                cell_data['paragraphs'].append(para_data)
                
                # 检查段落中的图片
                images = self._extract_images_from_paragraph(paragraph, row_index, cell_index, para_index)
                if images:
                    cell_data['images'].extend(images)
            
            # 更新图片统计信息
            cell_data['has_images'] = len(cell_data['images']) > 0
            
        except Exception as e:
            logger.error(f"提取单元格内容时发生错误 ({row_index}, {cell_index}): {str(e)}")
        
        return cell_data
    
    def _extract_images_from_paragraph(self, paragraph, row_index: int, cell_index: int, para_index: int) -> List[Dict[str, Any]]:
        """
        从段落中提取图片信息和数据

        Args:
            paragraph: Word段落对象
            row_index (int): 行索引
            cell_index (int): 列索引
            para_index (int): 段落索引

        Returns:
            List[Dict[str, Any]]: 图片信息列表
        """
        images = []

        try:
            # 检查段落中的内联形状（图片）
            for run in paragraph.runs:
                if hasattr(run, '_element'):
                    # 查找图片元素
                    for drawing in run._element.xpath('.//a:blip'):
                        embed_id = drawing.get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}embed')
                        if embed_id:
                            # 提取图片的实际数据和尺寸
                            image_data = self._extract_image_data(embed_id, paragraph._parent._parent._parent)
                            image_size = self._extract_image_size(run._element)

                            if image_data:
                                image_info = {
                                    'location': {
                                        'row': row_index,
                                        'cell': cell_index,
                                        'paragraph': para_index
                                    },
                                    'embed_id': embed_id,
                                    'type': 'inline_image',
                                    'extracted': True,
                                    'data': image_data['data'],
                                    'content_type': image_data['content_type'],
                                    'filename': image_data['filename'],
                                    'width': image_size.get('width'),
                                    'height': image_size.get('height')
                                }
                                images.append(image_info)

        except Exception as e:
            logger.error(f"提取段落图片时发生错误: {str(e)}")

        return images

    def _extract_image_data(self, embed_id: str, document) -> Optional[Dict[str, Any]]:
        """
        从文档中提取图片的实际数据

        Args:
            embed_id (str): 图片的嵌入ID
            document: Word文档对象

        Returns:
            Optional[Dict[str, Any]]: 图片数据字典，包含二进制数据、内容类型和文件名
        """
        try:
            # 获取文档的关系部分
            document_part = document.part

            # 通过embed_id获取图片关系
            if embed_id in document_part.rels:
                image_part = document_part.rels[embed_id].target_part

                # 获取图片数据
                image_data = image_part.blob
                content_type = image_part.content_type

                # 根据内容类型确定文件扩展名
                extension_map = {
                    'image/jpeg': '.jpg',
                    'image/jpg': '.jpg',
                    'image/png': '.png',
                    'image/gif': '.gif',
                    'image/bmp': '.bmp',
                    'image/tiff': '.tiff',
                    'image/webp': '.webp'
                }

                extension = extension_map.get(content_type, '.jpg')

                # 生成唯一的文件名，包含源文档标识符避免冲突
                import hashlib
                import time

                # 使用文档路径和当前时间戳生成唯一标识符
                doc_identifier = ""
                if hasattr(self, 'current_file_path') and self.current_file_path:
                    # 从文件路径生成短哈希
                    path_hash = hashlib.md5(self.current_file_path.encode()).hexdigest()[:8]
                    doc_identifier = f"_{path_hash}"
                else:
                    # 使用时间戳作为备选方案
                    doc_identifier = f"_{int(time.time() * 1000) % 100000}"

                filename = f"image_{embed_id}{doc_identifier}{extension}"

                return {
                    'data': image_data,
                    'content_type': content_type,
                    'filename': filename
                }

        except Exception as e:
            logger.error(f"提取图片数据时发生错误 (embed_id: {embed_id}): {str(e)}")

        return None

    def _extract_image_size(self, run_element) -> Dict[str, Any]:
        """
        从运行元素中提取图片的原始尺寸

        Args:
            run_element: 运行元素

        Returns:
            Dict[str, Any]: 包含width和height的字典
        """
        try:
            from docx.shared import Inches

            # 查找图片的尺寸信息
            for drawing in run_element.xpath('.//wp:extent'):
                cx = drawing.get('cx')  # 宽度（EMU单位）
                cy = drawing.get('cy')  # 高度（EMU单位）

                if cx and cy:
                    # 将EMU转换为英寸（1英寸 = 914400 EMU）
                    width_inches = int(cx) / 914400
                    height_inches = int(cy) / 914400

                    # 限制尺寸在合理范围内（最大3英寸）
                    max_size = 3.0
                    width_inches = min(width_inches, max_size)
                    height_inches = min(height_inches, max_size)

                    # 确保尺寸不为零或负数
                    width_inches = max(width_inches, 0.1)
                    height_inches = max(height_inches, 0.1)

                    return {
                        'width': Inches(width_inches),
                        'height': Inches(height_inches),
                        'width_emu': int(cx),
                        'height_emu': int(cy),
                        'width_inches_raw': width_inches,
                        'height_inches_raw': height_inches
                    }

            # 如果没有找到尺寸信息，尝试其他方法
            for inline in run_element.xpath('.//wp:inline'):
                for extent in inline.xpath('.//wp:extent'):
                    cx = extent.get('cx')
                    cy = extent.get('cy')

                    if cx and cy:
                        width_inches = int(cx) / 914400
                        height_inches = int(cy) / 914400

                        # 限制尺寸在合理范围内（最大3英寸）
                        max_size = 3.0
                        width_inches = min(width_inches, max_size)
                        height_inches = min(height_inches, max_size)

                        # 确保尺寸不为零或负数
                        width_inches = max(width_inches, 0.1)
                        height_inches = max(height_inches, 0.1)

                        return {
                            'width': Inches(width_inches),
                            'height': Inches(height_inches),
                            'width_emu': int(cx),
                            'height_emu': int(cy),
                            'width_inches_raw': width_inches,
                            'height_inches_raw': height_inches
                        }

        except Exception as e:
            logger.error(f"提取图片尺寸时发生错误: {str(e)}")

        return {}

    def get_extraction_summary(self, doc_path: str) -> Dict[str, Any]:
        """
        获取文档提取摘要信息

        Args:
            doc_path (str): 文档路径

        Returns:
            Dict[str, Any]: 提取摘要
        """
        if doc_path not in self.extracted_data:
            return {
                'file_path': doc_path,
                'extracted': False,
                'error': '文档未提取'
            }

        data = self.extracted_data[doc_path]
        return {
            'file_path': doc_path,
            'file_name': data.get('file_name', ''),
            'extracted': data.get('extraction_success', False),
            'table_count': data.get('table_count', 0),
            'has_tables': data.get('has_tables', False),
            'total_images': sum(len(table.get('images', [])) for table in data.get('tables', [])),
            'error': data.get('error', None)
        }

    def batch_extract_tables(self, file_paths: List[str]) -> Dict[str, Dict[str, Any]]:
        """
        批量提取多个文档的表格
        为每个文档创建独立的提取器实例，避免图片数据状态污染

        Args:
            file_paths (List[str]): 文档路径列表

        Returns:
            Dict[str, Dict[str, Any]]: 批量提取结果
        """
        logger.info(f"开始批量提取 {len(file_paths)} 个文档的表格")

        results = {}
        for doc_path in file_paths:
            try:
                # 为每个文档创建独立的提取器实例，避免状态污染
                independent_extractor = TableExtractor()
                table_data = independent_extractor.extract_tables_from_document(doc_path)

                # 使用深拷贝避免对象引用问题，确保每个文档的图片数据完全独立
                self.extracted_data[doc_path] = copy.deepcopy(table_data)
                results[doc_path] = copy.deepcopy(table_data)

                logger.debug(f"文档 {os.path.basename(doc_path)} 使用独立提取器实例处理完成")
            except Exception as e:
                logger.error(f"批量提取文档 {doc_path} 失败: {str(e)}")
                results[doc_path] = {
                    'file_path': doc_path,
                    'extraction_success': False,
                    'error': str(e)
                }

        logger.info(f"批量提取完成，成功: {sum(1 for r in results.values() if r.get('extraction_success', False))}")
        return results

    def _should_reorganize_table(self, table_data: Dict[str, Any]) -> bool:
        """
        场景一：不需要重新排列表格，保持原始结构

        Args:
            table_data (Dict[str, Any]): 表格数据

        Returns:
            bool: 始终返回False，保持原始表格结构
        """
        # 场景一：简单表格复制，不重新排列，保持原始表格结构
        return False


