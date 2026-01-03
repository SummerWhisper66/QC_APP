import sys
import os
from PyQt5.QtWidgets import QApplication

# 条件导入: 根据不同的运行方式使用不同的导入路径
if __name__ == '__main__':
    # 直接运行脚本时使用绝对导入
    from ImageToWord.ui import ImportingPicturesIntoWordApp
    from ImageToWord.logger_config import get_logger
else:
    # 作为模块被导入时使用相对导入
    from .ImageToWord.ui import ImportingPicturesIntoWordApp
    from .ImageToWord.logger_config import get_logger

if __name__ == '__main__':
    # 获取日志记录器    
    logger = get_logger()
    logger.info("启动ImageToWord主程序")
    
    # 确保 QApplication 在创建任何 QWidget 之前被实例化
    app = QApplication(sys.argv)
    logger.info("创建QApplication实例")
    
    # 创建主窗口实例
    window = ImportingPicturesIntoWordApp()
    logger.info("创建主窗口实例")
    
    # 在显示窗口前检查配置并显示警告（如果需要）
    window.check_config_and_warn()
    
    # 显示窗口
    window.show()
    logger.info("显示主窗口")
    
    # 启动应用程序事件循环
    logger.info("启动应用程序事件循环")
    sys.exit(app.exec_())
