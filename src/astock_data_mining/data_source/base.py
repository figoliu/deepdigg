# 数据源基类定义

import abc
from typing import Optional, Dict, Any
import pandas as pd
from astock_data_mining.config.settings import DataSourceConfig


class StockDataSource(abc.ABC):
    """
    股票数据源抽象基类
    定义所有数据源必须实现的接口方法
    """
    
    def __init__(self, api_type: str = 'baostock', config: Optional[DataSourceConfig] = None):
        """
        初始化数据源实例
        
        参数:
            api_type (str): API类型，支持'baostock'或'akshare'
            config (DataSourceConfig, optional): 自定义配置对象
        """
        self.api_type = api_type
        self.config = config if config else DataSourceConfig(api_type=api_type)
    
    @abc.abstractmethod
    def get_minute_data(self, code: str, frequency: str, start_date: str, end_date: str) -> Optional[pd.DataFrame]:
        """
        获取股票分钟级数据
        
        参数:
            code (str): 股票代码，格式为'sh.xxx'或'sz.xxx'
            frequency (str): 数据频率，支持'5min', '15min', '30min', '60min'
            start_date (str): 开始日期，格式为'YYYY-MM-DD'
            end_date (str): 结束日期，格式为'YYYY-MM-DD'
        
        返回:
            pandas.DataFrame: 包含分钟数据的DataFrame，格式符合StockData模型
            如果获取失败，返回None
            
        异常:
            ValueError: 参数无效时抛出
            ConnectionError: 网络连接失败时抛出
            TimeoutError: 请求超时时抛出
        """
        pass
    
    @abc.abstractmethod
    def get_daily_data(self, code: str, start_date: str, end_date: str, adjustflag: int = 3) -> Optional[pd.DataFrame]:
        """
        获取股票日线数据
        
        参数:
            code (str): 股票代码，格式为'sh.xxx'或'sz.xxx'
            start_date (str): 开始日期，格式为'YYYY-MM-DD'
            end_date (str): 结束日期，格式为'YYYY-MM-DD'
            adjustflag (int, optional): 复权类型，1:后复权, 2:前复权, 3:不复权
        
        返回:
            pandas.DataFrame: 包含日线数据的DataFrame
            如果获取失败，返回None
        """
        pass
    
    @abc.abstractmethod
    def connect(self) -> bool:
        """
        连接到数据源
        
        返回:
            bool: 连接是否成功
        """
        pass
    
    @abc.abstractmethod
    def disconnect(self) -> bool:
        """
        断开与数据源的连接
        
        返回:
            bool: 断开是否成功
        """
        pass
    
    def validate_params(self, code: str, start_date: str, end_date: str) -> None:
        """
        验证参数的有效性
        
        参数:
            code (str): 股票代码
            start_date (str): 开始日期
            end_date (str): 结束日期
            
        异常:
            ValueError: 参数无效时抛出
        """
        # 验证股票代码格式
        if not (code.startswith('sh.') or code.startswith('sz.')):
            raise ValueError("股票代码格式必须为'sh.xxx'或'sz.xxx'")
        
        # 验证日期格式（简单验证）
        import re
        date_pattern = r'^\d{4}-\d{2}-\d{2}$'
        if not re.match(date_pattern, start_date):
            raise ValueError("start_date格式必须为'YYYY-MM-DD'")
        if not re.match(date_pattern, end_date):
            raise ValueError("end_date格式必须为'YYYY-MM-DD'")
        
        # 验证开始日期不晚于结束日期
        from datetime import datetime
        start = datetime.strptime(start_date, '%Y-%m-%d')
        end = datetime.strptime(end_date, '%Y-%m-%d')
        if start > end:
            raise ValueError("start_date不能晚于end_date")
    
    def validate_frequency(self, frequency: str) -> None:
        """
        验证频率参数的有效性
        
        参数:
            frequency (str): 数据频率
            
        异常:
            ValueError: 频率无效时抛出
        """
        valid_frequencies = ['5min', '15min', '30min', '60min']
        if frequency not in valid_frequencies:
            raise ValueError(f"频率必须为以下之一: {', '.join(valid_frequencies)}")