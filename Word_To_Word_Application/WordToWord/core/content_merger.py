# WordToWord内容合并器
# -*- coding: utf-8 -*-

"""
内容合并器模块，用于将提取的表格内容合并到目标Word文档
"""

import os
import tempfile
from typing import List, Dict, Any, Optional, Tuple
from docx import Document
from docx.shared import Inches, Pt, Cm
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT
from docx.oxml.shared import qn
from ..utils.logger import logger
from ..utils.file_utils import FileUtils
from ..utils.constants import ScenarioType
from ..SceneOne.scene_one_merger import SceneOneMerger


class ContentMerger:
    """Word文档内容合并器"""
    
    def __init__(self):
        """初始化内容合并器"""
        self.target_document = None
        self.target_doc_path = None
        self.scene_one_merger = SceneOneMerger(self)
        self.merge_results = {}
    
    def load_target_document(self, doc_path: str) -> bool:
        """
        加载目标Word文档
        
        Args:
            doc_path (str): 目标文档路径
            
        Returns:
            bool: 是否成功加载
        """
        logger.info(f"加载目标文档: {doc_path}")
        
        if not FileUtils.is_word_document(doc_path):
            logger.error(f"不是有效的Word文档: {doc_path}")
            return False
        
        if not FileUtils.validate_file_access(doc_path, 'rw'):
            logger.error(f"无法访问目标文档: {doc_path}")
            return False
        
        try:
            self.target_document = Document(doc_path)
            self.target_doc_path = doc_path
            logger.info("目标文档加载成功")
            return True
            
        except Exception as e:
            logger.error(f"加载目标文档失败: {str(e)}")
            return False
    
    def find_headers_in_document(self) -> Dict[str, Dict[str, Any]]:
        """
        查找目标文档中的所有标题

        Returns:
            Dict[str, Dict[str, Any]]: 标题信息字典
        """
        if not self.target_document:
            logger.error("目标文档未加载")
            return {}

        headers = {}

        try:
            for i, paragraph in enumerate(self.target_document.paragraphs):
                header_text = paragraph.text.strip()
                if not header_text:
                    continue

                level = None
                is_header = False

                # 方法1：检查段落样式是否为标题
                if paragraph.style.name.startswith('Heading'):
                    level = int(paragraph.style.name.split()[-1]) if paragraph.style.name.split()[-1].isdigit() else 1
                    is_header = True

                # 方法2：检查是否为加粗且独立的段落（可能是标题）
                elif self._is_likely_header(paragraph):
                    # 根据内容特征判断标题级别
                    level = self._guess_header_level(header_text, i)
                    is_header = True

                if is_header and header_text:
                    # 为了处理重复的标题名称，使用位置索引作为唯一键
                    unique_key = f"{header_text}_{i}"
                    headers[unique_key] = {
                        'text': header_text,
                        'level': level,
                        'paragraph_index': i,
                        'paragraph': paragraph,
                        'is_primary': level == 1,
                        'is_secondary': level == 2,
                        'unique_key': unique_key
                    }

            logger.info(f"找到 {len(headers)} 个标题")
            return headers

        except Exception as e:
            logger.error(f"查找标题时发生错误: {str(e)}")
            return {}

    def _is_likely_header(self, paragraph) -> bool:
        """
        判断段落是否可能是标题

        Args:
            paragraph: Word段落对象

        Returns:
            bool: 是否可能是标题
        """
        try:
            text = paragraph.text.strip()
            if not text:
                return False

            # 检查是否为加粗
            is_bold = False
            for run in paragraph.runs:
                if run.bold:
                    is_bold = True
                    break

            # 检查文本长度（标题通常较短）
            is_short = len(text) < 100

            # 检查是否包含常见标题特征
            has_header_features = (
                text.isupper() or  # 全大写
                any(keyword in text.lower() for keyword in ['inspection', 'check', 'test', 'report', 'goods', 'box']) or
                text.replace(' ', '').replace('_', '').isalnum()  # 只包含字母数字
            )

            return is_bold and is_short and has_header_features

        except Exception:
            return False

    def _guess_header_level(self, text: str, paragraph_index: int) -> int:
        """
        根据文本特征猜测标题级别

        Args:
            text (str): 标题文本
            paragraph_index (int): 段落索引

        Returns:
            int: 标题级别
        """
        # 简单的启发式规则
        if '_' in text or '/' in text:
            return 2  # 包含分隔符的可能是二级标题
        elif len(text) < 30 and not ' ' in text:
            return 1  # 短且无空格的可能是一级标题
        else:
            return 1  # 默认为一级标题

    def create_missing_titles(self, missing_titles: Dict[str, Any]) -> bool:
        """
        创建缺失的标题

        Args:
            missing_titles (Dict[str, Any]): 缺失标题信息

        Returns:
            bool: 是否成功创建
        """
        if not self.target_document:
            logger.error("目标文档未加载")
            return False

        if not missing_titles:
            logger.info("没有需要创建的标题")
            return True

        try:
            # 在文档末尾创建缺失的标题
            for file_name, title_info in missing_titles.items():
                if 'missing_level1' in title_info:
                    for title in title_info['missing_level1']:
                        self._add_header_at_end(title, 1)
                        logger.info(f"创建一级标题: {title}")

                if 'missing_level2' in title_info:
                    for parent_title, sub_titles in title_info['missing_level2'].items():
                        # 确保父标题存在
                        if parent_title not in [p.text.strip() for p in self.target_document.paragraphs]:
                            self._add_header_at_end(parent_title, 1)
                            logger.info(f"创建父级标题: {parent_title}")

                        # 创建子标题
                        for sub_title in sub_titles:
                            self._add_header_at_end(sub_title, 2)
                            logger.info(f"创建二级标题: {sub_title}")

            return True

        except Exception as e:
            logger.error(f"创建缺失标题时发生错误: {str(e)}")
            return False

    def _add_header_at_end(self, title: str, level: int):
        """
        在文档末尾添加标题

        Args:
            title (str): 标题文本
            level (int): 标题级别
        """
        try:
            # 添加一个空段落
            paragraph = self.target_document.add_paragraph()

            # 设置标题样式
            if level == 1:
                paragraph.style = 'Heading 1'
            elif level == 2:
                paragraph.style = 'Heading 2'
            else:
                paragraph.style = 'Heading 1'  # 默认为一级标题

            # 设置标题文本
            paragraph.text = title

            # 添加一个空段落作为内容区域
            self.target_document.add_paragraph()

        except Exception as e:
            logger.error(f"添加标题 '{title}' 时发生错误: {str(e)}")
            # 如果样式设置失败，尝试手动设置格式
            try:
                paragraph = self.target_document.add_paragraph(title)
                run = paragraph.runs[0] if paragraph.runs else paragraph.add_run(title)
                run.bold = True
                if level == 1:
                    run.font.size = Pt(16)
                else:
                    run.font.size = Pt(14)
                self.target_document.add_paragraph()
            except Exception as e2:
                logger.error(f"手动设置标题格式也失败: {str(e2)}")

    def check_missing_titles(self, matching_info: Dict[str, Any], scenario_type: int) -> Dict[str, Any]:
        """
        检查缺失的标题

        Args:
            matching_info (Dict[str, Any]): 文件匹配信息
            scenario_type (int): 场景类型

        Returns:
            Dict[str, Any]: 缺失标题信息
        """
        if not self.target_document:
            logger.error("目标文档未加载")
            return {}

        # 获取现有标题
        existing_headers = self.find_headers_in_document()
        # 提取纯标题文本（去除索引后缀）
        header_texts = [header_info['text'] for header_info in existing_headers.values()]
        missing_titles = {}

        try:
            for file_name, match_info in matching_info.items():
                file_missing = {}

                if scenario_type == ScenarioType.SCENARIO_ONE:
                    # 使用场景一合并器检查缺失标题
                    scene_one_missing = self.scene_one_merger.check_missing_titles(
                        {file_name: match_info}, header_texts
                    )
                    if scene_one_missing:
                        file_missing.update(scene_one_missing.get(file_name, {}))

                if file_missing:
                    missing_titles[file_name] = file_missing

            if missing_titles:
                logger.warning(f"检测到 {len(missing_titles)} 个文件需要创建缺失标题")
            else:
                logger.info("所有标题都存在，无需创建")

            return missing_titles

        except Exception as e:
            logger.error(f"检查缺失标题时发生错误: {str(e)}")
            return {}

    def find_insertion_point(self, target_location: str, headers: Dict[str, Dict[str, Any]]) -> Optional[int]:
        """
        查找插入点位置
        
        Args:
            target_location (str): 目标位置（如 "RF01AM505DS07" 或 "IM12KB27/Outer Box Inspection"）
            headers (Dict[str, Dict[str, Any]]): 标题信息
            
        Returns:
            Optional[int]: 插入点的段落索引，未找到返回None
        """
        if '/' in target_location:
            # 二级标题匹配
            primary, secondary = target_location.split('/', 1)
            return self._find_secondary_header_insertion_point(primary, secondary, headers)
        else:
            # 一级标题匹配
            return self._find_primary_header_insertion_point(target_location, headers)
    
    def _find_primary_header_insertion_point(self, header_name: str, headers: Dict[str, Dict[str, Any]]) -> Optional[int]:
        """
        查找一级标题的插入点

        Args:
            header_name (str): 标题名称
            headers (Dict[str, Dict[str, Any]]): 标题信息

        Returns:
            Optional[int]: 插入点索引
        """
        # 精确匹配（通过文本内容匹配）
        for unique_key, header_info in headers.items():
            if header_info.get('text', '').strip() == header_name.strip():
                return header_info['paragraph_index'] + 1

        # 模糊匹配（通过文本内容匹配）
        for unique_key, header_info in headers.items():
            header_text = header_info.get('text', '').strip()
            if header_name in header_text or header_text in header_name:
                return header_info['paragraph_index'] + 1

        logger.warning(f"未找到匹配的一级标题: {header_name}")
        return None
    
    def _find_secondary_header_insertion_point(self, primary: str, secondary: str, headers: Dict[str, Dict[str, Any]]) -> Optional[int]:
        """
        查找二级标题的插入点

        Args:
            primary (str): 一级标题名称
            secondary (str): 二级标题名称
            headers (Dict[str, Dict[str, Any]]): 标题信息

        Returns:
            Optional[int]: 插入点索引
        """
        # 首先查找一级标题
        primary_found = False
        primary_index = None

        for unique_key, header_info in headers.items():
            header_text = header_info.get('text', '').strip()
            if header_info['is_primary'] and (primary in header_text or header_text in primary):
                primary_found = True
                primary_index = header_info['paragraph_index']
                break

        if not primary_found:
            logger.warning(f"未找到匹配的一级标题: {primary}")
            return None

        # 在一级标题后查找二级标题
        for unique_key, header_info in headers.items():
            header_text = header_info.get('text', '').strip()
            if (header_info['is_secondary'] and
                header_info['paragraph_index'] > primary_index and
                (secondary in header_text or header_text in secondary)):
                return header_info['paragraph_index'] + 1

        logger.warning(f"未找到匹配的二级标题: {primary}/{secondary}")
        return None
    
    def insert_table_content(self, table_data: Dict[str, Any], insertion_point: int, target_location: str = None) -> bool:
        """
        在指定位置插入表格内容

        Args:
            table_data (Dict[str, Any]): 表格数据
            insertion_point (int): 插入点索引
            target_location (str): 目标标题名称，用于清除现有内容

        Returns:
            bool: 是否成功插入
        """
        if not self.target_document:
            logger.error("目标文档未加载")
            return False

        try:
            # 如果指定了目标位置，先清除该标题下的现有内容
            if target_location:
                self._clear_content_under_header(target_location, insertion_point)

            # 在指定位置插入表格（多个表格都插在同一段落前，后插入的表格自然排在前一个之后）
            for table_info in table_data.get('tables', []):
                if not self._insert_single_table(table_info, insertion_point):
                    logger.warning(f"插入表格 {table_info.get('index', 'unknown')} 失败")
                    return False

            logger.info(f"成功插入 {len(table_data.get('tables', []))} 个表格")
            return True

        except Exception as e:
            logger.error(f"插入表格内容时发生错误: {str(e)}")
            return False
    
    def _insert_single_table(self, table_info: Dict[str, Any], insertion_point: int) -> bool:
        """
        插入单个表格
        
        Args:
            table_info (Dict[str, Any]): 表格信息
            insertion_point (int): 插入点
            
        Returns:
            bool: 是否成功
        """
        try:
            rows = table_info.get('rows', [])
            if not rows:
                logger.warning("表格无行数据，跳过插入")
                return True

            # 检查表格是否有实际内容（文本或图片）
            has_content = False
            for row in rows:
                for cell in row.get('cells', []):
                    if cell.get('text', '').strip() or cell.get('has_images', False):
                        has_content = True
                        break
                if has_content:
                    break

            if not has_content:
                logger.info("表格无实际内容，但仍然插入表格结构")
                # 即使没有内容，我们也插入表格结构
            
            # 创建新表格
            row_count = len(rows)
            col_count = max(len(row.get('cells', [])) for row in rows) if rows else 1
            
            # 在指定位置插入表格
            if insertion_point < len(self.target_document.paragraphs):
                # 在指定段落位置插入表格
                target_paragraph = self.target_document.paragraphs[insertion_point]

                # 创建表格并插入到指定位置
                table = self._insert_table_at_paragraph(target_paragraph, row_count, col_count)
            else:
                # 在文档末尾添加
                table = self.target_document.add_table(rows=row_count, cols=col_count)

            # 为表格应用自动调整设置
            try:
                self._apply_table_autofit(table)
                logger.info("已为表格设置自动调整")
            except Exception as autofit_error:
                logger.warning(f"为表格设置自动调整失败: {str(autofit_error)}")

            # 填充表格内容
            for row_index, row_data in enumerate(rows):
                cells = row_data.get('cells', [])
                for cell_index, cell_data in enumerate(cells):
                    if cell_index < col_count:
                        target_cell = table.cell(row_index, cell_index)
                        self._fill_cell_content(target_cell, cell_data)

            return True
            
        except Exception as e:
            logger.error(f"插入单个表格时发生错误: {str(e)}")
            return False
    
    def _fill_cell_content(self, target_cell, cell_data: Dict[str, Any]):
        """
        填充单元格内容

        Args:
            target_cell: 目标单元格
            cell_data (Dict[str, Any]): 单元格数据
        """
        try:
            # 清空单元格
            target_cell.text = ""

            # 添加文本内容
            text_content = cell_data.get('text', '').strip()
            if text_content:
                target_cell.text = text_content

            # 安全的图片插入策略 - 使用固定尺寸避免尺寸计算错误
            if cell_data.get('has_images', False):
                images = cell_data.get('images', [])
                logger.info(f"单元格包含 {len(images)} 张图片 - 使用安全固定尺寸插入")

                # 使用安全的图片插入方法，完全避免原始尺寸数据
                self._safe_insert_images_with_fixed_size(target_cell, images)

            # 如果既没有文本也没有图片，添加空白占位符
            if not text_content and not cell_data.get('has_images', False):
                target_cell.text = " "  # 添加一个空格作为占位符

        except Exception as e:
            logger.error(f"填充单元格内容时发生错误: {str(e)}")
    
    def save_target_document(self, output_path: Optional[str] = None) -> bool:
        """
        保存目标文档（简化版本）

        Args:
            output_path (Optional[str]): 输出路径，为None时覆盖原文档

        Returns:
            bool: 是否成功保存
        """
        if not self.target_document:
            logger.error("目标文档未加载")
            return False

        save_path = output_path or self.target_doc_path

        try:
            # 使用最简单的保存方式，避免复杂操作
            self.target_document.save(save_path)
            logger.info(f"目标文档已保存: {save_path}")
            return True

        except Exception as e:
            logger.error(f"保存目标文档失败: {str(e)}")
            return False

    def _clear_content_under_header(self, header_name: str, start_index: int):
        """
        清除指定标题下的现有内容（包括段落和表格）

        Args:
            header_name (str): 标题名称
            start_index (int): 开始清除的段落索引
        """
        try:
            headers = self.find_headers_in_document()

            # 查找匹配的标题（通过文本内容匹配，而不是键匹配）
            header_info = None
            search_name = header_name.strip()
            for unique_key, info in headers.items():
                if info.get('text', '').strip() == search_name:
                    header_info = info
                    break

            # 与插入点逻辑保持一致：精确匹配失败时按包含关系模糊匹配
            if header_info is None:
                for unique_key, info in headers.items():
                    header_text = info.get('text', '').strip()
                    if header_text and (search_name in header_text or header_text in search_name):
                        header_info = info
                        break

            # 兜底：insertion_point 由标题 paragraph_index + 1 计算而来，据此定位标题
            if header_info is None and isinstance(start_index, int) and start_index > 0:
                for unique_key, info in headers.items():
                    if info.get('paragraph_index') == start_index - 1:
                        header_info = info
                        break

            if header_info is None:
                logger.warning(f"未找到标题: {header_name}")
                return
            header_level = header_info.get('level', 1)
            header_index = header_info.get('paragraph_index')

            # 找到下一个同级或更高级标题的位置（复用统一的标题识别，含加粗伪标题）
            next_header_index = len(self.target_document.paragraphs)
            for info in headers.values():
                idx = info.get('paragraph_index')
                if idx is not None and idx > header_index and info.get('level', 1) <= header_level:
                    if idx < next_header_index:
                        next_header_index = idx

            # 首先删除标题下的所有表格（通过XML直接删除）
            self._delete_all_tables_under_header(header_index, next_header_index)

            # 删除标题下的内容（从插入点到下一个标题之间的内容）
            delete_start = max(start_index, header_index + 1)
            delete_end = next_header_index

            if delete_start < delete_end:
                # 获取要删除的段落范围
                paragraphs_to_delete = []
                for i in range(delete_start, delete_end):
                    if i < len(self.target_document.paragraphs):
                        paragraphs_to_delete.append(self.target_document.paragraphs[i])

                # 删除段落
                deleted_count = 0
                for para in paragraphs_to_delete:
                    try:
                        # 删除段落本身
                        p = para._element
                        p.getparent().remove(p)
                        deleted_count += 1
                    except Exception as e:
                        logger.warning(f"删除段落时出错: {str(e)}")

                logger.info(f"清除标题 '{header_name}' 下的 {deleted_count} 个段落和相关表格")
            else:
                logger.info(f"清除标题 '{header_name}' 下的表格（无段落需要删除）")

        except Exception as e:
            logger.error(f"清除标题下内容时发生错误: {str(e)}")

    def _delete_all_tables_under_header(self, header_index: int, next_header_index: int):
        """
        删除指定标题下的所有表格（通过XML直接操作）

        Args:
            header_index (int): 标题段落索引
            next_header_index (int): 下一个标题段落索引
        """
        try:
            if header_index >= len(self.target_document.paragraphs):
                logger.warning("标题索引超出范围")
                return

            # 获取标题段落的XML元素
            header_para_element = self.target_document.paragraphs[header_index]._element

            # 获取下一个标题段落的XML元素（如果存在）
            next_header_element = None
            if next_header_index < len(self.target_document.paragraphs):
                next_header_element = self.target_document.paragraphs[next_header_index]._element

            # 从标题后开始遍历XML元素
            current_element = header_para_element.getnext()
            deleted_tables = 0

            while current_element is not None:
                next_element = current_element.getnext()

                # 如果遇到下一个标题，停止删除
                if next_header_element is not None and current_element == next_header_element:
                    break

                # 如果是表格元素，删除它
                if current_element.tag.endswith('tbl'):
                    current_element.getparent().remove(current_element)
                    deleted_tables += 1
                    logger.debug(f"删除了标题下的表格 {deleted_tables}")

                # 如果遇到段落且是标题，检查是否应该停止
                elif current_element.tag.endswith('p'):
                    # 检查这个段落是否是下一个同级或更高级标题
                    try:
                        # 通过段落索引判断是否到达下一个标题
                        para_index = self._get_paragraph_index_by_element(current_element)
                        if para_index is not None and para_index >= next_header_index:
                            break
                    except:
                        pass

                current_element = next_element

            if deleted_tables > 0:
                logger.info(f"通过XML删除了 {deleted_tables} 个表格")
            else:
                logger.debug("标题下没有找到表格需要删除")

        except Exception as e:
            logger.error(f"删除标题下表格时发生错误: {str(e)}")

    def _delete_tables_after_paragraph(self, paragraph):
        """
        删除指定段落后的表格

        Args:
            paragraph: 段落对象
        """
        try:
            # 检查段落后的下一个元素是否是表格
            current_element = paragraph._element
            next_element = current_element.getnext()

            while next_element is not None:
                # 如果下一个元素是表格，删除它
                if next_element.tag.endswith('tbl'):
                    table_to_delete = next_element
                    next_element = next_element.getnext()  # 先获取下一个元素
                    table_to_delete.getparent().remove(table_to_delete)
                    logger.debug("删除了段落后的表格")
                else:
                    # 如果不是表格，停止检查
                    break

        except Exception as e:
            logger.warning(f"删除段落后表格时出错: {str(e)}")

    def _delete_orphaned_tables_under_header(self, header_index: int, next_header_index: int):
        """
        删除标题下可能存在的孤立表格

        Args:
            header_index (int): 标题段落索引
            next_header_index (int): 下一个标题段落索引
        """
        try:
            # 获取文档的根元素
            body = self.target_document._body._element

            # 找到标题段落对应的元素
            if header_index < len(self.target_document.paragraphs):
                header_para_element = self.target_document.paragraphs[header_index]._element

                # 从标题后开始检查
                current_element = header_para_element.getnext()

                while current_element is not None:
                    next_element = current_element.getnext()

                    # 如果是表格，删除它
                    if current_element.tag.endswith('tbl'):
                        current_element.getparent().remove(current_element)
                        logger.debug("删除了孤立表格")
                    # 如果遇到段落，检查是否是下一个标题
                    elif current_element.tag.endswith('p'):
                        # 检查这个段落是否是下一个标题的开始
                        para_index = self._get_paragraph_index_by_element(current_element)
                        if para_index is not None and para_index >= next_header_index:
                            break

                    current_element = next_element

        except Exception as e:
            logger.warning(f"删除孤立表格时出错: {str(e)}")

    def _get_paragraph_index_by_element(self, para_element):
        """
        根据段落元素获取其在文档中的索引

        Args:
            para_element: 段落元素

        Returns:
            int: 段落索引，未找到返回None
        """
        try:
            for i, para in enumerate(self.target_document.paragraphs):
                if para._element == para_element:
                    return i
            return None
        except:
            return None

    def _insert_table_at_paragraph(self, target_paragraph, row_count: int, col_count: int):
        """
        在指定段落位置插入表格

        Args:
            target_paragraph: 目标段落
            row_count (int): 行数
            col_count (int): 列数

        Returns:
            Table: 创建的表格对象
        """
        try:
            from docx.oxml import OxmlElement
            from docx.oxml.ns import qn
            from docx.table import Table

            # 创建表格元素
            tbl_element = OxmlElement('w:tbl')

            # 创建表格属性
            tbl_props = OxmlElement('w:tblPr')

            # 添加表格边框
            tbl_borders = OxmlElement('w:tblBorders')

            # 定义边框样式
            border_attrs = {
                qn('w:val'): 'single',
                qn('w:sz'): '4',
                qn('w:space'): '0',
                qn('w:color'): '000000'
            }

            # 添加各个方向的边框
            for border_name in ['top', 'left', 'bottom', 'right', 'insideH', 'insideV']:
                border_element = OxmlElement(f'w:{border_name}')
                for attr, value in border_attrs.items():
                    border_element.set(attr, value)
                tbl_borders.append(border_element)

            tbl_props.append(tbl_borders)

            # 添加表格宽度 - 设置为100%宽度以适应窗口
            tbl_width = OxmlElement('w:tblW')
            tbl_width.set(qn('w:w'), '5000')  # 100% 宽度
            tbl_width.set(qn('w:type'), 'pct')  # 百分比类型
            tbl_props.append(tbl_width)

            # 添加表格居中对齐
            tbl_jc = OxmlElement('w:jc')
            tbl_jc.set(qn('w:val'), 'center')
            tbl_props.append(tbl_jc)

            # 添加表格布局类型 - 自动调整
            tbl_layout = OxmlElement('w:tblLayout')
            tbl_layout.set(qn('w:type'), 'autofit')
            tbl_props.append(tbl_layout)

            tbl_element.append(tbl_props)

            # 创建表格网格 - 使用相等的列宽百分比
            tbl_grid = OxmlElement('w:tblGrid')
            col_width_pct = 5000 // col_count  # 平均分配宽度百分比
            for _ in range(col_count):
                grid_col = OxmlElement('w:gridCol')
                grid_col.set(qn('w:w'), str(col_width_pct))  # 使用百分比宽度
                tbl_grid.append(grid_col)
            tbl_element.append(tbl_grid)

            # 创建表格行
            for _ in range(row_count):
                tr_element = OxmlElement('w:tr')

                # 创建表格单元格
                for _ in range(col_count):
                    tc_element = OxmlElement('w:tc')

                    # 添加单元格属性
                    tc_props = OxmlElement('w:tcPr')

                    # 添加单元格宽度 - 使用百分比自动调整
                    tc_width = OxmlElement('w:tcW')
                    tc_width.set(qn('w:w'), str(col_width_pct))  # 使用计算的百分比宽度
                    tc_width.set(qn('w:type'), 'pct')  # 百分比类型
                    tc_props.append(tc_width)

                    # 添加单元格底纹
                    shd = OxmlElement('w:shd')
                    shd.set(qn('w:val'), 'clear')
                    shd.set(qn('w:color'), 'auto')
                    shd.set(qn('w:fill'), 'F2F2F2')  # 浅灰色底纹
                    tc_props.append(shd)

                    # 添加单元格边距
                    tc_mar = OxmlElement('w:tcMar')
                    for margin in ['top', 'left', 'bottom', 'right']:
                        mar_element = OxmlElement(f'w:{margin}')
                        mar_element.set(qn('w:w'), '108')  # 1.5pt
                        mar_element.set(qn('w:type'), 'dxa')
                        tc_mar.append(mar_element)
                    tc_props.append(tc_mar)

                    tc_element.append(tc_props)

                    # 添加段落到单元格
                    p_element = OxmlElement('w:p')

                    # 添加段落属性（居中对齐）
                    p_props = OxmlElement('w:pPr')
                    jc = OxmlElement('w:jc')
                    jc.set(qn('w:val'), 'center')
                    p_props.append(jc)
                    p_element.append(p_props)

                    tc_element.append(p_element)

                    tr_element.append(tc_element)

                tbl_element.append(tr_element)

            # 将表格插入到目标段落前
            target_paragraph._element.getparent().insert(
                target_paragraph._element.getparent().index(target_paragraph._element),
                tbl_element
            )

            # 创建表格对象
            table = Table(tbl_element, self.target_document)

            # 设置表格自动调整到窗口宽度
            try:
                # 设置表格样式为自动调整到窗口
                table.autofit = True
                table.allow_autofit = True

                # 通过XML设置AutoFit属性
                tbl_props = table._element.find('.//w:tblPr', table._element.nsmap)
                if tbl_props is not None:
                    # 确保表格布局为autofit
                    tbl_layout = tbl_props.find('.//w:tblLayout', table._element.nsmap)
                    if tbl_layout is None:
                        tbl_layout = OxmlElement('w:tblLayout')
                        tbl_layout.set(qn('w:type'), 'autofit')
                        tbl_props.append(tbl_layout)
                    else:
                        tbl_layout.set(qn('w:type'), 'autofit')

                logger.info("已设置表格自动调整到窗口宽度")
            except Exception as e:
                logger.warning(f"设置表格自动调整失败: {str(e)}")

            # 为表格的每个单元格设置底纹
            self._apply_table_cell_shading(table)

            # 为表格的每个单元格设置居中对齐
            self._apply_table_cell_alignment(table)

            logger.info(f"成功在段落位置插入 {row_count}x{col_count} 表格")
            return table

        except Exception as e:
            logger.error(f"在段落位置插入表格时发生错误: {str(e)}")
            # 回退到文档末尾添加
            fallback_table = self.target_document.add_table(rows=row_count, cols=col_count)

            # 为回退表格也设置自动调整
            try:
                self._apply_table_autofit(fallback_table)
                logger.info("已为回退表格设置自动调整")
            except Exception as autofit_error:
                logger.warning(f"为回退表格设置自动调整失败: {str(autofit_error)}")

            return fallback_table

    def _apply_table_autofit(self, table):
        """
        为表格应用自动调整设置、边框和底纹

        Args:
            table: 表格对象
        """
        try:
            from docx.oxml import OxmlElement
            from docx.oxml.ns import qn

            # 设置表格宽度为100%
            table_element = table._element
            tbl_props = table_element.find('.//w:tblPr', table_element.nsmap)

            if tbl_props is not None:
                # 设置表格宽度
                tbl_width = tbl_props.find('.//w:tblW', table_element.nsmap)
                if tbl_width is None:
                    tbl_width = OxmlElement('w:tblW')
                    tbl_props.append(tbl_width)
                tbl_width.set(qn('w:w'), '5000')  # 100% 宽度
                tbl_width.set(qn('w:type'), 'pct')  # 百分比类型

                # 设置表格布局为autofit
                tbl_layout = tbl_props.find('.//w:tblLayout', table_element.nsmap)
                if tbl_layout is None:
                    tbl_layout = OxmlElement('w:tblLayout')
                    tbl_props.append(tbl_layout)
                tbl_layout.set(qn('w:type'), 'autofit')

                # 设置表格居中对齐
                tbl_jc = tbl_props.find('.//w:jc', table_element.nsmap)
                if tbl_jc is None:
                    tbl_jc = OxmlElement('w:jc')
                    tbl_props.append(tbl_jc)
                tbl_jc.set(qn('w:val'), 'center')

                # 添加表格边框
                tbl_borders = tbl_props.find('.//w:tblBorders', table_element.nsmap)
                if tbl_borders is None:
                    tbl_borders = OxmlElement('w:tblBorders')
                    tbl_props.append(tbl_borders)
                else:
                    # 清除现有边框设置
                    tbl_borders.clear()

                # 定义边框样式
                border_attrs = {
                    qn('w:val'): 'single',
                    qn('w:sz'): '4',
                    qn('w:space'): '0',
                    qn('w:color'): '000000'
                }

                # 添加各个方向的边框
                for border_name in ['top', 'left', 'bottom', 'right', 'insideH', 'insideV']:
                    border_element = OxmlElement(f'w:{border_name}')
                    for attr, value in border_attrs.items():
                        border_element.set(attr, value)
                    tbl_borders.append(border_element)

                logger.info("成功应用表格自动调整设置和边框")
            else:
                logger.warning("未找到表格属性元素")

            # 为表格的每个单元格设置底纹
            self._apply_table_cell_shading(table)

            # 为表格的每个单元格设置居中对齐
            self._apply_table_cell_alignment(table)

        except Exception as e:
            logger.error(f"应用表格自动调整设置时发生错误: {str(e)}")

    def _apply_table_cell_shading(self, table):
        """
        为表格单元格应用底纹

        Args:
            table: 表格对象
        """
        try:
            from docx.oxml import OxmlElement
            from docx.oxml.ns import qn

            # 遍历表格的所有行和单元格
            for row in table.rows:
                for cell in row.cells:
                    # 获取单元格属性
                    tc_props = cell._element.find('.//w:tcPr', cell._element.nsmap)
                    if tc_props is None:
                        tc_props = OxmlElement('w:tcPr')
                        cell._element.insert(0, tc_props)

                    # 设置单元格底纹
                    shd = tc_props.find('.//w:shd', cell._element.nsmap)
                    if shd is None:
                        shd = OxmlElement('w:shd')
                        tc_props.append(shd)

                    # 为所有单元格设置一致的底纹颜色
                    shd.set(qn('w:val'), 'clear')
                    shd.set(qn('w:color'), 'auto')
                    shd.set(qn('w:fill'), 'F2F2F2')  # 统一使用浅灰色底纹

            logger.info("成功为表格单元格应用底纹")

        except Exception as e:
            logger.error(f"应用表格单元格底纹时发生错误: {str(e)}")

    def _apply_table_cell_alignment(self, table):
        """
        为表格单元格应用居中对齐和统一间距

        Args:
            table: 表格对象
        """
        try:
            from docx.enum.text import WD_ALIGN_PARAGRAPH
            from docx.shared import Pt
            from docx.oxml.shared import qn
            from docx.oxml import OxmlElement

            # 遍历表格的所有行和单元格
            for row in table.rows:
                for cell in row.cells:
                    # 设置单元格垂直对齐为居中
                    try:
                        tc = cell._tc
                        tc_props = tc.get_or_add_tcPr()

                        # 设置垂直对齐为居中
                        v_align = OxmlElement('w:vAlign')
                        v_align.set(qn('w:val'), 'center')
                        tc_props.append(v_align)

                        # 设置单元格边距为0
                        tc_mar = OxmlElement('w:tcMar')
                        for margin in ['top', 'bottom']:
                            mar_element = OxmlElement(f'w:{margin}')
                            mar_element.set(qn('w:w'), '0')  # 设置为0
                            mar_element.set(qn('w:type'), 'dxa')
                            tc_mar.append(mar_element)
                        tc_props.append(tc_mar)
                    except Exception as cell_format_error:
                        logger.warning(f"设置单元格格式时发生错误: {str(cell_format_error)}")

                    # 为单元格中的所有段落设置居中对齐和统一间距
                    for paragraph in cell.paragraphs:
                        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
                        # 设置段落间距为0，确保内容上下没有边距
                        paragraph.paragraph_format.space_before = Pt(0)
                        paragraph.paragraph_format.space_after = Pt(0)
                        paragraph.paragraph_format.line_spacing = 1.0

                        # 设置段落的上下边距为0
                        try:
                            p = paragraph._element
                            p_props = p.get_or_add_pPr()

                            # 设置段落间距
                            spacing = OxmlElement('w:spacing')
                            spacing.set(qn('w:before'), '0')
                            spacing.set(qn('w:after'), '0')
                            spacing.set(qn('w:line'), '240')  # 单倍行距
                            spacing.set(qn('w:lineRule'), 'auto')
                            p_props.append(spacing)
                        except Exception as para_format_error:
                            logger.warning(f"设置段落格式时发生错误: {str(para_format_error)}")

            logger.info("成功为表格单元格应用居中对齐和统一间距")

        except Exception as e:
            logger.error(f"应用表格单元格居中对齐和统一间距时发生错误: {str(e)}")

    def _insert_images_to_cell(self, target_cell, images: List[Dict[str, Any]]):
        """
        将图片插入到目标单元格中（简化版本，避免复杂XML操作）

        Args:
            target_cell: 目标单元格对象
            images (List[Dict[str, Any]]): 图片数据列表
        """
        try:
            from docx.shared import Inches, Pt
            from docx.enum.text import WD_ALIGN_PARAGRAPH
            import io

            # 简化的单元格格式设置，避免复杂的XML操作
            logger.debug(f"开始插入 {len(images)} 张图片到单元格")

            for image in images:
                if image.get('extracted', False) and image.get('data'):
                    try:
                        # 创建图片流
                        image_stream = io.BytesIO(image['data'])

                        # 清空单元格内容
                        target_cell.text = ""

                        # 在单元格的第一个段落中插入图片
                        paragraph = target_cell.paragraphs[0]

                        # 简单的段落居中对齐
                        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER

                        # 简化的段落格式设置
                        try:
                            paragraph.paragraph_format.space_before = Pt(0)
                            paragraph.paragraph_format.space_after = Pt(0)
                            paragraph.paragraph_format.line_spacing = 1.0
                        except Exception as format_error:
                            logger.debug(f"段落格式设置跳过: {str(format_error)}")

                        run = paragraph.runs[0] if paragraph.runs else paragraph.add_run()

                        # 插入图片，使用简化的尺寸处理
                        image_stream.seek(0)

                        # 完全跳过原始尺寸数据，只使用固定的安全尺寸
                        # 不使用任何来自image的尺寸信息
                        safe_width = 2.5  # 英寸
                        safe_height = 2.0  # 英寸

                        # 直接使用安全尺寸插入图片，不传递任何原始尺寸数据
                        run.add_picture(image_stream,
                                      width=Inches(safe_width),
                                      height=Inches(safe_height))
                        logger.info(f"使用固定安全尺寸: {safe_width}x{safe_height} 英寸 - {image.get('filename', 'unknown')}")

                    except Exception as img_error:
                        # 如果插入图片失败，添加占位符文本
                        logger.warning(f"插入图片失败，使用占位符: {str(img_error)}")
                        target_cell.text = f"[图片: {image.get('filename', 'image')}]"
                else:
                    # 如果图片数据不完整，添加占位符
                    logger.warning(f"图片数据不完整，使用占位符")
                    target_cell.text = "[图片]"

        except Exception as e:
            logger.error(f"插入图片到单元格时发生错误: {str(e)}")
            # 发生错误时，至少添加一个占位符
            if not target_cell.text.strip():
                target_cell.text = f"[图片 x{len(images)}]"

    def save_target_document(self) -> bool:
        """
        保存目标文档

        Returns:
            bool: 是否保存成功
        """
        if not self.target_document or not self.target_doc_path:
            logger.error("目标文档未加载或路径未设置")
            return False

        try:
            self.target_document.save(self.target_doc_path)
            logger.info(f"目标文档已保存: {self.target_doc_path}")
            return True
        except Exception as e:
            logger.error(f"保存目标文档失败: {str(e)}")
            return False

    def refresh_document_state(self):
        """
        刷新文档状态，重新加载文档以避免图片关系ID冲突
        这个方法在批量处理时调用，确保每次处理都有干净的文档状态
        """
        if not self.target_doc_path:
            logger.warning("无法刷新文档状态：目标文档路径未设置")
            return False

        try:
            # 先保存当前状态
            if self.target_document:
                self.target_document.save(self.target_doc_path)

            # 重新加载文档
            self.target_document = Document(self.target_doc_path)
            logger.debug("已刷新文档状态，重新加载目标文档")
            return True
        except Exception as e:
            logger.error(f"刷新文档状态失败: {str(e)}")
            return False

    def _safe_insert_images_to_cell(self, target_cell, images: List[Dict[str, Any]]):
        """
        安全地将图片插入到表格单元格中
        使用多种策略确保文档不会损坏
        """
        try:
            # 策略1: 尝试直接插入（最小尺寸）
            for i, image_data in enumerate(images):
                try:
                    # 创建新的段落用于图片
                    if i > 0 or target_cell.text.strip():
                        paragraph = target_cell.add_paragraph()
                    else:
                        paragraph = target_cell.paragraphs[0] if target_cell.paragraphs else target_cell.add_paragraph()

                    # 使用非常小的尺寸插入图片，避免内存问题
                    run = paragraph.add_run()

                    # 将图片数据写入临时文件
                    with tempfile.NamedTemporaryFile(delete=False, suffix='.png') as temp_file:
                        temp_file.write(image_data['data'])
                        temp_path = temp_file.name

                    try:
                        # 完全跳过原始尺寸数据，只使用固定的安全尺寸
                        # 不使用任何来自image_data的尺寸信息
                        safe_width = 2.5  # 英寸
                        safe_height = 2.0  # 英寸

                        # 直接使用安全尺寸插入图片，不传递任何原始尺寸数据
                        run.add_picture(temp_path,
                                      width=Inches(safe_width),
                                      height=Inches(safe_height))
                        logger.info(f"使用固定安全尺寸: {safe_width}x{safe_height} 英寸")

                        # 设置段落居中
                        paragraph.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER

                        logger.info(f"成功插入图片 {i+1}/{len(images)}")

                    finally:
                        # 清理临时文件
                        try:
                            os.unlink(temp_path)
                        except:
                            pass

                except Exception as img_error:
                    logger.warning(f"插入图片 {i+1} 失败: {str(img_error)}")
                    # 如果图片插入失败，使用文本占位符
                    if target_cell.text.strip():
                        target_cell.text += f"\n[图片{i+1}]"
                    else:
                        target_cell.text = f"[图片{i+1}]"

        except Exception as e:
            logger.error(f"安全图片插入失败: {str(e)}")
            # 最后的备用方案：使用文本占位符
            placeholder_text = f"[图片占位符: {len(images)}张图片]"
            if target_cell.text.strip():
                target_cell.text += f"\n{placeholder_text}"
            else:
                target_cell.text = placeholder_text

    def _safe_insert_images_with_fixed_size(self, target_cell, images: List[Dict[str, Any]]):
        """
        使用源文档原始尺寸安全插入图片，确保尺寸完全一致

        Args:
            target_cell: 目标单元格
            images: 图片数据列表
        """
        try:
            # 使用源文档的实际尺寸
            # 优先使用厘米单位，更精确（高度5.64厘米、宽度7.51厘米）
            USE_CM_UNITS = True  # 设置为True使用厘米，False使用英寸

            if USE_CM_UNITS:
                # 方案1：厘米单位（更精确）
                SOURCE_WIDTH = 7.51   # 厘米
                SOURCE_HEIGHT = 5.64  # 厘米
                size_unit = "厘米"
                width_param = Cm(SOURCE_WIDTH)
                height_param = Cm(SOURCE_HEIGHT)
            else:
                # 方案2：英寸单位
                SOURCE_WIDTH = 2.96   # 英寸
                SOURCE_HEIGHT = 2.22  # 英寸
                size_unit = "英寸"
                width_param = Inches(SOURCE_WIDTH)
                height_param = Inches(SOURCE_HEIGHT)

            for i, image_data in enumerate(images):
                try:
                    # 检查图片数据是否完整
                    if not image_data.get('extracted', False) or not image_data.get('data'):
                        logger.warning(f"图片 {i+1} 数据不完整，跳过")
                        continue

                    # 创建段落用于图片
                    if i > 0 or target_cell.text.strip():
                        paragraph = target_cell.add_paragraph()
                    else:
                        paragraph = target_cell.paragraphs[0] if target_cell.paragraphs else target_cell.add_paragraph()

                    # 设置段落居中
                    paragraph.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER

                    # 创建运行并插入图片
                    run = paragraph.add_run()

                    # 将图片数据写入临时文件
                    with tempfile.NamedTemporaryFile(delete=False, suffix='.png') as temp_file:
                        temp_file.write(image_data['data'])
                        temp_path = temp_file.name

                    try:
                        # 优先使用源文档提取出的原始宽高，缺失时才回退到默认尺寸
                        src_width = image_data.get('width')
                        src_height = image_data.get('height')
                        if src_width is not None and src_height is not None:
                            run.add_picture(temp_path, width=src_width, height=src_height)
                        elif src_width is not None:
                            run.add_picture(temp_path, width=src_width)
                        elif src_height is not None:
                            run.add_picture(temp_path, height=src_height)
                        else:
                            run.add_picture(temp_path, width=width_param, height=height_param)
                        logger.info(f"成功插入图片 {i+1}/{len(images)}")

                    finally:
                        # 清理临时文件
                        try:
                            os.unlink(temp_path)
                        except:
                            pass

                except Exception as img_error:
                    logger.warning(f"插入图片 {i+1} 失败: {str(img_error)}")
                    # 如果图片插入失败，使用文本占位符
                    if target_cell.text.strip():
                        target_cell.text += f"\n[图片{i+1}]"
                    else:
                        target_cell.text = f"[图片{i+1}]"

        except Exception as e:
            logger.error(f"安全图片插入失败: {str(e)}")
            # 最后的备用方案：使用文本占位符
            placeholder_text = f"[图片占位符: {len(images)}张图片]"
            if target_cell.text.strip():
                target_cell.text += f"\n{placeholder_text}"
            else:
                target_cell.text = placeholder_text

    def save_target_document(self) -> bool:
        """
        保存目标文档

        Returns:
            bool: 保存是否成功
        """
        try:
            if self.target_document and self.target_doc_path:
                self.target_document.save(self.target_doc_path)
                logger.info(f"目标文档已保存: {self.target_doc_path}")
                return True
            else:
                logger.error("目标文档或路径为空，无法保存")
                return False
        except Exception as e:
            logger.error(f"保存目标文档失败: {str(e)}")
            return False
