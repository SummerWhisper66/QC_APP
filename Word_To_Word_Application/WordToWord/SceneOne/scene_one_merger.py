# WordToWord场景一合并器
# -*- coding: utf-8 -*-

"""
场景一合并器模块
负责场景一的内容合并逻辑
"""

import os
from typing import List, Dict, Any, Optional
from ..utils.logger import logger


class SceneOneMerger:
    """场景一内容合并器"""
    
    def __init__(self, content_merger):
        """
        初始化场景一合并器
        
        Args:
            content_merger: 通用内容合并器实例
        """
        self.content_merger = content_merger
    
    def check_missing_titles(self, matching_info: Dict[str, Any], target_headers: List[str]) -> Dict[str, Any]:
        """
        检查场景一中缺失的标题
        
        Args:
            matching_info (Dict[str, Any]): 文件匹配信息
            target_headers (List[str]): 目标文档标题列表
            
        Returns:
            Dict[str, Any]: 缺失标题信息
        """
        missing_titles = {}
        
        try:
            for file_name, match_info in matching_info.items():
                file_missing = {}
                
                # 场景一：检查一级标题
                target_title = match_info.get('target_title', '')
                if target_title and target_title not in target_headers:
                    file_missing['missing_level1'] = [target_title]
                    logger.info(f"场景一检测到缺失标题: {target_title}")
                
                if file_missing:
                    missing_titles[file_name] = file_missing
            
            return missing_titles
            
        except Exception as e:
            logger.error(f"场景一检查缺失标题时发生错误: {str(e)}")
            return {}
    
    def create_missing_titles(self, missing_titles: Dict[str, Any]) -> bool:
        """
        创建场景一中缺失的标题

        注意：场景一不再预先创建标题，而是在插入内容时按需智能创建
        这样可以确保表格紧跟在对应标题后面

        Args:
            missing_titles (Dict[str, Any]): 缺失标题信息

        Returns:
            bool: 是否成功创建
        """
        if not missing_titles:
            logger.info("场景一没有需要创建的标题")
            return True

        # 场景一不再预先创建标题，而是在插入内容时按需创建
        logger.info("场景一将在插入内容时按需创建缺失标题，以确保表格紧跟标题")
        logger.info("【DEBUG】场景一合并器的create_missing_titles方法被调用，但不会预先创建标题")
        return True
    
    def insert_content(self, table_data: Dict[str, Any], target_location: str,
                      target_headers: Dict[str, Any]) -> bool:
        """
        插入场景一的内容

        Args:
            table_data (Dict[str, Any]): 表格数据
            target_location (str): 目标位置（一级标题名称）
            target_headers (Dict[str, Any]): 目标文档标题信息

        Returns:
            bool: 是否成功插入
        """
        try:
            logger.info(f"场景一开始插入内容: 目标位置='{target_location}'")
            logger.info(f"可用标题数量: {len(target_headers)}")

            # 打印所有可用标题用于调试
            for key, header_info in target_headers.items():
                header_text = header_info.get('text', '').strip()
                logger.info(f"可用标题: '{header_text}' (索引: {header_info.get('paragraph_index', 'N/A')})")

            # 查找一级标题的插入点
            insertion_point = self._find_primary_header_insertion_point(target_location, target_headers)

            if insertion_point is None:
                # 如果找不到插入点，需要智能地创建标题
                logger.info(f"场景一未找到标题: {target_location}，将智能创建")
                insertion_point = self._create_header_at_appropriate_position(target_location, target_headers)

                if insertion_point is None:
                    logger.error(f"场景一无法创建标题: {target_location}")
                    return False
            else:
                logger.info(f"场景一找到插入点: {insertion_point}")

            # 插入表格内容
            success = self.content_merger.insert_table_content(table_data, insertion_point, target_location)
            logger.info(f"场景一表格插入结果: {success}")
            return success

        except Exception as e:
            logger.error(f"场景一插入内容时发生错误: {str(e)}")
            return False
    
    def _find_primary_header_insertion_point(self, header_name: str, headers: Dict[str, Dict[str, Any]]) -> Optional[int]:
        """
        查找一级标题的插入点

        Args:
            header_name (str): 标题名称
            headers (Dict[str, Dict[str, Any]]): 标题信息

        Returns:
            Optional[int]: 插入点索引
        """
        logger.info(f"场景一查找标题匹配: 目标='{header_name}'")

        # 精确匹配（通过文本内容匹配）
        for unique_key, header_info in headers.items():
            header_text = header_info.get('text', '').strip()
            if header_text == header_name.strip():
                logger.info(f"场景一精确匹配成功: '{header_text}' == '{header_name}' (索引: {header_info['paragraph_index']})")
                return header_info['paragraph_index'] + 1

        # 模糊匹配（通过文本内容匹配）
        for unique_key, header_info in headers.items():
            header_text = header_info.get('text', '').strip()
            if header_name in header_text or header_text in header_name:
                logger.info(f"场景一模糊匹配成功: '{header_text}' <-> '{header_name}' (索引: {header_info['paragraph_index']})")
                logger.info(f"匹配条件: '{header_name}' in '{header_text}' = {header_name in header_text}")
                logger.info(f"匹配条件: '{header_text}' in '{header_name}' = {header_text in header_name}")
                return header_info['paragraph_index'] + 1

        logger.warning(f"场景一未找到匹配的一级标题: {header_name}")
        return None

    def _create_header_at_appropriate_position(self, header_name: str, target_headers: Dict[str, Any]) -> Optional[int]:
        """
        在合适的位置创建标题

        Args:
            header_name (str): 要创建的标题名称
            target_headers (Dict[str, Any]): 现有标题信息

        Returns:
            Optional[int]: 创建后的插入点位置
        """
        try:
            # 获取所有现有的一级标题，按位置排序
            existing_headers = []
            for title, info in target_headers.items():
                if info.get('level') == 1:  # 只考虑一级标题
                    existing_headers.append((info['paragraph_index'], title))

            existing_headers.sort()  # 按段落索引排序

            # 找到合适的插入位置
            insertion_position = None

            if not existing_headers:
                # 如果没有现有的一级标题，在文档开头创建
                insertion_position = 0
            else:
                # 缺失的标题应该在已有标题的下方，而不是按字母顺序插入
                # 找到最后一个已有标题的位置
                last_header_index = existing_headers[-1][0]
                # 找到最后一个标题下的内容结束位置
                insertion_position = self._find_content_end_after_header(last_header_index)

            # 在确定的位置插入标题
            if insertion_position is not None:
                # 在指定位置插入标题
                self._insert_header_at_position(header_name, insertion_position)

                # 更新target_headers
                target_headers[header_name] = {
                    'paragraph_index': insertion_position,
                    'level': 1,
                    'text': header_name
                }

                # 更新其他标题的索引（因为插入了新段落）
                self._update_header_indices_after_insertion(target_headers, insertion_position)

                logger.info(f"场景一在位置 {insertion_position} 创建标题: {header_name}")
                return insertion_position + 1  # 返回标题下一行作为插入点

            return None

        except Exception as e:
            logger.error(f"创建标题时发生错误: {str(e)}")
            return None

    def _find_content_end_after_header(self, header_index: int) -> int:
        """
        找到标题后内容的结束位置

        Args:
            header_index (int): 标题的段落索引

        Returns:
            int: 内容结束位置
        """
        try:
            paragraphs = self.content_merger.target_document.paragraphs

            # 从标题的下一段开始查找
            for i in range(header_index + 1, len(paragraphs)):
                para = paragraphs[i]

                # 如果遇到另一个标题，返回这个位置
                if para.style.name.startswith('Heading'):
                    return i

            # 如果没有找到下一个标题，返回文档末尾
            return len(paragraphs)

        except Exception as e:
            logger.error(f"查找内容结束位置时发生错误: {str(e)}")
            return len(self.content_merger.target_document.paragraphs)

    def _insert_header_at_position(self, header_name: str, position: int):
        """
        在指定位置插入标题

        Args:
            header_name (str): 标题名称
            position (int): 插入位置
        """
        try:
            paragraphs = self.content_merger.target_document.paragraphs

            if position >= len(paragraphs):
                # 在文档末尾添加
                new_para = self.content_merger.target_document.add_paragraph(header_name)
            else:
                # 在指定位置插入
                target_para = paragraphs[position]
                new_para = target_para.insert_paragraph_before(header_name)

            # 设置为一级标题样式
            new_para.style = self.content_merger.target_document.styles['Heading 1']

            logger.info(f"在位置 {position} 插入标题: {header_name}")

        except Exception as e:
            logger.error(f"插入标题时发生错误: {str(e)}")

    def _update_header_indices_after_insertion(self, target_headers: Dict[str, Any], insertion_position: int):
        """
        更新插入位置之后的所有标题索引

        Args:
            target_headers (Dict[str, Any]): 标题信息
            insertion_position (int): 插入位置
        """
        try:
            for title, info in target_headers.items():
                if info['paragraph_index'] >= insertion_position:
                    info['paragraph_index'] += 1

            logger.debug(f"更新了插入位置 {insertion_position} 之后的标题索引")

        except Exception as e:
            logger.error(f"更新标题索引时发生错误: {str(e)}")
