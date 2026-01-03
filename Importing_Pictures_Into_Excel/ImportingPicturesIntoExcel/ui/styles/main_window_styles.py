"""
主窗口样式定义
包含主窗口所有UI组件的CSS样式
"""


class MainWindowStyles:
    """主窗口样式类"""
    
    def __init__(self):
        """初始化样式类"""
        self.font_family = '"Microsoft YaHei", "SimHei", sans-serif'
        
    def get_main_window_style(self) -> str:
        """获取主窗口基本样式"""
        return """
            QMainWindow {
                background-color: #f5f5f5;
                font-size: 12px;
            }
        """
    
    def get_group_box_style(self) -> str:
        """获取GroupBox样式"""
        return """
            QGroupBox {
                font-weight: bold;
                font-size: 13px;
                border: 2px solid #cccccc;
                border-radius: 8px;
                margin-top: 15px;
                margin-bottom: 10px;
                padding-top: 15px;
                background-color: rgba(255, 255, 255, 0.8);
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 20px;
                padding: 0 10px 0 10px;
                background-color: #f5f5f5;
                border-radius: 4px;
            }
        """
    
    def get_line_edit_style(self) -> str:
        """获取LineEdit样式"""
        return """
            QLineEdit {
                padding: 8px 12px;
                border: 1px solid #ddd;
                border-radius: 4px;
                background-color: white;
                font-size: 11px;
                min-height: 16px;
            }
            QLineEdit:focus {
                border-color: #4CAF50;
                outline: none;
            }
            QLineEdit:disabled {
                background-color: #f5f5f5;
                color: #888;
            }
        """
    
    def get_push_button_style(self) -> str:
        """获取PushButton样式"""
        return """
            QPushButton {
                padding: 8px 15px;
                border: 1px solid #ddd;
                border-radius: 4px;
                background-color: #ffffff;
                font-size: 11px;
                min-height: 16px;
                font-weight: normal;
            }
            QPushButton:hover {
                background-color: #f0f0f0;
                border-color: #bbb;
            }
            QPushButton:pressed {
                background-color: #e0e0e0;
                border-color: #999;
            }
            QPushButton:disabled {
                background-color: #f5f5f5;
                color: #888;
                border-color: #ddd;
            }
        """
    
    def get_label_style(self) -> str:
        """获取Label样式"""
        return f"""
            QLabel {{
                font-size: 12px;
                color: #333;
                font-weight: normal;
                font-family: {self.font_family};
            }}
        """
    
    def get_checkbox_style(self) -> str:
        """获取CheckBox样式"""
        return f"""
            QCheckBox {{
                font-size: 12px;
                color: #333;
                font-weight: normal;
                font-family: {self.font_family};
            }}
        """
    
    def get_radio_button_style(self) -> str:
        """获取RadioButton样式"""
        return f"""
            QRadioButton {{
                font-size: 12px;
                color: #333;
                font-weight: normal;
                font-family: {self.font_family};
            }}
        """
    
    def get_spin_box_style(self) -> str:
        """获取SpinBox样式"""
        return """
            QSpinBox, QDoubleSpinBox {
                padding: 4px 8px;
                border: 1px solid #ddd;
                border-radius: 4px;
                background-color: white;
                font-size: 11px;
            }
            QSpinBox:focus, QDoubleSpinBox:focus {
                border-color: #4CAF50;
                outline: none;
            }
            QSpinBox:disabled, QDoubleSpinBox:disabled {
                background-color: #f5f5f5;
                color: #888;
            }
        """
    
    def get_combo_box_style(self) -> str:
        """获取ComboBox样式"""
        return """
            QComboBox {
                padding: 4px 8px;
                border: 1px solid #ddd;
                border-radius: 4px;
                background-color: white;
                font-size: 11px;
            }
            QComboBox:focus {
                border-color: #4CAF50;
            }
            QComboBox:disabled {
                background-color: #f5f5f5;
                color: #888;
            }
            QComboBox::drop-down {
                subcontrol-origin: padding;
                subcontrol-position: top right;
                width: 20px;
                border-left-width: 1px;
                border-left-color: #ddd;
                border-left-style: solid;
                border-top-right-radius: 3px;
                border-bottom-right-radius: 3px;
            }
            QComboBox::down-arrow {
                image: none;
                border-left: 4px solid transparent;
                border-right: 4px solid transparent;
                border-top: 4px solid #666;
                width: 0px;
                height: 0px;
            }
        """
    
    def get_progress_bar_style(self) -> str:
        """获取ProgressBar样式"""
        return """
            QProgressBar {
                border: 1px solid #ddd;
                border-radius: 4px;
                text-align: center;
                background-color: #f5f5f5;
                font-size: 11px;
            }
            QProgressBar::chunk {
                background-color: #4CAF50;
                border-radius: 3px;
            }
        """
    
    def get_status_bar_style(self) -> str:
        """获取StatusBar样式"""
        return """
            QStatusBar {
                background-color: #f8f8f8;
                border-top: 1px solid #ddd;
                font-size: 11px;
                padding: 2px;
            }
        """
    
    def get_dynamic_label_style(self, enabled: bool = True) -> str:
        """获取动态标签样式（用于单选框切换）"""
        color = "#333" if enabled else "#888888"
        return f"""
            color: {color}; 
            font-size: 12px; 
            font-family: {self.font_family}; 
            font-weight: normal;
        """
    
    def get_aspect_ratio_label_style(self) -> str:
        """获取宽高比标签的特殊样式"""
        return f"""
            font-weight: bold; 
            color: #0066cc; 
            font-size: 12px; 
            font-family: {self.font_family};
        """
    
    def get_scroll_area_style(self) -> str:
        """获取ScrollArea样式"""
        return """
            QScrollArea {
                border: none;
                background-color: transparent;
            }
            QScrollArea > QWidget > QWidget {
                background-color: transparent;
            }
            QScrollBar:vertical {
                background-color: #f0f0f0;
                width: 12px;
                border: none;
                border-radius: 6px;
                margin: 0px;
            }
            QScrollBar::handle:vertical {
                background-color: #c0c0c0;
                border-radius: 6px;
                margin: 2px;
                min-height: 20px;
            }
            QScrollBar::handle:vertical:hover {
                background-color: #a0a0a0;
            }
            QScrollBar::handle:vertical:pressed {
                background-color: #808080;
            }
            QScrollBar::add-line:vertical,
            QScrollBar::sub-line:vertical {
                background: none;
                border: none;
                height: 0px;
            }
            QScrollBar::add-page:vertical,
            QScrollBar::sub-page:vertical {
                background: none;
            }
            QScrollBar:horizontal {
                background-color: #f0f0f0;
                height: 12px;
                border: none;
                border-radius: 6px;
                margin: 0px;
            }
            QScrollBar::handle:horizontal {
                background-color: #c0c0c0;
                border-radius: 6px;
                margin: 2px;
                min-width: 20px;
            }
            QScrollBar::handle:horizontal:hover {
                background-color: #a0a0a0;
            }
            QScrollBar::handle:horizontal:pressed {
                background-color: #808080;
            }
            QScrollBar::add-line:horizontal,
            QScrollBar::sub-line:horizontal {
                background: none;
                border: none;
                width: 0px;
            }
            QScrollBar::add-page:horizontal,
            QScrollBar::sub-page:horizontal {
                background: none;
            }
        """
    
    def get_complete_style(self) -> str:
        """获取完整的样式表"""
        return (
            self.get_main_window_style() +
            self.get_group_box_style() +
            self.get_line_edit_style() +
            self.get_push_button_style() +
            self.get_label_style() +
            self.get_checkbox_style() +
            self.get_radio_button_style() +
            self.get_spin_box_style() +
            self.get_combo_box_style() +
            self.get_progress_bar_style() +
            self.get_status_bar_style() +
            self.get_scroll_area_style()
        ) 