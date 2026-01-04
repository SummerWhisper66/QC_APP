#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
应用程序入口文件 - 统一管理所有应用程序
Application Launcher - Unified Management for All Applications

作者: MiemieY
版本: 1.0.0
日期: 2025.01.13
"""

import sys
import os
import traceback

# 设置Qt插件路径（必须在导入PyQt5之前设置）
# 修复Qt平台插件找不到的问题
if hasattr(sys, 'frozen'):
    # 如果是打包后的exe文件
    os.environ['QT_PLUGIN_PATH'] = os.path.join(sys._MEIPASS, 'PyQt5', 'Qt5', 'plugins')
else:
    # 开发环境，自动检测PyQt5插件路径
    try:
        import PyQt5
        pyqt5_path = os.path.dirname(PyQt5.__file__)
        plugin_path = os.path.join(pyqt5_path, 'Qt5', 'plugins')
        if os.path.exists(plugin_path):
            os.environ['QT_PLUGIN_PATH'] = plugin_path
    except ImportError:
        pass

from PyQt5.QtWidgets import (QApplication, QWidget, QPushButton, QVBoxLayout, 
                             QHBoxLayout, QLabel, QMessageBox)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPixmap, QIcon, QPalette, QBrush


class ApplicationLauncher(QWidget):
    """应用程序启动器主窗口"""
    
    def __init__(self):
        super().__init__()
        self.app_windows = {}  # 存储打开的应用程序窗口
        self.init_ui()
        self.center_window()
        self.apply_styles()
    
    def init_ui(self):
        """初始化用户界面"""
        # 设置窗口属性
        self.setWindowTitle("应用程序启动器")
        self.setFixedSize(800, 600)
        
        # 设置窗口图标
        icon_path = os.path.join(os.path.dirname(__file__), 'icon', '00002.png')
        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))
        
        # 设置背景图片
        bg_path = os.path.join(os.path.dirname(__file__), 'Background_Image', '00065-3853250584.png')
        if os.path.exists(bg_path):
            self.set_background(bg_path)
        
        # 创建按钮
        self.create_buttons()
        
        # 创建布局
        self.create_layout()
    
    def create_buttons(self):
        """创建所有应用程序启动按钮"""
        # 第一行按钮
        self.btn_import_to_word = QPushButton("图片导入Word")
        self.btn_import_to_excel = QPushButton("图片导入Excel")
        
        # 第二行按钮
        self.btn_compress_image = QPushButton("压缩图片")
        self.btn_crop_image = QPushButton("裁剪图片")
        
        # 第三行按钮
        self.btn_rename_image = QPushButton("图片重命名")
        self.btn_word_to_word = QPushButton("Word文档合并")
        
        # 第四行按钮
        self.btn_calculator = QPushButton("计算器工具")
        self.btn_exit = QPushButton("退出程序")
        
        # 设置按钮大小
        button_size = (150, 40)
        for btn in [self.btn_import_to_word, self.btn_import_to_excel, 
                   self.btn_compress_image, self.btn_crop_image,
                   self.btn_rename_image, self.btn_word_to_word,
                   self.btn_calculator, self.btn_exit]:
            btn.setFixedSize(*button_size)
        
        # 设置工具提示
        self.btn_compress_image.setToolTip("通过压缩转换图片比例，注意目标图片尺寸不可以大于实际图片尺寸")
        self.btn_crop_image.setToolTip("通过裁剪转换图片比例，注意目标图片尺寸不可以大于实际图片尺寸")
        
        # 绑定事件
        self.btn_import_to_word.clicked.connect(self.launch_import_to_word)
        self.btn_import_to_excel.clicked.connect(self.launch_import_to_excel)
        self.btn_compress_image.clicked.connect(self.launch_compress_image)
        self.btn_crop_image.clicked.connect(self.launch_crop_image)
        self.btn_rename_image.clicked.connect(self.launch_rename_image)
        self.btn_word_to_word.clicked.connect(self.launch_word_to_word)
        self.btn_calculator.clicked.connect(self.launch_calculator)
        self.btn_exit.clicked.connect(self.exit_program)
    
    def create_layout(self):
        """创建布局"""
        layout = QVBoxLayout()
        
        # 第一行
        row1 = QHBoxLayout()
        row1.addWidget(self.btn_import_to_word)
        row1.addSpacing(30)
        row1.addWidget(self.btn_import_to_excel)
        row1.setAlignment(Qt.AlignCenter)
        
        # 第二行
        row2 = QHBoxLayout()
        row2.addWidget(self.btn_compress_image)
        row2.addSpacing(30)
        row2.addWidget(self.btn_crop_image)
        row2.setAlignment(Qt.AlignCenter)
        
        # 第三行
        row3 = QHBoxLayout()
        row3.addWidget(self.btn_rename_image)
        row3.addSpacing(30)
        row3.addWidget(self.btn_word_to_word)
        row3.setAlignment(Qt.AlignCenter)
        
        # 第四行
        row4 = QHBoxLayout()
        row4.addWidget(self.btn_calculator)
        row4.addSpacing(30)
        row4.addWidget(self.btn_exit)
        row4.setAlignment(Qt.AlignCenter)
        
        # 添加到主布局
        layout.addLayout(row1)
        layout.addLayout(row2)
        layout.addLayout(row3)
        layout.addLayout(row4)
        
        # 底部版权信息
        footer_layout = QHBoxLayout()
        footer_label = QLabel("Copyright: MiemieY | 2025.01.13")
        footer_label.setAlignment(Qt.AlignLeft | Qt.AlignBottom)
        footer_layout.addWidget(footer_label)
        footer_layout.addStretch()
        
        layout.addLayout(footer_layout)
        self.setLayout(layout)
    
    def set_background(self, image_path):
        """设置背景图片"""
        palette = QPalette()
        pixmap = QPixmap(image_path)
        pixmap = pixmap.scaled(self.size(), Qt.KeepAspectRatioByExpanding, Qt.SmoothTransformation)
        palette.setBrush(QPalette.Background, QBrush(pixmap))
        self.setPalette(palette)
    
    def center_window(self):
        """将窗口居中显示"""
        screen = QApplication.primaryScreen()
        screen_geometry = screen.availableGeometry()
        window_geometry = self.frameGeometry()
        x_pos = (screen_geometry.width() - window_geometry.width()) // 2
        y_pos = (screen_geometry.height() - window_geometry.height()) // 2
        self.move(x_pos, y_pos)
    
    def apply_styles(self):
        """应用按钮样式"""
        button_style = '''
            QPushButton {
                background-color: rgba(255, 192, 203, 0.5);
                color: white;
                font-weight: bold;
                border-radius: 10px;
            }
            QPushButton:hover {
                background-color: #FF1493;
            }
        '''
        
        exit_button_style = '''
            QPushButton {
                background-color: rgba(255, 255, 255, 0.3);
                color: black;
                font-weight: bold;
                border-radius: 10px;
            }
            QPushButton:hover {
                background-color: #FF1493;
            }
        '''
        
        for btn in [self.btn_import_to_word, self.btn_import_to_excel,
                   self.btn_compress_image, self.btn_crop_image,
                   self.btn_rename_image, self.btn_word_to_word,
                   self.btn_calculator]:
            btn.setStyleSheet(button_style)
        
        self.btn_exit.setStyleSheet(exit_button_style)
    
    def close_app_window(self, app_name):
        """关闭指定的应用程序窗口"""
        if app_name in self.app_windows and self.app_windows[app_name] is not None:
            try:
                self.app_windows[app_name].close()
                self.app_windows[app_name].deleteLater()
            except Exception as e:
                # 静默处理关闭窗口时的异常，避免影响其他窗口的关闭
                print(f"关闭窗口 {app_name} 时出错: {e}")
            finally:
                self.app_windows[app_name] = None
    
    def launch_import_to_word(self):
        """启动图片导入Word应用程序"""
        app_name = 'import_to_word'
        # 如果窗口已存在且正在显示，则不重复创建
        if app_name in self.app_windows and self.app_windows[app_name] is not None:
            try:
                if self.app_windows[app_name].isVisible():
                    self.app_windows[app_name].raise_()
                    self.app_windows[app_name].activateWindow()
                    return
            except Exception as e:
                # 窗口对象可能已失效，重置为None以便重新创建
                print(f"激活窗口 {app_name} 时出错: {e}")
                self.app_windows[app_name] = None
        
        try:
            # 在打包后的exe中，使用sys._MEIPASS来找到数据文件
            if hasattr(sys, 'frozen') and hasattr(sys, '_MEIPASS'):
                base_path = sys._MEIPASS
            else:
                base_path = os.path.dirname(__file__)
            app_dir = os.path.join(base_path, 'Importing_Pictures_Into_Word')
            if app_dir not in sys.path:
                sys.path.insert(0, app_dir)
            
            # 动态导入：路径已添加到sys.path，linter无法静态解析
            from ImageToWord.ui import ImportingPicturesIntoWordApp  # type: ignore
            window = ImportingPicturesIntoWordApp()
            window.show()
            self.app_windows[app_name] = window
        except Exception as e:
            QMessageBox.critical(self, "错误", f"启动图片导入Word应用程序失败:\n{str(e)}")
    
    def launch_import_to_excel(self):
        """启动图片导入Excel应用程序"""
        app_name = 'import_to_excel'
        if app_name in self.app_windows and self.app_windows[app_name] is not None:
            try:
                if self.app_windows[app_name].isVisible():
                    self.app_windows[app_name].raise_()
                    self.app_windows[app_name].activateWindow()
                    return
            except Exception as e:
                # 窗口对象可能已失效，重置为None以便重新创建
                print(f"激活窗口 {app_name} 时出错: {e}")
                self.app_windows[app_name] = None
        
        try:
            # 在打包后的exe中，使用sys._MEIPASS来找到数据文件
            if hasattr(sys, 'frozen') and hasattr(sys, '_MEIPASS'):
                base_path = sys._MEIPASS
            else:
                base_path = os.path.dirname(__file__)
            app_dir = os.path.join(base_path, 'Importing_Pictures_Into_Excel')
            if app_dir not in sys.path:
                sys.path.insert(0, app_dir)
            
            # 动态导入：路径已添加到sys.path，linter无法静态解析
            from ImportingPicturesIntoExcel.ui.main_window import MainWindow  # type: ignore
            window = MainWindow()
            window.show()
            self.app_windows[app_name] = window
        except Exception as e:
            QMessageBox.critical(self, "错误", f"启动图片导入Excel应用程序失败:\n{str(e)}")
    
    def launch_compress_image(self):
        """启动图片压缩应用程序"""
        app_name = 'compress_image'
        if app_name in self.app_windows and self.app_windows[app_name] is not None:
            try:
                if self.app_windows[app_name].isVisible():
                    self.app_windows[app_name].raise_()
                    self.app_windows[app_name].activateWindow()
                    return
            except Exception as e:
                # 窗口对象可能已失效，重置为None以便重新创建
                print(f"激活窗口 {app_name} 时出错: {e}")
                self.app_windows[app_name] = None
        
        try:
            # 在打包后的exe中，使用sys._MEIPASS来找到数据文件
            if hasattr(sys, 'frozen') and hasattr(sys, '_MEIPASS'):
                base_path = sys._MEIPASS
            else:
                base_path = os.path.dirname(__file__)
            app_dir = os.path.join(base_path, 'Image_Compress_Application')
            compress_dir = os.path.join(app_dir, 'CompressPictures')
            
            for path in [app_dir, compress_dir]:
                if path not in sys.path:
                    sys.path.insert(0, path)
            
            # 动态导入：路径已添加到sys.path，linter无法静态解析
            from CompressPictures.main_window import ImageResizerApp  # type: ignore
            window = ImageResizerApp()
            window.show()
            self.app_windows[app_name] = window
        except Exception as e:
            QMessageBox.critical(self, "错误", f"启动图片压缩应用程序失败:\n{str(e)}")
    
    def launch_crop_image(self):
        """启动图片裁剪应用程序"""
        app_name = 'crop_image'
        if app_name in self.app_windows and self.app_windows[app_name] is not None:
            try:
                if self.app_windows[app_name].isVisible():
                    self.app_windows[app_name].raise_()
                    self.app_windows[app_name].activateWindow()
                    return
            except Exception as e:
                # 窗口对象可能已失效，重置为None以便重新创建
                print(f"激活窗口 {app_name} 时出错: {e}")
                self.app_windows[app_name] = None
        
        try:
            # 在打包后的exe中，使用sys._MEIPASS来找到数据文件
            if hasattr(sys, 'frozen') and hasattr(sys, '_MEIPASS'):
                base_path = sys._MEIPASS
            else:
                base_path = os.path.dirname(__file__)
            app_dir = os.path.join(base_path, 'Image_Cropping_Application')
            project_dir = os.path.join(app_dir, 'ImageCroppingApplication')
            if project_dir not in sys.path:
                sys.path.insert(0, project_dir)
            
            # 动态导入：路径已添加到sys.path，linter无法静态解析
            from ui.main_window import MainWindow  # type: ignore
            window = MainWindow()
            window.show()
            self.app_windows[app_name] = window
        except Exception as e:
            QMessageBox.critical(self, "错误", f"启动图片裁剪应用程序失败:\n{str(e)}")
    
    def launch_rename_image(self):
        """启动图片重命名应用程序"""
        app_name = 'rename_image'
        if app_name in self.app_windows and self.app_windows[app_name] is not None:
            try:
                if self.app_windows[app_name].isVisible():
                    self.app_windows[app_name].raise_()
                    self.app_windows[app_name].activateWindow()
                    return
            except Exception as e:
                # 窗口对象可能已失效，重置为None以便重新创建
                print(f"激活窗口 {app_name} 时出错: {e}")
                self.app_windows[app_name] = None
        
        try:
            # 在打包后的exe中，使用sys._MEIPASS来找到数据文件
            if hasattr(sys, 'frozen') and hasattr(sys, '_MEIPASS'):
                base_path = sys._MEIPASS
            else:
                base_path = os.path.dirname(__file__)
            app_dir = os.path.join(base_path, 'Image_Renaming_Application')
            project_dir = os.path.join(app_dir, 'ImageRenamingApplication')
            if project_dir not in sys.path:
                sys.path.insert(0, project_dir)
            
            # 动态导入：路径已添加到sys.path，linter无法静态解析
            from UI.MainWindow import MainWindow  # type: ignore
            window = MainWindow()
            window.show()
            self.app_windows[app_name] = window
        except Exception as e:
            QMessageBox.critical(self, "错误", f"启动图片重命名应用程序失败:\n{str(e)}")
    
    def launch_word_to_word(self):
        """启动Word文档合并应用程序"""
        app_name = 'word_to_word'
        if app_name in self.app_windows and self.app_windows[app_name] is not None:
            try:
                if self.app_windows[app_name].isVisible():
                    self.app_windows[app_name].raise_()
                    self.app_windows[app_name].activateWindow()
                    return
            except Exception as e:
                # 窗口对象可能已失效，重置为None以便重新创建
                print(f"激活窗口 {app_name} 时出错: {e}")
                self.app_windows[app_name] = None
        
        try:
            # 在打包后的exe中，使用sys._MEIPASS来找到数据文件
            if hasattr(sys, 'frozen') and hasattr(sys, '_MEIPASS'):
                base_path = sys._MEIPASS
            else:
                base_path = os.path.dirname(__file__)
            app_dir = os.path.join(base_path, 'Word_To_Word_Application')
            if app_dir not in sys.path:
                sys.path.insert(0, app_dir)
            
            # 动态导入：路径已添加到sys.path，linter无法静态解析
            from WordToWord.ui.main_window import MainWindow  # type: ignore
            window = MainWindow()
            window.show()
            self.app_windows[app_name] = window
        except Exception as e:
            QMessageBox.critical(self, "错误", f"启动Word文档合并应用程序失败:\n{str(e)}")
    
    def launch_calculator(self):
        """启动计算器工具应用程序"""
        app_name = 'calculator'
        if app_name in self.app_windows and self.app_windows[app_name] is not None:
            try:
                if self.app_windows[app_name].isVisible():
                    self.app_windows[app_name].raise_()
                    self.app_windows[app_name].activateWindow()
                    return
            except Exception as e:
                # 窗口对象可能已失效，重置为None以便重新创建
                print(f"激活窗口 {app_name} 时出错: {e}")
                self.app_windows[app_name] = None
        
        try:
            # 在打包后的exe中，使用sys._MEIPASS来找到数据文件
            if hasattr(sys, 'frozen') and hasattr(sys, '_MEIPASS'):
                base_path = sys._MEIPASS
            else:
                base_path = os.path.dirname(__file__)
            app_dir = os.path.join(base_path, 'Calculator_Tools')
            if app_dir not in sys.path:
                sys.path.insert(0, app_dir)
            
            # 动态导入：路径已添加到sys.path，linter无法静态解析
            from CalculatorTools.ui.main_window import MainWindow  # type: ignore
            
            # 加载计算器样式文件
            style_path = os.path.join(app_dir, 'CalculatorTools', 'style.qss')
            if os.path.exists(style_path):
                with open(style_path, 'r', encoding='utf-8') as f:
                    calculator_style = f.read()
            else:
                calculator_style = ""
            
            window = MainWindow()
            # 应用样式到计算器窗口
            if calculator_style:
                window.setStyleSheet(calculator_style)
            window.show()
            self.app_windows[app_name] = window
        except Exception as e:
            QMessageBox.critical(self, "错误", f"启动计算器工具应用程序失败:\n{str(e)}")
    
    def exit_program(self):
        """退出程序"""
        # 关闭所有打开的应用程序窗口
        for app_name in list(self.app_windows.keys()):
            self.close_app_window(app_name)
        
        # 退出程序
        QApplication.quit()


def main():
    """主函数"""
    try:
        app = QApplication(sys.argv)
        app.setApplicationName("应用程序启动器")
        app.setApplicationVersion("1.0.0")
        app.setOrganizationName("MiemieY")
        
        window = ApplicationLauncher()
        window.show()
        
        return app.exec_()
    except Exception as e:
        print(f"程序启动失败: {e}")
        traceback.print_exc()
        return 1


if __name__ == '__main__':
    sys.exit(main())

