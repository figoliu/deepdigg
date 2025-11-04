"""A股分时数据挖掘桌面应用主入口"""

import sys
import os
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import QCoreApplication, QSettings

from astock_data_mining.ui.main_window import MainWindow
from astock_data_mining.ui.dark_theme import setup_dark_theme
from astock_data_mining.utils.config_manager import ConfigManager
from astock_data_mining.utils.logger import setup_logger

# 设置应用信息
QCoreApplication.setOrganizationName("DeepDigg")
QCoreApplication.setOrganizationDomain("deepdigg.com")
QCoreApplication.setApplicationName("A股分时数据挖掘")

# 设置日志
logger = setup_logger()

def main():
    """应用主函数"""
    logger.info("启动A股分时数据挖掘应用")
    
    # 创建应用实例
    app = QApplication(sys.argv)
    
    # 设置深色主题
    setup_dark_theme(app)
    
    # 初始化配置管理器
    config_manager = ConfigManager()
    
    # 检查API密钥配置
    if not config_manager.has_deepseek_api_key():
        logger.warning("未配置DeepSeek API密钥")
    
    # 创建并显示主窗口
    window = MainWindow(config_manager)
    window.show()
    
    logger.info("应用启动成功")
    
    # 运行应用
    sys.exit(app.exec_())

if __name__ == "__main__":
    main()