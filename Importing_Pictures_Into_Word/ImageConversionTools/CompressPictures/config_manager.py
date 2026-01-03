#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
配置管理模块
负责配置文件的加载、保存和语言管理
"""

import os
import json
import sys
from pathlib import Path
from typing import Dict, Any, Optional

try:
    from logger_config import get_logger
except ImportError:
    # 如果直接导入失败，尝试从当前目录导入
    current_dir = os.path.dirname(os.path.abspath(__file__))
    if current_dir not in sys.path:
        sys.path.insert(0, current_dir)
    from logger_config import get_logger

logger = get_logger()


class ConfigManager:
    """配置管理器"""
    
    def __init__(self):
        self.config_data: Dict[str, Any] = {}
        self.config_path = Path(__file__).parent / 'config.json'
        
    def load_config_file(self) -> bool:
        """加载配置文件"""
        try:
            with open(self.config_path, 'r', encoding='utf-8') as f:
                self.config_data = json.load(f)
            logger.info("配置文件加载成功")
            return True
        except Exception as e:
            logger.error(f"无法加载配置文件: {e}")
            return False

    def save_config_file(self) -> bool:
        """保存配置文件"""
        try:
            with open(self.config_path, 'w', encoding='utf-8') as f:
                json.dump(self.config_data, f, ensure_ascii=False, indent=4)
            logger.info("配置文件保存成功")
            return True
        except Exception as e:
            logger.error(f"无法保存配置文件: {e}")
            return False

    def get_text(self, key_path: str) -> str:
        """获取当前语言的文本"""
        try:
            current_lang = self.config_data.get("current_language", "中文")
            keys = key_path.split('.')
            value = self.config_data["languages"][current_lang]
            for key in keys:
                value = value[key]
            return value
        except (KeyError, TypeError) as e:
            logger.warning(f"获取文本失败 {key_path}: {e}")
            logger.debug(f"当前语言: {self.config_data.get('current_language', '未设置')}")
            logger.debug(f"可用语言: {list(self.config_data.get('languages', {}).keys())}")
            logger.debug(f"查找路径: {key_path}")
            return key_path.split('.')[-1]

    def get_text_safe(self, key_path: str, default: str = "") -> str:
        """安全的文本获取方法"""
        try:
            return self.get_text(key_path)
        except:
            return default

    def change_language(self, new_language: str) -> bool:
        """切换语言"""
        try:
            if new_language in self.config_data.get("languages", {}):
                self.config_data["current_language"] = new_language
                return self.save_config_file()
            else:
                logger.warning(f"不支持的语言: {new_language}")
                return False
        except Exception as e:
            logger.error(f"切换语言失败: {e}")
            return False

    def get_current_language(self) -> str:
        """获取当前语言"""
        return self.config_data.get("current_language", "中文")

    def get_available_languages(self) -> list:
        """获取可用语言列表"""
        return list(self.config_data.get("languages", {}).keys())

    def get_default_settings(self) -> Dict[str, Any]:
        """获取默认设置"""
        return self.config_data.get("default_settings", {})

    def get_window_config(self) -> Dict[str, Any]:
        """获取窗口配置"""
        default_settings = self.get_default_settings()
        return {
            'width': default_settings.get("window_size", {}).get("width", 800),
            'height': default_settings.get("window_size", {}).get("height", 600),
            'min_width': default_settings.get("min_window_size", {}).get("width", 600),
            'min_height': default_settings.get("min_window_size", {}).get("height", 400)
        }

    def get_background_config(self) -> Dict[str, str]:
        """获取背景配置"""
        default_settings = self.get_default_settings()
        bg_config = default_settings.get("background_image", {})
        return {
            'path': bg_config.get("path", ""),
            'fallback_path': bg_config.get("fallback_path", "")
        }

    def update_user_settings(self, **settings) -> bool:
        """更新用户设置"""
        try:
            for key, value in settings.items():
                self.config_data[key] = value
            return self.save_config_file()
        except Exception as e:
            logger.error(f"更新用户设置失败: {e}")
            return False 