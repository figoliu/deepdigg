"""主窗口模块，实现应用的核心用户界面"""

import sys
from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QComboBox, QGroupBox, QTextBrowser, QSplitter,
    QStatusBar, QProgressBar, QMessageBox, QTabWidget, QListWidget,
    QListWidgetItem, QMenu, QAction
)
from PyQt5.QtCore import Qt, QThread, pyqtSignal, QTimer
from PyQt5.QtGui import QFont

from astock_data_mining.ui.chart_widget import ChartWidget
from astock_data_mining.data.stock_service import StockService
from astock_data_mining.analysis.ai_analyzer import AIAnalyzer
from astock_data_mining.utils.logger import setup_logger

logger = setup_logger()

class DataFetchThread(QThread):
    """数据获取线程"""
    
    progress = pyqtSignal(int)
    finished = pyqtSignal(object, str)
    error = pyqtSignal(str)
    
    def __init__(self, stock_service, stock_code, period):
        super().__init__()
        self.stock_service = stock_service
        self.stock_code = stock_code
        self.period = period
    
    def run(self):
        try:
            self.progress.emit(10)
            # 获取股票数据
            stock_data = self.stock_service.get_stock_minute_data(
                self.stock_code, self.period
            )
            self.progress.emit(90)
            # 获取股票基本信息
            basic_info = self.stock_service.get_stock_basic_info(self.stock_code)
            self.progress.emit(100)
            
            # 合并数据
            result = {
                "stock_data": stock_data,
                "basic_info": basic_info
            }
            
            self.finished.emit(result, self.stock_code)
        except Exception as e:
            self.error.emit(str(e))

class AnalysisThread(QThread):
    """AI分析线程"""
    
    chunk_received = pyqtSignal(str)
    finished = pyqtSignal()
    error = pyqtSignal(str)
    
    def __init__(self, ai_analyzer, stock_data, basic_info):
        super().__init__()
        self.ai_analyzer = ai_analyzer
        self.stock_data = stock_data
        self.basic_info = basic_info
    
    def run(self):
        try:
            # 执行分析并流式接收结果
            for chunk in self.ai_analyzer.analyze_stock_stream(
                self.stock_data, self.basic_info
            ):
                self.chunk_received.emit(chunk)
            self.finished.emit()
        except Exception as e:
            self.error.emit(str(e))

class MainWindow(QMainWindow):
    """主窗口类"""
    
    def __init__(self, config_manager):
        super().__init__()
        self.config_manager = config_manager
        self.stock_service = StockService()
        self.ai_analyzer = AIAnalyzer(config_manager)
        self.current_stock_data = None
        self.current_basic_info = None
        
        # 初始化UI
        self.init_ui()
        
        # 加载收藏股票
        self.load_favorite_stocks()
        
        # 检查API密钥
        self.check_api_key()
    
    def init_ui(self):
        """初始化用户界面"""
        # 设置窗口标题和大小
        self.setWindowTitle("A股分时数据挖掘")
        self.resize(1200, 800)
        
        # 创建中央控件
        central_widget = QWidget()
        central_widget.setObjectName("central_widget")
        self.setCentralWidget(central_widget)
        
        # 创建主布局
        main_layout = QVBoxLayout(central_widget)
        
        # 创建顶部工具栏
        self.create_toolbar(main_layout)
        
        # 创建分隔器
        splitter = QSplitter(Qt.Vertical)
        
        # 创建图表和分析结果区域
        self.create_chart_and_analysis(splitter)
        
        # 添加分隔器到主布局
        main_layout.addWidget(splitter)
        
        # 创建状态栏
        self.create_status_bar()
    
    def create_toolbar(self, layout):
        """创建顶部工具栏"""
        toolbar_layout = QHBoxLayout()
        
        # 股票搜索
        toolbar_layout.addWidget(QLabel("股票代码:"))
        self.stock_input = QLineEdit()
        self.stock_input.setPlaceholderText("输入股票代码，如 sh600000")
        self.stock_input.returnPressed.connect(self.on_search)
        toolbar_layout.addWidget(self.stock_input)
        
        # 搜索按钮
        self.search_button = QPushButton("搜索")
        self.search_button.clicked.connect(self.on_search)
        toolbar_layout.addWidget(self.search_button)
        
        # 时间周期选择
        toolbar_layout.addWidget(QLabel("时间周期:"))
        self.period_combo = QComboBox()
        self.period_combo.addItems(["5分钟", "15分钟", "30分钟", "60分钟"])
        default_period = self.config_manager.get("default_period", "5分钟")
        index = self.period_combo.findText(default_period)
        if index >= 0:
            self.period_combo.setCurrentIndex(index)
        self.period_combo.currentTextChanged.connect(self.on_period_change)
        toolbar_layout.addWidget(self.period_combo)
        
        # 深度分析按钮
        self.analyze_button = QPushButton("深度分析")
        self.analyze_button.clicked.connect(self.on_analyze)
        self.analyze_button.setEnabled(False)
        toolbar_layout.addWidget(self.analyze_button)
        
        # 刷新按钮
        self.refresh_button = QPushButton("刷新")
        self.refresh_button.clicked.connect(self.on_refresh)
        toolbar_layout.addWidget(self.refresh_button)
        
        # 添加工具栏到主布局
        layout.addLayout(toolbar_layout)
    
    def create_chart_and_analysis(self, splitter):
        """创建图表和分析结果区域"""
        # 创建左侧标签页（图表和收藏）
        left_tab_widget = QTabWidget()
        
        # 图表区域
        chart_group = QGroupBox("")
        chart_layout = QVBoxLayout(chart_group)
        self.chart_widget = ChartWidget()
        chart_layout.addWidget(self.chart_widget)
        left_tab_widget.addTab(chart_group, "图表")
        
        # 收藏股票列表
        favorite_group = QGroupBox("收藏股票")
        favorite_layout = QVBoxLayout(favorite_group)
        self.favorite_list = QListWidget()
        self.favorite_list.itemClicked.connect(self.on_favorite_clicked)
        self.favorite_list.setContextMenuPolicy(Qt.CustomContextMenu)
        self.favorite_list.customContextMenuRequested.connect(self.show_favorite_menu)
        favorite_layout.addWidget(self.favorite_list)
        left_tab_widget.addTab(favorite_group, "收藏")
        
        # 右侧分析结果区域
        analysis_group = QGroupBox("AI分析结果")
        analysis_layout = QVBoxLayout(analysis_group)
        self.analysis_result = QTextBrowser()
        # 设置更大的字体
        font = QFont()
        font.setPointSize(26)
        self.analysis_result.setFont(font)
        analysis_layout.addWidget(self.analysis_result)
        
        # 添加到分隔器
        splitter.addWidget(left_tab_widget)
        splitter.addWidget(analysis_group)
        
        # 设置初始分割比例，增大AI分析框范围
        splitter.setSizes([400, 400])
    
    def create_status_bar(self):
        """创建状态栏"""
        self.statusBar = QStatusBar()
        self.setStatusBar(self.statusBar)
        
        # 添加进度条
        self.progress_bar = QProgressBar()
        self.progress_bar.setMaximumWidth(200)
        self.progress_bar.setMinimum(0)
        self.progress_bar.setMaximum(100)
        self.progress_bar.hide()
        self.statusBar.addPermanentWidget(self.progress_bar)
        
        # 设置初始状态
        self.statusBar.showMessage("就绪")
    
    def load_favorite_stocks(self):
        """加载收藏的股票列表"""
        favorite_stocks = self.config_manager.get_favorite_stocks()
        for stock_code in favorite_stocks:
            item = QListWidgetItem(stock_code)
            self.favorite_list.addItem(item)
    
    def check_api_key(self):
        """检查API密钥配置"""
        if not self.config_manager.has_deepseek_api_key():
            reply = QMessageBox.question(
                self,
                "API密钥配置",
                "未检测到DeepSeek API密钥，是否现在配置？",
                QMessageBox.Yes | QMessageBox.No
            )
            if reply == QMessageBox.Yes:
                self.show_api_key_dialog()
    
    def show_api_key_dialog(self):
        """显示API密钥配置对话框"""
        from PyQt5.QtWidgets import QInputDialog, QLineEdit
        
        api_key, ok = QInputDialog.getText(
            self,
            "配置DeepSeek API密钥",
            "请输入DeepSeek API密钥:",
            QLineEdit.Password
        )
        
        if ok and api_key:
            self.config_manager.set_deepseek_api_key(api_key)
            QMessageBox.information(self, "成功", "API密钥配置成功")
    
    def on_search(self):
        """搜索按钮点击事件"""
        stock_code = self.stock_input.text().strip()
        if not stock_code:
            QMessageBox.warning(self, "警告", "请输入股票代码")
            return
        
        self.fetch_stock_data(stock_code)
    
    def fetch_stock_data(self, stock_code):
        """获取股票数据"""
        period = self.period_combo.currentText()
        
        # 显示进度条
        self.progress_bar.show()
        self.progress_bar.setValue(0)
        self.statusBar.showMessage(f"正在获取 {stock_code} 的数据...")
        
        # 禁用按钮
        self.search_button.setEnabled(False)
        self.analyze_button.setEnabled(False)
        
        # 创建并启动数据获取线程
        self.data_thread = DataFetchThread(
            self.stock_service, stock_code, period
        )
        self.data_thread.progress.connect(self.progress_bar.setValue)
        self.data_thread.finished.connect(self.on_data_fetched)
        self.data_thread.error.connect(self.on_data_error)
        self.data_thread.start()
    
    def on_data_fetched(self, result, stock_code):
        """数据获取完成回调"""
        try:
            self.current_stock_data = result["stock_data"]
            self.current_basic_info = result["basic_info"]
            
            # 更新图表
            self.chart_widget.update_chart(
                self.current_stock_data,
                self.current_basic_info
            )
            
            # 启用分析按钮
            self.analyze_button.setEnabled(True)
            
            # 更新状态
            stock_name = self.current_basic_info.get("name", stock_code)
            self.statusBar.showMessage(f"已获取 {stock_name}({stock_code}) 的数据")
        except Exception as e:
            logger.error(f"处理股票数据时出错: {str(e)}")
            QMessageBox.critical(self, "错误", f"处理股票数据时出错: {str(e)}")
        finally:
            # 重置UI状态
            self.progress_bar.hide()
            self.search_button.setEnabled(True)
    
    def on_data_error(self, error_msg):
        """数据获取错误回调"""
        logger.error(f"获取股票数据失败: {error_msg}")
        QMessageBox.critical(self, "错误", f"获取股票数据失败: {error_msg}")
        
        # 重置UI状态
        self.progress_bar.hide()
        self.search_button.setEnabled(True)
        self.statusBar.showMessage("就绪")
    
    def on_analyze(self):
        """深度分析按钮点击事件"""
        if not self.current_stock_data or not self.current_basic_info:
            return
        
        # 清空分析结果
        self.analysis_result.clear()
        
        # 禁用分析按钮
        self.analyze_button.setEnabled(False)
        self.statusBar.showMessage("正在进行深度分析，请稍候...")
        
        # 创建并启动分析线程
        self.analysis_thread = AnalysisThread(
            self.ai_analyzer,
            self.current_stock_data,
            self.current_basic_info
        )
        self.analysis_thread.chunk_received.connect(self.on_analysis_chunk)
        self.analysis_thread.finished.connect(self.on_analysis_finished)
        self.analysis_thread.error.connect(self.on_analysis_error)
        self.analysis_thread.start()
    
    def on_analysis_chunk(self, chunk):
        """接收分析结果片段，支持Markdown格式渲染"""
        try:
            # 检查是否启用了markdown渲染
            if self.config_manager.is_markdown_enabled():
                try:
                    # 尝试将Markdown转换为HTML
                    import markdown
                    # 获取当前字体大小
                    current_font = self.analysis_result.font()
                    font_size = current_font.pointSize()
                    # 添加CSS样式以确保所有文本元素都使用相同的字体大小
                    css_style = f'<style>body, p, h1, h2, h3, h4, h5, h6, ul, ol, li {{ font-size: {font_size}px; font-family: {current_font.family()}; line-height: 1.6; }}</style>'
                    html_chunk = css_style + markdown.markdown(chunk)
                    # 使用HTML格式插入内容
                    self.analysis_result.insertHtml(html_chunk)
                except ImportError:
                    # 如果markdown库不可用，回退到纯文本
                    logger.warning("markdown库未安装，使用纯文本模式显示")
                    self.analysis_result.insertPlainText(chunk)
            else:
                # 如果未启用markdown，直接使用纯文本
                self.analysis_result.insertPlainText(chunk)
        except Exception as e:
            # 如果处理失败，记录错误并使用纯文本
            logger.error(f"处理分析结果失败: {e}")
            self.analysis_result.insertPlainText(chunk)
        
        # 滚动到底部
        self.analysis_result.moveCursor(self.analysis_result.textCursor().End)
    
    def on_analysis_finished(self):
        """分析完成回调"""
        self.analyze_button.setEnabled(True)
        self.statusBar.showMessage("分析完成")
    
    def on_analysis_error(self, error_msg):
        """分析错误回调"""
        logger.error(f"分析过程出错: {error_msg}")
        self.analysis_result.insertHtml(f"<span style='color:red;'>分析出错: {error_msg}</span>")
        self.analyze_button.setEnabled(True)
        self.statusBar.showMessage("就绪")
    
    def on_period_change(self):
        """时间周期变更事件"""
        # 保存新的默认周期
        self.config_manager.set("default_period", self.period_combo.currentText())
        
        # 如果已有数据，重新获取
        if self.stock_input.text().strip():
            self.on_refresh()
    
    def on_refresh(self):
        """刷新按钮点击事件"""
        stock_code = self.stock_input.text().strip()
        if stock_code:
            self.fetch_stock_data(stock_code)
    
    def on_favorite_clicked(self, item):
        """点击收藏股票事件"""
        stock_code = item.text()
        self.stock_input.setText(stock_code)
        self.fetch_stock_data(stock_code)
    
    def show_favorite_menu(self, position):
        """显示收藏列表上下文菜单"""
        item = self.favorite_list.itemAt(position)
        if not item:
            return
        
        menu = QMenu()
        
        # 添加分析菜单项
        analyze_action = QAction("分析", self)
        analyze_action.triggered.connect(lambda: self.on_favorite_clicked(item))
        menu.addAction(analyze_action)
        
        # 添加删除菜单项
        remove_action = QAction("删除", self)
        remove_action.triggered.connect(lambda: self.remove_favorite(item))
        menu.addAction(remove_action)
        
        menu.exec_(self.favorite_list.mapToGlobal(position))
    
    def remove_favorite(self, item):
        """移除收藏的股票"""
        stock_code = item.text()
        self.config_manager.remove_favorite_stock(stock_code)
        self.favorite_list.takeItem(self.favorite_list.row(item))