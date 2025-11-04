"""深色主题模块，定义应用的深色主题样式"""

from PyQt5.QtWidgets import QApplication, QStyleFactory
from PyQt5.QtGui import QPalette, QColor
from PyQt5.QtCore import Qt

def setup_dark_theme(app: QApplication):
    """设置应用的深色主题"""
    # 启用融合风格
    app.setStyle(QStyleFactory.create("Fusion"))
    
    # 创建深色调色板
    palette = QPalette()
    
    # 设置背景颜色
    palette.setColor(QPalette.Window, QColor(30, 30, 30))
    palette.setColor(QPalette.WindowText, Qt.white)
    palette.setColor(QPalette.Base, QColor(25, 25, 25))
    palette.setColor(QPalette.AlternateBase, QColor(40, 40, 40))
    palette.setColor(QPalette.ToolTipBase, Qt.white)
    palette.setColor(QPalette.ToolTipText, Qt.white)
    
    # 设置文本颜色
    palette.setColor(QPalette.Text, Qt.white)
    
    # 设置按钮颜色
    palette.setColor(QPalette.Button, QColor(40, 40, 40))
    palette.setColor(QPalette.ButtonText, Qt.white)
    
    # 设置高亮颜色
    palette.setColor(QPalette.Highlight, QColor(120, 120, 120))
    palette.setColor(QPalette.HighlightedText, Qt.black)
    
    # 设置禁用颜色
    palette.setColor(QPalette.Disabled, QPalette.Text, Qt.darkGray)
    palette.setColor(QPalette.Disabled, QPalette.ButtonText, Qt.darkGray)
    
    # 应用调色板
    app.setPalette(palette)
    
    # 设置全局样式表
    app.setStyleSheet("""
        /* 主窗口样式 */
        QMainWindow {
            background-color: #1e1e1e;
        }
        
        /* 中央控件容器 */
        QWidget#central_widget {
            background-color: #1e1e1e;
        }
        
        /* 标签样式 */
        QLabel {
            color: #ffffff;
            font-size: 12px;
        }
        
        /* 标题标签 */
        QLabel#title_label {
            font-size: 16px;
            font-weight: bold;
        }
        
        /* 输入框样式 */
        QLineEdit {
            background-color: #2d2d30;
            color: #ffffff;
            border: 1px solid #464647;
            padding: 4px;
            border-radius: 4px;
        }
        
        QLineEdit:focus {
            border-color: #569cd6;
        }
        
        /* 按钮样式 */
        QPushButton {
            background-color: #464647;
            color: #ffffff;
            border: none;
            padding: 6px 12px;
            border-radius: 4px;
        }
        
        QPushButton:hover {
            background-color: #565657;
        }
        
        QPushButton:pressed {
            background-color: #363637;
        }
        
        /* 组合框样式 */
        QComboBox {
            background-color: #2d2d30;
            color: #ffffff;
            border: 1px solid #464647;
            padding: 4px;
            border-radius: 4px;
        }
        
        QComboBox QAbstractItemView {
            background-color: #2d2d30;
            color: #ffffff;
            border: 1px solid #464647;
        }
        
        /* 分组框样式 */
        QGroupBox {
            background-color: #252526;
            color: #ffffff;
            border: 1px solid #3c3c3c;
            border-radius: 4px;
            margin-top: 10px;
            padding: 10px;
        }
        
        QGroupBox::title {
            subcontrol-origin: margin;
            subcontrol-position: top left;
            left: 10px;
            padding: 0 5px 0 5px;
        }
        
        /* 文本浏览器样式 - 用于分析结果 */
        QTextBrowser {
            background-color: #252526;
            color: #ffffff;
            border: 1px solid #3c3c3c;
            padding: 8px;
            font-family: "Consolas", "Monaco", monospace;
            font-size: 11px;
        }
        
        /* 滚动条样式 */
        QScrollBar:vertical {
            background-color: #2d2d30;
            width: 10px;
            margin: 0;
        }
        
        QScrollBar::handle:vertical {
            background-color: #464647;
            min-height: 20px;
            border-radius: 5px;
        }
        
        QScrollBar::handle:vertical:hover {
            background-color: #565657;
        }
        
        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
            background-color: #2d2d30;
            border: none;
            height: 0;
        }
        
        QScrollBar:horizontal {
            background-color: #2d2d30;
            height: 10px;
            margin: 0;
        }
        
        QScrollBar::handle:horizontal {
            background-color: #464647;
            min-width: 20px;
            border-radius: 5px;
        }
        
        QScrollBar::handle:horizontal:hover {
            background-color: #565657;
        }
        
        QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
            background-color: #2d2d30;
            border: none;
            width: 0;
        }
        
        /* 状态栏样式 */
        QStatusBar {
            background-color: #252526;
            color: #cccccc;
            border-top: 1px solid #3c3c3c;
        }
        
        /* 进度条样式 */
        QProgressBar {
            background-color: #2d2d30;
            color: #ffffff;
            border: 1px solid #464647;
            border-radius: 4px;
            text-align: center;
            padding: 2px;
        }
        
        QProgressBar::chunk {
            background-color: #569cd6;
            border-radius: 3px;
        }
    """)