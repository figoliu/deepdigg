"""设置对话框模块，用于用户配置API密钥和应用设置"""

from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit,
    QPushButton, QGroupBox, QTextEdit, QMessageBox, QTabWidget,
    QCheckBox, QComboBox, QFileDialog, QWidget, QFormLayout
)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont

from astock_data_mining.analysis.ai_analyzer import AIAnalyzer
from astock_data_mining.utils.logger import setup_logger

logger = setup_logger()

class SettingsDialog(QDialog):
    """设置对话框类"""
    
    # 信号定义
    settings_saved = pyqtSignal()
    
    def __init__(self, config_manager, parent=None):
        """初始化设置对话框
        
        Args:
            config_manager: 配置管理器实例
            parent: 父窗口
        """
        super().__init__(parent)
        self.config_manager = config_manager
        self.ai_analyzer = AIAnalyzer(config_manager)
        self._init_ui()
    
    def _init_ui(self):
        """初始化用户界面"""
        # 设置对话框标题和大小
        self.setWindowTitle("设置")
        self.resize(500, 400)
        
        # 创建选项卡
        self.tab_widget = QTabWidget()
        
        # 创建各个选项卡页面
        self.api_tab = self._create_api_tab()
        self.appearance_tab = self._create_appearance_tab()
        self.data_tab = self._create_data_tab()
        self.about_tab = self._create_about_tab()
        self.display_tab = self._create_display_tab()
        
        # 添加选项卡
        self.tab_widget.addTab(self.api_tab, "API")
        self.tab_widget.addTab(self.appearance_tab, "外观")
        self.tab_widget.addTab(self.data_tab, "数据")
        self.tab_widget.addTab(self.display_tab, "显示设置")
        self.tab_widget.addTab(self.about_tab, "关于")
        
        # 创建按钮布局
        buttons_layout = QHBoxLayout()
        buttons_layout.addStretch()
        
        # 保存按钮
        self.save_button = QPushButton("保存")
        self.save_button.setMinimumWidth(100)
        self.save_button.clicked.connect(self.save_settings)
        buttons_layout.addWidget(self.save_button)
        
        # 取消按钮
        self.cancel_button = QPushButton("取消")
        self.cancel_button.setMinimumWidth(100)
        self.cancel_button.clicked.connect(self.reject)
        buttons_layout.addWidget(self.cancel_button)
        
        # 创建主布局
        main_layout = QVBoxLayout()
        main_layout.addWidget(self.tab_widget)
        main_layout.addLayout(buttons_layout)
        
        self.setLayout(main_layout)
        self._load_settings()
    
    def _create_api_tab(self):
        """创建API设置选项卡"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        # DeepSeek API 设置
        deepseek_group = QGroupBox("DeepSeek API 设置")
        deepseek_layout = QFormLayout()
        
        # API密钥输入框
        self.deepseek_api_key_edit = QLineEdit()
        self.deepseek_api_key_edit.setEchoMode(QLineEdit.Password)
        deepseek_layout.addRow(QLabel("API 密钥:"), self.deepseek_api_key_edit)
        
        # 显示/隐藏密码按钮
        self.show_password_button = QPushButton("显示")
        self.show_password_button.setCheckable(True)
        self.show_password_button.toggled.connect(self.toggle_password_visibility)
        deepseek_layout.addRow(QLabel(), self.show_password_button)
        
        # 验证API密钥按钮
        self.validate_button = QPushButton("验证密钥")
        self.validate_button.clicked.connect(self.validate_api_key)
        deepseek_layout.addRow(QLabel(), self.validate_button)
        
        deepseek_group.setLayout(deepseek_layout)
        
        # API 使用说明
        usage_note = QLabel(
            "注意：\n"
            "1. DeepSeek API 用于股票数据的AI分析功能\n"
            "2. 请访问 https://deepseek.com 获取您的API密钥\n"
            "3. 免费用户有使用限额，请合理使用API调用"
        )
        usage_note.setWordWrap(True)
        usage_note.setStyleSheet("color: #999999; font-style: italic;")
        
        layout.addWidget(deepseek_group)
        layout.addWidget(usage_note)
        layout.addStretch()
        
        return tab
    
    def _create_appearance_tab(self):
        """创建外观设置选项卡"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        # 主题设置
        theme_group = QGroupBox("主题设置")
        theme_layout = QVBoxLayout()
        
        # 深色主题选项
        self.dark_theme_checkbox = QCheckBox("使用深色主题")
        self.dark_theme_checkbox.setChecked(True)  # 默认使用深色主题
        theme_layout.addWidget(self.dark_theme_checkbox)
        
        theme_group.setLayout(theme_layout)
        
        # 字体设置
        font_group = QGroupBox("字体设置")
        font_layout = QFormLayout()
        
        # 字体大小选项
        self.font_size_combo = QComboBox()
        font_sizes = ["10", "11", "12", "13", "14", "16", "18", "20"]
        self.font_size_combo.addItems(font_sizes)
        self.font_size_combo.setCurrentText("12")  # 默认字体大小
        font_layout.addRow(QLabel("默认字体大小:"), self.font_size_combo)
        
        font_group.setLayout(font_layout)
        
        # 界面设置
        ui_group = QGroupBox("界面设置")
        ui_layout = QVBoxLayout()
        
        # 显示状态栏选项
        self.show_status_bar_checkbox = QCheckBox("显示状态栏")
        self.show_status_bar_checkbox.setChecked(True)
        ui_layout.addWidget(self.show_status_bar_checkbox)
        
        # 自动刷新选项
        self.auto_refresh_checkbox = QCheckBox("启用数据自动刷新")
        self.auto_refresh_checkbox.setChecked(False)
        ui_layout.addWidget(self.auto_refresh_checkbox)
        
        ui_group.setLayout(ui_layout)
        
        layout.addWidget(theme_group)
        layout.addWidget(font_group)
        layout.addWidget(ui_group)
        layout.addStretch()
        
        return tab
    
    def _create_data_tab(self):
        """创建数据设置选项卡"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        # 缓存设置
        cache_group = QGroupBox("缓存设置")
        cache_layout = QFormLayout()
        
        # 缓存目录
        self.cache_dir_edit = QLineEdit()
        self.cache_dir_edit.setReadOnly(True)
        
        # 浏览按钮
        browse_button = QPushButton("浏览...")
        browse_button.clicked.connect(self.select_cache_directory)
        
        cache_layout.addRow(QLabel("缓存目录:"), self.cache_dir_edit)
        cache_layout.addRow(QLabel(), browse_button)
        
        # 缓存有效期
        self.cache_ttl_combo = QComboBox()
        self.cache_ttl_combo.addItems([
            "10分钟", "30分钟", "1小时", "3小时", 
            "6小时", "12小时", "24小时", "7天"
        ])
        self.cache_ttl_combo.setCurrentText("1小时")
        cache_layout.addRow(QLabel("缓存有效期:"), self.cache_ttl_combo)
        
        cache_group.setLayout(cache_layout)
        
        # 数据设置
        data_group = QGroupBox("数据设置")
        data_layout = QVBoxLayout()
        
        # 数据源配置
        source_group = QGroupBox("数据源配置")
        source_layout = QFormLayout()
        
        # 使用stock_intraday_em接口
        self.use_intraday_em_checkbox = QCheckBox("使用stock_intraday_em接口获取当日分时数据")
        self.use_intraday_em_checkbox.setChecked(True)
        source_layout.addRow(self.use_intraday_em_checkbox)
        
        # API超时设置
        self.api_timeout_spin = QSpinBox()
        self.api_timeout_spin.setRange(5, 60)
        self.api_timeout_spin.setValue(10)
        self.api_timeout_spin.setSuffix("秒")
        source_layout.addRow(QLabel("API超时时间:"), self.api_timeout_spin)
        
        # API重试次数
        self.max_retries_spin = QSpinBox()
        self.max_retries_spin.setRange(1, 10)
        self.max_retries_spin.setValue(3)
        source_layout.addRow(QLabel("API最大重试次数:"), self.max_retries_spin)
        
        source_group.setLayout(source_layout)
        
        # 分析结果设置
        analysis_group = QGroupBox("分析结果设置")
        analysis_layout = QVBoxLayout()
        
        # 自动保存分析结果
        self.save_analysis_checkbox = QCheckBox("自动保存分析结果")
        self.save_analysis_checkbox.setChecked(True)
        analysis_layout.addWidget(self.save_analysis_checkbox)
        
        analysis_group.setLayout(analysis_layout)
        
        # 刷新设置
        refresh_group = QGroupBox("刷新设置")
        refresh_layout = QFormLayout()
        
        # 数据刷新间隔
        self.refresh_interval_combo = QComboBox()
        self.refresh_interval_combo.addItems([
            "30秒", "1分钟", "2分钟", "5分钟", "10分钟"
        ])
        self.refresh_interval_combo.setCurrentText("2分钟")
        refresh_layout.addRow(QLabel("数据刷新间隔:"), self.refresh_interval_combo)
        
        refresh_group.setLayout(refresh_layout)
        
        # 添加到数据布局
        data_layout.addWidget(source_group)
        data_layout.addWidget(analysis_group)
        data_layout.addWidget(refresh_group)
        
        data_group.setLayout(data_layout)
        
        # 清除缓存按钮
        clear_cache_button = QPushButton("清除所有缓存")
        clear_cache_button.clicked.connect(self.clear_cache)
        clear_cache_button.setStyleSheet("color: #ff6b6b;")
        
        layout.addWidget(cache_group)
        layout.addWidget(data_group)
        layout.addWidget(clear_cache_button)
        layout.addStretch()
        
        return tab
    
    def _create_about_tab(self):
        """创建关于选项卡"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        # 应用信息
        about_text = QTextEdit()
        about_text.setReadOnly(True)
        about_text.setFrameStyle(QTextEdit.NoFrame)
        about_text.setAlignment(Qt.AlignCenter)
        about_text.setStyleSheet("background-color: transparent;")
        
        # 设置字体
        font = QFont()
        font.setPointSize(12)
        about_text.setFont(font)
        
        about_text.setHtml(
            "<h2>A股分时数据挖掘工具</h2>\n"
            "<p>版本: 0.1.0</p>\n"
            "<p>基于 PyQt5 和 Matplotlib 的桌面应用程序</p>\n"
            "<p>使用 AKShare 获取股票数据，DeepSeek API 提供AI分析</p>\n"
            "<hr>\n"
            "<p>© 2024 Trae AI</p>\n"
            "<p>本应用仅供学习和研究使用</p>"
        )
        
        layout.addWidget(about_text)
        layout.addStretch()
        
        return tab
    
    def _create_display_tab(self):
        """创建显示设置选项卡"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        
        # 创建markdown设置部分
        markdown_group = QGroupBox("Markdown 渲染设置")
        markdown_layout = QVBoxLayout(markdown_group)
        
        # markdown启用复选框
        self.markdown_enabled_checkbox = QCheckBox("启用 Markdown 渲染")
        markdown_layout.addWidget(self.markdown_enabled_checkbox)
        
        # 添加说明文本
        explanation = QLabel("启用后，分析结果将以格式化的Markdown样式显示。")
        explanation.setWordWrap(True)
        markdown_layout.addWidget(explanation)
        
        # 将markdown组添加到主布局
        layout.addWidget(markdown_group)
        layout.addStretch()
        
        # 加载当前设置
        try:
            # 假设配置管理器有is_markdown_enabled方法
            # 如果没有，默认启用
            if hasattr(self.config_manager, 'is_markdown_enabled'):
                self.markdown_enabled_checkbox.setChecked(self.config_manager.is_markdown_enabled())
            else:
                # 尝试从通用设置获取
                markdown_enabled = self.config_manager.get_setting("display", "markdown_enabled", True)
                self.markdown_enabled_checkbox.setChecked(markdown_enabled)
        except:
            # 默认启用
            self.markdown_enabled_checkbox.setChecked(True)
        
        return tab
    
    def _load_settings(self):
        """加载当前设置"""
        try:
            # 加载API密钥
            api_key = self.config_manager.get_deepseek_api_key()
            if api_key:
                self.deepseek_api_key_edit.setText(api_key)
            
            # 加载外观设置
            theme = self.config_manager.get_setting("appearance", "theme", "dark")
            self.dark_theme_checkbox.setChecked(theme == "dark")
            
            # 加载字体大小
            font_size = self.config_manager.get_setting("appearance", "font_size", "12")
            self.font_size_combo.setCurrentText(font_size)
            
            # 加载界面设置
            show_status = self.config_manager.get_setting("appearance", "show_status_bar", True)
            self.show_status_bar_checkbox.setChecked(show_status)
            
            auto_refresh = self.config_manager.get_setting("data", "auto_refresh", False)
            self.auto_refresh_checkbox.setChecked(auto_refresh)
            
            # 加载缓存设置
            cache_dir = self.config_manager.get_setting("data", "cache_dir", "")
            if cache_dir:
                self.cache_dir_edit.setText(cache_dir)
            else:
                self.cache_dir_edit.setText(self.config_manager.get_cache_dir())
            
            cache_ttl = self.config_manager.get_setting("data", "cache_ttl", "1小时")
            self.cache_ttl_combo.setCurrentText(cache_ttl)
            
            save_analysis = self.config_manager.get_setting("data", "save_analysis", True)
            self.save_analysis_checkbox.setChecked(save_analysis)
            
            refresh_interval = self.config_manager.get_setting("data", "refresh_interval", "2分钟")
            self.refresh_interval_combo.setCurrentText(refresh_interval)
            
            # 加载数据源配置
            data_source = self.config_manager.get("data_source", {})
            use_intraday_em = data_source.get("use_stock_intraday_em", True)
            self.use_intraday_em_checkbox.setChecked(use_intraday_em)
            
            api_timeout = data_source.get("akshare_timeout", 10)
            self.api_timeout_spin.setValue(api_timeout)
            
            max_retries = data_source.get("max_retries", 3)
            self.max_retries_spin.setValue(max_retries)
            
        except Exception as e:
            logger.error(f"加载设置失败: {str(e)}")
            QMessageBox.warning(self, "警告", "加载设置时出现错误")
    
    def save_settings(self):
        """保存设置"""
        try:
            # 保存API密钥
            api_key = self.deepseek_api_key_edit.text()
            self.config_manager.set_deepseek_api_key(api_key)
            
            # 保存外观设置
            theme = "dark" if self.dark_theme_checkbox.isChecked() else "light"
            self.config_manager.set_setting("appearance", "theme", theme)
            
            # 保存字体大小
            font_size = self.font_size_combo.currentText()
            self.config_manager.set_setting("appearance", "font_size", font_size)
            
            # 保存界面设置
            show_status = self.show_status_bar_checkbox.isChecked()
            self.config_manager.set_setting("appearance", "show_status_bar", show_status)
            
            auto_refresh = self.auto_refresh_checkbox.isChecked()
            self.config_manager.set_setting("data", "auto_refresh", auto_refresh)
            
            # 保存缓存设置
            cache_dir = self.cache_dir_edit.text()
            self.config_manager.set_setting("data", "cache_dir", cache_dir)
            
            cache_ttl = self.cache_ttl_combo.currentText()
            self.config_manager.set_setting("data", "cache_ttl", cache_ttl)
            
            save_analysis = self.save_analysis_checkbox.isChecked()
            self.config_manager.set_setting("data", "save_analysis", save_analysis)
            
            refresh_interval = self.refresh_interval_combo.currentText()
            self.config_manager.set_setting("data", "refresh_interval", refresh_interval)
            
            # 保存数据源配置
            data_source = {
                "use_stock_intraday_em": self.use_intraday_em_checkbox.isChecked(),
                "akshare_timeout": self.api_timeout_spin.value(),
                "max_retries": self.max_retries_spin.value()
            }
            self.config_manager.set("data_source", data_source)
            
            # 保存显示设置
            markdown_enabled = self.markdown_enabled_checkbox.isChecked()
            # 尝试使用专门的方法
            if hasattr(self.config_manager, 'set_markdown_enabled'):
                self.config_manager.set_markdown_enabled(markdown_enabled)
            else:
                # 保存到通用设置
                self.config_manager.set_setting("display", "markdown_enabled", markdown_enabled)
            
            # 保存配置
            self.config_manager.save()
            
            # 发送设置已保存信号
            self.settings_saved.emit()
            
            # 显示保存成功消息
            QMessageBox.information(self, "成功", "设置已保存")
            
            # 关闭对话框
            self.accept()
            
        except Exception as e:
            logger.error(f"保存设置失败: {str(e)}")
            QMessageBox.critical(self, "错误", f"保存设置时出现错误: {str(e)}")
    
    def toggle_password_visibility(self, checked):
        """切换密码显示/隐藏状态"""
        if checked:
            self.deepseek_api_key_edit.setEchoMode(QLineEdit.Normal)
            self.show_password_button.setText("隐藏")
        else:
            self.deepseek_api_key_edit.setEchoMode(QLineEdit.Password)
            self.show_password_button.setText("显示")
    
    def validate_api_key(self):
        """验证API密钥是否有效"""
        api_key = self.deepseek_api_key_edit.text()
        
        if not api_key:
            QMessageBox.warning(self, "警告", "请输入API密钥")
            return
        
        # 禁用按钮避免重复点击
        self.validate_button.setEnabled(False)
        self.validate_button.setText("验证中...")
        
        # 模拟异步验证
        self.parent().statusBar().showMessage("正在验证API密钥...")
        
        # 直接验证（实际使用中可以使用线程）
        try:
            is_valid = self.ai_analyzer.validate_api_key(api_key)
            
            if is_valid:
                QMessageBox.information(self, "成功", "API密钥有效")
                self.parent().statusBar().showMessage("API密钥验证成功", 3000)
            else:
                QMessageBox.warning(self, "验证失败", "API密钥无效或已过期")
                self.parent().statusBar().showMessage("API密钥验证失败", 3000)
                
        except Exception as e:
            logger.error(f"验证API密钥时出错: {str(e)}")
            QMessageBox.critical(self, "错误", f"验证过程中出现错误: {str(e)}")
            self.parent().statusBar().showMessage("验证过程中出现错误", 3000)
        finally:
            # 恢复按钮状态
            self.validate_button.setEnabled(True)
            self.validate_button.setText("验证密钥")
    
    def select_cache_directory(self):
        """选择缓存目录"""
        directory = QFileDialog.getExistingDirectory(
            self, "选择缓存目录", self.cache_dir_edit.text()
        )
        
        if directory:
            self.cache_dir_edit.setText(directory)
    
    def clear_cache(self):
        """清除所有缓存"""
        # 确认对话框
        reply = QMessageBox.question(
            self,
            "确认清除",
            "确定要清除所有缓存数据吗？这将删除所有本地存储的股票数据。",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            try:
                # 调用配置管理器清除缓存
                self.config_manager.clear_cache()
                QMessageBox.information(self, "成功", "缓存已清除")
                self.parent().statusBar().showMessage("缓存已清除", 3000)
                
            except Exception as e:
                logger.error(f"清除缓存时出错: {str(e)}")
                QMessageBox.critical(self, "错误", f"清除缓存时出现错误: {str(e)}")