# WordToWord配置管理器
# -*- coding: utf-8 -*-

"""
配置管理模块，处理应用程序配置
"""

import json
import os
from typing import Dict, Any
from .logger import logger
from .constants import CONFIG_FILE_NAME


class Config:
    """配置管理器类"""
    
    def __init__(self):
        """初始化配置管理器"""
        self.config_file = os.path.join(os.path.dirname(os.path.dirname(__file__)), CONFIG_FILE_NAME)
        self.config_data = self._load_default_config()
        self.load_config()
    
    def _load_default_config(self) -> Dict[str, Any]:
        """加载默认配置"""
        return {
            "ui": {
                "window_width": 1000,
                "window_height": 700,
                "remember_window_size": True,
                "remember_last_paths": True
            },
            "processing": {
                "backup_target_document": True,
                "max_concurrent_files": 5,
                "processing_timeout": 300,
                "auto_save_interval": 30
            },
            "logging": {
                "log_level": "INFO",
                "max_log_files": 10,
                "max_log_size_mb": 10
            },
            "paths": {
                "last_source_folder": "",
                "last_target_document": ""
            }
        }
    
    def load_config(self) -> bool:
        """
        从文件加载配置
        
        Returns:
            bool: 是否成功加载
        """
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    file_config = json.load(f)
                    # 合并配置，保留默认值
                    self._merge_config(self.config_data, file_config)
                logger.info("配置文件加载成功")
                return True
            else:
                logger.info("配置文件不存在，使用默认配置")
                return False
        except Exception as e:
            logger.error(f"加载配置文件失败: {str(e)}")
            return False
    
    def save_config(self) -> bool:
        """
        保存配置到文件
        
        Returns:
            bool: 是否成功保存
        """
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config_data, f, indent=4, ensure_ascii=False)
            logger.info("配置文件保存成功")
            return True
        except Exception as e:
            logger.error(f"保存配置文件失败: {str(e)}")
            return False
    
    def get(self, key: str, default=None) -> Any:
        """
        获取配置值
        
        Args:
            key (str): 配置键，支持点号分隔的嵌套键
            default: 默认值
            
        Returns:
            Any: 配置值
        """
        try:
            keys = key.split('.')
            value = self.config_data
            for k in keys:
                value = value[k]
            return value
        except (KeyError, TypeError):
            return default
    
    def set(self, key: str, value: Any) -> bool:
        """
        设置配置值
        
        Args:
            key (str): 配置键，支持点号分隔的嵌套键
            value (Any): 配置值
            
        Returns:
            bool: 是否成功设置
        """
        try:
            keys = key.split('.')
            config = self.config_data
            for k in keys[:-1]:
                if k not in config:
                    config[k] = {}
                config = config[k]
            config[keys[-1]] = value
            return True
        except Exception as e:
            logger.error(f"设置配置值失败: {str(e)}")
            return False
    
    def _merge_config(self, default: Dict[str, Any], file_config: Dict[str, Any]):
        """
        合并配置，保留默认值
        
        Args:
            default (Dict[str, Any]): 默认配置
            file_config (Dict[str, Any]): 文件配置
        """
        for key, value in file_config.items():
            if key in default:
                if isinstance(default[key], dict) and isinstance(value, dict):
                    self._merge_config(default[key], value)
                else:
                    default[key] = value
            else:
                default[key] = value
    
    def get_ui_config(self) -> Dict[str, Any]:
        """获取UI配置"""
        return self.get('ui', {})
    
    def get_processing_config(self) -> Dict[str, Any]:
        """获取处理配置"""
        return self.get('processing', {})
    
    def get_logging_config(self) -> Dict[str, Any]:
        """获取日志配置"""
        return self.get('logging', {})
    
    def update_last_paths(self, source_folder: str = None, target_document: str = None):
        """
        更新最后使用的路径
        
        Args:
            source_folder (str, optional): 源文件夹路径
            target_document (str, optional): 目标文档路径
        """
        if source_folder:
            self.set('paths.last_source_folder', source_folder)
        if target_document:
            self.set('paths.last_target_document', target_document)
        self.save_config()


# 创建全局配置实例
config = Config()
