# -*- coding: utf-8 -*-

"""
标题缺失确认对话框
当检测到目标文档缺少对应标题时，询问用户是否自动创建
"""

from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
                             QPushButton, QTextEdit, QGroupBox, QScrollArea)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QIcon
from ...utils.logger import logger


class TitleMissingDialog(QDialog):
    """标题缺失确认对话框"""
    
    def __init__(self, missing_titles_info, parent=None):
        """
        初始化对话框
        
        Args:
            missing_titles_info (dict): 缺失标题信息
            parent: 父窗口
        """
        super().__init__(parent)
        self.missing_titles_info = missing_titles_info
        self.user_choice = False  # 用户选择结果
        
        self.init_ui()
        self.setup_connections()
        
        logger.info("标题缺失确认对话框已创建")
    
    def init_ui(self):
        """初始化用户界面"""
        self.setWindowTitle("标题缺失确认")
        self.setModal(True)
        self.resize(600, 400)
        
        # 设置窗口图标
        self.setWindowIcon(self.parent().windowIcon() if self.parent() else QIcon())
        
        # 创建主布局
        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(15)
        main_layout.setContentsMargins(20, 20, 20, 20)
        
        # 创建标题
        title_label = QLabel("检测到目标文档中缺少以下标题")
        title_label.setFont(QFont("Microsoft YaHei", 12, QFont.Bold))
        title_label.setStyleSheet("color: #d32f2f; margin-bottom: 10px;")
        main_layout.addWidget(title_label)
        
        # 创建说明文本
        desc_label = QLabel("应用程序可以自动创建这些缺失的标题，请确认是否继续：")
        desc_label.setFont(QFont("Microsoft YaHei", 10))
        desc_label.setStyleSheet("color: #666; margin-bottom: 15px;")
        main_layout.addWidget(desc_label)
        
        # 创建缺失标题显示区域
        self.create_missing_titles_area(main_layout)
        
        # 创建按钮区域
        self.create_button_area(main_layout)
    
    def create_missing_titles_area(self, parent_layout):
        """创建缺失标题显示区域"""
        group = QGroupBox("将要创建的标题结构")
        group.setFont(QFont("Microsoft YaHei", 10, QFont.Bold))
        layout = QVBoxLayout(group)
        
        # 创建滚动区域
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setMaximumHeight(200)
        
        # 创建内容区域
        content_widget = QTextEdit()
        content_widget.setReadOnly(True)
        content_widget.setFont(QFont("Consolas", 10))
        
        # 构建显示文本
        display_text = self.build_display_text()
        content_widget.setPlainText(display_text)
        
        # 设置样式
        content_widget.setStyleSheet("""
            QTextEdit {
                border: 1px solid #ddd;
                border-radius: 4px;
                background-color: #f9f9f9;
                padding: 10px;
            }
        """)
        
        scroll_area.setWidget(content_widget)
        layout.addWidget(scroll_area)
        parent_layout.addWidget(group)
    
    def build_display_text(self):
        """构建显示文本"""
        try:
            if not self.missing_titles_info:
                return "没有缺失的标题"

            # 确保数据是字典类型
            if not isinstance(self.missing_titles_info, dict):
                logger.error(f"缺失标题信息应该是字典类型，但收到: {type(self.missing_titles_info)}")
                return f"数据格式错误: {type(self.missing_titles_info)}"

            text_lines = []

            # 遍历缺失的标题信息
            for file_name, title_info in self.missing_titles_info.items():
                text_lines.append(f"文档: {file_name}")

                # 处理缺失标题的数据结构
                if 'missing_level1' in title_info:
                    if isinstance(title_info['missing_level1'], str):
                        # missing_level1 是字符串
                        level1_title = title_info['missing_level1']
                        text_lines.append(f"  ├─ 一级标题: {level1_title}")

                        # 如果同时有 missing_level2，显示二级标题
                        if 'missing_level2' in title_info:
                            level2_title = title_info['missing_level2']
                            text_lines.append(f"  │   └─ 二级标题: {level2_title}")
                    elif isinstance(title_info['missing_level1'], list):
                        # missing_level1 是列表
                        for title in title_info['missing_level1']:
                            text_lines.append(f"  ├─ 一级标题: {title}")

                elif 'missing_level2' in title_info:
                    # 只缺失二级标题
                    level2_title = title_info['missing_level2']
                    parent_title = title_info.get('parent_level1', '未知')
                    text_lines.append(f"  ├─ 在 '{parent_title}' 下创建二级标题:")
                    text_lines.append(f"  │   └─ {level2_title}")

                elif isinstance(title_info.get('missing_level2'), dict):
                    # 复杂二级标题结构：missing_level2 是字典
                    for parent_title, sub_titles in title_info['missing_level2'].items():
                        text_lines.append(f"  ├─ 在 '{parent_title}' 下创建二级标题:")
                        if isinstance(sub_titles, list):
                            for sub_title in sub_titles:
                                text_lines.append(f"  │   └─ {sub_title}")
                        else:
                            text_lines.append(f"  │   └─ {sub_titles}")

                text_lines.append("")  # 空行分隔

            return "\n".join(text_lines)

        except Exception as e:
            logger.error(f"构建显示文本时发生错误: {str(e)}")
            return f"显示错误: {str(e)}"
    
    def create_button_area(self, parent_layout):
        """创建按钮区域"""
        button_layout = QHBoxLayout()
        button_layout.addStretch()
        
        # 取消按钮
        self.cancel_btn = QPushButton("取消")
        self.cancel_btn.setFixedSize(100, 35)
        self.cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #f5f5f5;
                border: 1px solid #ddd;
                border-radius: 4px;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #e0e0e0;
            }
        """)
        button_layout.addWidget(self.cancel_btn)
        
        # 确认按钮
        self.confirm_btn = QPushButton("确认创建")
        self.confirm_btn.setFixedSize(100, 35)
        self.confirm_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                border-radius: 4px;
                font-size: 12px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #45a049;
            }
        """)
        button_layout.addWidget(self.confirm_btn)
        
        parent_layout.addLayout(button_layout)
    
    def setup_connections(self):
        """设置信号连接"""
        self.cancel_btn.clicked.connect(self.reject_creation)
        self.confirm_btn.clicked.connect(self.accept_creation)
    
    def accept_creation(self):
        """用户确认创建标题"""
        self.user_choice = True
        logger.info("用户确认创建缺失的标题")
        self.accept()
    
    def reject_creation(self):
        """用户取消创建标题"""
        self.user_choice = False
        logger.info("用户取消创建缺失的标题")
        self.reject()
    
    def get_user_choice(self):
        """获取用户选择结果"""
        return self.user_choice


def show_title_missing_dialog(missing_titles_info, parent=None):
    """
    显示标题缺失确认对话框
    
    Args:
        missing_titles_info (dict): 缺失标题信息
        parent: 父窗口
        
    Returns:
        bool: 用户是否确认创建标题
    """
    dialog = TitleMissingDialog(missing_titles_info, parent)
    result = dialog.exec_()
    return dialog.get_user_choice() if result == QDialog.Accepted else False
