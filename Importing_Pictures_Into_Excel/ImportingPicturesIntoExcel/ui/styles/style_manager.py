"""
样式管理器
负责加载、管理和应用所有UI样式
"""

import os
from typing import Dict, Optional
from ...utils.logger import get_logger


class StyleManager:
    """样式管理器类"""
    
    def __init__(self):
        """初始化样式管理器"""
        self.logger = get_logger()
        self._styles_cache: Dict[str, str] = {}
        self._current_theme = "default"
    
    def get_main_window_style(self) -> str:
        """获取主窗口样式"""
        from .main_window_styles import MainWindowStyles
        
        if "main_window" not in self._styles_cache:
            styles = MainWindowStyles()
            self._styles_cache["main_window"] = styles.get_complete_style()
            self.logger.debug("主窗口样式已加载到缓存")
        
        return self._styles_cache["main_window"]
    
    def get_component_style(self, component_name: str) -> str:
        """获取特定组件的样式"""
        from .main_window_styles import MainWindowStyles
        
        styles = MainWindowStyles()
        component_styles = {
            "main_window": styles.get_main_window_style(),
            "group_box": styles.get_group_box_style(),
            "line_edit": styles.get_line_edit_style(),
            "push_button": styles.get_push_button_style(),
            "label": styles.get_label_style(),
            "checkbox": styles.get_checkbox_style(),
            "radio_button": styles.get_radio_button_style(),
            "spin_box": styles.get_spin_box_style(),
            "combo_box": styles.get_combo_box_style(),
            "progress_bar": styles.get_progress_bar_style(),
            "aspect_ratio_label": styles.get_aspect_ratio_label_style()
        }
        
        return component_styles.get(component_name, "")
    
    def get_dynamic_label_style(self, enabled: bool = True) -> str:
        """获取动态标签样式（用于单选框切换时的标签样式）"""
        from .main_window_styles import MainWindowStyles
        
        styles = MainWindowStyles()
        return styles.get_dynamic_label_style(enabled)
    
    def clear_cache(self):
        """清空样式缓存"""
        self._styles_cache.clear()
        self.logger.debug("样式缓存已清空")
    
    def set_theme(self, theme_name: str):
        """设置主题（为将来的主题扩展预留接口）"""
        self._current_theme = theme_name
        self.clear_cache()
        self.logger.info(f"主题已切换到: {theme_name}")
    
    def get_current_theme(self) -> str:
        """获取当前主题名称"""
        return self._current_theme 