# WordToWord场景一处理器
# -*- coding: utf-8 -*-

"""
场景一处理器模块
负责场景一的整体处理流程协调
"""

import os
from typing import List, Dict, Any, Optional
from ..utils.logger import logger
from ..utils.constants import ProcessStatus
from .scene_one_detector import SceneOneDetector
from .scene_one_merger import SceneOneMerger


class SceneOneProcessor:
    """场景一处理器"""
    
    def __init__(self, table_extractor, content_merger):
        """
        初始化场景一处理器
        
        Args:
            table_extractor: 表格提取器实例
            content_merger: 内容合并器实例
        """
        self.table_extractor = table_extractor
        self.content_merger = content_merger
        self.detector = SceneOneDetector()
        self.merger = SceneOneMerger(content_merger)
        
    def can_handle(self, file_names: List[str], target_headers: List[str]) -> bool:
        """
        检查是否可以处理为场景一
        
        Args:
            file_names (List[str]): 源文件名列表
            target_headers (List[str]): 目标文档标题列表
            
        Returns:
            bool: 是否可以处理为场景一
        """
        return self.detector.detect(file_names, target_headers)
    
    def get_preview_info(self, file_names: List[str], target_headers: List[str]) -> Dict[str, Any]:
        """
        获取场景一的预览信息
        
        Args:
            file_names (List[str]): 源文件名列表
            target_headers (List[str]): 目标文档标题列表
            
        Returns:
            Dict[str, Any]: 预览信息
        """
        matching_info = self.detector.get_file_matching_info(file_names)
        missing_titles = self.merger.check_missing_titles(matching_info, target_headers)
        
        return {
            'scenario_type': 1,  # ScenarioType.SCENARIO_ONE
            'matching_info': matching_info,
            'missing_titles': missing_titles,
            'has_missing_titles': bool(missing_titles),
            'file_count': len(file_names)
        }
    
    def process_files(self, source_files: List[str], extraction_results: Dict[str, Any],
                     target_headers: Dict[str, Any], progress_callback=None,
                     cancel_check=None) -> Dict[str, Any]:
        """
        处理场景一的文件

        Args:
            source_files (List[str]): 源文件路径列表
            extraction_results (Dict[str, Any]): 表格提取结果
            target_headers (Dict[str, Any]): 目标文档标题信息
            progress_callback: 进度回调函数

        Returns:
            Dict[str, Any]: 处理结果
        """
        logger.info("开始场景一文件处理")

        # 获取文件匹配信息
        matching_info = self.detector.get_file_matching_info(source_files)

        # 注意：不再预先创建所有缺失标题，而是在处理每个文件时按需创建
        # 这样可以确保表格紧跟在对应标题后面
        logger.info("场景一将在处理每个文件时按需创建缺失标题")

        # 处理结果统计
        results = {
            'total_files': len(source_files),
            'processed_files': 0,
            'success_count': 0,
            'failed_count': 0,
            'skipped_count': 0,
            'file_results': {},
            'cancelled': False
        }

        # 逐个处理文件
        for i, file_path in enumerate(source_files):
            if cancel_check and cancel_check():
                logger.info("用户停止处理，中止剩余文件的合并")
                results['cancelled'] = True
                break
            if progress_callback:
                progress_callback(i + 1, len(source_files), f"处理文件: {os.path.basename(file_path)}")

            # 获取文件匹配信息
            file_matching_info = matching_info.get(file_path, {})

            # 【关键修复】每次处理文件前都重新获取最新的标题信息
            # 这样可以确保之前文件创建的新标题能被后续文件识别
            current_target_headers = self.content_merger.find_headers_in_document()
            logger.info(f"处理文件 {os.path.basename(file_path)} 前，重新获取标题信息，当前标题数量: {len(current_target_headers)}")

            # 处理单个文件
            file_result = self._process_single_file(
                file_path,
                extraction_results.get(file_path, {}),
                file_matching_info,
                current_target_headers  # 使用最新的标题信息
            )

            # 完全禁用文档状态刷新，避免文档损坏
            # 图片插入问题通过其他方式解决
            # if file_result['status'] == ProcessStatus.COMPLETED:
            #     logger.debug(f"文件 {os.path.basename(file_path)} 处理完成")
            pass

            results['file_results'][file_path] = file_result
            results['processed_files'] += 1

            # 更新统计
            if file_result['status'] == ProcessStatus.COMPLETED:
                results['success_count'] += 1
            elif file_result['status'] == ProcessStatus.FAILED:
                results['failed_count'] += 1
            elif file_result['status'] == ProcessStatus.SKIPPED:
                results['skipped_count'] += 1

        logger.info(f"场景一处理完成: 成功 {results['success_count']}, 失败 {results['failed_count']}, 跳过 {results['skipped_count']}")
        return results
    
    def _process_single_file(self, file_path: str, extraction_data: Dict[str, Any],
                           matching_info: Dict[str, Any], target_headers: Dict[str, Any]) -> Dict[str, Any]:
        """
        处理单个文件

        Args:
            file_path (str): 文件路径
            extraction_data (Dict[str, Any]): 提取的数据
            matching_info (Dict[str, Any]): 匹配信息
            target_headers (Dict[str, Any]): 目标文档标题

        Returns:
            Dict[str, Any]: 处理结果
        """
        file_name = os.path.basename(file_path)
        result = {
            'file_path': file_path,
            'file_name': file_name,
            'status': ProcessStatus.NOT_STARTED,
            'message': '',
            'tables_inserted': 0,
            'insertion_point': None
        }

        try:
            # 检查提取是否成功
            if not extraction_data.get('extraction_success', False):
                result['status'] = ProcessStatus.FAILED
                result['message'] = f"表格提取失败: {extraction_data.get('error', '未知错误')}"
                return result

            # 检查是否有表格
            if not extraction_data.get('has_tables', False):
                result['status'] = ProcessStatus.SKIPPED
                result['message'] = "文档中没有表格"
                return result

            # 查找插入点
            target_location = matching_info.get('target_location')
            if not target_location:
                result['status'] = ProcessStatus.FAILED
                result['message'] = "无法确定目标位置"
                return result

            # 添加详细的调试信息
            logger.info(f"场景一处理文件: {file_name}")
            logger.info(f"目标位置: {target_location}")
            logger.info(f"匹配信息: {matching_info}")
            logger.info(f"提取数据文件路径: {extraction_data.get('file_path', 'N/A')}")
            logger.info(f"提取数据文件名: {extraction_data.get('file_name', 'N/A')}")
            logger.info(f"表格数量: {extraction_data.get('table_count', 0)}")

            # 使用场景一的合并器处理
            if self.merger.insert_content(extraction_data, target_location, target_headers):
                result['status'] = ProcessStatus.COMPLETED
                result['message'] = f"成功插入到位置: {target_location}"
                result['tables_inserted'] = extraction_data.get('table_count', 0)
                logger.info(f"场景一文件处理成功: {file_name}")
            else:
                result['status'] = ProcessStatus.FAILED
                result['message'] = "插入表格内容失败"
                logger.error(f"场景一插入内容失败: {file_name} -> {target_location}")

            return result

        except Exception as e:
            result['status'] = ProcessStatus.FAILED
            result['message'] = f"处理文件时发生错误: {str(e)}"
            logger.error(f"场景一处理文件失败 {file_path}: {str(e)}")
            return result
