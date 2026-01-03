#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
配置管理模块
Configuration Management Module
"""

import os
import json
from typing import Dict, Any, Optional
from .Logger import Logger

class Config:
    """配置管理器类"""
    
    def __init__(self, config_file: str = "config.json"):
        """
        初始化配置管理器
        
        Args:
            config_file (str): 配置文件名
        """
        self.logger = Logger("Config")
        self.config_dir = os.path.dirname(os.path.dirname(__file__))
        self.config_file = os.path.join(self.config_dir, config_file)
        self.config_data = {}
        
        # 默认配置
        self.default_config = {
            "ui": {
                "window_width": 800,
                "window_height": 600,
                "theme": "default"
            },
            "processing": {
                "default_prefix": "Image",
                "default_start_number": 1,
                "default_copy_files": True,
                "preview_count": 5
            },
            "paths": {
                "last_input_folder": "",
                "last_output_folder": ""
            },
            "sorting": {
                "default_sort_type": "BY_NATURAL_NAME",
                "default_reverse": False
            },
            "language": {
                "current_language": "zh_CN"
            }
        }
        
        self.loadConfig()
    
    def loadConfig(self):
        """加载配置文件"""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    loaded_config = json.load(f)
                    # 合并默认配置和加载的配置
                    self.config_data = self._mergeConfig(self.default_config, loaded_config)
                    self.logger.info(f"配置文件加载成功: {self.config_file}")
            else:
                self.config_data = self.default_config.copy()
                self.saveConfig()
                self.logger.info("使用默认配置并保存")
        except Exception as e:
            self.logger.error(f"加载配置文件失败: {str(e)}")
            self.config_data = self.default_config.copy()
    
    def saveConfig(self):
        """保存配置文件"""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self.config_data, f, indent=4, ensure_ascii=False)
            self.logger.info(f"配置文件保存成功: {self.config_file}")
        except Exception as e:
            self.logger.error(f"保存配置文件失败: {str(e)}")
    
    def _mergeConfig(self, default: Dict[str, Any], loaded: Dict[str, Any]) -> Dict[str, Any]:
        """
        合并配置字典
        
        Args:
            default (Dict): 默认配置
            loaded (Dict): 已加载的配置
            
        Returns:
            Dict: 合并后的配置
        """
        result = default.copy()
        for key, value in loaded.items():
            if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                result[key] = self._mergeConfig(result[key], value)
            else:
                result[key] = value
        return result
    
    def get(self, key_path: str, default_value: Any = None) -> Any:
        """
        获取配置值
        
        Args:
            key_path (str): 配置键路径，用点分隔，如 "ui.window_width"
            default_value (Any): 默认值
            
        Returns:
            Any: 配置值
        """
        try:
            keys = key_path.split('.')
            value = self.config_data
            for key in keys:
                value = value[key]
            return value
        except (KeyError, TypeError):
            return default_value
    
    def set(self, key_path: str, value: Any):
        """
        设置配置值
        
        Args:
            key_path (str): 配置键路径，用点分隔
            value (Any): 配置值
        """
        try:
            keys = key_path.split('.')
            config = self.config_data
            
            # 导航到最后一级的父级
            for key in keys[:-1]:
                if key not in config:
                    config[key] = {}
                config = config[key]
            
            # 设置值
            config[keys[-1]] = value
            
        except Exception as e:
            self.logger.error(f"设置配置值失败 {key_path}: {str(e)}")
    
    def getUIConfig(self) -> Dict[str, Any]:
        """获取UI配置"""
        return self.get("ui", {})
    
    def getProcessingConfig(self) -> Dict[str, Any]:
        """获取处理配置"""
        return self.get("processing", {})
    
    def getPathsConfig(self) -> Dict[str, Any]:
        """获取路径配置"""
        return self.get("paths", {})
    
    def getSortingConfig(self) -> Dict[str, Any]:
        """获取排序配置"""
        return self.get("sorting", {})
    
    def updateLastPaths(self, input_folder: str, output_folder: str):
        """
        更新最后使用的路径
        
        Args:
            input_folder (str): 输入文件夹路径
            output_folder (str): 输出文件夹路径
        """
        self.set("paths.last_input_folder", input_folder)
        self.set("paths.last_output_folder", output_folder)
        self.saveConfig()
    
    def updateWindowSize(self, width: int, height: int):
        """
        更新窗口大小
        
        Args:
            width (int): 窗口宽度
            height (int): 窗口高度
        """
        self.set("ui.window_width", width)
        self.set("ui.window_height", height)
        self.saveConfig()
    
    def getDefaultPrefix(self) -> str:
        """获取默认前缀"""
        return self.get("processing.default_prefix", "Image")
    
    def getDefaultStartNumber(self) -> int:
        """获取默认起始编号"""
        return self.get("processing.default_start_number", 1)
    
    def getDefaultCopyFiles(self) -> bool:
        """获取默认是否复制文件"""
        return self.get("processing.default_copy_files", True)
    
    def getPreviewCount(self) -> int:
        """获取预览数量"""
        return self.get("processing.preview_count", 5)
    
    def getCurrentLanguage(self) -> str:
        """获取当前语言"""
        return self.get("language.current_language", "zh_CN")
    
    def setCurrentLanguage(self, language_code: str):
        """
        设置当前语言
        
        Args:
            language_code (str): 语言代码，如 'zh_CN' 或 'en_US'
        """
        self.set("language.current_language", language_code)
        self.saveConfig() 