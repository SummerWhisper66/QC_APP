# WordToWord文档处理器
# -*- coding: utf-8 -*-

"""
文档处理器模块，协调整个Word文档批量合并流程
"""

import os
from typing import List, Dict, Any, Optional, Callable
from .scenario_detector import ScenarioDetector
from .table_extractor import TableExtractor
from .content_merger import ContentMerger
from ..utils.logger import logger
from ..utils.file_utils import FileUtils
from ..utils.constants import ProcessStatus, ScenarioType
from ..SceneOne.scene_one_processor import SceneOneProcessor


class DocumentProcessor:
    """Word文档批量处理器"""
    
    def __init__(self):
        """初始化文档处理器"""
        self.scenario_detector = ScenarioDetector()
        self.table_extractor = TableExtractor()
        self.content_merger = ContentMerger()
        self.scene_one_processor = SceneOneProcessor(self.table_extractor, self.content_merger)
        
        self.source_folder = None
        self.target_document_path = None
        self.source_files = []
        self.processing_results = {}
        self.scenario_type = ScenarioType.UNKNOWN
        
        # 进度回调函数
        self.progress_callback = None
        self.status_callback = None
        # 协作式取消检查回调（返回 True 表示用户请求停止）
        self.cancel_check = None

    def set_cancel_check(self, callback: Callable[[], bool]):
        """设置取消检查回调"""
        self.cancel_check = callback

    def _is_cancelled(self) -> bool:
        return bool(self.cancel_check and self.cancel_check())
    
    def set_progress_callback(self, callback: Callable[[int, int, str], None]):
        """
        设置进度回调函数
        
        Args:
            callback: 回调函数 (current, total, message)
        """
        self.progress_callback = callback
    
    def set_status_callback(self, callback: Callable[[str], None]):
        """
        设置状态回调函数
        
        Args:
            callback: 回调函数 (status_message)
        """
        self.status_callback = callback
    
    def _update_progress(self, current: int, total: int, message: str):
        """更新进度"""
        if self.progress_callback:
            self.progress_callback(current, total, message)
    
    def _update_status(self, message: str):
        """更新状态"""
        if self.status_callback:
            self.status_callback(message)
        logger.info(message)
    
    def set_source_folder(self, folder_path: str) -> bool:
        """
        设置源文件夹
        
        Args:
            folder_path (str): 源文件夹路径
            
        Returns:
            bool: 是否设置成功
        """
        if not os.path.isdir(folder_path):
            logger.error(f"源文件夹不存在: {folder_path}")
            return False
        
        self.source_folder = folder_path
        self.source_files = FileUtils.get_word_documents_in_folder(folder_path)
        
        logger.info(f"设置源文件夹: {folder_path}, 找到 {len(self.source_files)} 个Word文档")
        return True
    
    def set_target_document(self, doc_path: str) -> bool:
        """
        设置目标文档
        
        Args:
            doc_path (str): 目标文档路径
            
        Returns:
            bool: 是否设置成功
        """
        if not FileUtils.is_word_document(doc_path):
            logger.error(f"目标文件不是有效的Word文档: {doc_path}")
            return False
        
        self.target_document_path = doc_path
        
        # 加载目标文档到合并器
        if not self.content_merger.load_target_document(doc_path):
            logger.error("加载目标文档到合并器失败")
            return False
        
        logger.info(f"设置目标文档: {doc_path}")
        return True

    def set_selected_documents(self, selected_files: List[str]):
        """
        设置用户选中的文档列表

        Args:
            selected_files (List[str]): 用户选中的文档文件名列表
        """
        if not self.source_folder:
            logger.warning("源文件夹未设置，无法设置选中文档")
            return

        # 过滤出实际存在的文件，并保存完整路径
        valid_files = []
        for file_name in selected_files:
            file_path = os.path.join(self.source_folder, file_name)
            if os.path.exists(file_path) and FileUtils.is_word_document(file_path):
                valid_files.append(file_path)  # 保存完整路径而不是文件名
            else:
                logger.warning(f"选中的文件不存在或不是有效的Word文档: {file_name}")

        self.source_files = valid_files
        logger.info(f"设置选中文档: {len(valid_files)} 个文件")

    def analyze_scenario(self) -> int:
        """
        分析文档结构场景
        
        Returns:
            int: 场景类型
        """
        if not self.source_files:
            logger.warning("没有源文件，无法分析场景")
            return ScenarioType.UNKNOWN
        
        self._update_status("正在分析文档结构场景...")
        
        # 获取目标文档的标题
        headers = self.content_merger.find_headers_in_document()
        # 提取纯标题文本（去除索引后缀）
        header_texts = [header_info['text'] for header_info in headers.values()]

        # 检测场景类型
        self.scenario_type = self.scenario_detector.detect_scenario(self.source_files, header_texts)
        
        scenario_names = {
            ScenarioType.SCENARIO_ONE: "场景一：简单一级标题匹配",
            ScenarioType.UNKNOWN: "未知场景"
        }
        
        self._update_status(f"检测到文档结构: {scenario_names.get(self.scenario_type, '未知')}")
        return self.scenario_type
    
    def get_preview_info(self) -> Dict[str, Any]:
        """
        获取预览信息
        
        Returns:
            Dict[str, Any]: 预览信息
        """
        if not self.source_files or self.scenario_type == ScenarioType.UNKNOWN:
            return {
                'scenario_type': self.scenario_type,
                'source_files': [],
                'matching_info': {},
                'target_headers': [],
                'preview_ready': False
            }
        
        # 获取目标文档标题
        headers = self.content_merger.find_headers_in_document()
        # 提取纯标题文本（去除索引后缀）
        header_texts = [header_info['text'] for header_info in headers.values()]

        if self.scenario_type == ScenarioType.SCENARIO_ONE:
            # 使用场景一处理器获取预览信息
            preview_info = self.scene_one_processor.get_preview_info(self.source_files, header_texts)
            preview_info.update({
                'source_files': self.source_files,
                'target_headers': header_texts,
                'preview_ready': True
            })
            return preview_info
        else:
            # 通用处理流程（备用）
            matching_info = self.scenario_detector.get_file_matching_info(self.source_files, self.scenario_type)
            missing_titles = self.content_merger.check_missing_titles(matching_info, self.scenario_type)

            return {
                'scenario_type': self.scenario_type,
                'source_files': self.source_files,
                'matching_info': matching_info,
                'target_headers': list(headers.keys()),
                'missing_titles': missing_titles,
                'has_missing_titles': bool(missing_titles),
                'preview_ready': True,
                'file_count': len(self.source_files)
            }
    
    def process_documents(self) -> Dict[str, Any]:
        """
        批量处理文档
        
        Returns:
            Dict[str, Any]: 处理结果
        """
        if not self.source_files:
            logger.error("没有源文件需要处理")
            return self._create_empty_result()
        
        if not self.target_document_path:
            logger.error("未设置目标文档")
            return self._create_empty_result()
        
        self._update_status("开始批量处理文档...")
        logger.log_operation_start("批量文档处理", f"处理 {len(self.source_files)} 个文件")
        
        # 初始化结果统计
        results = {
            'total_files': len(self.source_files),
            'processed_files': 0,
            'success_count': 0,
            'failed_count': 0,
            'skipped_count': 0,
            'file_results': {},
            'processing_success': False,
            'error_message': None
        }
        
        try:
            # 第一步：批量提取表格
            self._update_status("正在提取源文档表格...")
            extraction_results = self.table_extractor.batch_extract_tables(self.source_files)

            # 第二步：分析场景类型
            scenario_type = self.analyze_scenario()

            # 第三步：获取文件匹配信息
            matching_info = self.scenario_detector.get_file_matching_info(self.source_files, scenario_type)
            
            # 第四步：获取目标文档标题
            target_headers = self.content_merger.find_headers_in_document()

            # 第五步：根据场景类型选择处理方式
            if scenario_type == ScenarioType.SCENARIO_ONE:
                # 使用场景一专门的处理器
                scene_one_results = self.scene_one_processor.process_files(
                    self.source_files,
                    extraction_results,
                    target_headers,
                    self._update_progress,
                    cancel_check=self._is_cancelled
                )
                results.update(scene_one_results)
            else:
                # 使用通用处理流程（备用）
                missing_titles = self.content_merger.check_missing_titles(matching_info, self.scenario_type)
                if missing_titles:
                    self._update_status("正在创建缺失的标题...")
                    if self.content_merger.create_missing_titles(missing_titles):
                        logger.info("成功创建缺失的标题")
                        # 重新获取标题信息
                        target_headers = self.content_merger.find_headers_in_document()
                    else:
                        logger.warning("创建缺失标题失败，继续处理")

                # 逐个处理文件
                for i, file_path in enumerate(self.source_files):
                    if self._is_cancelled():
                        results['cancelled'] = True
                        break
                    self._update_progress(i + 1, len(self.source_files), f"处理文件: {os.path.basename(file_path)}")

                    # 获取文件匹配信息
                    file_matching_info = matching_info.get(file_path, {})

                    file_result = self._process_single_file(
                        file_path,
                        extraction_results.get(file_path, {}),
                        file_matching_info,
                        target_headers  # 使用更新后的标题信息
                    )

                    results['file_results'][file_path] = file_result
                    results['processed_files'] += 1

                    # 更新统计
                    if file_result['status'] == ProcessStatus.COMPLETED:
                        results['success_count'] += 1
                        # 完全禁用文档刷新，避免文档损坏
                        # logger.debug(f"文件 {os.path.basename(file_path)} 处理完成")
                    elif file_result['status'] == ProcessStatus.FAILED:
                        results['failed_count'] += 1
                    elif file_result['status'] == ProcessStatus.SKIPPED:
                        results['skipped_count'] += 1
            
            # 用户停止处理：不保存部分结果，保持目标文档原样
            if results.get('cancelled') or self._is_cancelled():
                results['processing_success'] = False
                results['error_message'] = "用户已停止处理"
                self._update_status("处理已停止")
                logger.info("用户停止处理，未保存目标文档")
                return results

            # 第七步：保存目标文档
            if results['success_count'] > 0:
                if self.content_merger.save_target_document():
                    results['processing_success'] = True
                    self._update_status("文档处理完成并已保存")
                else:
                    results['error_message'] = "保存目标文档失败"
                    self._update_status("处理完成但保存失败")
            else:
                results['error_message'] = "没有成功处理的文件"
                self._update_status("处理完成，但没有成功合并的内容")
            
            # 记录处理结果
            logger.log_batch_summary(
                results['total_files'],
                results['success_count'], 
                results['failed_count'],
                results['skipped_count']
            )
            
            return results
            
        except Exception as e:
            error_msg = f"批量处理过程中发生错误: {str(e)}"
            logger.error(error_msg)
            results['error_message'] = error_msg
            results['processing_success'] = False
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
                logger.log_file_processing(file_path, ProcessStatus.SKIPPED, "无表格")
                return result
            
            # 查找插入点
            target_location = matching_info.get('target_location')
            if not target_location:
                result['status'] = ProcessStatus.FAILED
                result['message'] = "无法确定目标位置"
                return result

            # 重新获取最新的标题信息（可能包含新创建的标题）
            current_headers = self.content_merger.find_headers_in_document()

            insertion_point = self.content_merger.find_insertion_point(target_location, current_headers)
            if insertion_point is None:
                result['status'] = ProcessStatus.FAILED
                result['message'] = f"未找到匹配的标题位置: {target_location}"
                logger.warning(f"可用标题: {list(current_headers.keys())}")
                return result
            
            # 插入表格内容
            if self.content_merger.insert_table_content(extraction_data, insertion_point, target_location):
                result['status'] = ProcessStatus.COMPLETED
                result['message'] = f"成功插入到位置: {target_location}"
                result['tables_inserted'] = extraction_data.get('table_count', 0)
                result['insertion_point'] = insertion_point
                logger.log_file_processing(file_path, ProcessStatus.COMPLETED, f"插入 {result['tables_inserted']} 个表格")
            else:
                result['status'] = ProcessStatus.FAILED
                result['message'] = "插入表格内容失败"
            
            return result
            
        except Exception as e:
            result['status'] = ProcessStatus.FAILED
            result['message'] = f"处理文件时发生错误: {str(e)}"
            logger.log_file_processing(file_path, ProcessStatus.FAILED, str(e))
            return result
    
    def _create_empty_result(self) -> Dict[str, Any]:
        """创建空的处理结果"""
        return {
            'total_files': 0,
            'processed_files': 0,
            'success_count': 0,
            'failed_count': 0,
            'skipped_count': 0,
            'file_results': {},
            'processing_success': False,
            'error_message': '没有文件需要处理'
        }
