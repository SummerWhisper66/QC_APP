#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
样式管理模块
负责处理UI样式、主题和背景设置
"""

import os
import sys
from pathlib import Path
from PyQt5.QtWidgets import QApplication, QLabel, QGroupBox, QCheckBox, QDesktopWidget
from PyQt5.QtGui import QPixmap, QPalette, QBrush, QIcon
from PyQt5.QtCore import Qt

try:
    from logger_config import get_logger
except ImportError:
    # 如果直接导入失败，尝试从当前目录导入
    current_dir = os.path.dirname(os.path.abspath(__file__))
    if current_dir not in sys.path:
        sys.path.insert(0, current_dir)
    from logger_config import get_logger

logger = get_logger()


class StyleManager:
    """样式管理器"""
    
    def __init__(self, widget):
        self.widget = widget
        
    def load_stylesheet(self) -> bool:
        """加载CSS样式文件"""
        try:
            css_path = Path(__file__).parent / 'styles.css'
            if css_path.exists():
                with open(css_path, 'r', encoding='utf-8') as f:
                    stylesheet = f.read()
                self.widget.setStyleSheet(stylesheet)
                logger.info("CSS样式加载成功")
                return True
            else:
                logger.warning(f"CSS文件不存在: {css_path}")
                return False
        except Exception as e:
            logger.error(f"加载样式文件失败: {e}")
            return False

    def set_background(self, bg_config: dict) -> bool:
        """设置背景图片"""
        try:
            # 获取CompressPictures目录的绝对路径
            # style_manager.py位于CompressPictures/目录下
            compress_pictures_dir = os.path.dirname(os.path.abspath(__file__))
            
            primary_bg_path = os.path.join(
                compress_pictures_dir,
                bg_config.get('path', '')
            )
            
            fallback_bg_path = os.path.join(
                compress_pictures_dir,
                bg_config.get('fallback_path', '')
            )
            
            background_loaded = False
            
            # 首先尝试加载主要背景图片
            if os.path.exists(primary_bg_path):
                if self._apply_background_image(primary_bg_path):
                    logger.info(f"主要背景图片已加载: {primary_bg_path}")
                    background_loaded = True
                else:
                    logger.warning(f"主要背景图片加载失败: {primary_bg_path}")
            else:
                logger.warning(f"主要背景图片文件未找到: {primary_bg_path}")
            
            # 如果主要背景图片加载失败，尝试加载备用背景图片
            if not background_loaded and os.path.exists(fallback_bg_path):
                if self._apply_background_image(fallback_bg_path):
                    logger.info(f"备用背景图片已加载: {fallback_bg_path}")
                    background_loaded = True
                else:
                    logger.warning(f"备用背景图片加载失败: {fallback_bg_path}")
            elif not background_loaded:
                logger.warning(f"备用背景图片文件未找到: {fallback_bg_path}")
            
            # 如果所有背景图片都加载失败，使用默认背景色
            if not background_loaded:
                logger.info("使用默认背景色")
                self.widget.setStyleSheet("background-color: #2b2b2b;")
                
            return background_loaded
                
        except Exception as e:
            logger.error(f"设置背景图片时出错: {e}")
            self.widget.setStyleSheet("background-color: #2b2b2b;")
            return False

    def _apply_background_image(self, image_path: str) -> bool:
        """应用背景图片"""
        try:
            palette = QPalette()
            pixmap = QPixmap(image_path)
            if not pixmap.isNull():
                pixmap = pixmap.scaled(
                    self.widget.size(), 
                    Qt.IgnoreAspectRatio, 
                    Qt.SmoothTransformation
                )
                palette.setBrush(QPalette.Window, QBrush(pixmap))
                self.widget.setPalette(palette)
                self.widget.setAutoFillBackground(True)
                return True
            return False
        except Exception as e:
            logger.error(f"应用背景图片失败: {e}")
            return False

    def set_white_labels(self):
        """设置所有QLabel为白色字体"""
        try:
            # 设置所有QLabel为白色字体
            for label in self.widget.findChildren(QLabel):
                label.setStyleSheet("color: white;")
            
            # 设置所有QGroupBox标题为白色字体
            for group in self.widget.findChildren(QGroupBox):
                group.setStyleSheet("QGroupBox { color: white; }")
                
            # 设置QCheckBox为白色字体
            for checkbox in self.widget.findChildren(QCheckBox):
                checkbox.setStyleSheet("color: white;")
                
            logger.debug("白色标签样式设置完成")
        except Exception as e:
            logger.error(f"设置白色标签失败: {e}")

    def setup_component_styles(self):
        """设置组件样式"""
        try:
            # 设置进度条样式
            if hasattr(self.widget, 'progress_bar'):
                self.widget.progress_bar.setStyleSheet("""
                    QProgressBar {
                        border: 2px solid rgba(255, 255, 255, 0.3);
                        border-radius: 8px;
                        background-color: rgba(255, 255, 255, 0.1);
                        text-align: center;
                        color: white;
                        font-weight: bold;
                        font-size: 10pt;
                    }
                    QProgressBar::chunk {
                        background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                            stop:0 rgba(76, 175, 80, 0.8), 
                            stop:1 rgba(139, 195, 74, 0.8));
                        border-radius: 6px;
                    }
                """)
            logger.debug("组件样式设置完成")
        except Exception as e:
            logger.error(f"设置组件样式失败: {e}")

    def get_dialog_stylesheet(self) -> str:
        """获取图片选择对话框的样式表"""
        return """
        QDialog {
            background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                stop:0 rgba(26, 35, 126, 0.95), 
                stop:0.3 rgba(63, 81, 181, 0.95), 
                stop:0.7 rgba(92, 107, 192, 0.95), 
                stop:1 rgba(121, 134, 203, 0.95));
            color: white;
            font-family: "Microsoft YaHei", "Segoe UI", Arial, sans-serif;
            border-radius: 8px;
        }
        
        QLabel {
            color: white;
            font-weight: bold;
            font-size: 10pt;
            background: transparent;
            padding: 8px;
        }
        
        QListWidget, QTreeWidget {
            background: rgba(255, 255, 255, 0.9);
            border: 1px solid rgba(255, 255, 255, 0.3);
            border-radius: 6px;
            color: #333333;
            font-size: 9pt;
            padding: 4px;
            selection-background-color: rgba(121, 134, 203, 0.8);
            selection-color: white;
        }
        
        QListWidget::item, QTreeWidget::item {
            padding: 6px;
            border-radius: 3px;
            margin: 1px;
            background: transparent;
            color: #333333;
        }
        
        QListWidget::item:selected, QTreeWidget::item:selected {
            background: rgba(121, 134, 203, 0.8);
            color: white;
            font-weight: bold;
        }
        
        QListWidget::item:hover, QTreeWidget::item:hover {
            background: rgba(121, 134, 203, 0.3);
            color: #333333;
        }
        
        QPushButton {
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 rgba(121, 134, 203, 0.8), 
                stop:1 rgba(63, 81, 181, 0.8));
            color: white;
            border: none;
            border-radius: 6px;
            padding: 8px 16px;
            font-weight: bold;
            font-size: 9pt;
            min-height: 12px;
        }
        
        QPushButton:hover {
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 rgba(121, 134, 203, 1.0), 
                stop:1 rgba(63, 81, 181, 1.0));
        }
        
        QPushButton:pressed {
            background: qlineargradient(x1:0, y1:0, x2:0, y2:1,
                stop:0 rgba(63, 81, 181, 0.8), 
                stop:1 rgba(26, 35, 126, 0.8));
        }
        """

    def center_window(self):
        """窗口居中显示"""
        try:
            screen = QApplication.primaryScreen()
            screen_geometry = screen.availableGeometry()
            window_geometry = self.widget.frameGeometry()
            x = (screen_geometry.width() - window_geometry.width()) // 2
            y = (screen_geometry.height() - window_geometry.height()) // 2
            self.widget.move(x, y)
            logger.debug("窗口已居中")
        except Exception as e:
            logger.error(f"居中窗口失败: {e}")

    def setup_window_icon(self):
        """设置窗口图标"""
        try:
            from PyQt5.QtWidgets import QMessageBox
            from PyQt5.QtGui import QIcon
            
            # 获取CompressPictures目录的绝对路径
            # style_manager.py位于CompressPictures/目录下
            compress_pictures_dir = os.path.dirname(os.path.abspath(__file__))
            icon_path = os.path.join(compress_pictures_dir, 'icon', 'eye.png')
            
            if os.path.exists(icon_path):
                self.widget.setWindowIcon(QIcon(icon_path))
                logger.info(f"窗口图标设置成功: {icon_path}")
            else:
                logger.warning(f"图标文件不存在: {icon_path}")
                # 可以选择显示警告或使用默认图标
                
        except Exception as e:
            logger.error(f"设置窗口图标失败: {e}") 