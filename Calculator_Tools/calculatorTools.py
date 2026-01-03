import sys
from PyQt5.QtWidgets import QApplication
from CalculatorTools.ui.main_window import MainWindow
from CalculatorTools.utils.logger import get_logger
import os

def main():
    logger = get_logger()
    logger.info("计算器应用程序启动")
    
    app = QApplication(sys.argv)
    logger.info("PyQt5应用程序实例创建完成")
    
    # 加载全局样式
    style_path = os.path.join(os.path.dirname(__file__), 'CalculatorTools', 'style.qss')
    if os.path.exists(style_path):
        with open(style_path, 'r', encoding='utf-8') as f:
            app.setStyleSheet(f.read())
        logger.info("全局样式加载成功")
    else:
        logger.warning(f"样式文件未找到: {style_path}")
    
    window = MainWindow()
    window.show()
    logger.info("主窗口显示完成")
    
    try:
        sys.exit(app.exec_())
    except Exception as e:
        logger.error(f"应用程序异常退出: {str(e)}")
        raise

if __name__ == '__main__':
    main() 