#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
import os
from PyQt5.QtWidgets import QApplication

# 添加当前目录到Python路径
sys.path.insert(0, os.path.dirname(__file__))

try:
    from CompressImagesUI_enhanced import ImageResizerApp
    print("成功导入增强版UI")
except ImportError as e:
    print(f"导入增强版UI失败: {e}")
    from CompressImagesUI import ImageResizerApp
    print("使用原始UI")

def main():
    print("启动图像压缩工具...")
    
    # 创建应用程序实例
    app = QApplication(sys.argv)
    
    # 创建主窗口
    window = ImageResizerApp()
    print("主窗口创建成功")
    
    # 显示窗口
    window.show()
    print("窗口已显示")
    
    # 运行应用程序
    sys.exit(app.exec_())

if __name__ == '__main__':
    main() 