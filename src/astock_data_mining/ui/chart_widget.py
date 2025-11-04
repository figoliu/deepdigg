"""图表组件模块，用于显示股票分时数据的图表"""

from PyQt5.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QSizePolicy
from PyQt5.QtCore import Qt, QTimer
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.backends.backend_qt5agg import NavigationToolbar2QT as NavigationToolbar
from matplotlib.ticker import MaxNLocator
import numpy as np
from datetime import datetime

# 设置matplotlib支持中文
plt.rcParams['font.sans-serif'] = ['SimHei']  # 用来正常显示中文标签
plt.rcParams['axes.unicode_minus'] = False  # 用来正常显示负号

class ChartWidget(QWidget):
    """股票图表组件"""
    
    def __init__(self):
        super().__init__()
        self.init_ui()
        self.stock_data = None
        self.basic_info = None
    
    def init_ui(self):
        """初始化图表界面"""
        # 创建主布局
        main_layout = QVBoxLayout(self)
        
        # 创建信息标签区域
        info_layout = QHBoxLayout()
        self.stock_name_label = QLabel("股票名称")
        self.stock_name_label.setStyleSheet("font-weight: bold; font-size: 18px;")
        self.price_label = QLabel("价格: --")
        self.price_label.setStyleSheet("font-size: 16px;")
        self.change_label = QLabel("涨跌幅: --")
        self.change_label.setStyleSheet("font-size: 16px;")
        self.volume_label = QLabel("成交量: --")
        self.volume_label.setStyleSheet("font-size: 16px;")
        
        info_layout.addWidget(self.stock_name_label)
        info_layout.addWidget(self.price_label)
        info_layout.addWidget(self.change_label)
        info_layout.addWidget(self.volume_label)
        info_layout.addStretch()
        
        main_layout.addLayout(info_layout)
        
        # 创建matplotlib图表
        self.figure = plt.figure(figsize=(10, 8), facecolor='#252526')
        
        # 只创建两个子图：上部分为价格图，下部分为成交量图
        self.price_ax = self.figure.add_subplot(211)  # 价格图占2行中的1行
        self.volume_ax = self.figure.add_subplot(212)  # 成交量图占2行中的1行
        
        # 创建画布
        self.canvas = FigureCanvas(self.figure)
        self.canvas.setStyleSheet("background-color: #252526;")
        
        # 创建导航工具栏
        self.toolbar = NavigationToolbar(self.canvas, self)
        
        # 添加到布局
        main_layout.addWidget(self.toolbar)
        main_layout.addWidget(self.canvas)
        
        # 设置布局比例
        self.setLayout(main_layout)
        
        # 初始化图表样式
        self._init_chart_style()
    
    def _init_chart_style(self):
        """初始化图表样式为深色主题"""
        # 设置图表背景色
        self.figure.patch.set_facecolor('#252526')
        
        # 设置价格图样式
        self.price_ax.set_facecolor('#252526')
        self.price_ax.tick_params(axis='x', colors='white', labelsize=12)
        self.price_ax.tick_params(axis='y', colors='white', labelsize=12)
        self.price_ax.spines['bottom'].set_color('white')
        self.price_ax.spines['top'].set_color('white')
        self.price_ax.spines['left'].set_color('white')
        self.price_ax.spines['right'].set_color('white')
        self.price_ax.title.set_color('white')
        self.price_ax.title.set_fontsize(16)
        self.price_ax.xaxis.label.set_color('white')
        self.price_ax.xaxis.label.set_fontsize(14)
        self.price_ax.yaxis.label.set_color('white')
        self.price_ax.yaxis.label.set_fontsize(14)
        
        # 设置成交量图样式
        self.volume_ax.set_facecolor('#252526')
        self.volume_ax.tick_params(axis='x', colors='white', labelsize=12)
        self.volume_ax.tick_params(axis='y', colors='white', labelsize=12)
        self.volume_ax.spines['bottom'].set_color('white')
        self.volume_ax.spines['top'].set_color('white')
        self.volume_ax.spines['left'].set_color('white')
        self.volume_ax.spines['right'].set_color('white')
        self.volume_ax.title.set_color('white')
        self.volume_ax.title.set_fontsize(16)
        self.volume_ax.xaxis.label.set_color('white')
        self.volume_ax.xaxis.label.set_fontsize(14)
        self.volume_ax.yaxis.label.set_color('white')
        self.volume_ax.yaxis.label.set_fontsize(14)
        
        # 减少子图之间的间距
        self.figure.tight_layout()
        plt.subplots_adjust(hspace=0.5)
    
    def update_chart(self, stock_data, basic_info):
        """更新图表数据"""
        self.stock_data = stock_data
        self.basic_info = basic_info
        
        # 更新信息标签
        self._update_info_labels()
        
        # 清除现有图表
        self.price_ax.clear()
        self.volume_ax.clear()
        
        # 重新初始化样式
        self._init_chart_style()
        
        # 提取数据
        # 确保时间戳正确处理为时间格式
        timestamps = []
        for point in stock_data['data_points']:
            time_str = point['time']
            # 尝试不同的时间格式解析
            if isinstance(time_str, str):
                try:
                    if len(time_str) > 10:  # 包含日期和时间
                        dt = datetime.strptime(time_str, '%Y-%m-%d %H:%M:%S')
                    else:  # 可能只有时间
                        dt = datetime.strptime(time_str, '%H:%M:%S')
                    timestamps.append(dt)
                except:
                    # 如果解析失败，保持原样
                    timestamps.append(time_str)
            else:
                timestamps.append(time_str)
        
        close_prices = [point['close'] for point in stock_data['data_points']]
        volumes = [point['volume'] for point in stock_data['data_points']]
        
        # 计算涨跌幅
        price_changes = [(close_prices[i] - close_prices[i-1]) / close_prices[i-1] * 100 
                        for i in range(1, len(close_prices))]
        price_changes.insert(0, 0)  # 第一个数据点涨跌幅为0
        
        # 绘制价格线
        self._plot_price_chart(timestamps, close_prices, price_changes)
        
        # 绘制成交量图
        self._plot_volume_chart(timestamps, volumes, price_changes)
        
        # 刷新画布
        self.canvas.draw()
    
    def _update_info_labels(self):
        """更新股票信息标签"""
        if self.basic_info and self.stock_data:
            stock_name = f"{self.basic_info.get('name', '')} ({self.basic_info.get('code', '')})"
            
            # 获取最新价格和成交量
            data_points = self.stock_data['data_points']
            if data_points:
                latest = data_points[-1]
                previous = data_points[0] if len(data_points) > 1 else latest
                
                # 计算涨跌幅
                change = latest['close'] - previous['close']
                change_pct = (change / previous['close']) * 100
                
                # 设置标签文本
                self.stock_name_label.setText(stock_name)
                self.price_label.setText(f"价格: {latest['close']:.2f}")
                
                # 根据涨跌设置颜色
                if change > 0:
                    color = '#ff0000'  # 红色表示上涨
                    sign = '+'
                elif change < 0:
                    color = '#00ff00'  # 绿色表示下跌
                    sign = ''
                else:
                    color = 'white'
                    sign = ''
                
                self.change_label.setText(f"涨跌幅: <span style='color:{color};'>{sign}{change_pct:.2f}%</span>")
                self.volume_label.setText(f"成交量: {latest['volume']:,}")
    
    def _plot_price_chart(self, timestamps, prices, changes):
        """绘制价格走势图"""
        # 设置标题
        self.price_ax.set_title('分时价格走势', fontsize=16)
        
        # 绘制价格线
        self.price_ax.plot(timestamps, prices, 'w-', linewidth=2)  # 加粗线条
        
        # 高亮显示涨跌幅
        colors = ['#ff0000' if change > 0 else '#00ff00' if change < 0 else 'white' 
                 for change in changes]
        self.price_ax.scatter(timestamps, prices, c=colors, s=20, alpha=0.7)  # 增大点的大小
        
        # 添加网格线
        self.price_ax.grid(True, alpha=0.2, color='white')
        
        # 设置时间刻度格式
        self.price_ax.xaxis.set_major_formatter(plt.FuncFormatter(self._format_time))
        self.price_ax.tick_params(axis='x', rotation=45, labelsize=12)
        
        # 设置价格刻度格式
        self.price_ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f'{x:.2f}'))
        self.price_ax.tick_params(axis='y', labelsize=12)
    
    def _plot_volume_chart(self, timestamps, volumes, changes):
        """绘制成交量图"""
        # 设置标题
        self.volume_ax.set_title('成交量', fontsize=16)
        
        # 绘制成交量柱状图，根据涨跌幅设置颜色
        bars = []
        for i in range(len(timestamps)):
            if i > 0:
                color = '#ff0000' if changes[i] > 0 else '#00ff00' if changes[i] < 0 else '#808080'
            else:
                color = '#808080'  # 第一个数据点
            
            bar = self.volume_ax.bar(timestamps[i], volumes[i], color=color, alpha=0.7)
            bars.append(bar)
        
        # 添加网格线
        self.volume_ax.grid(True, alpha=0.2, color='white')
        
        # 设置时间刻度格式
        self.volume_ax.xaxis.set_major_formatter(plt.FuncFormatter(self._format_time))
        self.volume_ax.tick_params(axis='x', rotation=45, labelsize=12)
        
        # 设置成交量刻度格式（以万为单位）
        self.volume_ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f'{x/10000:.0f}万'))
        self.volume_ax.tick_params(axis='y', labelsize=12)
    
    # 移除了MACD相关方法，只保留价格和成交量图表
    
    def _format_time(self, x, pos):
        """格式化时间显示"""
        try:
            if isinstance(x, str):
                dt = datetime.strptime(x, '%Y-%m-%d %H:%M:%S')
            elif isinstance(x, datetime):
                dt = x
            else:
                return str(x)
            return dt.strftime('%H:%M')
        except:
            return str(x)