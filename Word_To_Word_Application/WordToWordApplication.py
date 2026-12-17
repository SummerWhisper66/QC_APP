#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
WordToWord文档合并应用程序主入口文件

这是一个用于批量合并Word文档表格内容的应用程序。
程序能够自动识别不同的文档结构场景，智能匹配文件名和标题，
并将源文档中的表格内容（包括图片）合并到目标文档的指定位置。

作者: MiemieY
版本: 1.0.0
日期: 2025.07.08
"""

import sys
import os
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QIcon

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from WordToWord.ui.main_window import MainWindow
from WordToWord.utils.logger import logger
from WordToWord.utils.constants import APP_NAME, APP_VERSION


def clean_target_document(doc_path):
    """
    清理目标文档中的所有表格内容，保留标题结构

    Args:
        doc_path (str): 目标文档路径
    """
    try:
        from docx import Document
        import shutil

        # 创建备份
        backup_path = doc_path.replace('.docx', '_backup.docx')
        shutil.copy2(doc_path, backup_path)
        print(f"已创建备份文件: {backup_path}")

        # 打开文档
        doc = Document(doc_path)

        # 删除所有表格
        tables_removed = 0
        for table in doc.tables[:]:  # 使用切片复制避免修改列表时的问题
            table._element.getparent().remove(table._element)
            tables_removed += 1

        # 保存文档
        doc.save(doc_path)
        print(f"成功清理目标文档，删除了 {tables_removed} 个表格")
        print(f"清理后的文档已保存: {doc_path}")

        return True

    except Exception as e:
        print(f"清理目标文档时发生错误: {str(e)}")
        return False


def main():
    """主函数"""
    try:
        # 记录应用程序启动
        logger.info(f"启动 {APP_NAME} v{APP_VERSION}")
        
        # 启用高DPI支持（必须在创建 QApplication 之前设置，否则 Qt 会忽略）
        QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
        QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)

        # 创建QApplication实例
        app = QApplication(sys.argv)
        app.setApplicationName(APP_NAME)
        app.setApplicationVersion(APP_VERSION)

        # 设置应用程序图标
        icon_path = os.path.join(os.path.dirname(__file__), 'WordToWord', 'icon', '羊.png')
        if os.path.exists(icon_path):
            app.setWindowIcon(QIcon(icon_path))
        
        # 创建主窗口
        main_window = MainWindow()
        main_window.show()
        
        logger.info("主窗口已显示，应用程序准备就绪")
        
        # 运行应用程序
        exit_code = app.exec_()
        
        logger.info(f"应用程序退出，退出代码: {exit_code}")
        return exit_code
        
    except Exception as e:
        logger.critical(f"应用程序启动失败: {str(e)}")
        return 1


if __name__ == '__main__':
    # 检查是否是清理模式
    if len(sys.argv) > 1 and sys.argv[1] == "--clean":
        if len(sys.argv) > 2:
            doc_path = sys.argv[2]
            if os.path.exists(doc_path):
                clean_target_document(doc_path)
            else:
                print(f"文件不存在: {doc_path}")
        else:
            print("使用方法: python WordToWordApplication.py --clean <目标文档路径>")
        sys.exit(0)

    exit_code = main()
    sys.exit(exit_code)
